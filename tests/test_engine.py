"""抽奖引擎单元测试。"""
from __future__ import annotations

import pytest

from app.core import LotteryEngine, LotteryMode, ParticipantStatus
from app.core.engine import EngineError, NoAvailablePrize, NoEligibleParticipant


class TestDrawOne:
    def test_basic_draw(self, engine, session):
        result = engine.draw_one()
        assert result.participant.name in [p.name for p in session.participants]
        assert result.prize.name == "特等奖"
        assert session.prizes[0].remaining_quantity == 0

    def test_draw_with_specific_prize(self, engine, session):
        prize_id = session.prizes[1].id
        result = engine.draw_one(prize_id=prize_id)
        assert result.prize.name == "一等奖"

    def test_draw_reduces_eligible(self, engine, session):
        before = len(session.eligible_participants())
        engine.draw_one()
        after = len(session.eligible_participants())
        assert after == before - 1

    def test_no_eligible_raises(self, engine, session):
        for p in session.participants:
            p.status = ParticipantStatus.WINNER
        with pytest.raises(NoEligibleParticipant):
            engine.draw_one()

    def test_no_available_prize_raises(self, engine, session):
        session.prizes[0].remaining_quantity = 0
        with pytest.raises(NoAvailablePrize):
            engine.draw_one(session.prizes[0].id)

    def test_allow_repeat_winners(self, session):
        session.allow_repeat_winners = True
        engine = LotteryEngine(session, seed=1)
        engine.draw_one()
        assert len(session.eligible_participants()) == 5  # 不减少


class TestDrawBatch:
    def test_batch_draw(self, engine, session):
        results = engine.draw_batch(3)
        assert len(results) == 3
        assert len(session.eligible_participants()) == 2

    def test_batch_stops_when_out_of_prizes(self, engine, session):
        results = engine.draw_batch(10)
        total_qty = sum(p.total_quantity for p in session.prizes)
        participant_count = len(session.participants)
        # 不可能超过 奖品总数 和 参与者总数 中较小的那个
        assert len(results) == min(total_qty, participant_count)

    def test_batch_zero_count_raises(self, engine):
        with pytest.raises(EngineError):
            engine.draw_batch(0)


class TestVoidAndRedraw:
    def test_void_restores_stock(self, engine, session):
        prize = session.prizes[0]
        result = engine.draw_one(prize.id)
        assert prize.remaining_quantity == 0
        engine.void_result(result.id)
        assert prize.remaining_quantity == 1

    def test_void_restores_participant(self, engine, session):
        result = engine.draw_one(session.prizes[0].id)
        winner = result.participant
        assert winner.status == ParticipantStatus.WINNER
        engine.void_result(result.id)
        assert winner.status == ParticipantStatus.ACTIVE

    def test_void_already_voided_raises(self, engine, session):
        result = engine.draw_one(session.prizes[0].id)
        engine.void_result(result.id)
        with pytest.raises(EngineError):
            engine.void_result(result.id)

    def test_redraw(self, engine, session):
        result = engine.draw_one(session.prizes[0].id)
        new_result = engine.redraw(result.id, "补抽")
        assert new_result.id != result.id
        # Original is voided
        assert session.results[0].is_voided

    def test_redraw_already_voided(self, engine, session):
        result = engine.draw_one(session.prizes[0].id)
        engine.void_result(result.id)
        # redraw on already voided record: should not double-void
        new_result = engine.redraw(result.id, "补抽")
        assert new_result.prize.id == result.prize.id


class TestWeighted:
    def test_weighted_draw(self, session):
        session.mode = LotteryMode.WEIGHTED
        session.participants[0].weight = 10.0
        session.participants[1].weight = 0.1
        engine = LotteryEngine(session, seed=42)
        result = engine.draw_one()
        assert result.participant.name in [p.name for p in session.participants]


class TestStatistics:
    def test_statistics(self, engine, session):
        stats = engine.statistics()
        assert stats["total_participants"] == 5
        assert stats["eligible_participants"] == 5


class TestReset:
    def test_reset(self, engine, session):
        engine.draw_one()
        engine.reset_session()
        assert len(session.results) == 0
        for p in session.participants:
            assert p.status == ParticipantStatus.ACTIVE
        for prize in session.prizes:
            assert prize.remaining_quantity == prize.total_quantity
