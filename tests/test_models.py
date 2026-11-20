"""数据模型单元测试。"""
from __future__ import annotations

import pytest

from app.core import (
    LotteryMode,
    LotterySession,
    Participant,
    ParticipantStatus,
    Prize,
    PrizeCategory,
)


class TestParticipant:
    def test_create(self):
        p = Participant(name="张三", department="技术部")
        assert p.name == "张三"
        assert p.status == ParticipantStatus.ACTIVE
        assert p.weight == 1.0

    def test_name_stripped(self):
        p = Participant(name="  张三  ")
        assert p.name == "张三"

    def test_name_empty_raises(self):
        with pytest.raises(ValueError):
            Participant(name="  ")

    def test_phone_pattern_valid(self):
        p = Participant(name="Test", phone="13812345678")
        assert p.phone == "13812345678"

    def test_phone_pattern_invalid(self):
        with pytest.raises(ValueError):
            Participant(name="Test", phone="12345")

    def test_mask_phone(self):
        p = Participant(name="Test", phone="13812345678")
        assert p.mask_phone() == "138****5678"

    def test_mask_phone_none(self):
        p = Participant(name="Test")
        assert p.mask_phone() is None

    def test_is_eligible(self):
        p = Participant(name="Test")
        assert p.is_eligible() is True
        p.status = ParticipantStatus.WINNER
        assert p.is_eligible() is False
        p.status = ParticipantStatus.EXCLUDED
        assert p.is_eligible() is False

    def test_weight_boundary(self):
        p = Participant(name="Test", weight=10.0)
        assert p.weight == 10.0
        with pytest.raises(ValueError):
            Participant(name="Test", weight=11.0)


class TestPrize:
    def test_create(self):
        p = Prize(name="一等奖", total_quantity=3)
        assert p.remaining_quantity == 3
        assert p.is_available

    def test_consume(self):
        p = Prize(name="Prize", total_quantity=3)
        assert p.consume(1) is True
        assert p.remaining_quantity == 2
        assert p.consume(3) is False

    def test_reset(self):
        p = Prize(name="Prize", total_quantity=5)
        p.consume(3)
        p.reset()
        assert p.remaining_quantity == 5

    def test_remaining_gt_total_raises(self):
        with pytest.raises(ValueError):
            Prize(name="Prize", total_quantity=1, remaining_quantity=2)


class TestSession:
    def test_eligible_filter(self, sample_participants):
        session = LotterySession(
            name="Test",
            participants=sample_participants,
        )
        session.participants[0].status = ParticipantStatus.WINNER
        eligible = session.eligible_participants()
        assert len(eligible) == 4

    def test_statistics(self, sample_participants):
        session = LotterySession(
            name="Test",
            participants=sample_participants,
            prizes=[
                Prize(name="A", total_quantity=3, remaining_quantity=2),
                Prize(name="B", total_quantity=1, remaining_quantity=0),
            ],
        )
        stats = session.statistics()
        assert stats["total_participants"] == 5
        assert stats["total_prize_quantity"] == 4
        assert stats["remaining_prize_quantity"] == 2
