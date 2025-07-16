"""
幸运抽奖系统 - 重构版本

一个功能完整、架构清晰、稳定可靠的抽奖系统
支持多种抽奖模式、现代化UI界面、数据管理等功能

版本: 2.0.0
作者: AI Assistant
"""

__version__ = "2.0.0"
__author__ = "AI Assistant"
__description__ = "幸运抽奖系统 - 重构版本"

# 导入核心模块
from .models import Participant, Prize, LotteryResult, LotterySession
from .engine import LotteryEngine
from .data import DataManager
from .config import ConfigManager
from .exceptions import LotteryError, DataError, ValidationError

__all__ = [
    "Participant",
    "Prize", 
    "LotteryResult",
    "LotterySession",
    "LotteryEngine",
    "DataManager",
    "ConfigManager",
    "LotteryError",
    "DataError", 
    "ValidationError",
]
