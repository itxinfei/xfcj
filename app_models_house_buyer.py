class HouseBuyer:
    """
    购房者模型类，用于购房抽签功能
    包含购房者的基本信息和购房偏好
    """
    def __init__(self, id: str, name: str, phone: str, id_number: str, 
                 preferred_layouts: list = None, preferred_areas: list = None, 
                 preferred_locations: list = None, max_price: float = 0.0,
                 priority: int = 0, status: str = "未抽签"):
        self.id = id                                 # 购房者ID
        self.name = name                             # 姓名
        self.phone = phone                           # 电话
        self.id_number = id_number                   # 身份证号
        self.preferred_layouts = preferred_layouts or []   # 期望户型
        self.preferred_areas = preferred_areas or []       # 期望面积范围
        self.preferred_locations = preferred_locations or []   # 期望位置
        self.max_price = max_price                   # 最高可接受价格
        self.priority = priority                     # 优先级（用于特殊群体优先选择）
        self.status = status                         # 状态：未抽签、已抽签、已选房等
        
    def to_dict(self) -> dict:
        """将购房者信息转换为字典形式"""
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "id_number": self.id_number,
            "preferred_layouts": self.preferred_layouts,
            "preferred_areas": self.preferred_areas,
            "preferred_locations": self.preferred_locations,
            "max_price": self.max_price,
            "priority": self.priority,
            "status": self.status
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'HouseBuyer':
        """从字典创建购房者对象"""
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            phone=data.get("phone", ""),
            id_number=data.get("id_number", ""),
            preferred_layouts=data.get("preferred_layouts", []),
            preferred_areas=data.get("preferred_areas", []),
            preferred_locations=data.get("preferred_locations", []),
            max_price=data.get("max_price", 0.0),
            priority=data.get("priority", 0),
            status=data.get("status", "未抽签")
        ) 