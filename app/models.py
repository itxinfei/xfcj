"""
数据模型模块
包含参与者和奖品的数据类
"""
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional


class Participant:
    """参与者类"""
    
    def __init__(self, name: str, id: str = "", department: str = "", info: str = ""):
        """
        初始化参与者
        
        Args:
            name: 参与者姓名
            id: 参与者ID或编号
            department: 部门/组别
            info: 其他信息
        """
        self.name = name
        self.id = id
        self.department = department
        self.info = info
        self.is_winner = False
        self.prize_name = None
        
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "name": self.name,
            "id": self.id,
            "department": self.department,
            "info": self.info,
            "is_winner": self.is_winner,
            "prize_name": self.prize_name
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Participant':
        """从字典创建参与者对象"""
        participant = cls(
            name=data.get("name", ""),
            id=data.get("id", ""),
            department=data.get("department", ""),
            info=data.get("info", "")
        )
        participant.is_winner = data.get("is_winner", False)
        participant.prize_name = data.get("prize_name", None)
        return participant


class Prize:
    """奖品类"""
    
    def __init__(self, name: str, count: int, image_path: str = "", description: str = ""):
        """
        初始化奖品
        
        Args:
            name: 奖品名称
            count: 奖品数量
            image_path: 奖品图片路径
            description: 奖品描述
        """
        self.name = name
        self.count = count
        self.image_path = image_path
        self.description = description
        self.remaining = count
        self.winners: List[Participant] = []
        
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "name": self.name,
            "count": self.count,
            "image_path": self.image_path,
            "description": self.description,
            "remaining": self.remaining,
            "winners": [w.to_dict() for w in self.winners]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Prize':
        """从字典创建奖品对象"""
        prize = cls(
            name=data.get("name", ""),
            count=data.get("count", 0),
            image_path=data.get("image_path", ""),
            description=data.get("description", "")
        )
        prize.remaining = data.get("remaining", prize.count)
        
        # 加载获奖者
        prize.winners = []
        for winner_data in data.get("winners", []):
            participant = Participant.from_dict(winner_data)
            prize.winners.append(participant)
            
        return prize


class DrawResult:
    """抽奖结果类"""
    
    def __init__(self, prize: Prize, winner: Participant, timestamp: Optional[datetime] = None):
        """
        初始化抽奖结果
        
        Args:
            prize: 奖品对象
            winner: 获奖者对象
            timestamp: 抽奖时间戳
        """
        self.prize = prize
        self.winner = winner
        self.timestamp = timestamp or datetime.now()
        
        # 更新获奖者状态
        winner.is_winner = True
        winner.prize_name = prize.name
        
        # 更新奖品剩余数量和获奖者列表
        # 确保不会减为负数
        if prize.remaining > 0:
            prize.remaining -= 1
        else:
            prize.remaining = 0
            
        prize.winners.append(winner)
        
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "prize": self.prize.to_dict(),
            "winner": self.winner.to_dict(),
            "timestamp": self.timestamp.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DrawResult':
        """从字典创建抽奖结果对象"""
        prize = Prize.from_dict(data.get("prize", {}))
        winner = Participant.from_dict(data.get("winner", {}))
        timestamp = datetime.fromisoformat(data.get("timestamp", datetime.now().isoformat()))
        
        result = cls(prize, winner, timestamp)
        return result


class DataManager:
    """数据管理类"""
    
    def __init__(self, data_dir: str = "data"):
        """
        初始化数据管理器
        
        Args:
            data_dir: 数据文件目录
        """
        self.data_dir = data_dir
        self.participants_file = os.path.join(data_dir, "participants.json")
        self.prizes_file = os.path.join(data_dir, "prizes.json")
        self.results_file = os.path.join(data_dir, "results.json")
        
        # 确保数据目录存在
        os.makedirs(data_dir, exist_ok=True)
        
    def save_participants(self, participants: List[Participant]) -> bool:
        """
        保存参与者列表
        
        Args:
            participants: 参与者列表
            
        Returns:
            保存是否成功
        """
        try:
            data = [p.to_dict() for p in participants]
            with open(self.participants_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存参与者失败: {e}")
            return False
            
    def load_participants(self) -> List[Participant]:
        """
        加载参与者列表
        
        Returns:
            参与者列表
        """
        participants = []
        try:
            if os.path.exists(self.participants_file):
                with open(self.participants_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for item in data:
                        participant = Participant.from_dict(item)
                        participants.append(participant)
        except Exception as e:
            print(f"加载参与者失败: {e}")
        
        return participants
        
    def save_prizes(self, prizes: List[Prize]) -> bool:
        """
        保存奖品列表
        
        Args:
            prizes: 奖品列表
            
        Returns:
            保存是否成功
        """
        try:
            data = [p.to_dict() for p in prizes]
            with open(self.prizes_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存奖品失败: {e}")
            return False
            
    def load_prizes(self) -> List[Prize]:
        """
        加载奖品列表
        
        Returns:
            奖品列表
        """
        prizes = []
        try:
            if os.path.exists(self.prizes_file):
                with open(self.prizes_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for item in data:
                        prize = Prize.from_dict(item)
                        prizes.append(prize)
        except Exception as e:
            print(f"加载奖品失败: {e}")
        
        return prizes
        
    def save_results(self, results: List[DrawResult]) -> bool:
        """
        保存抽奖结果
        
        Args:
            results: 抽奖结果列表
            
        Returns:
            保存是否成功
        """
        try:
            data = [r.to_dict() for r in results]
            with open(self.results_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存抽奖结果失败: {e}")
            return False
            
    def load_results(self) -> List[DrawResult]:
        """
        加载抽奖结果
        
        Returns:
            抽奖结果列表
        """
        results = []
        try:
            if os.path.exists(self.results_file):
                with open(self.results_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for item in data:
                        result = DrawResult.from_dict(item)
                        results.append(result)
        except Exception as e:
            print(f"加载抽奖结果失败: {e}")
        
        return results

    def save_settings(self, settings: Dict[str, Any]) -> bool:
        """
        保存系统设置
        
        Args:
            settings: 设置字典
            
        Returns:
            保存是否成功
        """
        try:
            settings_file = os.path.join(self.data_dir, "settings.json")
            with open(settings_file, "w", encoding="utf-8") as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存设置失败: {e}")
            return False 