#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
许可证管理模块
处理软件注册和激活
"""
import os
import json
import time
import hashlib
import platform
import uuid

class LicenseManager:
    """许可证管理类"""
    
    def __init__(self, license_file="data/license.json"):
        """
        初始化许可证管理器
        
        Args:
            license_file: 许可证文件路径
        """
        self.license_file = license_file
        self.trial_days = 7  # 试用期天数
        
        # 创建许可证文件所在目录
        os.makedirs(os.path.dirname(license_file), exist_ok=True)
        
        # 加载许可证
        self.license_data = self.load_license()
        
        # 如果许可证不存在，创建一个默认的未激活许可证
        if not self.license_data:
            self.license_data = {
                "is_activated": False,
                "trial_start": time.time(),
                "trial_end": time.time() + self.trial_days * 24 * 60 * 60,
                "name": "",
                "email": "",
                "activation_date": 0,
                "license_key": "",
                "machine_id": self.get_machine_id()
            }
            self.save_license()
    
    def load_license(self):
        """
        加载许可证
        
        Returns:
            许可证数据字典
        """
        if not os.path.exists(self.license_file):
            return {}
            
        try:
            with open(self.license_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"加载许可证失败: {e}")
            return {}
    
    def save_license(self):
        """
        保存许可证
        
        Returns:
            是否保存成功
        """
        try:
            with open(self.license_file, "w", encoding="utf-8") as f:
                json.dump(self.license_data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存许可证失败: {e}")
            return False
    
    def get_machine_id(self):
        """
        获取机器ID
        
        Returns:
            机器ID
        """
        # 获取唯一的机器ID，结合多种硬件信息
        machine_id = ""
        
        # 获取主机名
        try:
            machine_id += platform.node()
        except:
            pass
            
        # 获取MAC地址
        try:
            mac = uuid.getnode()
            machine_id += str(mac)
        except:
            pass
            
        # 获取CPU信息
        try:
            machine_id += platform.processor()
        except:
            pass
            
        # 对信息进行哈希处理，生成一个固定长度的ID
        return hashlib.md5(machine_id.encode()).hexdigest()
    
    def is_activated(self):
        """
        检查是否已激活
        
        Returns:
            是否已激活
        """
        return self.license_data.get("is_activated", False)
    
    def in_trial_period(self):
        """
        检查是否在试用期内
        
        Returns:
            是否在试用期内
        """
        if self.is_activated():
            return True
            
        # 检查试用期结束时间
        trial_end = self.license_data.get("trial_end", 0)
        return time.time() < trial_end
    
    def get_trial_days_left(self):
        """
        获取剩余试用天数
        
        Returns:
            剩余试用天数
        """
        if self.is_activated():
            return -1  # 已激活，不再计算试用天数
            
        # 计算剩余时间
        trial_end = self.license_data.get("trial_end", 0)
        days_left = max(0, int((trial_end - time.time()) / (24 * 60 * 60)))
        return days_left
    
    def validate_license_key(self, license_key, name, email):
        """
        验证许可证密钥
        
        Args:
            license_key: 许可证密钥
            name: 用户名
            email: 电子邮箱
            
        Returns:
            验证结果
        """
        # 这里实现真实的许可证验证逻辑
        # 在实际应用中，应该与服务器进行通信验证
        # 这里简化为本地验证，可以根据需要进行扩展
        
        # 检查密钥是否为有效的格式
        if not license_key or len(license_key) < 8:
            return False, "无效的许可证密钥"
            
        # 检查是否与机器ID匹配（可选）
        machine_id = self.get_machine_id()
        
        # 简单的验证逻辑：检查密钥是否为以下预设的几个值
        valid_keys = [
            "LUCKY-DRAW-1234-5678",
            "LUCKY-DRAW-8765-4321",
            "LD-VIP-99-" + machine_id[:8]  # 与机器绑定的密钥
        ]
        
        # 如果密钥有效
        if license_key in valid_keys:
            # 更新许可证数据
            self.license_data["is_activated"] = True
            self.license_data["name"] = name
            self.license_data["email"] = email
            self.license_data["activation_date"] = time.time()
            self.license_data["license_key"] = license_key
            
            # 保存许可证
            if self.save_license():
                return True, "许可证激活成功"
            else:
                return False, "许可证数据保存失败"
        
        return False, "无效的许可证密钥"
    
    def get_license_info(self):
        """
        获取许可证信息
        
        Returns:
            许可证信息字典
        """
        info = {
            "is_activated": self.is_activated(),
            "in_trial": self.in_trial_period(),
            "trial_days_left": self.get_trial_days_left(),
            "name": self.license_data.get("name", ""),
            "email": self.license_data.get("email", ""),
            "machine_id": self.license_data.get("machine_id", "")
        }
        
        # 添加激活日期（如果已激活）
        if self.is_activated():
            activation_timestamp = self.license_data.get("activation_date", 0)
            if activation_timestamp > 0:
                from datetime import datetime
                activation_date = datetime.fromtimestamp(activation_timestamp).strftime("%Y-%m-%d")
                info["activation_date"] = activation_date
        
        return info 