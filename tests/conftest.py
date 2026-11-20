"""pytest fixtures · 业务逻辑层共用。"""
from __future__ import annotations

import pytest

from app.core import (
    LotteryEngine,
    LotteryMode,
    LotterySession,
    Participant,
    Prize,
)


@pytest.fixture
def sample_participants() -> list[Participant]:
    return [
        Participant(name="张三", employee_id="P001", department="技术部"),
        Participant(name="李四", employee_id="P002", department="市场部"),
        Participant(name="王五", employee_id="P003", department="财务部"),
        Participant(name="赵六", employee_id="P004", department="技术部"),
        Participant(name="钱七", employee_id="P005", department="人事部"),
    ]


@pytest.fixture
def sample_prizes() -> list[Prize]:
    return [
        Prize(name="特等奖", category="grand", total_quantity=1, remaining_quantity=1, priority=5),
        Prize(name="一等奖", category="first", total_quantity=2, remaining_quantity=2, priority=4),
        Prize(name="二等奖", category="second", total_quantity=3, remaining_quantity=3, priority=3),
    ]


@pytest.fixture
def session(sample_participants, sample_prizes) -> LotterySession:
    return LotterySession(
        name="测试活动",
        mode=LotteryMode.RANDOM,
        participants=list(sample_participants),
        prizes=list(sample_prizes),
    )


@pytest.fixture
def engine(session) -> LotteryEngine:
    return LotteryEngine(session, seed=42)
