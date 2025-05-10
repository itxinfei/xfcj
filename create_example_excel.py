#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
生成示例Excel文件
"""
import os
import pandas as pd

# 确保目录存在
os.makedirs("data", exist_ok=True)

# 创建参与者示例数据
participants_data = {
    "姓名": ["张三", "李四", "王五", "赵六", "钱七", "孙八", "周九", "吴十", "郑十一", "王十二"],
    "编号": ["001", "002", "003", "004", "005", "006", "007", "008", "009", "010"],
    "部门": ["技术部", "市场部", "财务部", "人事部", "技术部", "销售部", "技术部", "市场部", "技术部", "销售部"],
    "信息": ["开发工程师", "市场经理", "会计", "HR专员", "测试工程师", "销售经理", "UI设计师", "市场专员", "产品经理", "销售代表"]
}

# 创建奖品示例数据
prizes_data = {
    "奖品名称": ["一等奖", "二等奖", "三等奖", "纪念奖"],
    "数量": [1, 2, 3, 5],
    "描述": ["Apple iPad Pro 12.9英寸", "Bose QuietComfort 45耳机", "小米手环7", "定制保温杯"],
    "图片路径": ["assets/images/一等奖.png", "assets/images/二等奖.png", "assets/images/三等奖.png", "assets/images/纪念奖.png"]
}

# 创建DataFrame
participants_df = pd.DataFrame(participants_data)
prizes_df = pd.DataFrame(prizes_data)

# 导出为Excel文件
participants_df.to_excel("data/example_participants.xlsx", index=False)
prizes_df.to_excel("data/example_prizes.xlsx", index=False)

print("示例Excel文件已生成:")
print("- data/example_participants.xlsx")
print("- data/example_prizes.xlsx") 