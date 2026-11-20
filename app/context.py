"""应用上下文：单例，集中管理 session / 仓库 / 主窗口。

简单实现 — 模块级单例。
"""
from __future__ import annotations

from typing import Optional

from app.core import (
    JsonRepository,
    LotterySession,
    Participant,
    Prize,
    SqliteRepository,
)
from app.core.settings import Settings


class AppContext:
    """应用全局状态。"""

    json_repo: JsonRepository
    sqlite_repo: SqliteRepository
    settings: Settings
    session: Optional[LotterySession] = None

    @classmethod
    def init(cls) -> None:
        cls.json_repo = JsonRepository("data")
        cls.sqlite_repo = SqliteRepository("data/lottery.db")
        cls.settings = Settings.load(cls.json_repo)
        try:
            cls.json_repo.save_settings(cls.settings.to_json_dict())
        except Exception:
            pass

    @classmethod
    def load_default_session(cls) -> LotterySession:
        """加载或创建默认会话。"""
        participants = cls.json_repo.load_participants()
        prizes = cls.json_repo.load_prizes()

        if cls.session is None:
            cls.session = LotterySession(
                name="XX 公司 2026 年度盛典",
                mode="random",
                allow_repeat_winners=False,
                participants=participants,
                prizes=prizes,
            )
        else:
            cls.session.participants = participants
            cls.session.prizes = prizes

        return cls.session

    @classmethod
    def save_session(cls) -> None:
        if cls.session is None:
            return
        cls.json_repo.save_participants(cls.session.participants)
        cls.json_repo.save_prizes(cls.session.prizes)
        cls.sqlite_repo.upsert_session(cls.session)
        for r in cls.session.results:
            cls.sqlite_repo.insert_result(r)