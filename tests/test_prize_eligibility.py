"""奖项级参与范围：部门、工号段、只抽没中过的人。

现场问得最多的三句话，对应这三个条件。这里守两件事：
写进去的条件真的会筛池子；没写条件的奖项，行为和以前一字不差。
"""
from __future__ import annotations

import pytest

from app.core import LotteryEngine, Prize, PrizeEligibility
from app.core.engine import NoEligibleParticipant


def _prize(**rule) -> Prize:
    return Prize(
        name="限定奖",
        total_quantity=5,
        remaining_quantity=5,
        eligibility=PrizeEligibility(**rule),
    )


def test_empty_rule_keeps_everyone(session):
    """没设过范围的奖项，可抽人数必须等于全场的活跃人数。"""
    assert session.prizes[0].eligibility.is_empty
    assert len(LotteryEngine(session, seed=1).eligible()) == 5
    assert len(LotteryEngine(session, seed=1).eligible(session.prizes[0])) == 5


def test_department_filter(session):
    prize = _prize(departments=["技术部"])
    names = [p.name for p in LotteryEngine(session, seed=1).eligible(prize)]
    assert names == ["张三", "赵六"], f"技术部应正好两人，实得 {names}"


def test_employee_id_prefix(session):
    prize = _prize(employee_id_prefix="P003")
    names = [p.name for p in LotteryEngine(session, seed=1).eligible(prize)]
    assert names == ["王五"], f"工号 P003 只有王五，实得 {names}"


def test_conditions_stack(session):
    """部门和工号同时写，是两个条件都满足，不是任选其一。"""
    prize = _prize(departments=["技术部"], employee_id_prefix="P004")
    names = [p.name for p in LotteryEngine(session, seed=1).eligible(prize)]
    assert names == ["赵六"], f"实得 {names}"


def test_only_unwon_ignores_already_won(session):
    """「仅未中奖者」看的是结果记录，不是状态位。

    允许重复中奖时中奖者状态也会标成 WINNER（否则名单上看不出他中过），
    但他依然留在可抽池子里 —— 这两件事互不干扰。
    """
    session.allow_repeat_winners = True
    first = LotteryEngine(session, seed=1).draw_one(session.prizes[0].id)
    assert first.participant.status.name == "WINNER", "中奖者状态应被标记"
    assert first.participant in session.eligible_participants(), "重复模式池子里还得有他"

    prize = _prize(only_unwon=True)
    names = [p.name for p in LotteryEngine(session, seed=1).eligible(prize)]
    assert first.participant.name not in names, "刚中过奖的人又进了「仅未中奖者」的池子"
    assert len(names) == 4, f"应剩 4 人，实得 {len(names)}"


def test_draw_one_stays_inside_scope(session):
    """连抽 5 次，中奖者必须全是市场部那一个 —— 滚动里滚出别人就是这里漏了。"""
    session.allow_repeat_winners = True
    prize = _prize(departments=["市场部"])
    session.prizes.append(prize)
    engine = LotteryEngine(session, seed=7)
    winners = {engine.draw_one(prize.id).participant.name for _ in range(5)}
    assert winners == {"李四"}, f"抽出了范围外的人：{winners}"


def test_empty_scope_raises_instead_of_drawing(session):
    prize = _prize(departments=["不存在的部门"])
    session.prizes.append(prize)
    with pytest.raises(NoEligibleParticipant):
        LotteryEngine(session, seed=1).draw_one(prize.id)


def test_rule_normalizes_input():
    rule = PrizeEligibility(
        departments=["技术部", " 市场部 ", "技术部", ""],
        employee_id_prefix="  A  ",
        only_unwon=True,
    )
    assert rule.departments == ["技术部", "市场部"], f"实得 {rule.departments}"
    assert rule.employee_id_prefix == "A", f"实得 {rule.employee_id_prefix!r}"
    label = rule.label()
    assert label == "限 技术部、市场部，工号 A 开头，仅未中奖者", label


def test_legacy_prize_data_still_loads():
    """老数据文件里没有 eligibility 字段，读进来必须是不限。"""
    p = Prize.model_validate(
        {"name": "老奖项", "total_quantity": 1, "remaining_quantity": 1}
    )
    assert p.eligibility.is_empty
    assert p.eligibility.label() == ""
