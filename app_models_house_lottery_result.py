import datetime

class HouseLotteryResult:
    """
    购房抽签结果模型类
    记录每次抽签活动的结果
    """
    def __init__(self, id: str, buyer_id: str, house_id: str = "", 
                 lottery_number: int = 0, lottery_time: datetime.datetime = None,
                 selection_time: datetime.datetime = None, status: str = "已抽签未选房"):
        self.id = id                        # 结果ID
        self.buyer_id = buyer_id            # 购房者ID
        self.house_id = house_id            # 选中的房屋ID（如果已选）
        self.lottery_number = lottery_number # 抽签号码
        self.lottery_time = lottery_time or datetime.datetime.now()  # 抽签时间
        self.selection_time = selection_time  # 选房时间
        self.status = status                # 状态：已抽签未选房、已选房、放弃选房等
        
    def to_dict(self) -> dict:
        """将抽签结果转换为字典形式"""
        result = {
            "id": self.id,
            "buyer_id": self.buyer_id,
            "lottery_number": self.lottery_number,
            "lottery_time": self.lottery_time.isoformat() if self.lottery_time else None,
            "status": self.status
        }
        
        if self.house_id:
            result["house_id"] = self.house_id
            
        if self.selection_time:
            result["selection_time"] = self.selection_time.isoformat()
            
        return result
    
    @classmethod
    def from_dict(cls, data: dict) -> 'HouseLotteryResult':
        """从字典创建抽签结果对象"""
        lottery_time = None
        if data.get("lottery_time"):
            try:
                lottery_time = datetime.datetime.fromisoformat(data["lottery_time"])
            except (ValueError, TypeError):
                lottery_time = datetime.datetime.now()
                
        selection_time = None
        if data.get("selection_time"):
            try:
                selection_time = datetime.datetime.fromisoformat(data["selection_time"])
            except (ValueError, TypeError):
                selection_time = None
                
        return cls(
            id=data.get("id", ""),
            buyer_id=data.get("buyer_id", ""),
            house_id=data.get("house_id", ""),
            lottery_number=data.get("lottery_number", 0),
            lottery_time=lottery_time,
            selection_time=selection_time,
            status=data.get("status", "已抽签未选房")
        ) 