"""
抽奖引擎模块
实现抽奖的核心逻辑
"""
import random
import time  # 引入time模块用于基于时间的随机性
import hashlib  # 引入hashlib用于添加加密随机性
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime

from .models import Participant, Prize, DrawResult, House, HouseBuyer, HouseLotteryResult


class LotteryEngine:
    """抽奖引擎类"""
    
    def __init__(self):
        """初始化抽奖引擎"""
        self.participants: List[Participant] = []
        self.prizes: List[Prize] = []
        self.results: List[DrawResult] = []
        self.houses: List[House] = []  # 房源列表
        self.buyers: List[HouseBuyer] = []  # 购房者列表
        self.house_results: List[HouseLotteryResult] = []  # 购房抽签结果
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
        
    def set_houses(self, houses: List[House]) -> None:
        """设置房源"""
        self.houses = houses
        
    def set_buyers(self, buyers: List[HouseBuyer]) -> None:
        """设置购房者"""
        self.buyers = buyers
        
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
        
    def draw(self, prize: Prize, allow_repeat_winner: bool = False) -> Tuple[Optional[Participant], Optional[DrawResult]]:
        """
        进行抽奖
        
        Args:
            prize: 要抽取的奖品
            allow_repeat_winner: 是否允许重复中奖者
            
        Returns:
            抽奖结果，如果未中奖则返回None
        """
        if prize.remaining <= 0:
            return None, None
            
        # 获取随机参与者
        participant = self.get_random_participant(allow_repeat_winner)
        if not participant:
            return None, None
            
        # 减少奖品剩余数量
        prize.remaining -= 1
        
        # 更新参与者状态
        participant.is_winner = True
        participant.prize_name = prize.name
        
        # 创建抽奖结果
        result = DrawResult(
            prize=prize,
            winner=participant,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        # 添加到结果列表
        self.results.append(result)
        
        return participant, result
        
    def draw_all_prizes(self) -> List[DrawResult]:
        """
        抽取所有奖品
        
        Returns:
            所有抽奖结果
        """
        results = []
        for prize in self.get_available_prizes():
            prize_results = self.draw(prize, False)
            if prize_results[0] and prize_results[1]:
                results.append(prize_results[1])
            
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
        
    def get_random_participant(self, allow_repeat_winner: bool = False) -> Optional[Participant]:
        """
        获取一个随机参与者
        
        Args:
            allow_repeat_winner: 是否允许重复中奖者
            
        Returns:
            随机参与者对象，如果没有可用参与者则返回None
        """
        if not self.participants:
            return None
            
        if allow_repeat_winner or self.allow_repeat:
            return random.choice(self.participants)
            
        available = [p for p in self.participants if not p.is_winner]
        if available:
            return random.choice(available)
            
        return None
        
    def get_house_by_id(self, house_id: str) -> Optional[House]:
        """通过ID获取房源"""
        for house in self.houses:
            if house.id == house_id:
                return house
        return None
        
    def get_buyer_by_id(self, buyer_id: str) -> Optional[HouseBuyer]:
        """通过ID获取购房者"""
        for buyer in self.buyers:
            if buyer.id == buyer_id:
                return buyer
        return None
        
    def get_available_houses(self) -> List[House]:
        """获取可用房源"""
        return [h for h in self.houses if h.status == "可选"]
        
    def get_waiting_buyers(self) -> List[HouseBuyer]:
        """获取等待选房的购房者"""
        return [b for b in self.buyers if b.status == "待选房"]
        
    def house_draw(self, buyer: HouseBuyer, house: House) -> Optional[HouseLotteryResult]:
        """购房摇号"""
        if house.status != "可选":
            return None
        
        if buyer.status != "待选房":
            return None
        
        # 更新房源状态
        house.status = "已选"
        
        # 更新购房者状态
        buyer.status = "已选房"
        buyer.selected_house = house
        
        # 创建结果
        result = HouseLotteryResult(
            buyer=buyer,
            house=house,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        # 添加到结果列表
        self.house_results.append(result)
        
        return result
        
    def get_random_buyer(self) -> Optional[HouseBuyer]:
        """获取随机购房者"""
        available = self.get_waiting_buyers()
        if not available:
            return None
        return random.choice(available)
        
    def get_random_house(self) -> Optional[House]:
        """获取随机房源"""
        available = self.get_available_houses()
        if not available:
            return None
        return random.choice(available)
        
    def get_matching_houses(self, buyer: HouseBuyer) -> List[House]:
        """获取符合购房者条件的房源"""
        if not buyer:
            return []
        
        available = self.get_available_houses()
        matches = []
        
        for house in available:
            # 检查价格
            if buyer.max_price > 0 and house.price > buyer.max_price:
                continue
                
            # 检查面积
            if buyer.min_area > 0 and house.area < buyer.min_area:
                continue
                
            # 检查偏好
            if buyer.preference and buyer.preference not in (house.type + house.location + house.tag + house.floor):
                continue
                
            matches.append(house)
            
        return matches
        
    def get_house_lottery_statistics(self) -> Dict[str, Any]:
        """获取购房抽签统计信息"""
        total_houses = len(self.houses)
        available_houses = len(self.get_available_houses())
        total_buyers = len(self.buyers)
        waiting_buyers = len(self.get_waiting_buyers())
        
        return {
            "total_houses": total_houses,
            "available_houses": available_houses,
            "total_buyers": total_buyers,
            "waiting_buyers": waiting_buyers,
            "success_rate": f"{(total_buyers - waiting_buyers) / total_buyers * 100:.1f}%" if total_buyers > 0 else "0%",
            "occupation_rate": f"{(total_houses - available_houses) / total_houses * 100:.1f}%" if total_houses > 0 else "0%"
        } 