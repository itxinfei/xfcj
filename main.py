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
5. 音乐管理：添加、播放背景音乐和音效
6. 许可证管理：支持试用期和激活功能
"""
import os
import sys
import json
import tkinter as tk
import threading
import time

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
        self.geometry("500x300")  # 增加启动画面大小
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
        
        # 启动进度线程
        self.load_thread = threading.Thread(target=self.simulate_loading)
        self.load_thread.daemon = True
        self.load_thread.start()
        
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
            text="让每一次抽奖都公平、透明、有趣",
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
        
    def simulate_loading(self):
        """模拟加载过程"""
        steps = [
            ("正在初始化系统...", 10),
            ("正在检查资源文件...", 20),
            ("正在加载参与者数据...", 40),
            ("正在加载奖品数据...", 60),
            ("正在检查许可证状态...", 70),
            ("正在准备抽奖引擎...", 80),
            ("正在启动用户界面...", 90),
            ("准备就绪", 100)
        ]
        
        for message, progress in steps:
            time.sleep(0.3)  # 模拟加载延迟
            self.status_var.set(message)
            self.progress_var.set(progress)
            
        # 延迟一下再关闭启动画面
        time.sleep(0.5)
        self.parent.deiconify()  # 显示主窗口
        self.destroy()  # 关闭启动画面


def load_settings():
    """
    加载设置
    
    从设置文件加载软件配置，如果不存在则创建默认设置
    
    Returns:
        设置字典
    """
    settings = {
        "software_name": "幸运抽奖",
        "theme": "darkly",
        "font_family": "Microsoft YaHei UI",
        "language": "中文",
        "lottery": {
            "animation_speed": 50,
            "animation_duration": 3000,
            "winners_count": 1,
            "allow_repeat": False
        },
        "window_size": {
            "width": 1200,  # 增加窗口宽度
            "height": 800  # 增加窗口高度
        }
    }
    
    try:
        settings_file = os.path.join("data", "settings.json")
        
        # 确保目录存在
        os.makedirs("data", exist_ok=True)
        
        if os.path.exists(settings_file):
            with open(settings_file, "r", encoding="utf-8") as f:
                loaded_settings = json.load(f)
                settings.update(loaded_settings)
        else:
            # 如果设置文件不存在，创建一个
            with open(settings_file, "w", encoding="utf-8") as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"加载设置失败: {e}")
    
    return settings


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


def main():
    """
    主函数
    
    程序入口点，负责初始化应用程序并启动主循环
    """
    # 加载设置
    settings = load_settings()
    
    # 创建资源目录
    os.makedirs("assets/music", exist_ok=True)
    os.makedirs("assets/images", exist_ok=True)
    
    # 创建根窗口
    if BOOTSTRAP_AVAILABLE:
        # 使用ttkbootstrap创建带主题的窗口
        root = ttk.Window(
            title=settings["software_name"],
            themename=settings.get("theme", "darkly"),
            size=(settings["window_size"]["width"], settings["window_size"]["height"])
        )
    else:
        # 使用原生tkinter创建窗口
        root = tk.Tk()
        root.title(settings["software_name"])
        root.geometry(f"{settings['window_size']['width']}x{settings['window_size']['height']}")
    
    # 先隐藏主窗口
    root.withdraw()
    
    # 显示启动画面
    splash = SplashScreen(root)
    
    # 创建并运行应用
    app = LotteryApp(root, settings)
    
    # 运行主循环
    root.mainloop()


if __name__ == "__main__":
    main() 