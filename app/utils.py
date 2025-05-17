"""
工具模块
包含文件导入导出等辅助功能
"""
import os
import csv
import json
import pandas as pd
from typing import List, Dict, Any, Optional
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import re
import time
import datetime
import logging
import logging.handlers
from pathlib import Path


class FileHandler:
    """文件处理工具类"""
    
    @staticmethod
    def import_csv(file_path: str) -> List[Dict[str, str]]:
        """
        导入CSV文件
        
        Args:
            file_path: CSV文件路径
            
        Returns:
            数据列表
        """
        data = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    data.append(row)
        except Exception as e:
            print(f"导入CSV文件失败: {e}")
            
        return data
        
    @staticmethod
    def import_excel(file_path: str) -> List[Dict[str, str]]:
        """
        导入Excel文件
        
        Args:
            file_path: Excel文件路径
            
        Returns:
            数据列表
        """
        data = []
        try:
            df = pd.read_excel(file_path)
            data = df.to_dict('records')
        except Exception as e:
            print(f"导入Excel文件失败: {e}")
            
        return data
        
    @staticmethod
    def import_txt(file_path: str, delimiter: str = '\t') -> List[Dict[str, str]]:
        """
        导入文本文件
        
        Args:
            file_path: 文本文件路径
            delimiter: 分隔符
            
        Returns:
            数据列表
        """
        data = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
                # 如果只有名字，没有其他信息
                if len(lines) > 0 and delimiter not in lines[0]:
                    for i, line in enumerate(lines):
                        name = line.strip()
                        if name:
                            data.append({
                                "name": name,
                                "id": str(i + 1)
                            })
                else:
                    # 尝试解析为带分隔符的格式
                    for line in lines:
                        parts = line.strip().split(delimiter)
                        if len(parts) >= 1:
                            item = {"name": parts[0]}
                            if len(parts) >= 2:
                                item["id"] = parts[1]
                            if len(parts) >= 3:
                                item["department"] = parts[2]
                            data.append(item)
        except Exception as e:
            print(f"导入文本文件失败: {e}")
            
        return data
        
    @staticmethod
    def export_csv(data: List[Dict[str, Any]], file_path: str) -> bool:
        """
        导出CSV文件
        
        Args:
            data: 数据列表
            file_path: 导出文件路径
            
        Returns:
            是否成功
        """
        try:
            if not data:
                return False
                
            with open(file_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
            return True
        except Exception as e:
            print(f"导出CSV文件失败: {e}")
            return False
            
    @staticmethod
    def export_excel(data: List[Dict[str, Any]], file_path: str) -> bool:
        """
        导出Excel文件
        
        Args:
            data: 数据列表
            file_path: 导出文件路径
            
        Returns:
            是否成功
        """
        try:
            if not data:
                return False
                
            df = pd.DataFrame(data)
            df.to_excel(file_path, index=False)
            return True
        except Exception as e:
            print(f"导出Excel文件失败: {e}")
            return False
            
    @staticmethod
    def select_file(title: str = "选择文件", filetypes: List[tuple] = None) -> Optional[str]:
        """
        选择文件对话框
        
        Args:
            title: 对话框标题
            filetypes: 文件类型列表
            
        Returns:
            选择的文件路径，如果取消则返回None
        """
        if filetypes is None:
            filetypes = [
                ("所有文件", "*.*"),
                ("CSV文件", "*.csv"),
                ("Excel文件", "*.xlsx;*.xls"),
                ("文本文件", "*.txt")
            ]
            
        file_path = filedialog.askopenfilename(title=title, filetypes=filetypes)
        return file_path if file_path else None
        
    @staticmethod
    def select_save_file(title: str = "保存文件", defaultextension: str = ".csv", filetypes: List[tuple] = None) -> Optional[str]:
        """
        保存文件对话框
        
        Args:
            title: 对话框标题
            defaultextension: 默认扩展名
            filetypes: 文件类型列表
            
        Returns:
            选择的文件路径，如果取消则返回None
        """
        if filetypes is None:
            filetypes = [
                ("CSV文件", "*.csv"),
                ("Excel文件", "*.xlsx"),
                ("文本文件", "*.txt"),
                ("所有文件", "*.*")
            ]
            
        file_path = filedialog.asksaveasfilename(
            title=title,
            defaultextension=defaultextension,
            filetypes=filetypes
        )
        return file_path if file_path else None

    @staticmethod
    def select_open_file(title: str = "选择文件", filetypes: List[tuple] = None) -> Optional[str]:
        """
        选择文件对话框 (兼容性方法，与select_file相同)
        
        Args:
            title: 对话框标题
            filetypes: 文件类型列表
            
        Returns:
            选择的文件路径，如果取消则返回None
        """
        return FileHandler.select_file(title, filetypes)


class LogManager:
    """日志管理器，提供统一的日志记录功能"""
    
    _instance = None
    
    @classmethod
    def get_instance(cls):
        """获取日志管理器单例实例"""
        if cls._instance is None:
            cls._instance = LogManager()
        return cls._instance
    
    def __init__(self):
        """初始化日志管理器"""
        # 创建日志目录
        self.log_dir = "logs"
        os.makedirs(self.log_dir, exist_ok=True)
        
        # 获取当前日期作为日志文件名
        current_date = datetime.datetime.now().strftime("%Y-%m-%d")
        log_file = os.path.join(self.log_dir, f"{current_date}.log")
        
        # 配置日志格式
        log_formatter = logging.Formatter(
            '[%(asctime)s] [%(levelname)s] [%(filename)s:%(lineno)d] - %(message)s'
        )
        
        # 创建根日志记录器
        self.logger = logging.getLogger()
        self.logger.setLevel(logging.DEBUG)
        
        # 清除可能存在的处理器
        for handler in self.logger.handlers:
            self.logger.removeHandler(handler)
        
        # 添加控制台处理器（开发阶段使用）
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(log_formatter)
        console_handler.setLevel(logging.DEBUG)
        self.logger.addHandler(console_handler)
        
        # 添加文件处理器（保存日志文件）
        file_handler = logging.handlers.RotatingFileHandler(
            log_file, 
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setFormatter(log_formatter)
        file_handler.setLevel(logging.INFO)
        self.logger.addHandler(file_handler)
        
        # 记录启动信息
        self.logger.info("=====================================================")
        self.logger.info("应用程序启动")
        self.logger.info(f"日志文件: {log_file}")
        self.logger.info("=====================================================")
    
    def debug(self, message):
        """记录调试信息"""
        self.logger.debug(message)
    
    def info(self, message):
        """记录一般信息"""
        self.logger.info(message)
    
    def warning(self, message):
        """记录警告信息"""
        self.logger.warning(message)
    
    def error(self, message):
        """记录错误信息"""
        self.logger.error(message)
    
    def critical(self, message):
        """记录严重错误信息"""
        self.logger.critical(message)
    
    def exception(self, message):
        """记录异常信息，包含堆栈跟踪"""
        self.logger.exception(message)

# 为方便使用，提供便捷访问方式
def get_logger():
    """获取日志记录器"""
    return LogManager.get_instance() 