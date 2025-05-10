class House:
    """
    房屋模型类，用于购房抽签功能
    包含房屋的基本信息：位置、户型、面积、价格等
    """
    def __init__(self, id: str, location: str, layout: str, area: float, price: float, floor: str = "", direction: str = "", status: str = "可选"):
        self.id = id                # 房屋ID
        self.location = location    # 位置
        self.layout = layout        # 户型
        self.area = area            # 面积（平方米）
        self.price = price          # 价格（万元）
        self.floor = floor          # 楼层
        self.direction = direction  # 朝向
        self.status = status        # 状态：可选、已选、锁定等
        
    def to_dict(self) -> dict:
        """将房屋信息转换为字典形式"""
        return {
            "id": self.id,
            "location": self.location,
            "layout": self.layout,
            "area": self.area,
            "price": self.price,
            "floor": self.floor,
            "direction": self.direction,
            "status": self.status
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'House':
        """从字典创建房屋对象"""
        return cls(
            id=data.get("id", ""),
            location=data.get("location", ""),
            layout=data.get("layout", ""),
            area=data.get("area", 0.0),
            price=data.get("price", 0.0),
            floor=data.get("floor", ""),
            direction=data.get("direction", ""),
            status=data.get("status", "可选")
        ) 