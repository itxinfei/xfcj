"""仓库层：JSON 主存 + SQLite 活动/历史日志。

设计：
- JSON：参与者、奖品、设置（可手编）
- SQLite：活动会话 + 抽奖结果（断电恢复 / 历史回溯）

数据目录：data/
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .models import (
    LotteryResult,
    Participant,
    Prize,
    LotterySession,
)


# ============================================================
# JSON 仓库
# ============================================================

class JsonRepository:
    """JSON 文件仓库。读写参与者、奖品、设置。"""

    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True, parents=True)
        self._participants_file = self.data_dir / "participants.json"
        self._prizes_file = self.data_dir / "prizes.json"
        self._settings_file = self.data_dir / "settings.json"
        self._session_file = self.data_dir / "current_session.json"

    # ----- 当前活动 -----

    def load_session_meta(self) -> dict:
        """当前活动的最小标识（id / name）。

        LotterySession 一构造就是一个新 UUID。不把 id 落盘的话，
        每次启动都算「另一场活动」，上次的中奖记录再也接不回来。
        """
        if not self._session_file.exists():
            return {}
        try:
            with self._session_file.open("r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError):
            return {}

    def save_session_meta(self, meta: dict) -> None:
        with self._session_file.open("w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

    # ----- 参与者 -----

    def load_participants(self) -> List[Participant]:
        return self._load_list(self._participants_file, Participant)

    def save_participants(self, items: List[Participant]) -> None:
        self._save_list(self._participants_file, items)

    # ----- 奖品 -----

    def load_prizes(self) -> List[Prize]:
        return self._load_list(self._prizes_file, Prize)

    def save_prizes(self, items: List[Prize]) -> None:
        self._save_list(self._prizes_file, items)

    # ----- 设置 -----

    def load_settings(self) -> dict:
        if not self._settings_file.exists():
            return {}
        try:
            with self._settings_file.open("r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}

    def save_settings(self, settings: dict) -> None:
        self._settings_file.parent.mkdir(exist_ok=True, parents=True)
        with self._settings_file.open("w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)

    # ----- helpers -----

    def _load_list(self, path: Path, model):
        if not path.exists():
            return []
        try:
            with path.open("r", encoding="utf-8") as f:
                raw = json.load(f)
            return [model(**item) for item in raw]
        except (json.JSONDecodeError, OSError, ValueError):
            return []

    def _save_list(self, path: Path, items: list) -> None:
        path.parent.mkdir(exist_ok=True, parents=True)
        payload = [item.model_dump(mode="json") for item in items]
        with path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)


# ============================================================
# SQLite 仓库
# ============================================================

class SqliteRepository:
    """SQLite 仓库：会话 + 结果。

    Schema:
        sessions (id, name, mode, allow_repeat, created_at, updated_at, payload)
        results (id, session_id, participant_name, prize_name, draw_time, is_voided, payload)

    payload 字段保存完整 Pydantic dump，便于 schema 演进。
    """

    def __init__(self, db_path: str | Path = "data/lottery.db") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True, parents=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.execute("PRAGMA journal_mode=WAL")  # 断电安全
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id          TEXT PRIMARY KEY,
                    name        TEXT NOT NULL,
                    mode        TEXT NOT NULL,
                    allow_repeat INTEGER NOT NULL DEFAULT 0,
                    created_at  TEXT NOT NULL,
                    updated_at  TEXT NOT NULL,
                    is_active   INTEGER NOT NULL DEFAULT 1,
                    payload     TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS results (
                    id                TEXT PRIMARY KEY,
                    session_id        TEXT NOT NULL,
                    participant_name  TEXT,
                    prize_name        TEXT,
                    draw_time         TEXT NOT NULL,
                    is_voided         INTEGER NOT NULL DEFAULT 0,
                    payload           TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                          ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_results_session
                    ON results(session_id);
                CREATE INDEX IF NOT EXISTS idx_results_time
                    ON results(draw_time);
            """)

    # ----- 会话 -----

    def upsert_session(self, session: LotterySession) -> None:
        payload = session.model_dump(mode="json")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sessions
                    (id, name, mode, allow_repeat, created_at, updated_at, is_active, payload)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name=excluded.name,
                    mode=excluded.mode,
                    allow_repeat=excluded.allow_repeat,
                    updated_at=excluded.updated_at,
                    is_active=excluded.is_active,
                    payload=excluded.payload
                """,
                (
                    session.id,
                    session.name,
                    session.mode,
                    int(session.allow_repeat_winners),
                    session.created_at.isoformat(),
                    session.updated_at.isoformat(),
                    int(session.is_active),
                    json.dumps(payload, ensure_ascii=False),
                ),
            )

    def load_session(self, session_id: str) -> Optional[LotterySession]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload FROM sessions WHERE id=?", (session_id,)
            ).fetchone()
        if not row:
            return None
        return LotterySession(**json.loads(row[0]))

    def list_sessions(self) -> List[dict]:
        """返回所有会话的概要（不含完整 participants/prizes）。"""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, name, mode, created_at, updated_at, "
                "(SELECT COUNT(*) FROM results WHERE session_id = sessions.id) AS result_count "
                "FROM sessions ORDER BY updated_at DESC"
            ).fetchall()
        return [
            {
                "id": r[0],
                "name": r[1],
                "mode": r[2],
                "created_at": r[3],
                "updated_at": r[4],
                "result_count": r[5],
            }
            for r in rows
        ]

    def delete_session(self, session_id: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM sessions WHERE id=?", (session_id,))

    def rename_session(self, session_id: str, name: str) -> None:
        """只改名字。payload 里也存了一份，两处一起改，不然重新载入会打回旧名。"""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload FROM sessions WHERE id=?", (session_id,)
            ).fetchone()
            if not row:
                return
            payload = json.loads(row[0])
            payload["name"] = name
            conn.execute(
                "UPDATE sessions SET name=?, updated_at=?, payload=? WHERE id=?",
                (name, datetime.now().isoformat(), json.dumps(payload, ensure_ascii=False),
                 session_id),
            )

    # ----- 结果 -----

    def insert_result(self, result: LotteryResult) -> None:
        payload = result.model_dump(mode="json")
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO results
                    (id, session_id, participant_name, prize_name, draw_time,
                     is_voided, payload)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result.id,
                    result.session_id,
                    result.participant.name,
                    result.prize.name,
                    result.draw_time.isoformat(),
                    int(result.is_voided),
                    json.dumps(payload, ensure_ascii=False),
                ),
            )

    def list_results(self, session_id: str) -> List[LotteryResult]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT payload FROM results WHERE session_id=? ORDER BY draw_time",
                (session_id,),
            ).fetchall()
        return [LotteryResult(**json.loads(r[0])) for r in rows]

    def replace_results(self, session_id: str, results: List[LotteryResult]) -> None:
        """整场结果一次写齐：先删这个会话的旧行，再逐条插。

        只做 upsert 的话，界面上已经清掉/作废掉的行会一直留在库里，
        历史页翻出来跟当前活动对不上。
        """
        with self._connect() as conn:
            conn.execute("DELETE FROM results WHERE session_id=?", (session_id,))
            for r in results:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO results
                        (id, session_id, participant_name, prize_name, draw_time,
                         is_voided, payload)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        r.id,
                        session_id,
                        r.participant.name,
                        r.prize.name,
                        r.draw_time.isoformat(),
                        int(r.is_voided),
                        json.dumps(r.model_dump(mode="json"), ensure_ascii=False),
                    ),
                )

    def delete_results(self, session_id: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM results WHERE session_id=?", (session_id,))

    # ----- 备份 -----

    def backup_to(self, dest: str | Path) -> Path:
        """拷贝 sqlite db 到目标路径。"""
        dest = Path(dest)
        dest.parent.mkdir(exist_ok=True, parents=True)
        import shutil
        shutil.copy2(self.db_path, dest)
        return dest