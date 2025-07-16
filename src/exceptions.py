"""
异常定义模块

定义系统中使用的所有自定义异常类
"""

from typing import Optional, Any


class LotteryError(Exception):
    """抽奖系统基础异常类"""
    
    def __init__(self, message: str, code: Optional[str] = None, details: Optional[Any] = None):
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details
    
    def __str__(self) -> str:
        if self.code:
            return f"[{self.code}] {self.message}"
        return self.message


class ValidationError(LotteryError):
    """数据验证异常"""
    
    def __init__(self, message: str, field: Optional[str] = None, value: Optional[Any] = None):
        super().__init__(message, "VALIDATION_ERROR")
        self.field = field
        self.value = value


class DataError(LotteryError):
    """数据操作异常"""
    
    def __init__(self, message: str, operation: Optional[str] = None, file_path: Optional[str] = None):
        super().__init__(message, "DATA_ERROR")
        self.operation = operation
        self.file_path = file_path


class ConfigError(LotteryError):
    """配置异常"""
    
    def __init__(self, message: str, config_key: Optional[str] = None):
        super().__init__(message, "CONFIG_ERROR")
        self.config_key = config_key


class EngineError(LotteryError):
    """抽奖引擎异常"""
    
    def __init__(self, message: str, engine_state: Optional[str] = None):
        super().__init__(message, "ENGINE_ERROR")
        self.engine_state = engine_state


class UIError(LotteryError):
    """UI界面异常"""
    
    def __init__(self, message: str, component: Optional[str] = None):
        super().__init__(message, "UI_ERROR")
        self.component = component
