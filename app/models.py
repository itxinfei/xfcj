"""
数据模型模块
包含参与者和奖品的数据类
"""
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional


class House:
    """房源数据模型"""
    
    def __init__(self, 
                 id: str = "",
                 building: str = "",
                 unit: str = "",
                 floor: str = "",
                 number: str = "",
                 type: str = "",
                 area: float = 0.0,
                 price: float = 0.0,
                 location: str = "",
                 tag: str = "",
                 status: str = "可选"):
        """
        初始化房源对象
        
        Args:
            id: 房源编号
            building: 楼栋
            unit: 单元
            floor: 楼层
            number: 房号
            type: 户型
            area: 面积
            price: 价格(万元)
            location: 位置
            tag: 特殊标签
            status: 状态(可选/已选/锁定)
        """
        self.id = id
        self.building = building
        self.unit = unit
        self.floor = floor
        self.number = number
        self.type = type
        self.area = area
        self.price = price
        self.location = location
        self.tag = tag
        self.status = status
        
    @property
    def full_name(self) -> str:
        """获取房源完整名称"""
        return f"{self.building}栋{self.unit}单元{self.floor}层{self.number}号"
        
    @property
    def price_per_sqm(self) -> float:
        """获取每平米单价(万元)"""
        if self.area <= 0:
            return 0
        return round(self.price / self.area, 2)
        
    @property
    def total_price(self) -> str:
        """获取总价格字符串"""
        return f"{self.price}万元"
        
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "id": self.id,
            "building": self.building,
            "unit": self.unit,
            "floor": self.floor,
            "number": self.number,
            "type": self.type,
            "area": self.area,
            "price": self.price,
            "location": self.location,
            "tag": self.tag,
            "status": self.status
        }
        
    @classmethod
    def from_dict(cls, data: dict) -> 'House':
        """从字典创建房源对象"""
        return cls(**data)


class HouseBuyer:
    """购房者数据模型"""
    
    def __init__(self, 
                 name: str = "",
                 id: str = "",
                 id_card: str = "",
                 phone: str = "",
                 priority: int = 0,
                 preference: str = "",
                 max_price: float = 0,
                 min_area: float = 0,
                 status: str = "待选房"):
        """
        初始化购房者对象
        
        Args:
            name: 姓名
            id: 编号
            id_card: 身份证号
            phone: 电话
            priority: 优先级(数字越小优先级越高)
            preference: 偏好(户型/楼层等)
            max_price: 最大可接受价格(万元)
            min_area: 最小可接受面积
            status: 状态(待选房/已选房/弃选)
        """
        self.name = name
        self.id = id
        self.id_card = id_card
        self.phone = phone
        self.priority = priority
        self.preference = preference
        self.max_price = max_price
        self.min_area = min_area
        self.status = status
        self.selected_house = None  # 选择的房源
        
    def to_dict(self) -> dict:
        """转换为字典"""
        data = {
            "name": self.name,
            "id": self.id,
            "id_card": self.id_card,
            "phone": self.phone,
            "priority": self.priority,
            "preference": self.preference,
            "max_price": self.max_price,
            "min_area": self.min_area,
            "status": self.status
        }
        if self.selected_house:
            data["selected_house"] = self.selected_house.to_dict()
        return data
        
    @classmethod
    def from_dict(cls, data: dict) -> 'HouseBuyer':
        """从字典创建购房者对象"""
        buyer_data = data.copy()
        if "selected_house" in buyer_data:
            selected_house_data = buyer_data.pop("selected_house")
            buyer = cls(**buyer_data)
            buyer.selected_house = House.from_dict(selected_house_data)
            return buyer
        return cls(**buyer_data)


class HouseLotteryResult:
    """购房摇号结果"""
    
    def __init__(self, buyer: HouseBuyer = None, house: House = None, timestamp: str = ""):
        """
        初始化抽签结果
        
        Args:
            buyer: 购房者
            house: 房源
            timestamp: 时间戳
        """
        self.buyer = buyer
        self.house = house
        self.timestamp = timestamp if timestamp else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "buyer": self.buyer.to_dict() if self.buyer else {},
            "house": self.house.to_dict() if self.house else {},
            "timestamp": self.timestamp
        }
        
    @classmethod
    def from_dict(cls, data: dict) -> 'HouseLotteryResult':
        """从字典创建抽签结果对象"""
        result = cls(
            timestamp=data.get("timestamp", "")
        )
        if "buyer" in data and data["buyer"]:
            result.buyer = HouseBuyer.from_dict(data["buyer"])
        if "house" in data and data["house"]:
            result.house = House.from_dict(data["house"])
        return result


class Participant:
    """参与者类"""
    
    def __init__(self, name: str, id: str = "", department: str = "", info: str = "", is_winner: bool = False, prize_name: str = None):
        """
        初始化参与者
        
        Args:
            name: 参与者姓名
            id: 参与者ID或编号
            department: 部门/组别
            info: 其他信息
            is_winner: 是否中奖
            prize_name: 中奖奖品名称
        """
        self.name = name
        self.id = id
        self.department = department
        self.info = info
        self.is_winner = is_winner
        self.prize_name = prize_name
        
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
            info=data.get("info", ""),
            is_winner=data.get("is_winner", False),
            prize_name=data.get("prize_name", None)
        )
        return participant


class Prize:
    """奖品类"""
    
    def __init__(self, name: str, count: int, image_path: str = "", description: str = "", 
                 remaining: int = None, winners: List[Participant] = None):
        """
        初始化奖品
        
        Args:
            name: 奖品名称
            count: 奖品数量
            image_path: 奖品图片路径
            description: 奖品描述
            remaining: 剩余数量
            winners: 获奖者列表
        """
        self.name = name
        self.count = count
        self.image_path = image_path
        self.description = description
        self.remaining = remaining if remaining is not None else count
        self.winners = winners if winners is not None else []
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "name": self.name,
            "count": self.count,
            "image_path": self.image_path,
            "description": self.description,
            "remaining": self.remaining,
            "winners": [winner.to_dict() for winner in self.winners]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Prize':
        """从字典创建奖品对象"""
        # 先创建奖品对象
        prize = cls(
            name=data.get("name", ""),
            count=data.get("count", 0),
            image_path=data.get("image_path", ""),
            description=data.get("description", ""),
            remaining=data.get("remaining", data.get("count", 0))
        )
        
        # 加载获奖者
        winners_data = data.get("winners", [])
        prize.winners = [Participant.from_dict(w) for w in winners_data]
        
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
    """数据管理器"""
    
    def __init__(self):
        """初始化数据管理器"""
        self.participants_file = "data/participants.json"
        self.prizes_file = "data/prizes.json"
        self.results_file = "data/results.json"
        self.settings_file = "data/settings.json"
        self.houses_file = "data/houses.json"
        self.buyers_file = "data/buyers.json"
        self.house_results_file = "data/house_results.json"
        
    def load_participants(self) -> List[Participant]:
        """加载参与者数据"""
        return self._load_data(self.participants_file, Participant)
        
    def save_participants(self, participants: List[Participant]) -> None:
        """保存参与者数据"""
        data = [p.__dict__ for p in participants]
        self._save_data(self.participants_file, data)
        
    def load_prizes(self) -> List[Prize]:
        """加载奖品数据"""
        return self._load_data(self.prizes_file, Prize)
        
    def save_prizes(self, prizes: List[Prize]) -> None:
        """保存奖品数据"""
        data = [p.__dict__ for p in prizes]
        self._save_data(self.prizes_file, data)
        
    def load_results(self) -> List[DrawResult]:
        """加载抽奖结果"""
        results = []
        if os.path.exists(self.results_file):
            try:
                with open(self.results_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for result_data in data:
                        prize_data = result_data.get("prize", {})
                        winner_data = result_data.get("winner", {})
                        
                        prize = Prize(
                            name=prize_data.get("name", ""),
                            count=prize_data.get("count", 0),
                            description=prize_data.get("description", "")
                        )
                        prize.remaining = prize_data.get("remaining", 0)
                        
                        winner = Participant(
                            name=winner_data.get("name", ""),
                            id=winner_data.get("id", ""),
                            department=winner_data.get("department", "")
                        )
                        winner.is_winner = winner_data.get("is_winner", False)
                        winner.prize_name = winner_data.get("prize_name", "")
                        
                        result = DrawResult(
                            prize=prize,
                            winner=winner,
                            timestamp=result_data.get("timestamp", "")
                        )
                        results.append(result)
            except Exception as e:
                print(f"加载抽奖结果失败: {e}")
        return results
        
    def save_results(self, results: List[DrawResult]) -> None:
        """保存抽奖结果"""
        data = []
        for result in results:
            result_data = {
                "timestamp": result.timestamp
            }
            
            if result.prize:
                prize_data = {
                    "name": result.prize.name,
                    "count": result.prize.count,
                    "remaining": result.prize.remaining,
                    "description": result.prize.description
                }
                result_data["prize"] = prize_data
                
            if result.winner:
                winner_data = {
                    "name": result.winner.name,
                    "id": result.winner.id,
                    "department": result.winner.department,
                    "is_winner": result.winner.is_winner,
                    "prize_name": result.winner.prize_name
                }
                result_data["winner"] = winner_data
                
            data.append(result_data)
            
        self._save_data(self.results_file, data)
    
    def load_settings(self) -> Dict[str, Any]:
        """加载设置"""
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, "r", encoding="utf-8") as f:
                    settings = json.load(f)
                return settings
            except Exception as e:
                print(f"加载设置失败: {e}")
        return {}
        
    def save_settings(self, settings: Dict[str, Any]) -> None:
        """保存设置"""
        self._save_data(self.settings_file, settings)
        print("设置已保存")

    def load_houses(self) -> List[House]:
        """加载房源数据"""
        houses = []
        if os.path.exists(self.houses_file):
            try:
                with open(self.houses_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for house_data in data:
                        houses.append(House.from_dict(house_data))
            except Exception as e:
                print(f"加载房源数据失败: {e}")
        return houses
    
    def save_houses(self, houses: List[House]) -> None:
        """保存房源数据"""
        data = [house.to_dict() for house in houses]
        self._save_data(self.houses_file, data)
        
    def load_buyers(self) -> List[HouseBuyer]:
        """加载购房者数据"""
        buyers = []
        if os.path.exists(self.buyers_file):
            try:
                with open(self.buyers_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for buyer_data in data:
                        buyers.append(HouseBuyer.from_dict(buyer_data))
            except Exception as e:
                print(f"加载购房者数据失败: {e}")
        return buyers
    
    def save_buyers(self, buyers: List[HouseBuyer]) -> None:
        """保存购房者数据"""
        data = [buyer.to_dict() for buyer in buyers]
        self._save_data(self.buyers_file, data)
    
    def load_house_results(self) -> List[HouseLotteryResult]:
        """加载购房抽签结果"""
        results = []
        if os.path.exists(self.house_results_file):
            try:
                with open(self.house_results_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for result_data in data:
                        results.append(HouseLotteryResult.from_dict(result_data))
            except Exception as e:
                print(f"加载购房抽签结果失败: {e}")
        return results
    
    def save_house_results(self, results: List[HouseLotteryResult]) -> None:
        """保存购房抽签结果"""
        data = [result.to_dict() for result in results]
        self._save_data(self.house_results_file, data)
    
    def _load_data(self, file_path: str, cls: Any) -> List[Any]:
        """通用数据加载方法"""
        items = []
        if os.path.exists(file_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for item_data in data:
                        item = cls(**item_data)
                        items.append(item)
            except Exception as e:
                print(f"加载数据失败: {e}")
        return items
        
    def _save_data(self, file_path: str, data: Any) -> None:
        """通用数据保存方法"""
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"保存数据失败: {e}")
            raise e 