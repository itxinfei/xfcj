"""
抽奖引擎模块

实现公平、稳定、可扩展的抽奖核心算法
"""

import random
import secrets
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime
import logging

from .models import (
    Participant, Prize, LotteryResult, LotterySession,
    LotteryMode, ParticipantStatus, PrizeCategory
)
from .exceptions import EngineError, ValidationError


class LotteryEngine:
    """抽奖引擎核心类"""
    
    def __init__(self, session: LotterySession, seed: Optional[int] = None):
        """
        初始化抽奖引擎
        
        Args:
            session: 抽奖会话
            seed: 随机种子，用于可重现的抽奖结果
        """
        self.session = session
        self.logger = logging.getLogger(__name__)
        
        # 设置随机种子
        if seed is not None:
            random.seed(seed)
            self.logger.info(f"使用随机种子: {seed}")
        else:
            # 使用加密安全的随机数生成器
            seed = secrets.randbits(32)
            random.seed(seed)
            self.logger.info(f"生成随机种子: {seed}")
        
        self._validate_session()
    
    def _validate_session(self) -> None:
        """验证抽奖会话的有效性"""
        if not self.session.is_active:
            raise EngineError("抽奖会话未激活")
        
        if not self.session.participants:
            raise EngineError("没有参与者")
        
        if not self.session.prizes:
            raise EngineError("没有奖品")
        
        eligible_count = len(self.session.get_eligible_participants())
        if eligible_count == 0:
            raise EngineError("没有符合条件的参与者")
    
    def draw_single(self, prize_id: Optional[str] = None) -> Optional[LotteryResult]:
        """
        单次抽奖
        
        Args:
            prize_id: 指定奖品ID，如果为None则自动选择
            
        Returns:
            抽奖结果，如果抽奖失败返回None
        """
        try:
            # 获取可用奖品
            if prize_id:
                prize = self._get_prize_by_id(prize_id)
                if not prize or not prize.is_available():
                    raise EngineError(f"奖品 {prize_id} 不可用")
            else:
                prize = self._select_prize()
                if not prize:
                    raise EngineError("没有可用的奖品")
            
            # 获取符合条件的参与者
            eligible_participants = self.session.get_eligible_participants()
            if not eligible_participants:
                raise EngineError("没有符合条件的参与者")
            
            # 根据抽奖模式选择参与者
            winner = self._select_participant(eligible_participants)
            if not winner:
                raise EngineError("参与者选择失败")
            
            # 执行抽奖
            result = self._execute_draw(winner, prize)
            
            self.logger.info(f"抽奖成功: {winner.name} 获得 {prize.name}")
            return result
            
        except Exception as e:
            self.logger.error(f"抽奖失败: {e}")
            raise EngineError(f"抽奖执行失败: {e}")
    
    def draw_batch(self, count: int, prize_id: Optional[str] = None) -> List[LotteryResult]:
        """
        批量抽奖
        
        Args:
            count: 抽奖次数
            prize_id: 指定奖品ID
            
        Returns:
            抽奖结果列表
        """
        if count <= 0:
            raise ValidationError("抽奖次数必须大于0")
        
        results = []
        for i in range(count):
            try:
                result = self.draw_single(prize_id)
                if result:
                    results.append(result)
                else:
                    self.logger.warning(f"第 {i+1} 次抽奖失败")
                    break
            except EngineError as e:
                self.logger.warning(f"第 {i+1} 次抽奖失败: {e}")
                break
        
        return results
    
    def _get_prize_by_id(self, prize_id: str) -> Optional[Prize]:
        """根据ID获取奖品"""
        for prize in self.session.prizes:
            if prize.id == prize_id:
                return prize
        return None
    
    def _select_prize(self) -> Optional[Prize]:
        """选择奖品（按优先级）"""
        available_prizes = self.session.get_available_prizes()
        if not available_prizes:
            return None
        
        # 按优先级排序，优先级高的先抽
        available_prizes.sort(key=lambda p: p.priority, reverse=True)
        return available_prizes[0]
    
    def _select_participant(self, participants: List[Participant]) -> Optional[Participant]:
        """根据抽奖模式选择参与者"""
        if not participants:
            return None
        
        if self.session.mode == LotteryMode.RANDOM:
            return self._random_select(participants)
        elif self.session.mode == LotteryMode.WEIGHTED:
            return self._weighted_select(participants)
        elif self.session.mode == LotteryMode.SEQUENTIAL:
            return self._sequential_select(participants)
        else:
            # 默认使用随机选择
            return self._random_select(participants)
    
    def _random_select(self, participants: List[Participant]) -> Participant:
        """随机选择参与者"""
        return random.choice(participants)
    
    def _weighted_select(self, participants: List[Participant]) -> Participant:
        """权重选择参与者"""
        weights = [p.weight for p in participants]
        total_weight = sum(weights)
        
        if total_weight == 0:
            return random.choice(participants)
        
        # 使用权重随机选择
        return random.choices(participants, weights=weights)[0]
    
    def _sequential_select(self, participants: List[Participant]) -> Participant:
        """顺序选择参与者（按创建时间）"""
        participants.sort(key=lambda p: p.created_at)
        return participants[0]
    
    def _execute_draw(self, winner: Participant, prize: Prize) -> LotteryResult:
        """执行抽奖逻辑"""
        # 消耗奖品数量
        if not prize.consume(1):
            raise EngineError("奖品数量不足")
        
        # 更新参与者状态
        if not self.session.allow_repeat_winners:
            winner.mark_as_winner()
        
        # 创建抽奖结果
        result = LotteryResult(
            session_id=self.session.id,
            participant=winner,
            prize=prize,
            draw_time=datetime.now(),
            draw_mode=self.session.mode
        )
        
        # 添加到会话结果
        self.session.add_result(result)
        
        return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取抽奖统计信息"""
        session_stats = self.session.get_statistics()
        
        # 添加引擎特定统计
        engine_stats = {
            "engine_mode": self.session.mode,
            "allow_repeat_winners": self.session.allow_repeat_winners,
            "last_draw_time": None
        }
        
        if self.session.results:
            last_result = max(self.session.results, key=lambda r: r.draw_time)
            engine_stats["last_draw_time"] = last_result.draw_time.isoformat()
        
        return {**session_stats, **engine_stats}
    
    def reset_session(self) -> None:
        """重置抽奖会话"""
        # 重置参与者状态
        for participant in self.session.participants:
            if participant.status == ParticipantStatus.WINNER:
                participant.status = ParticipantStatus.ACTIVE
        
        # 重置奖品数量
        for prize in self.session.prizes:
            prize.remaining_quantity = prize.total_quantity
        
        # 清空结果
        self.session.results.clear()
        
        # 更新时间戳
        self.session.updated_at = datetime.now()
        
        self.logger.info("抽奖会话已重置")
