"""
日志配置模块

配置和管理应用程序的日志系统
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional
import sys
from datetime import datetime

from .config import LogConfig


class ColoredFormatter(logging.Formatter):
    """彩色日志格式化器"""
    
    # 颜色代码
    COLORS = {
        'DEBUG': '\033[36m',      # 青色
        'INFO': '\033[32m',       # 绿色
        'WARNING': '\033[33m',    # 黄色
        'ERROR': '\033[31m',      # 红色
        'CRITICAL': '\033[35m',   # 紫色
        'RESET': '\033[0m'        # 重置
    }
    
    def format(self, record):
        # 添加颜色
        if record.levelname in self.COLORS:
            record.levelname = f"{self.COLORS[record.levelname]}{record.levelname}{self.COLORS['RESET']}"
        
        return super().format(record)


class LogManager:
    """日志管理器"""
    
    def __init__(self, config: LogConfig):
        """
        初始化日志管理器
        
        Args:
            config: 日志配置
        """
        self.config = config
        self._setup_logging()
    
    def _setup_logging(self) -> None:
        """设置日志系统"""
        # 创建根日志器
        root_logger = logging.getLogger()
        root_logger.setLevel(getattr(logging, self.config.level.upper()))
        
        # 清除现有处理器
        root_logger.handlers.clear()
        
        # 设置文件日志
        self._setup_file_logging(root_logger)
        
        # 设置控制台日志
        if self.config.console_output:
            self._setup_console_logging(root_logger)
    
    def _setup_file_logging(self, logger: logging.Logger) -> None:
        """设置文件日志"""
        try:
            # 确保日志目录存在
            log_path = Path(self.config.file_path)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 创建轮转文件处理器
            file_handler = logging.handlers.RotatingFileHandler(
                filename=log_path,
                maxBytes=self.config.max_file_size,
                backupCount=self.config.backup_count,
                encoding='utf-8'
            )
            
            # 设置格式
            file_formatter = logging.Formatter(
                fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(file_formatter)
            
            logger.addHandler(file_handler)
            
        except Exception as e:
            print(f"设置文件日志失败: {e}")
    
    def _setup_console_logging(self, logger: logging.Logger) -> None:
        """设置控制台日志"""
        try:
            # 创建控制台处理器
            console_handler = logging.StreamHandler(sys.stdout)
            
            # 设置彩色格式
            console_formatter = ColoredFormatter(
                fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%H:%M:%S'
            )
            console_handler.setFormatter(console_formatter)
            
            logger.addHandler(console_handler)
            
        except Exception as e:
            print(f"设置控制台日志失败: {e}")
    
    def get_logger(self, name: str) -> logging.Logger:
        """获取指定名称的日志器"""
        return logging.getLogger(name)


class ErrorHandler:
    """错误处理器"""
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """
        初始化错误处理器
        
        Args:
            logger: 日志器实例
        """
        self.logger = logger or logging.getLogger(__name__)
    
    def handle_exception(self, exc_type, exc_value, exc_traceback):
        """处理未捕获的异常"""
        if issubclass(exc_type, KeyboardInterrupt):
            # 允许 Ctrl+C 正常退出
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
        
        # 记录异常
        self.logger.critical(
            "未捕获的异常",
            exc_info=(exc_type, exc_value, exc_traceback)
        )
    
    def log_error(self, error: Exception, context: str = "") -> None:
        """记录错误"""
        error_msg = f"{context}: {error}" if context else str(error)
        self.logger.error(error_msg, exc_info=True)
    
    def log_warning(self, message: str, context: str = "") -> None:
        """记录警告"""
        warning_msg = f"{context}: {message}" if context else message
        self.logger.warning(warning_msg)
    
    def log_info(self, message: str, context: str = "") -> None:
        """记录信息"""
        info_msg = f"{context}: {message}" if context else message
        self.logger.info(info_msg)


def setup_logging(config: LogConfig) -> LogManager:
    """
    设置应用程序日志系统
    
    Args:
        config: 日志配置
        
    Returns:
        日志管理器实例
    """
    log_manager = LogManager(config)
    
    # 设置全局异常处理器
    error_handler = ErrorHandler(log_manager.get_logger("error_handler"))
    sys.excepthook = error_handler.handle_exception
    
    return log_manager


# 装饰器：用于方法调用日志记录
def log_method_call(logger: Optional[logging.Logger] = None):
    """方法调用日志装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            method_logger = logger or logging.getLogger(func.__module__)
            method_name = f"{func.__qualname__}"
            
            method_logger.debug(f"调用方法: {method_name}")
            
            try:
                result = func(*args, **kwargs)
                method_logger.debug(f"方法完成: {method_name}")
                return result
            except Exception as e:
                method_logger.error(f"方法异常: {method_name} - {e}")
                raise
        
        return wrapper
    return decorator


# 装饰器：用于性能监控
def log_performance(logger: Optional[logging.Logger] = None):
    """性能监控装饰器"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            perf_logger = logger or logging.getLogger(f"{func.__module__}.performance")
            method_name = f"{func.__qualname__}"
            
            start_time = datetime.now()
            
            try:
                result = func(*args, **kwargs)
                
                end_time = datetime.now()
                duration = (end_time - start_time).total_seconds()
                
                perf_logger.info(f"性能: {method_name} 耗时 {duration:.3f}s")
                
                return result
            except Exception as e:
                end_time = datetime.now()
                duration = (end_time - start_time).total_seconds()
                
                perf_logger.error(f"性能: {method_name} 异常 (耗时 {duration:.3f}s) - {e}")
                raise
        
        return wrapper
    return decorator
