"""
抽奖引擎模块
实现抽奖的核心逻辑
"""
import random
import time  # 引入time模块用于基于时间的随机性
import hashlib  # 引入hashlib用于添加加密随机性
from typing import List, Optional, Tuple, Dict, Any

from .models import Participant, Prize, DrawResult


class LotteryEngine:
    """抽奖引擎类"""
    
    def __init__(self):
        """初始化抽奖引擎"""
        self.participants: List[Participant] = []
        self.prizes: List[Prize] = []
        self.results: List[DrawResult] = []
        self.allow_repeat = False  # 是否允许重复中奖
        
    def set_participants(self, participants: List[Participant]) -> None:
        """
        设置参与者列表
        
        Args:
            participants: 参与者列表
        """
        self.participants = participants
        
    def set_prizes(self, prizes: List[Prize]) -> None:
        """
        设置奖品列表
        
        Args:
            prizes: 奖品列表
        """
        self.prizes = prizes
        
    def get_available_participants(self) -> List[Participant]:
        """
        获取可参与抽奖的人员列表
        
        Returns:
            可参与抽奖的人员列表
        """
        if self.allow_repeat:
            return self.participants.copy()
        else:
            return [p for p in self.participants if not p.is_winner]
            
    def get_available_prizes(self) -> List[Prize]:
        """
        获取可用的奖品列表
        
        Returns:
            可用的奖品列表
        """
        return [p for p in self.prizes if p.remaining > 0]
        
    def can_draw(self) -> bool:
        """
        检查是否可以进行抽奖
        
        Returns:
            是否可以抽奖
        """
        return len(self.get_available_participants()) > 0 and len(self.get_available_prizes()) > 0
        
    def draw(self, prize: Prize, count: int = 1) -> List[DrawResult]:
        """
        进行抽奖
        
        Args:
            prize: 要抽取的奖品
            count: 抽取人数
            
        Returns:
            抽奖结果列表
        """
        if prize.remaining < count:
            count = prize.remaining
            
        available_participants = self.get_available_participants()
        if len(available_participants) < count:
            count = len(available_participants)
            
        if count <= 0:
            return []
            
        # 随机选择获奖者
        winners = random.sample(available_participants, count)
        
        # 创建抽奖结果
        results = []
        for winner in winners:
            result = DrawResult(prize, winner)
            self.results.append(result)
            results.append(result)
            
            # 如果不允许重复中奖，从可用参与者中移除
            if not self.allow_repeat:
                available_participants = [p for p in available_participants if p != winner]
                
        return results
        
    def draw_all_prizes(self) -> List[DrawResult]:
        """
        抽取所有奖品
        
        Returns:
            所有抽奖结果
        """
        results = []
        for prize in self.get_available_prizes():
            prize_results = self.draw(prize, prize.remaining)
            results.extend(prize_results)
            
        return results
        
    def reset(self) -> None:
        """重置抽奖状态"""
        # 重置所有参与者的中奖状态
        for participant in self.participants:
            participant.is_winner = False
            participant.prize_name = None
            
        # 重置所有奖品的剩余数量和获奖者列表
        for prize in self.prizes:
            prize.remaining = prize.count
            prize.winners = []
            
        # 清空抽奖结果
        self.results = []
        
    def get_stats(self) -> Dict[str, Any]:
        """
        获取抽奖统计信息
        
        Returns:
            统计信息字典
        """
        total_participants = len(self.participants)
        available_participants = len(self.get_available_participants())
        total_prizes = sum(p.count for p in self.prizes)
        remaining_prizes = sum(p.remaining for p in self.prizes)
        
        return {
            "total_participants": total_participants,
            "available_participants": available_participants,
            "total_prizes": total_prizes,
            "remaining_prizes": remaining_prizes,
            "drawn_prizes": total_prizes - remaining_prizes,
            "winners_count": len([p for p in self.participants if p.is_winner]),
            "allow_repeat": self.allow_repeat
        }
        
    def get_prize_by_name(self, name: str) -> Optional[Prize]:
        """
        根据名称获取奖品
        
        Args:
            name: 奖品名称
            
        Returns:
            奖品对象，如果未找到则返回None
        """
        for prize in self.prizes:
            if prize.name == name:
                return prize
        return None
        
    def get_participant_by_name(self, name: str) -> Optional[Participant]:
        """
        根据名称获取参与者
        
        Args:
            name: 参与者名称
            
        Returns:
            参与者对象，如果未找到则返回None
        """
        for participant in self.participants:
            if participant.name == name:
                return participant
        return None
        
    def get_random_prize(self) -> Optional[Prize]:
        """
        获取一个随机奖品
        
        Returns:
            随机奖品对象，如果没有可用奖品则返回None
        """
        available_prizes = self.get_available_prizes()
        if not available_prizes:
            return None
            
        # 增强随机性：使用当前时间和奖品列表的哈希值作为种子
        seed_str = f"{time.time()}_{','.join([p.name for p in available_prizes])}"
        seed = int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % 10000000
        random.seed(seed)
        
        # 随机洗牌
        shuffled_prizes = available_prizes.copy()
        random.shuffle(shuffled_prizes)
        
        # 重置随机种子，以免影响后续操作
        random.seed()
        
        return shuffled_prizes[0]
        
    def get_random_participant(self, allow_repeat: bool = False) -> Optional[Participant]:
        """
        获取一个随机参与者
        
        Args:
            allow_repeat: 是否允许重复中奖者
            
        Returns:
            随机参与者对象，如果没有可用参与者则返回None
        """
        if allow_repeat:
            # 允许重复中奖，从所有参与者中选择
            available_participants = self.participants
        else:
            # 不允许重复中奖，从未中奖参与者中选择
            available_participants = self.get_available_participants()
            
        if not available_participants:
            return None
            
        # 增强随机性：使用当前时间和参与者列表的哈希值作为种子
        seed_str = f"{time.time()}_{','.join([p.name for p in available_participants])}"
        seed = int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % 10000000
        random.seed(seed)
        
        # 随机洗牌
        shuffled_participants = available_participants.copy()
        random.shuffle(shuffled_participants)
        
        # 重置随机种子，以免影响后续操作
        random.seed()
        
        return shuffled_participants[0] 