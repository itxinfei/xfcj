"""Pydantic 数据模型。

设计原则：
- 严格类型校验，手机号 / 邮箱用正则
- 状态用 Enum，可序列化
- 数量 / 权重有边界
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator, model_validator


# ============================================================
# Enums
# ============================================================

class ParticipantStatus(str, Enum):
    """参与者状态。"""
    ACTIVE = "active"           # 活跃，可参与
    WINNER = "winner"           # 已中奖
    EXCLUDED = "excluded"       # 已排除


class PrizeCategory(str, Enum):
    """奖品等级。"""
    GRAND = "grand"             # 特等奖
    FIRST = "first"             # 一等奖
    SECOND = "second"           # 二等奖
    THIRD = "third"             # 三等奖
    CONSOLATION = "consolation" # 纪念奖
    CUSTOM = "custom"           # 自定义


# 上屏一律用中文，别把 grand / consolation 这种值直接怼到界面上
CATEGORY_LABELS: Dict[PrizeCategory, str] = {
    PrizeCategory.GRAND: "特等奖",
    PrizeCategory.FIRST: "一等奖",
    PrizeCategory.SECOND: "二等奖",
    PrizeCategory.THIRD: "三等奖",
    PrizeCategory.CONSOLATION: "纪念奖",
    PrizeCategory.CUSTOM: "其他",
}


def category_label(value: object) -> str:
    """把枚举、字符串都换成中文名；认不出来就原样返回。"""
    if isinstance(value, PrizeCategory):
        return CATEGORY_LABELS.get(value, value.value)
    try:
        return CATEGORY_LABELS[PrizeCategory(str(value))]
    except (ValueError, KeyError):
        return str(value)


class LotteryMode(str, Enum):
    """抽奖模式。"""
    RANDOM = "random"           # 纯随机
    WEIGHTED = "weighted"       # 权重
    SEQUENTIAL = "sequential"   # 顺序


# ============================================================
# Participant
# ============================================================

class Participant(BaseModel):
    """参与者。

    name 是唯一必填。其它字段都可空。
    weight 在 WEIGHTED 模式下生效。
    """

    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str = Field(..., min_length=1, max_length=100)
    employee_id: Optional[str] = Field(None, max_length=50)
    department: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, pattern=r"^1[3-9]\d{9}$")
    email: Optional[str] = Field(None, pattern=r"^[^@]+@[^@]+\.[^@]+$")
    weight: float = Field(default=1.0, ge=0.0, le=10.0)
    status: ParticipantStatus = ParticipantStatus.ACTIVE
    avatar_path: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)

    model_config = ConfigDict(use_enum_values=True)

    @field_validator("name")
    @classmethod
    def _strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("参与者姓名不能为空")
        return v

    @field_serializer("created_at")
    def _ser_dt(self, v: datetime) -> str:
        return v.isoformat()

    def mask_phone(self) -> Optional[str]:
        """返回脱敏手机号 133****7777。None 时原样返回。"""
        if not self.phone or len(self.phone) != 11:
            return self.phone
        return f"{self.phone[:3]}****{self.phone[7:]}"

    def is_eligible(self) -> bool:
        """是否具备参与抽奖的资格（活跃且未中奖、未排除）。"""
        return self.status == ParticipantStatus.ACTIVE


# ============================================================
# Prize
# ============================================================

class PrizeEligibility(BaseModel):
    """单个奖项的参与范围。

    三个条件全是空，就是全公司一起抽，跟以前一样。
    这里只做「收窄范围」，不做「指定到人」——后者在国内的促销场景里
    属于法定禁止的内定中奖（反不正当竞争法第十一条），代码里不留这个口子。
    """

    departments: List[str] = Field(
        default_factory=list, description="只抽这些部门/组别，空表示不限")
    employee_id_prefix: str = Field(
        "", max_length=20, description="工号以此开头，空表示不限")
    only_unwon: bool = Field(
        False, description="只抽本次还没中过任何奖的人，福利轮常用")

    @field_validator("departments")
    @classmethod
    def _strip_depts(cls, v: List[str]) -> List[str]:
        seen: List[str] = []
        for d in v:
            d = (d or "").strip()
            if d and d not in seen:
                seen.append(d)
        return seen

    @field_validator("employee_id_prefix")
    @classmethod
    def _strip_prefix(cls, v: str) -> str:
        return (v or "").strip()

    @property
    def is_empty(self) -> bool:
        return not self.departments and not self.employee_id_prefix and not self.only_unwon

    def label(self) -> str:
        """给人看的一句话，奖品卡和抽奖页用同一个。"""
        parts: List[str] = []
        if self.departments:
            parts.append("限 " + "、".join(self.departments))
        if self.employee_id_prefix:
            parts.append(f"工号 {self.employee_id_prefix} 开头")
        if self.only_unwon:
            parts.append("仅未中奖者")
        return "，".join(parts)


class Prize(BaseModel):
    """奖品。

    total_quantity 是总数，remaining_quantity 是剩余。
    priority 越大越靠前抽（GRAND > FIRST > ... > CUSTOM）。
    eligibility 是这一个奖项自己的参与范围，空着就是全员。
    """

    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str = Field(..., min_length=1, max_length=200)
    category: PrizeCategory = PrizeCategory.CUSTOM
    description: Optional[str] = Field(None, max_length=1000)
    value: Optional[float] = Field(None, ge=0)
    total_quantity: int = Field(..., ge=1)
    remaining_quantity: int = Field(..., ge=0)
    image_path: Optional[str] = None
    priority: int = 0
    metadata: Dict[str, Any] = Field(default_factory=dict)
    eligibility: PrizeEligibility = Field(default_factory=PrizeEligibility)
    created_at: datetime = Field(default_factory=datetime.now)

    model_config = ConfigDict(use_enum_values=True)

    @field_validator("name")
    @classmethod
    def _strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("奖品名称不能为空")
        return v

    @model_validator(mode="before")
    @classmethod
    def _default_remaining(cls, values):
        if values.get("remaining_quantity") is None and values.get("total_quantity") is not None:
            values["remaining_quantity"] = values["total_quantity"]
        return values

    @model_validator(mode="after")
    def _check_remaining(self):
        if self.remaining_quantity > self.total_quantity:
            raise ValueError("剩余数量不能大于总数量")
        return self

    @field_serializer("created_at")
    def _ser_dt(self, v: datetime) -> str:
        return v.isoformat()

    @property
    def is_available(self) -> bool:
        return self.remaining_quantity > 0

    def consume(self, n: int = 1) -> bool:
        """消耗 n 个奖品。成功返回 True。"""
        if self.remaining_quantity < n:
            return False
        self.remaining_quantity -= n
        return True

    def reset(self) -> None:
        """重置剩余数量。"""
        self.remaining_quantity = self.total_quantity


# ============================================================
# LotteryResult
# ============================================================

class LotteryResult(BaseModel):
    """一次抽奖的结果。"""

    id: str = Field(default_factory=lambda: str(uuid4()))
    session_id: str
    participant: Participant
    prize: Prize
    draw_time: datetime = Field(default_factory=datetime.now)
    draw_mode: LotteryMode = LotteryMode.RANDOM
    is_voided: bool = False  # 是否被作废
    void_reason: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(use_enum_values=True)

    @field_serializer("draw_time")
    def _ser_dt(self, v: datetime) -> str:
        return v.isoformat()

    def display(self) -> str:
        return f"{self.participant.name} 获得 {self.prize.name}"


# ============================================================
# LotterySession
# ============================================================

class LotterySession(BaseModel):
    """一次活动（可能跨多个奖项）。"""

    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    mode: LotteryMode = LotteryMode.RANDOM
    allow_repeat_winners: bool = False
    participants: List[Participant] = Field(default_factory=list)
    prizes: List[Prize] = Field(default_factory=list)
    results: List[LotteryResult] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = True

    model_config = ConfigDict(use_enum_values=True)

    @field_validator("name")
    @classmethod
    def _strip_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("会话名称不能为空")
        return v

    @field_serializer("created_at", "updated_at")
    def _ser_dt(self, v: datetime) -> str:
        return v.isoformat()

    def eligible_participants(self) -> List[Participant]:
        """当前可抽的人。

        允许重复中奖时，已中奖的人放回池子；不允许时只留活跃的。
        这两个分支以前写成一模一样的两行，等于「允许重复中奖」
        这个开关从来没生效过。
        """
        if self.allow_repeat_winners:
            return [
                p for p in self.participants
                if p.status != ParticipantStatus.EXCLUDED
            ]
        return [p for p in self.participants if p.status == ParticipantStatus.ACTIVE]

    def available_prizes(self) -> List[Prize]:
        return [p for p in self.prizes if p.is_available]

    def statistics(self) -> Dict[str, Any]:
        total_prize_qty = sum(p.total_quantity for p in self.prizes)
        remaining_qty = sum(p.remaining_quantity for p in self.prizes)
        return {
            "total_participants": len(self.participants),
            "eligible_participants": len(self.eligible_participants()),
            "total_prize_quantity": total_prize_qty,
            "remaining_prize_quantity": remaining_qty,
            "drawn_count": len(self.results),
            "completion_rate": (
                (total_prize_qty - remaining_qty) / total_prize_qty
                if total_prize_qty > 0 else 0.0
            ),
        }