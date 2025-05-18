#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
抽奖系统主入口文件

用于启动抽奖应用程序，加载设置并初始化主界面
软件特性：
1. 抽奖功能：支持多种奖项设置和抽奖模式
2. 点名功能：随机选择参与者
3. 人员管理：添加、编辑、导入、导出参与者
4. 奖品管理：添加、编辑、导入、导出奖品
5. 许可证管理：支持试用期和激活功能
"""
import os
import sys
import logging
import argparse
import json
import tkinter as tk
import threading
import time
from typing import Dict, Any

# 尝试导入ttkbootstrap
try:
    import ttkbootstrap as ttk
    from ttkbootstrap.constants import *
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    import tkinter.ttk as ttk
    BOOTSTRAP_AVAILABLE = False
    print("提示: 未安装ttkbootstrap，将使用默认主题")
    print("可以通过运行 'pip install ttkbootstrap' 安装以获得更好的界面效果")

# 导入应用模块
from app.lottery import LotteryApp
# 导入许可证管理模块
from app.license import LicenseManager
# 不需要导入，因为已经在当前文件中定义了
# from app.splash import SplashScreen
from app.models import Participant, Prize


class SplashScreen(tk.Toplevel):
    """
    启动画面类
    
    显示软件启动时的过渡画面，展示加载进度
    """
    
    def __init__(self, parent):
        """
        初始化启动画面
        
        Args:
            parent: 父窗口
        """
        super().__init__(parent)
        self.parent = parent
        
        # 设置窗口属性
        self.title("启动中")
        self.geometry("600x300")  # 增加启动画面大小
        self.resizable(False, False)
        self.configure(background="#2c3e50")  # 深蓝色背景
        
        # 移除窗口边框
        self.overrideredirect(True)
        
        # 居中显示
        self.center_window()
        
        # 创建界面元素
        self.create_widgets()
        
        # 显示启动进度
        self.progress_var = tk.DoubleVar()
        self.progress = ttk.Progressbar(
            self, 
            variable=self.progress_var,
            length=400,  # 增加进度条长度
            mode="determinate",
            bootstyle="success" if BOOTSTRAP_AVAILABLE else ""
        )
        self.progress.pack(pady=20)
        
        # 状态标签
        self.status_var = tk.StringVar(value="正在加载系统组件...")
        self.status_label = tk.Label(
            self,
            textvariable=self.status_var,
            background="#2c3e50",
            foreground="white",
            font=("Microsoft YaHei UI", 9)
        )
        self.status_label.pack(pady=5)
        
        # 定义加载步骤
        self.steps = [
            ("正在初始化系统...", 10),
            ("正在检查资源文件...", 20),
            ("正在加载参与者数据...", 40),
            ("正在加载奖品数据...", 60),
            ("正在检查许可证状态...", 70),
            ("正在准备抽奖引擎...", 80),
            ("正在启动用户界面...", 90),
            ("准备就绪", 100)
        ]
        
        # 开始加载进度
        self.current_step = 0
        self.after(100, self.update_progress)
        
    def create_widgets(self):
        """创建界面元素"""
        # 标题标签
        title_label = tk.Label(
            self,
            text="幸运抽奖系统",
            font=("Microsoft YaHei UI", 24, "bold"),  # 增加字体大小
            background="#2c3e50",
            foreground="white"
        )
        title_label.pack(pady=25)  # 增加间距
        
        # 副标题
        subtitle_label = tk.Label(
            self,
            text="让每一次都公平、透明、有趣",
            font=("Microsoft YaHei UI", 12),  # 增加字体大小
            background="#2c3e50",
            foreground="#ecf0f1"
        )
        subtitle_label.pack(pady=10)  # 增加间距
        
    def center_window(self):
        """居中显示窗口"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"+{x}+{y}")
        
    def update_progress(self, progress=None):
        """更新加载进度"""
        if progress is not None:
            # 直接设置进度值
            self.progress_var.set(progress)
            status_text = "正在加载..." if progress < 100 else "加载完成"
            self.status_var.set(status_text)
            return
            
        if self.current_step >= len(self.steps):
            # 完成加载
            self.after(500, self.finish_loading)
            return
            
        message, progress = self.steps[self.current_step]
        self.status_var.set(message)
        self.progress_var.set(progress)
        
        self.current_step += 1
        self.after(300, self.update_progress)
        
    def finish_loading(self):
        """完成加载，关闭启动画面"""
        self.parent.deiconify()  # 显示主窗口
        self.destroy()  # 关闭启动画面


def load_settings() -> Dict[str, Any]:
    """加载应用设置
    
    Returns:
        Dict: 应用设置
    """
    settings_file = "data/settings.json"
    
    # 默认设置
    default_settings = {
        "version": "1.0.0",
        "software_name": "幸运抽奖",
        "language": "中文",
        "theme": "cosmo",
        "lottery": {
            "allow_repeat": False,
            "winners_count": 1,
            "animation_speed": 50,
            "animation_duration": 3000
        },
        "web_server": {
            "enabled": False,
            "port": 8080
        }
    }
    
    # 确保目录存在
    os.makedirs(os.path.dirname(settings_file), exist_ok=True)
    
    # 尝试加载设置
    try:
        if os.path.exists(settings_file):
            with open(settings_file, "r", encoding="utf-8") as f:
                settings = json.load(f)
            
            # 合并默认设置以确保所有必要字段都存在
            for key, value in default_settings.items():
                if key not in settings:
                    settings[key] = value
                elif isinstance(value, dict) and key in settings and isinstance(settings[key], dict):
                    # 合并嵌套字典
                    for subkey, subvalue in value.items():
                        if subkey not in settings[key]:
                            settings[key][subkey] = subvalue
        else:
            # 如果设置文件不存在，使用默认值
            settings = default_settings
            
            # 保存默认设置
            with open(settings_file, "w", encoding="utf-8") as f:
                json.dump(settings, f, ensure_ascii=False, indent=4)
                
        return settings
    except Exception as e:
        print(f"加载设置时出错: {e}")
        return default_settings


def check_license():
    """
    检查许可证状态
    
    验证当前软件许可证，确保在试用期内或已激活
    
    Returns:
        布尔值，表示许可证是否有效
    """
    # 创建许可证管理器
    license_manager = LicenseManager()
    
    # 检查是否已激活或在试用期内
    return license_manager.is_activated() or license_manager.in_trial_period()


def main() -> None:
    """主函数入口"""
    # 配置命令行参数
    parser = argparse.ArgumentParser(description='幸运抽奖系统')
    parser.add_argument('--reset-data', action='store_true', help='重置所有数据')
    parser.add_argument('--debug', action='store_true', help='启用调试模式')
    args = parser.parse_args()
    
    # 配置日志
    log_level = logging.DEBUG if args.debug else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='[%(asctime)s] [%(levelname)s] [%(filename)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 如果指定了重置数据
    if args.reset_data:
        try:
            data_files = [
                "data/participants.json", 
                "data/prizes.json", 
                "data/results.json",
                "data/houses.json",
                "data/buyers.json",
                "data/house_results.json"
            ]
            
            # 删除数据文件
            for file_path in data_files:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    print(f"已删除: {file_path}")
            
            print("所有数据已重置")
        except Exception as e:
            print(f"重置数据时出错: {e}")
    
    # 确保数据目录存在
    os.makedirs("data", exist_ok=True)
    
    # 加载设置
    settings = load_settings()
    
    # 创建主窗口
    if BOOTSTRAP_AVAILABLE:
        root = ttk.Window(themename=settings.get("theme", "cosmo"))
    else:
        root = tk.Tk()
    
    root.title(settings.get("software_name", "幸运抽奖"))
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    
    # 根据屏幕大小调整窗口尺寸
    window_width = int(screen_width * 0.8)
    window_height = int(screen_height * 0.8)
    
    root.geometry(f"{window_width}x{window_height}")
    
    # 隐藏主窗口，显示启动画面
    root.withdraw()
    
    # 创建启动画面
    splash = SplashScreen(root)
    
    # 等待启动画面关闭
    root.wait_window(splash)
    
    # 显示主窗口
    root.deiconify()
    
    # 创建应用实例
    app = LotteryApp(root, settings)
    
    # 开始主循环
    root.mainloop()


if __name__ == "__main__":
    main() 