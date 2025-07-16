"""
数据模型定义

使用Pydantic定义所有数据模型，确保数据验证和类型安全
"""

from datetime import datetime
from typing import List, Optional, Dict, Any, Union
from enum import Enum
from uuid import uuid4, UUID
from pydantic import BaseModel, Field, field_validator, model_validator, ConfigDict, field_serializer
from pathlib import Path

from .exceptions import ValidationError

 
class ParticipantStatus(str, Enum):
    """参与者状态枚举"""
    ACTIVE = "active"           # 活跃状态，可参与抽奖
    INACTIVE = "inactive"       # 非活跃状态，不参与抽奖
    WINNER = "winner"          # 已中奖状态
    EXCLUDED = "excluded"      # 被排除状态


class PrizeCategory(str, Enum):
    """奖品类别枚举"""
    GRAND = "grand"            # 特等奖
    FIRST = "first"            # 一等奖
    SECOND = "second"          # 二等奖
    THIRD = "third"            # 三等奖
    CONSOLATION = "consolation" # 安慰奖
    CUSTOM = "custom"          # 自定义奖品


class LotteryMode(str, Enum):
    """抽奖模式枚举"""
    RANDOM = "random"          # 随机抽奖
    SEQUENTIAL = "sequential"  # 顺序抽奖
    WEIGHTED = "weighted"      # 权重抽奖
    HOUSE = "house"           # 购房抽签


class Participant(BaseModel):
    """参与者数据模型"""
    
    id: str = Field(default_factory=lambda: str(uuid4()), description="参与者唯一ID")
    name: str = Field(..., min_length=1, max_length=100, description="参与者姓名")
    employee_id: Optional[str] = Field(None, max_length=50, description="员工编号")
    department: Optional[str] = Field(None, max_length=100, description="部门")
    phone: Optional[str] = Field(None, pattern=r'^1[3-9]\d{9}$', description="手机号码")
    email: Optional[str] = Field(None, pattern=r'^[^@]+@[^@]+\.[^@]+$', description="邮箱地址")
    status: ParticipantStatus = Field(default=ParticipantStatus.ACTIVE, description="参与者状态")
    weight: float = Field(default=1.0, ge=0.0, le=10.0, description="抽奖权重")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="扩展信息")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")
    
    model_config = ConfigDict(use_enum_values=True)

    @field_serializer('created_at', 'updated_at')
    def serialize_datetime(self, value: datetime) -> str:
        return value.isoformat()
    
    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValidationError("参与者姓名不能为空")
        return v.strip()

    @field_validator('weight')
    @classmethod
    def validate_weight(cls, v):
        if v < 0:
            raise ValidationError("权重不能为负数")
        return v
    
    def is_eligible(self) -> bool:
        """检查是否有资格参与抽奖"""
        return self.status == ParticipantStatus.ACTIVE
    
    def mark_as_winner(self) -> None:
        """标记为中奖者"""
        self.status = ParticipantStatus.WINNER
        self.updated_at = datetime.now()


class Prize(BaseModel):
    """奖品数据模型"""
    
    id: str = Field(default_factory=lambda: str(uuid4()), description="奖品唯一ID")
    name: str = Field(..., min_length=1, max_length=200, description="奖品名称")
    category: PrizeCategory = Field(default=PrizeCategory.CUSTOM, description="奖品类别")
    description: Optional[str] = Field(None, max_length=1000, description="奖品描述")
    value: Optional[float] = Field(None, ge=0, description="奖品价值")
    total_quantity: int = Field(..., ge=1, description="奖品总数量")
    remaining_quantity: int = Field(..., ge=0, description="剩余数量")
    image_path: Optional[str] = Field(None, description="奖品图片路径")
    priority: int = Field(default=0, description="抽奖优先级，数字越大优先级越高")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="扩展信息")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")
    
    model_config = ConfigDict(use_enum_values=True)

    @field_serializer('created_at', 'updated_at')
    def serialize_datetime(self, value: datetime) -> str:
        return value.isoformat()

    @model_validator(mode='after')
    def validate_quantities(self):
        if self.remaining_quantity > self.total_quantity:
            raise ValidationError("剩余数量不能大于总数量")
        return self

    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValidationError("奖品名称不能为空")
        return v.strip()
    
    def is_available(self) -> bool:
        """检查奖品是否可用"""
        return self.remaining_quantity > 0
    
    def consume(self, quantity: int = 1) -> bool:
        """消耗奖品数量"""
        if self.remaining_quantity >= quantity:
            self.remaining_quantity -= quantity
            self.updated_at = datetime.now()
            return True
        return False
    
    def get_availability_rate(self) -> float:
        """获取可用率"""
        if self.total_quantity == 0:
            return 0.0
        return self.remaining_quantity / self.total_quantity


class LotteryResult(BaseModel):
    """抽奖结果数据模型"""

    id: str = Field(default_factory=lambda: str(uuid4()), description="结果唯一ID")
    session_id: str = Field(..., description="抽奖会话ID")
    participant: Participant = Field(..., description="中奖参与者")
    prize: Prize = Field(..., description="获得的奖品")
    draw_time: datetime = Field(default_factory=datetime.now, description="抽奖时间")
    draw_mode: LotteryMode = Field(default=LotteryMode.RANDOM, description="抽奖模式")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="扩展信息")

    model_config = ConfigDict(use_enum_values=True)

    @field_serializer('draw_time')
    def serialize_datetime(self, value: datetime) -> str:
        return value.isoformat()

    def to_display_text(self) -> str:
        """转换为显示文本"""
        return f"{self.participant.name} 获得 {self.prize.name}"


class LotterySession(BaseModel):
    """抽奖会话数据模型"""

    id: str = Field(default_factory=lambda: str(uuid4()), description="会话唯一ID")
    name: str = Field(..., min_length=1, max_length=200, description="会话名称")
    description: Optional[str] = Field(None, max_length=1000, description="会话描述")
    mode: LotteryMode = Field(default=LotteryMode.RANDOM, description="抽奖模式")
    participants: List[Participant] = Field(default_factory=list, description="参与者列表")
    prizes: List[Prize] = Field(default_factory=list, description="奖品列表")
    results: List[LotteryResult] = Field(default_factory=list, description="抽奖结果")
    allow_repeat_winners: bool = Field(default=False, description="是否允许重复中奖")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")
    is_active: bool = Field(default=True, description="是否活跃")

    model_config = ConfigDict(use_enum_values=True)

    @field_serializer('created_at', 'updated_at')
    def serialize_datetime(self, value: datetime) -> str:
        return value.isoformat()

    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValidationError("会话名称不能为空")
        return v.strip()

    def get_eligible_participants(self) -> List[Participant]:
        """获取有资格参与抽奖的参与者"""
        if self.allow_repeat_winners:
            return [p for p in self.participants if p.status == ParticipantStatus.ACTIVE]
        else:
            return [p for p in self.participants if p.is_eligible()]

    def get_available_prizes(self) -> List[Prize]:
        """获取可用的奖品"""
        return [p for p in self.prizes if p.is_available()]

    def add_participant(self, participant: Participant) -> None:
        """添加参与者"""
        # 检查是否已存在
        for existing in self.participants:
            if existing.id == participant.id:
                raise ValidationError(f"参与者 {participant.name} 已存在")

        self.participants.append(participant)
        self.updated_at = datetime.now()

    def add_prize(self, prize: Prize) -> None:
        """添加奖品"""
        # 检查是否已存在
        for existing in self.prizes:
            if existing.id == prize.id:
                raise ValidationError(f"奖品 {prize.name} 已存在")

        self.prizes.append(prize)
        self.updated_at = datetime.now()

    def add_result(self, result: LotteryResult) -> None:
        """添加抽奖结果"""
        result.session_id = self.id
        self.results.append(result)
        self.updated_at = datetime.now()

    def get_statistics(self) -> Dict[str, Any]:
        """获取会话统计信息"""
        total_participants = len(self.participants)
        eligible_participants = len(self.get_eligible_participants())
        total_prizes = sum(p.total_quantity for p in self.prizes)
        remaining_prizes = sum(p.remaining_quantity for p in self.prizes)
        total_results = len(self.results)

        return {
            "total_participants": total_participants,
            "eligible_participants": eligible_participants,
            "total_prizes": total_prizes,
            "remaining_prizes": remaining_prizes,
            "drawn_prizes": total_prizes - remaining_prizes,
            "total_results": total_results,
            "completion_rate": (total_prizes - remaining_prizes) / total_prizes if total_prizes > 0 else 0.0
        }
