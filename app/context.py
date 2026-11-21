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
        """加载或创建默认会话，并把上次的中奖记录接回来。"""
        participants = cls.json_repo.load_participants()
        prizes = cls.json_repo.load_prizes()

        if cls.session is None:
            event_name = ""
            try:
                event_name = (cls.settings.wording.event_name or "").strip()
            except AttributeError:
                event_name = ""
            cls.session = LotterySession(
                name=event_name or "心飞为你飞 2026 年度盛典",
                mode="random",
                allow_repeat_winners=False,
                participants=participants,
                prizes=prizes,
            )
            # 沿用上次的 id，活动才不会每次启动都变成新的一场
            sid = str(cls.json_repo.load_session_meta().get("id") or "").strip()
            if sid:
                cls.session.id = sid
            cls.json_repo.save_session_meta(
                {"id": cls.session.id, "name": cls.session.name})
        else:
            cls.session.participants = participants
            cls.session.prizes = prizes

        cls._restore_results(cls.session)
        return cls.session

    @classmethod
    def _restore_results(cls, session: LotterySession) -> None:
        """把库里这场活动的中奖记录接回来。

        以前重启只恢复人、奖、库存，中奖名单是空的 —— 统计页四个数字全是 0，
        导出也导不出东西，现场电脑崩一次就交代不过去。
        """
        if session.results:
            return
        raw = cls.sqlite_repo.list_results(session.id)
        if not raw:
            return
        by_pid = {p.id: p for p in session.participants}
        by_zid = {z.id: z for z in session.prizes}
        for r in raw:
            # 结果里存的是当时的快照，换成当前活动里同一对象的引用，
            # 否则改权重、改库存以后，两边各说各话。
            r.participant = by_pid.get(r.participant.id, r.participant)
            r.prize = by_zid.get(r.prize.id, r.prize)
            session.results.append(r)

    @classmethod
    def save_session(cls) -> None:
        if cls.session is None:
            return
        cls.json_repo.save_participants(cls.session.participants)
        cls.json_repo.save_prizes(cls.session.prizes)
        cls.json_repo.save_session_meta(
            {"id": cls.session.id, "name": cls.session.name})
        cls.sqlite_repo.upsert_session(cls.session)
        cls.sqlite_repo.replace_results(cls.session.id, cls.session.results)