"""
许可证管理模块

实现软件许可证验证、试用限制和付费解锁功能
"""

import os
import json
import hashlib
import base64
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
import logging
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class LicenseManager:
    """许可证管理器"""
    
    def __init__(self, app_name: str = "抽奖系统", version: str = "5.0"):
        """
        初始化许可证管理器
        
        Args:
            app_name: 应用程序名称
            version: 应用程序版本
        """
        self.app_name = app_name
        self.version = version
        self.logger = logging.getLogger(__name__)
        
        # 许可证文件路径
        self.license_dir = Path.home() / ".lottery_system"
        self.license_file = self.license_dir / "license.dat"
        self.usage_file = self.license_dir / "usage.dat"
        
        # 确保目录存在
        self.license_dir.mkdir(exist_ok=True)
        
        # 试用限制
        self.trial_limit = 10  # 免费试用10次
        
        # 加密密钥（实际应用中应该更安全地存储）
        self.encryption_key = self._generate_key()
        
        # 初始化使用记录
        self._init_usage_tracking()
    
    def _generate_key(self) -> bytes:
        """生成加密密钥"""
        # 基于机器特征生成密钥
        machine_id = self._get_machine_id()
        password = f"{self.app_name}_{machine_id}_{self.version}".encode()
        
        salt = b'lottery_system_salt_2024'
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password))
        return key
    
    def _get_machine_id(self) -> str:
        """获取机器唯一标识"""
        try:
            # 使用多种系统信息生成唯一标识
            import platform
            import uuid
            
            system_info = f"{platform.system()}_{platform.machine()}_{platform.processor()}"
            mac_address = ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff) 
                                   for elements in range(0,2*6,2)][::-1])
            
            combined = f"{system_info}_{mac_address}"
            return hashlib.md5(combined.encode()).hexdigest()[:16]
        except:
            return "default_machine_id"
    
    def _init_usage_tracking(self) -> None:
        """初始化使用记录"""
        if not self.usage_file.exists():
            usage_data = {
                'first_use': datetime.now().isoformat(),
                'usage_count': 0,
                'last_use': None,
                'trial_expired': False
            }
            self._save_encrypted_data(self.usage_file, usage_data)
    
    def _save_encrypted_data(self, file_path: Path, data: Dict[str, Any]) -> None:
        """保存加密数据"""
        try:
            fernet = Fernet(self.encryption_key)
            json_data = json.dumps(data).encode()
            encrypted_data = fernet.encrypt(json_data)
            
            with open(file_path, 'wb') as f:
                f.write(encrypted_data)
        except Exception as e:
            self.logger.error(f"保存加密数据失败: {e}")
    
    def _load_encrypted_data(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """加载加密数据"""
        try:
            if not file_path.exists():
                return None
            
            fernet = Fernet(self.encryption_key)
            
            with open(file_path, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted_data = fernet.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode())
        except Exception as e:
            self.logger.error(f"加载加密数据失败: {e}")
            return None
    
    def check_license(self) -> Tuple[bool, str, Dict[str, Any]]:
        """
        检查许可证状态
        
        Returns:
            (是否有效, 状态信息, 详细信息)
        """
        try:
            # 检查付费许可证
            license_data = self._load_encrypted_data(self.license_file)
            if license_data and self._validate_license(license_data):
                return True, "已激活", license_data
            
            # 检查试用状态
            usage_data = self._load_encrypted_data(self.usage_file)
            if not usage_data:
                return False, "数据错误", {}
            
            usage_count = usage_data.get('usage_count', 0)
            trial_expired = usage_data.get('trial_expired', False)
            
            if trial_expired:
                return False, "试用已过期", usage_data
            
            if usage_count >= self.trial_limit:
                # 标记试用过期
                usage_data['trial_expired'] = True
                self._save_encrypted_data(self.usage_file, usage_data)
                return False, "试用次数已用完", usage_data
            
            remaining = self.trial_limit - usage_count
            return True, f"试用中，剩余 {remaining} 次", usage_data
            
        except Exception as e:
            self.logger.error(f"检查许可证失败: {e}")
            return False, "许可证检查失败", {}
    
    def _validate_license(self, license_data: Dict[str, Any]) -> bool:
        """验证许可证"""
        try:
            # 检查基本字段
            required_fields = ['license_key', 'user_name', 'expire_date', 'app_name', 'version']
            if not all(field in license_data for field in required_fields):
                return False
            
            # 检查应用信息
            if license_data['app_name'] != self.app_name:
                return False
            
            # 检查过期时间
            expire_date = datetime.fromisoformat(license_data['expire_date'])
            if datetime.now() > expire_date:
                return False
            
            # 验证许可证密钥
            expected_key = self._generate_license_key(
                license_data['user_name'],
                license_data['expire_date']
            )
            
            return license_data['license_key'] == expected_key
            
        except Exception as e:
            self.logger.error(f"验证许可证失败: {e}")
            return False
    
    def _generate_license_key(self, user_name: str, expire_date: str) -> str:
        """生成许可证密钥"""
        machine_id = self._get_machine_id()
        data = f"{user_name}_{expire_date}_{self.app_name}_{self.version}_{machine_id}"
        return hashlib.sha256(data.encode()).hexdigest()[:32].upper()
    
    def record_usage(self) -> bool:
        """记录使用次数"""
        try:
            usage_data = self._load_encrypted_data(self.usage_file)
            if not usage_data:
                return False
            
            usage_data['usage_count'] += 1
            usage_data['last_use'] = datetime.now().isoformat()
            
            self._save_encrypted_data(self.usage_file, usage_data)
            return True
            
        except Exception as e:
            self.logger.error(f"记录使用失败: {e}")
            return False
    
    def activate_license(self, user_name: str, license_key: str) -> Tuple[bool, str]:
        """
        激活许可证
        
        Args:
            user_name: 用户名
            license_key: 许可证密钥
            
        Returns:
            (是否成功, 消息)
        """
        try:
            # 验证许可证格式
            if len(license_key) != 32:
                return False, "许可证格式错误"
            
            # 生成过期时间（1年后）
            expire_date = (datetime.now() + timedelta(days=365)).isoformat()
            
            # 验证许可证密钥
            expected_key = self._generate_license_key(user_name, expire_date)
            if license_key.upper() != expected_key:
                return False, "许可证无效"
            
            # 保存许可证
            license_data = {
                'license_key': license_key.upper(),
                'user_name': user_name,
                'expire_date': expire_date,
                'app_name': self.app_name,
                'version': self.version,
                'activated_date': datetime.now().isoformat(),
                'machine_id': self._get_machine_id()
            }
            
            self._save_encrypted_data(self.license_file, license_data)
            return True, "许可证激活成功"
            
        except Exception as e:
            self.logger.error(f"激活许可证失败: {e}")
            return False, f"激活失败: {e}"
    
    def get_license_info(self) -> Dict[str, Any]:
        """获取许可证信息"""
        license_data = self._load_encrypted_data(self.license_file)
        usage_data = self._load_encrypted_data(self.usage_file)
        
        info = {
            'is_activated': license_data is not None and self._validate_license(license_data),
            'usage_count': usage_data.get('usage_count', 0) if usage_data else 0,
            'trial_limit': self.trial_limit,
            'machine_id': self._get_machine_id()
        }
        
        if license_data:
            info.update({
                'user_name': license_data.get('user_name'),
                'expire_date': license_data.get('expire_date'),
                'activated_date': license_data.get('activated_date')
            })
        
        return info
    
    def generate_trial_key(self, user_name: str) -> str:
        """生成试用密钥（用于演示）"""
        expire_date = (datetime.now() + timedelta(days=30)).isoformat()
        return self._generate_license_key(user_name, expire_date)
    
    def reset_trial(self) -> bool:
        """重置试用（仅用于开发测试）"""
        try:
            if self.usage_file.exists():
                self.usage_file.unlink()
            self._init_usage_tracking()
            return True
        except Exception as e:
            self.logger.error(f"重置试用失败: {e}")
            return False


# 全局许可证管理器实例
license_manager = LicenseManager()
