"""业务核心层：数据模型 + 引擎 + 仓库。"""
from .models import (
    CATEGORY_LABELS,
    category_label,
    Participant,
    Prize,
    PrizeEligibility,
    LotteryResult,
    LotterySession,
    LotteryMode,
    PrizeCategory,
    ParticipantStatus,
)
from .engine import (
    LotteryEngine,
    EngineError,
    NoEligibleParticipant,
    NoAvailablePrize,
)
from .repository import JsonRepository, SqliteRepository

__all__ = [
    "CATEGORY_LABELS", "category_label",
    "Participant", "Prize", "PrizeEligibility", "LotteryResult", "LotterySession",
    "LotteryMode", "PrizeCategory", "ParticipantStatus",
    "LotteryEngine", "EngineError",
    "NoEligibleParticipant", "NoAvailablePrize",
    "JsonRepository", "SqliteRepository",
]