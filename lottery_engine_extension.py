import random
import datetime
import uuid
from typing import List, Dict, Any, Optional, Tuple

# 导入数据模型
from app_models_house import House
from app_models_house_buyer import HouseBuyer
from house_lottery_result import HouseLotteryResult
from data_manager_extension import DataManagerExtension

class HouseLotteryEngine:
    """
    购房抽签引擎类
    负责处理购房抽签的核心逻辑
    """
    def __init__(self, data_manager: DataManagerExtension):
        self.data_manager = data_manager
        
    def generate_lottery_number(self, min_num: int = 1, max_num: int = 999) -> int:
        """生成随机抽签号码"""
        # 获取已使用的号码
        used_numbers = set(
            result.lottery_number 
            for result in self.data_manager.get_all_results() 
            if result.lottery_number > 0
        )
        
        # 找出未使用的号码
        available_numbers = [num for num in range(min_num, max_num + 1) if num not in used_numbers]
        
        if not available_numbers:
            # 如果所有号码都已使用，则重新使用已用过的号码
            return random.randint(min_num, max_num)
        
        # 随机选择一个未使用的号码
        return random.choice(available_numbers)
    
    def run_lottery(self, buyer_ids: List[str], batch_size: int = 10) -> List[HouseLotteryResult]:
        """
        执行抽签流程
        
        参数:
        - buyer_ids: 参与抽签的购房者ID列表
        - batch_size: 每批次抽取的人数
        
        返回:
        - 本次抽签产生的结果列表
        """
        results = []
        current_time = datetime.datetime.now()
        
        # 检查购房者是否都存在
        valid_buyer_ids = []
        for buyer_id in buyer_ids:
            buyer = self.data_manager.get_buyer(buyer_id)
            if buyer and buyer.status == "未抽签":
                valid_buyer_ids.append(buyer_id)
        
        # 按照批次进行抽签
        for i in range(0, len(valid_buyer_ids), batch_size):
            batch_ids = valid_buyer_ids[i:i+batch_size]
            
            # 生成本批次的抽签结果
            for buyer_id in batch_ids:
                buyer = self.data_manager.get_buyer(buyer_id)
                
                # 生成抽签号码
                lottery_number = self.generate_lottery_number()
                
                # 创建抽签结果
                result = HouseLotteryResult(
                    id=str(uuid.uuid4()),
                    buyer_id=buyer_id,
                    lottery_number=lottery_number,
                    lottery_time=current_time,
                    status="已抽签未选房"
                )
                
                # 保存结果
                self.data_manager.add_result(result)
                
                # 更新购房者状态
                buyer.status = "已抽签"
                self.data_manager.update_buyer(buyer)
                
                # 添加到结果列表
                results.append(result)
        
        return results
    
    def select_house(self, result_id: str, house_id: str) -> bool:
        """
        为抽签结果选择房屋
        
        参数:
        - result_id: 抽签结果ID
        - house_id: 所选房屋ID
        
        返回:
        - 选房是否成功
        """
        # 获取抽签结果和房屋
        result = self.data_manager.get_result(result_id)
        house = self.data_manager.get_house(house_id)
        
        if not result or not house:
            return False
        
        # 检查房屋是否可选
        if house.status != "可选":
            return False
        
        # 检查结果状态是否为未选房
        if result.status != "已抽签未选房":
            return False
        
        # 更新抽签结果
        result.house_id = house_id
        result.selection_time = datetime.datetime.now()
        result.status = "已选房"
        self.data_manager.update_result(result)
        
        # 更新房屋状态
        house.status = "已选"
        self.data_manager.update_house(house)
        
        # 更新购房者状态
        buyer = self.data_manager.get_buyer(result.buyer_id)
        if buyer:
            buyer.status = "已选房"
            self.data_manager.update_buyer(buyer)
        
        return True
    
    def match_houses_for_buyer(self, buyer_id: str) -> List[House]:
        """
        根据购房者偏好匹配合适的房屋
        
        参数:
        - buyer_id: 购房者ID
        
        返回:
        - 匹配的房屋列表，按匹配度排序
        """
        buyer = self.data_manager.get_buyer(buyer_id)
        if not buyer:
            return []
        
        # 获取所有可选房屋
        available_houses = [house for house in self.data_manager.get_all_houses() if house.status == "可选"]
        
        # 如果没有设置偏好，返回所有可选房屋
        if not (buyer.preferred_layouts or buyer.preferred_areas or buyer.preferred_locations):
            return available_houses
        
        # 计算每个房屋的匹配度
        scored_houses = []
        for house in available_houses:
            score = 0
            
            # 价格匹配
            if buyer.max_price > 0 and house.price <= buyer.max_price:
                score += 30
            elif buyer.max_price > 0:
                # 价格超出但在可接受范围内
                if house.price <= buyer.max_price * 1.1:
                    score += 15
            
            # 户型匹配
            if buyer.preferred_layouts and house.layout in buyer.preferred_layouts:
                score += 25
            
            # 面积匹配（假设preferred_areas存储的是面积范围，格式如"80-100"）
            if buyer.preferred_areas:
                for area_range in buyer.preferred_areas:
                    try:
                        min_area, max_area = map(float, area_range.split('-'))
                        if min_area <= house.area <= max_area:
                            score += 20
                            break
                    except (ValueError, AttributeError):
                        pass
            
            # 位置匹配
            if buyer.preferred_locations and house.location in buyer.preferred_locations:
                score += 25
            
            # 添加到评分列表
            scored_houses.append((house, score))
        
        # 按匹配度排序
        scored_houses.sort(key=lambda x: x[1], reverse=True)
        
        # 返回排序后的房屋列表
        return [house for house, _ in scored_houses]
    
    def get_selection_order(self) -> List[Tuple[HouseLotteryResult, HouseBuyer]]:
        """
        获取选房顺序列表
        
        返回:
        - 包含(抽签结果,购房者)元组的列表，按照选房顺序排序
        """
        # 获取所有已抽签未选房的结果
        pending_results = [
            result for result in self.data_manager.get_all_results()
            if result.status == "已抽签未选房"
        ]
        
        # 按照抽签号码排序（数字越小优先级越高）
        pending_results.sort(key=lambda x: x.lottery_number)
        
        # 构建结果列表
        selection_order = []
        for result in pending_results:
            buyer = self.data_manager.get_buyer(result.buyer_id)
            if buyer:
                selection_order.append((result, buyer))
        
        return selection_order 