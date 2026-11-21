"""持久化回归：关掉再打开，这一场的结果还在。

这几条都是实测出来的：以前活动 id 每次启动重新生成，中奖记录写进库也永远
接不回来；清空结果后旧行又删不掉，历史页跟当前活动对不上。
"""
from __future__ import annotations

import pytest

from app.context import AppContext
from app.core import LotteryEngine, Participant, Prize


@pytest.fixture
def isolated_context(tmp_path, monkeypatch):
    """把 data/ 挪到临时目录，跑完把上下文恢复原样。"""
    monkeypatch.chdir(tmp_path)
    saved = (getattr(AppContext, "session", None),
             getattr(AppContext, "json_repo", None),
             getattr(AppContext, "sqlite_repo", None),
             getattr(AppContext, "settings", None))
    AppContext.session = None
    AppContext.init()
    yield AppContext
    (AppContext.session, AppContext.json_repo,
     AppContext.sqlite_repo, AppContext.settings) = saved


def _boot() -> "object":
    AppContext.session = None
    AppContext.init()
    return AppContext.load_default_session()


def test_session_id_survives_restart(isolated_context):
    first = isolated_context.load_default_session()
    sid = first.id
    second = _boot()
    assert second.id == sid


def test_results_survive_restart(isolated_context):
    session = isolated_context.load_default_session()
    session.participants.append(Participant(name="甲"))
    session.participants.append(Participant(name="乙"))
    session.prizes.append(Prize(name="一等奖", total_quantity=2, remaining_quantity=2))
    isolated_context.save_session()

    engine = LotteryEngine(session, seed=1)
    engine.draw_one(session.prizes[-1].id)
    engine.draw_one(session.prizes[-1].id)
    isolated_context.save_session()

    restarted = _boot()
    assert len(restarted.results) == 2
    assert restarted.prizes[-1].remaining_quantity == 0
    # 结果里的人和奖要换成当前活动里的对象，不是脱离队伍的快照
    assert all(r.participant in restarted.participants for r in restarted.results)
    assert all(r.prize is restarted.prizes[-1] for r in restarted.results)


def test_cleared_results_do_not_resurrect(isolated_context):
    session = isolated_context.load_default_session()
    session.participants.append(Participant(name="甲"))
    session.prizes.append(Prize(name="一等奖", total_quantity=1, remaining_quantity=1))
    isolated_context.save_session()

    LotteryEngine(session, seed=1).draw_one(session.prizes[-1].id)
    isolated_context.save_session()
    sid = session.id
    assert len(isolated_context.sqlite_repo.list_results(sid)) == 1

    session.results.clear()
    session.prizes[-1].reset()
    isolated_context.save_session()
    assert isolated_context.sqlite_repo.list_results(sid) == []

    assert _boot().results == []


def test_first_session_name_follows_settings(isolated_context):
    """首次启动的活动名取设置里的，不是硬编码的占位文案。"""
    session = isolated_context.load_default_session()
    assert session.name == isolated_context.settings.wording.event_name
