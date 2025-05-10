import json
import os
import uuid
from typing import List, Dict, Any, Optional

# 导入模型类
from app_models_house import House
from app_models_house_buyer import HouseBuyer
from house_lottery_result import HouseLotteryResult

class DataManagerExtension:
    """
    数据管理器扩展类，用于处理购房抽签相关的数据
    """
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.houses_file = os.path.join(data_dir, "houses.json")
        self.buyers_file = os.path.join(data_dir, "house_buyers.json")
        self.results_file = os.path.join(data_dir, "house_lottery_results.json")
        
        # 确保数据目录存在
        os.makedirs(data_dir, exist_ok=True)
        
        # 内存中的数据缓存
        self.houses: Dict[str, House] = {}
        self.buyers: Dict[str, HouseBuyer] = {}
        self.results: Dict[str, HouseLotteryResult] = {}
        
        # 加载数据
        self._load_data()
        
    def _load_data(self) -> None:
        """加载所有数据文件到内存"""
        self._load_houses()
        self._load_buyers()
        self._load_results()
    
    def _load_houses(self) -> None:
        """加载房屋数据"""
        if os.path.exists(self.houses_file):
            try:
                with open(self.houses_file, 'r', encoding='utf-8') as file:
                    houses_data = json.load(file)
                    for house_data in houses_data:
                        house = House.from_dict(house_data)
                        self.houses[house.id] = house
            except (json.JSONDecodeError, IOError) as e:
                print(f"加载房屋数据时出错: {e}")
    
    def _load_buyers(self) -> None:
        """加载购房者数据"""
        if os.path.exists(self.buyers_file):
            try:
                with open(self.buyers_file, 'r', encoding='utf-8') as file:
                    buyers_data = json.load(file)
                    for buyer_data in buyers_data:
                        buyer = HouseBuyer.from_dict(buyer_data)
                        self.buyers[buyer.id] = buyer
            except (json.JSONDecodeError, IOError) as e:
                print(f"加载购房者数据时出错: {e}")
    
    def _load_results(self) -> None:
        """加载抽签结果数据"""
        if os.path.exists(self.results_file):
            try:
                with open(self.results_file, 'r', encoding='utf-8') as file:
                    results_data = json.load(file)
                    for result_data in results_data:
                        result = HouseLotteryResult.from_dict(result_data)
                        self.results[result.id] = result
            except (json.JSONDecodeError, IOError) as e:
                print(f"加载抽签结果数据时出错: {e}")
    
    def _save_houses(self) -> None:
        """保存房屋数据到文件"""
        try:
            with open(self.houses_file, 'w', encoding='utf-8') as file:
                houses_data = [house.to_dict() for house in self.houses.values()]
                json.dump(houses_data, file, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"保存房屋数据时出错: {e}")
    
    def _save_buyers(self) -> None:
        """保存购房者数据到文件"""
        try:
            with open(self.buyers_file, 'w', encoding='utf-8') as file:
                buyers_data = [buyer.to_dict() for buyer in self.buyers.values()]
                json.dump(buyers_data, file, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"保存购房者数据时出错: {e}")
    
    def _save_results(self) -> None:
        """保存抽签结果数据到文件"""
        try:
            with open(self.results_file, 'w', encoding='utf-8') as file:
                results_data = [result.to_dict() for result in self.results.values()]
                json.dump(results_data, file, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"保存抽签结果数据时出错: {e}")
    
    # 房屋管理方法
    def add_house(self, house: House) -> str:
        """添加房屋数据，返回生成的ID"""
        if not house.id:
            house.id = str(uuid.uuid4())
        self.houses[house.id] = house
        self._save_houses()
        return house.id
    
    def update_house(self, house: House) -> bool:
        """更新房屋数据，返回是否成功"""
        if house.id not in self.houses:
            return False
        self.houses[house.id] = house
        self._save_houses()
        return True
    
    def delete_house(self, house_id: str) -> bool:
        """删除房屋数据，返回是否成功"""
        if house_id not in self.houses:
            return False
        del self.houses[house_id]
        self._save_houses()
        return True
    
    def get_house(self, house_id: str) -> Optional[House]:
        """获取指定ID的房屋"""
        return self.houses.get(house_id)
    
    def get_all_houses(self) -> List[House]:
        """获取所有房屋"""
        return list(self.houses.values())
    
    # 购房者管理方法
    def add_buyer(self, buyer: HouseBuyer) -> str:
        """添加购房者数据，返回生成的ID"""
        if not buyer.id:
            buyer.id = str(uuid.uuid4())
        self.buyers[buyer.id] = buyer
        self._save_buyers()
        return buyer.id
    
    def update_buyer(self, buyer: HouseBuyer) -> bool:
        """更新购房者数据，返回是否成功"""
        if buyer.id not in self.buyers:
            return False
        self.buyers[buyer.id] = buyer
        self._save_buyers()
        return True
    
    def delete_buyer(self, buyer_id: str) -> bool:
        """删除购房者数据，返回是否成功"""
        if buyer_id not in self.buyers:
            return False
        del self.buyers[buyer_id]
        self._save_buyers()
        return True
    
    def get_buyer(self, buyer_id: str) -> Optional[HouseBuyer]:
        """获取指定ID的购房者"""
        return self.buyers.get(buyer_id)
    
    def get_all_buyers(self) -> List[HouseBuyer]:
        """获取所有购房者"""
        return list(self.buyers.values())
    
    # 抽签结果管理方法
    def add_result(self, result: HouseLotteryResult) -> str:
        """添加抽签结果数据，返回生成的ID"""
        if not result.id:
            result.id = str(uuid.uuid4())
        self.results[result.id] = result
        self._save_results()
        return result.id
    
    def update_result(self, result: HouseLotteryResult) -> bool:
        """更新抽签结果数据，返回是否成功"""
        if result.id not in self.results:
            return False
        self.results[result.id] = result
        self._save_results()
        return True
    
    def delete_result(self, result_id: str) -> bool:
        """删除抽签结果数据，返回是否成功"""
        if result_id not in self.results:
            return False
        del self.results[result_id]
        self._save_results()
        return True
    
    def get_result(self, result_id: str) -> Optional[HouseLotteryResult]:
        """获取指定ID的抽签结果"""
        return self.results.get(result_id)
    
    def get_all_results(self) -> List[HouseLotteryResult]:
        """获取所有抽签结果"""
        return list(self.results.values())
    
    def get_buyer_results(self, buyer_id: str) -> List[HouseLotteryResult]:
        """获取指定购房者的所有抽签结果"""
        return [result for result in self.results.values() if result.buyer_id == buyer_id]
    
    def get_house_results(self, house_id: str) -> List[HouseLotteryResult]:
        """获取与指定房屋相关的所有抽签结果"""
        return [result for result in self.results.values() if result.house_id == house_id] 