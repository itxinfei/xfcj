"""
抽奖应用主模块
实现抽奖系统的UI和交互逻辑
"""
import csv
import os
import sys
import random
import shutil
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, colorchooser
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import webbrowser
import time
import subprocess

# 检查平台
platform = sys.platform.lower()
is_windows = platform.startswith('win')
is_macos = platform.startswith('darwin')
is_linux = platform.startswith('linux')

# 尝试导入ttkbootstrap
try:
    import ttkbootstrap as ttk
    from ttkbootstrap.constants import *
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    import tkinter.ttk as ttk
    BOOTSTRAP_AVAILABLE = False

# 尝试导入pygame
try:
    import pygame
    pygame.mixer.init()
    PYGAME_AVAILABLE = True
except (ImportError, pygame.error):
    PYGAME_AVAILABLE = False

# 尝试导入pandas
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

# 尝试导入pillow
try:
    from PIL import Image, ImageTk
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False

# 导入自定义模块
from .engine import LotteryEngine
from .models import Participant, Prize, DrawResult, DataManager
from .utils import FileHandler, get_logger, AudioPlayer
from .components import DataTable, FormDialog, MessageDialog, ConfirmDialog, ScrollableFrame
from .license import LicenseManager


class LotteryApp:
    """抽奖应用主类"""
    
    def __init__(self, root, settings: Dict[str, Any]):
        """
        初始化抽奖应用
        
        Args:
            root: 根窗口
            settings: 设置字典
        """
        self.root = root
        self.settings = settings
        
        # 初始化数据
        self.engine = LotteryEngine()
        self.data_manager = DataManager()
        self.license_manager = LicenseManager()
        
        # 初始化状态变量
        self.is_drawing = False
        self.is_maximized = False
        self.current_music = None
        self.is_music_playing = False
        
        # 初始化日志
        self.logger = get_logger()
        self.logger.info("抽奖应用初始化开始")
        
        # 导入许可证管理器
        self.license_manager = LicenseManager()
        
        # 创建菜单变量
        self.fullscreen_var = tk.BooleanVar(value=False)
        self.web_server_var = tk.BooleanVar(value=False)
        self.dark_mode_var = tk.BooleanVar(value=BOOTSTRAP_AVAILABLE)
        self.winners_count_var = tk.IntVar(value=1)
        self.allow_repeat_var = tk.BooleanVar(value=False)
        self.save_screenshot_var = tk.BooleanVar(value=False)
        
        # 尝试加载数据
        self.load_data()
        
        # 设置UI
        # 创建抽奖引擎
        self.engine = LotteryEngine()
        self.engine.allow_repeat = settings.get("lottery", {}).get("allow_repeat", False)
        
        # 创建音频播放器
        self.audio_player = AudioPlayer()
        
        # 创建Web服务器
        try:
            from .web_server import WebServer, FLASK_AVAILABLE
            self.web_server = WebServer(self.engine, self.data_manager, settings)
            self.web_server_available = FLASK_AVAILABLE
        except ImportError:
            print("警告: Web服务模块导入失败，Web功能不可用")
            self.web_server = None
            self.web_server_available = False
        
        # 加载数据
        self.load_data()
        
        # 设置UI
        self.setup_ui()
        
        # 抽奖动画变量
        self.is_drawing = False
        self.animation_speed = settings.get("lottery", {}).get("animation_speed", 50)
        self.animation_duration = settings.get("lottery", {}).get("animation_duration", 3000)
        
        # 音乐相关变量
        self.current_music = None
        self.is_music_playing = False
        
        # 绑定窗口状态变化事件
        self.is_maximized = False
        self.root.bind("<Configure>", self.on_window_configure)
        
        # 绑定F11快捷键用于切换全屏模式
        self.root.bind("<F11>", lambda event: self.toggle_fullscreen())
        # 绑定ESC键退出全屏
        self.root.bind("<Escape>", lambda event: self.exit_fullscreen() if self.is_maximized else None)
        
        # 检查许可证状态
        if not self.license_manager.in_trial_period() and not self.license_manager.is_activated():
            messagebox.showwarning(
                "许可证过期", 
                "您的试用期已结束，请购买激活码继续使用！"
            )
            self.purchase_license()
        
    def load_data(self) -> None:
        """加载数据"""
        # 确保目录存在
        os.makedirs("data", exist_ok=True)
        os.makedirs("music", exist_ok=True)
        os.makedirs("sounds", exist_ok=True)
        
        # 加载参与者
        participants = self.data_manager.load_participants()
        self.engine.set_participants(participants)
        
        # 加载奖品
        prizes = self.data_manager.load_prizes()
        self.engine.set_prizes(prizes)
        
        # 加载抽奖结果
        results = self.data_manager.load_results()
        self.engine.results = results
        
    def setup_ui(self) -> None:
        """创建UI界面"""
        # 设置窗口图标
        # self.root.iconbitmap("assets/icon.ico")
        
        # 创建菜单栏
        self.create_menu()
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建主框架
        self.main_frame = ttk.Frame(self.root, padding=10)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建左侧面板
        self.left_panel = ttk.Frame(self.main_frame, width=350)  # 从300增加到350
        self.left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        self.left_panel.pack_propagate(False)
        
        # 创建右侧面板
        self.right_panel = ttk.Frame(self.main_frame)
        self.right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 创建选项卡控件
        self.tab_control = ttk.Notebook(self.right_panel)
        self.tab_control.pack(fill=tk.BOTH, expand=True)
        
        # 创建抽奖选项卡
        self.lottery_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.lottery_tab, text="  抽奖  ")
        
        # 创建点名选项卡
        self.roll_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.roll_tab, text="  点名  ")
        
        # 创建结果选项卡
        self.results_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.results_tab, text="  结果  ")
        
        # 创建抽奖标签页内容
        self.create_lottery_tab_content(self.lottery_tab)
        
        # 创建点名标签页内容
        self.create_roll_tab_content(self.roll_tab)
        
        # 创建结果标签页内容
        self.create_results_tab_content(self.results_tab)
        
        # 创建参与者区域
        self.create_participants_section()
        
        # 创建奖品区域
        self.create_prizes_section()
        
        # 创建状态栏
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM, pady=(5, 0))
        
        self.status_label = ttk.Label(self.status_bar, text="就绪", anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        # 更新状态信息
        self.update_status_info()
        
        # 绑定F11快捷键用于切换全屏模式
        self.root.bind("<F11>", lambda e: self.toggle_fullscreen())
        self.root.bind("<Escape>", lambda e: self.exit_fullscreen() if hasattr(self, 'fullscreen_window') and self.fullscreen_window else None)
        
        # 应用保存的文本颜色设置
        self.apply_text_colors()

    def fix_all_backgrounds(self):
        """强制所有窗口元素使用透明背景"""
        if BOOTSTRAP_AVAILABLE:
            def fix_widget_bg(widget):
                # 设置ttk控件的背景
                if isinstance(widget, ttk.Frame) or isinstance(widget, ttk.LabelFrame):
                    try:
                        widget.configure(style="Transparent.TLabelframe" if isinstance(widget, ttk.LabelFrame) else "TFrame")
                    except:
                        pass
                
                # 递归处理所有子控件
                for child in widget.winfo_children():
                    fix_widget_bg(child)
            
            # 从根窗口开始处理所有控件
            fix_widget_bg(self.root)
    
    def create_menu(self) -> None:
        """创建菜单栏"""
        # 创建菜单栏
        self.menu = tk.Menu(self.root)
        self.root.config(menu=self.menu)
        
        # 文件菜单
        self.file_menu = tk.Menu(self.menu, tearoff=0)
        self.file_menu.add_command(label="导入示例参与者", command=self.import_demo_participants)
        self.file_menu.add_command(label="导入示例奖品", command=self.import_demo_prizes)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="导出结果", command=self.export_results)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="退出", command=self.on_exit)
        self.menu.add_cascade(label="文件", menu=self.file_menu)
        
        # 参与者菜单
        self.participants_menu = tk.Menu(self.menu, tearoff=0)
        self.participants_menu.add_command(label="添加参与者", command=self.add_participant)
        self.participants_menu.add_command(label="导入参与者", command=self.import_participants)
        self.participants_menu.add_command(label="导出参与者", command=self.export_participants)
        self.participants_menu.add_separator()
        self.participants_menu.add_command(label="清空参与者", command=self.clear_participants)
        self.menu.add_cascade(label="参与者", menu=self.participants_menu)
        
        # 奖品菜单
        self.prizes_menu = tk.Menu(self.menu, tearoff=0)
        self.prizes_menu.add_command(label="添加奖品", command=self.add_prize)
        self.prizes_menu.add_command(label="导入奖品", command=self.import_prizes)
        self.prizes_menu.add_command(label="导出奖品", command=self.export_prizes)
        self.prizes_menu.add_separator()
        self.prizes_menu.add_command(label="清空奖品", command=self.clear_prizes)
        self.menu.add_cascade(label="奖品", menu=self.prizes_menu)
        
        # 抽奖菜单
        self.lottery_menu = tk.Menu(self.menu, tearoff=0)
        self.lottery_menu.add_command(label="开始抽奖", command=self.start_lottery)
        self.lottery_menu.add_command(label="重置抽奖", command=self.reset_lottery)
        self.lottery_menu.add_separator()
        self.lottery_menu.add_command(label="开始点名", command=self.start_roll)
        self.lottery_menu.add_command(label="重置点名", command=self.reset_roll)
        self.lottery_menu.add_separator()
        self.lottery_menu.add_command(label="清空结果", command=self.clear_results)
        self.menu.add_cascade(label="抽奖", menu=self.lottery_menu)
        
        # 多媒体菜单
        self.media_menu = tk.Menu(self.menu, tearoff=0)
        self.media_menu.add_command(label="播放音乐", command=lambda: self.play_music(from_lottery=False))
        self.media_menu.add_command(label="停止音乐", command=self.stop_music)
        self.media_menu.add_command(label="音乐管理", command=self.manage_music)
        self.media_menu.add_separator()
        self.media_menu.add_command(label="播放视频", command=self.play_video)
        self.media_menu.add_command(label="停止视频", command=self.stop_video)
        self.media_menu.add_command(label="视频管理", command=self.manage_video)
        self.menu.add_cascade(label="多媒体", menu=self.media_menu)
        
        # 设置菜单
        self.settings_menu = tk.Menu(self.menu, tearoff=0)
        self.settings_menu.add_command(label="一般设置", command=self.open_settings)
        
        # 语言子菜单
        self.language_menu = tk.Menu(self.settings_menu, tearoff=0)
        self.language_menu.add_command(label="简体中文", command=lambda: self.change_language("zh_CN"))
        self.language_menu.add_command(label="English", command=lambda: self.change_language("en_US"))
        self.settings_menu.add_cascade(label="语言", menu=self.language_menu)
        
        # 主题子菜单
        self.theme_menu = tk.Menu(self.settings_menu, tearoff=0)
        self.theme_menu.add_command(label="亮色主题", command=lambda: self.change_theme("light"))
        self.theme_menu.add_command(label="深色主题", command=lambda: self.change_theme("dark"))
        self.settings_menu.add_cascade(label="主题", menu=self.theme_menu)
        
        # Web服务器子菜单
        self.web_menu = tk.Menu(self.settings_menu, tearoff=0)
        self.web_menu.add_command(label="启动Web服务器", command=self.toggle_web_server)
        self.web_menu.add_command(label="Web服务器设置", command=self.open_web_settings)
        self.web_menu.add_command(label="在浏览器中打开", command=self.open_web_browser)
        self.settings_menu.add_cascade(label="Web服务器", menu=self.web_menu)
        
        # 添加显示设置菜单
        self.create_display_settings_menu()
        
        self.menu.add_cascade(label="设置", menu=self.settings_menu)
        
        # 帮助菜单
        self.help_menu = tk.Menu(self.menu, tearoff=0)
        self.help_menu.add_command(label="查看帮助", command=self.show_help)
        self.help_menu.add_command(label="检查更新", command=self.check_update)
        self.help_menu.add_separator()
        self.help_menu.add_command(label="购买授权", command=self.purchase_license)
        self.help_menu.add_command(label="激活软件", command=self.activate_license)
        self.help_menu.add_separator()
        self.help_menu.add_command(label="关于", command=self.show_about)
        self.menu.add_cascade(label="帮助", menu=self.help_menu)
        
    def create_lottery_settings(self) -> None:
        """创建抽奖设置区域"""
        # 创建标签框
        settings_frame = ttk.LabelFrame(self.left_panel, text="抽奖设置")
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 内部框架
        inner_frame = ttk.Frame(settings_frame, padding=5)
        inner_frame.pack(fill=tk.X)
        
        # 创建设置控件
        # 允许重复中奖设置
        self.allow_repeat_var = tk.BooleanVar(
            value=self.settings.get("lottery", {}).get("allow_repeat", False)
        )
        ttk.Checkbutton(
            inner_frame,
            text="允许重复中奖",
            variable=self.allow_repeat_var,
            command=self.on_allow_repeat_change
        ).pack(anchor=tk.W, pady=2)
        
        # 中奖人数设置
        winners_frame = ttk.Frame(inner_frame)
        winners_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(winners_frame, text="中奖人数:").pack(side=tk.LEFT)
        
        self.winners_count_var = tk.IntVar(
            value=self.settings.get("lottery", {}).get("winners_count", 1)
        )
        ttk.Spinbox(
            winners_frame,
            from_=1,
            to=100,
            textvariable=self.winners_count_var,
            width=5
        ).pack(side=tk.LEFT, padx=5)
        
        # 动画速度设置
        speed_frame = ttk.Frame(inner_frame)
        speed_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(speed_frame, text="动画速度:").pack(side=tk.LEFT)
        
        self.animation_speed_var = tk.IntVar(
            value=self.settings.get("lottery", {}).get("animation_speed", 50)
        )
        ttk.Scale(
            speed_frame,
            from_=10,
            to=100,
            variable=self.animation_speed_var,
            orient=tk.HORIZONTAL,
            command=self.on_animation_speed_change
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
    def create_participants_section(self) -> None:
        """创建参与者管理区域"""
        # 创建标签框
        style_name = "Transparent.TLabelframe" if BOOTSTRAP_AVAILABLE else "TLabelframe"
        participants_frame = ttk.LabelFrame(self.left_panel, text="参与者管理", style=style_name)
        participants_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 创建工具栏
        toolbar = ttk.Frame(participants_frame)
        toolbar.pack(fill=tk.X, pady=5, padx=5)
        
        ttk.Button(
            toolbar,
            text="添加",
            command=self.add_participant
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="编辑",
            command=self.edit_participant
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="删除",
            command=self.delete_participant
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="刷新",
            command=self.refresh_participants
        ).pack(side=tk.RIGHT, padx=2)
        
        # 创建表格
        columns = [
            {"id": "name", "text": "姓名", "width": 120, "minwidth": 100},
            {"id": "id", "text": "编号", "width": 100, "minwidth": 80},
            {"id": "department", "text": "部门", "width": 150, "minwidth": 120}
        ]
        
        self.participants_table = DataTable(participants_frame, columns)
        self.participants_table.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 加载参与者数据
        self.refresh_participants()
        
    def create_prizes_section(self) -> None:
        """创建奖品管理区域"""
        # 创建标签框
        style_name = "Transparent.TLabelframe" if BOOTSTRAP_AVAILABLE else "TLabelframe"
        prizes_frame = ttk.LabelFrame(self.left_panel, text="奖品管理", style=style_name)
        prizes_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建工具栏
        toolbar = ttk.Frame(prizes_frame)
        toolbar.pack(fill=tk.X, pady=5, padx=5)
        
        ttk.Button(
            toolbar,
            text="添加",
            command=self.add_prize
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="编辑",
            command=self.edit_prize
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="删除",
            command=self.delete_prize
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="刷新",
            command=self.refresh_prizes
        ).pack(side=tk.RIGHT, padx=2)
        
        # 创建表格
        columns = [
            {"id": "name", "text": "奖品名称", "width": 160, "minwidth": 120},
            {"id": "count", "text": "数量", "width": 80, "minwidth": 60},
            {"id": "remaining", "text": "剩余", "width": 80, "minwidth": 60}
        ]
        
        self.prizes_table = DataTable(prizes_frame, columns)
        self.prizes_table.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 加载奖品数据
        self.refresh_prizes()
        
    def create_lottery_section(self) -> None:
        """创建抽奖区域"""
        # 创建标签框
        lottery_frame = ttk.LabelFrame(self.right_panel, text="抽奖/点名区域")
        lottery_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 创建选项卡控件
        self.tab_control = ttk.Notebook(lottery_frame)
        self.tab_control.pack(fill=tk.BOTH, expand=True)
        
        # 创建抽奖选项卡
        self.lottery_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.lottery_tab, text="抽奖模式")
        
        # 创建点名选项卡
        self.roll_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.roll_tab, text="点名模式")
        
        # 创建抽奖选项卡内容
        self.create_lottery_tab_content(self.lottery_tab)
        
        # 创建点名选项卡内容
        self.create_roll_tab_content(self.roll_tab)
        
        # 默认选择抽奖选项卡
        self.tab_control.select(self.lottery_tab)
    
    def create_lottery_tab_content(self, parent_frame):
        """创建抽奖标签页内容"""
        # 创建抽奖显示区域，设置固定高度
        self.lottery_display_frame = ttk.Frame(parent_frame, height=300)
        self.lottery_display_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.lottery_display_frame.pack_propagate(False)  # 防止内容撑大Frame
        
        # 创建抽奖显示标签
        self.lottery_display_label = ttk.Label(
            self.lottery_display_frame,
            text="准备开始抽奖",
            font=("Microsoft YaHei UI", 36, "bold"),
            anchor="center",
            wraplength=600  # 添加文本换行宽度
        )
        self.lottery_display_label.pack(fill=tk.BOTH, expand=True, pady=20)
        
        # 创建抽奖控制区域
        control_frame = ttk.Frame(parent_frame)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 创建抽奖按钮
        self.lottery_button = ttk.Button(
            control_frame,
            text="开始抽奖",
            command=self.start_lottery,
            style="primary.TButton" if BOOTSTRAP_AVAILABLE else ""
        )
        self.lottery_button.pack(side=tk.LEFT, padx=5)
        
        # 创建停止按钮
        self.stop_lottery_button = ttk.Button(
            control_frame,
            text="停止",
            command=self.stop_manual_drawing,
            state=tk.DISABLED,
            style="danger.TButton" if BOOTSTRAP_AVAILABLE else ""
        )
        self.stop_lottery_button.pack(side=tk.LEFT, padx=5)
        
        # 创建重置按钮
        self.lottery_reset_button = ttk.Button(
            control_frame,
            text="重置",
            command=self.reset_lottery,
            style="warning.TButton" if BOOTSTRAP_AVAILABLE else ""
        )
        self.lottery_reset_button.pack(side=tk.LEFT, padx=5)
        
        # 创建结果展示区域
        style_name = "Transparent.TLabelframe" if BOOTSTRAP_AVAILABLE else "TLabelframe"
        results_frame = ttk.LabelFrame(parent_frame, text="抽奖结果", style=style_name)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # 创建工具栏
        toolbar = ttk.Frame(results_frame)
        toolbar.pack(fill=tk.X, pady=5, padx=5)
        
        ttk.Button(
            toolbar,
            text="清空结果",
            command=self.clear_results
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="导出结果",
            command=self.export_results
        ).pack(side=tk.LEFT, padx=2)
        
        # 创建表格
        columns = [
            {"id": "prize", "text": "奖项", "width": 150, "minwidth": 120},
            {"id": "winner", "text": "获奖者", "width": 120, "minwidth": 100},
            {"id": "winner_id", "text": "编号", "width": 100, "minwidth": 80},
            {"id": "timestamp", "text": "抽奖时间", "width": 180, "minwidth": 150}
        ]
        
        self.results_table = DataTable(results_frame, columns)
        self.results_table.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 加载结果数据
        self.refresh_results()
        
    def create_roll_tab_content(self, parent_frame):
        """创建点名标签页内容"""
        # 创建点名显示区域，设置固定高度
        self.roll_display_frame = ttk.Frame(parent_frame, height=300)
        self.roll_display_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.roll_display_frame.pack_propagate(False)  # 防止内容撑大Frame
        
        # 创建点名显示标签
        self.roll_display_label = ttk.Label(
            self.roll_display_frame,
            text="准备开始点名",
            font=("Microsoft YaHei UI", 36, "bold"),
            anchor="center",
            wraplength=600  # 添加文本换行宽度
        )
        self.roll_display_label.pack(fill=tk.BOTH, expand=True, pady=20)
        
        # 创建点名控制区域
        control_frame = ttk.Frame(parent_frame)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 创建点名按钮
        self.roll_button = ttk.Button(
            control_frame,
            text="开始点名",
            command=self.start_roll,
            style="primary.TButton" if BOOTSTRAP_AVAILABLE else ""
        )
        self.roll_button.pack(side=tk.LEFT, padx=5)
        
        # 创建停止按钮
        self.stop_roll_button = ttk.Button(
            control_frame,
            text="停止",
            command=self.stop_manual_drawing,
            state=tk.DISABLED,
            style="danger.TButton" if BOOTSTRAP_AVAILABLE else ""
        )
        self.stop_roll_button.pack(side=tk.LEFT, padx=5)
        
        # 创建历史记录区域
        history_frame = ttk.LabelFrame(parent_frame, text="点名历史记录")
        history_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 创建历史记录表格
        columns = ("序号", "时间", "被点名人", "部门", "编号")
        self.roll_history_tree = ttk.Treeview(
            history_frame,
            columns=columns,
            show="headings",
            height=10
        )
        
        # 设置列标题
        self.roll_history_tree.heading("序号", text="序号")
        self.roll_history_tree.heading("时间", text="时间")
        self.roll_history_tree.heading("被点名人", text="被点名人")
        self.roll_history_tree.heading("部门", text="部门")
        self.roll_history_tree.heading("编号", text="编号")
        
        # 设置列宽和对齐方式
        self.roll_history_tree.column("序号", width=50, anchor="center")
        self.roll_history_tree.column("时间", width=150, anchor="center")
        self.roll_history_tree.column("被点名人", width=150, anchor="center")
        self.roll_history_tree.column("部门", width=150, anchor="center")
        self.roll_history_tree.column("编号", width=100, anchor="center")
        
        # 设置表格样式
        if BOOTSTRAP_AVAILABLE:
            # 使用ttkbootstrap主题
            style = ttk.Style()
            style.configure(
                "Treeview",
                background=style.colors.bg,
                foreground=style.colors.fg,
                rowheight=25,
                fieldbackground=style.colors.bg
            )
            style.configure(
                "Treeview.Heading",
                background=style.colors.secondary,
                foreground=style.colors.fg,
                relief="flat"
            )
            style.map(
                "Treeview",
                background=[("selected", style.colors.primary)],
                foreground=[("selected", style.colors.selectfg)]
            )
        else:
            # 使用默认主题
            style = ttk.Style()
            style.configure(
                "Treeview",
                background="#ffffff",
                foreground="#000000",
                rowheight=25,
                fieldbackground="#ffffff"
            )
            style.configure(
                "Treeview.Heading",
                background="#f0f0f0",
                foreground="#000000",
                relief="flat"
            )
            style.map(
                "Treeview",
                background=[("selected", "#0078d7")],
                foreground=[("selected", "#ffffff")]
            )
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.roll_history_tree.yview)
        self.roll_history_tree.configure(yscrollcommand=scrollbar.set)
        
        # 放置表格和滚动条
        self.roll_history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 创建历史记录控制按钮
        history_control_frame = ttk.Frame(parent_frame)
        history_control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 清空历史记录按钮
        clear_history_btn = ttk.Button(
            history_control_frame,
            text="清空历史",
            command=self.clear_roll_history,
            style="warning.TButton" if BOOTSTRAP_AVAILABLE else ""
        )
        clear_history_btn.pack(side=tk.LEFT, padx=5)
        
        # 导出历史记录按钮
        export_history_btn = ttk.Button(
            history_control_frame,
            text="导出历史",
            command=self.export_roll_history,
            style="info.TButton" if BOOTSTRAP_AVAILABLE else ""
        )
        export_history_btn.pack(side=tk.LEFT, padx=5)
        
    def update_status_info(self) -> None:
        """更新状态信息"""
        # 获取参与者和奖品数量
        p_count = len(self.engine.participants)
        prize_count = len(self.engine.prizes)
        
        # 获取许可证信息
        license_info = self.license_manager.get_license_info()
        
        # 许可证状态文本
        if license_info["is_activated"]:
            license_text = f"已激活 (用户: {license_info['name']})"
        else:
            days_left = license_info["trial_days_left"]
            license_text = f"试用期剩余 {days_left} 天"
        
        # Web服务状态
        web_status = ""
        if hasattr(self, 'web_server') and self.web_server and self.web_server.is_running:
            web_url = self.web_server.get_server_url()
            if web_url:
                web_status = f" | Web服务: {web_url}"
        
        # 更新状态栏
        status_text = f"参与者: {p_count} | 奖品: {prize_count} | 许可证: {license_text}{web_status}"
        self.status_label.config(text=status_text)
        
    # 菜单命令方法
    def open_settings(self) -> None:
        """打开设置对话框"""
        fields = [
            {"name": "software_name", "label": "软件名称", "type": "entry", "default": self.settings.get("software_name", "幸运抽奖"), "required": True},
            {"name": "animation_duration", "label": "动画持续时间(ms)", "type": "spinbox", "from": 1000, "to": 10000, "default": self.settings.get("lottery", {}).get("animation_duration", 3000)}
        ]
        
        dialog = FormDialog(self.root, "软件设置", fields, width=500, height=300)  # 调整对话框尺寸
        result = dialog.show()
        
        if result:
            # 更新设置
            self.settings["software_name"] = result["software_name"]
            if "lottery" not in self.settings:
                self.settings["lottery"] = {}
            self.settings["lottery"]["animation_duration"] = int(result["animation_duration"])
            
            # 更新窗口标题
            self.root.title(self.settings["software_name"])
            
            # 保存设置
            self.save_settings()
            
    def change_language(self) -> None:
        """更改语言设置"""
        fields = [
            {"name": "language", "label": "语言", "type": "combobox", "values": ["中文", "English"], "default": self.settings.get("language", "中文")}
        ]
        
        dialog = FormDialog(self.root, "语言设置", fields, width=400, height=200)  # 调整对话框尺寸
        result = dialog.show()
        
        if result:
            # 更新设置
            self.settings["language"] = result["language"]
            
            # 保存设置
            self.save_settings()
            
            # 弹出提示
            messagebox.showinfo("提示", "语言设置已更改，重启程序后生效")
            
    def change_theme(self) -> None:
        """更改主题设置"""
        if not BOOTSTRAP_AVAILABLE:
            messagebox.showinfo("提示", "未安装ttkbootstrap，无法更改主题")
            return
            
        themes = [
            "darkly", "superhero", "vapor", "cyborg", "solar",
            "flatly", "litera", "minty", "lumen", "sandstone",
            "yeti", "pulse", "cosmo", "united", "morph",
            "journal", "simplex", "cerculean"
        ]
        
        fields = [
            {"name": "theme", "label": "主题", "type": "combobox", "values": themes, "default": self.settings.get("theme", "darkly")}
        ]
        
        dialog = FormDialog(self.root, "主题设置", fields, width=400, height=200)  # 调整对话框尺寸
        result = dialog.show()
        
        if result:
            # 更新设置
            self.settings["theme"] = result["theme"]
            
            # 保存设置
            self.save_settings()
            
            # 弹出提示
            messagebox.showinfo("提示", "主题设置已更改，重启程序后生效")
            
    def on_exit(self) -> None:
        """退出程序"""
        if messagebox.askyesno("确认", "确定要退出程序吗？"):
            self.root.quit()

    # 参与者管理方法
    def add_participant(self) -> None:
        """添加参与者"""
        fields = [
            {"name": "name", "label": "姓名", "type": "entry", "required": True},
            {"name": "id", "label": "编号", "type": "entry"},
            {"name": "department", "label": "部门", "type": "entry"}
        ]
        
        dialog = FormDialog(self.root, "添加参与者", fields, width=480, height=300)  # 调整对话框尺寸
        result = dialog.show()
        
        if result:
            # 创建参与者对象
            participant = Participant(
                name=result["name"],
                id=result["id"],
                department=result["department"]
            )
            
            # 添加到引擎
            self.engine.participants.append(participant)
            
            # 保存数据
            self.data_manager.save_participants(self.engine.participants)
            
            # 刷新显示
            self.refresh_participants()
            
            # 更新状态
            self.update_status_info()
            
    def edit_participant(self) -> None:
        """编辑参与者"""
        # 获取选中项
        selected = self.participants_table.get_selected()
        if not selected:
            messagebox.showinfo("提示", "请先选择要编辑的参与者")
            return
            
        # 获取选中的参与者
        selected_id = selected[0]
        values = self.participants_table.get_item_values(selected_id)
        
        # 查找对应的参与者对象
        participant = None
        for p in self.engine.participants:
            if p.name == values[0] and p.id == values[1]:
                participant = p
                break
                
        if not participant:
            messagebox.showerror("错误", "找不到选中的参与者")
            return
            
        # 创建编辑对话框
        fields = [
            {"name": "name", "label": "姓名", "type": "entry", "default": participant.name, "required": True},
            {"name": "id", "label": "编号", "type": "entry", "default": participant.id},
            {"name": "department", "label": "部门", "type": "entry", "default": participant.department}
        ]
        
        dialog = FormDialog(self.root, "编辑参与者", fields, width=400, height=250)
        result = dialog.show()
        
        if result:
            # 更新参与者对象
            participant.name = result["name"]
            participant.id = result["id"]
            participant.department = result["department"]
            
            # 保存数据
            self.data_manager.save_participants(self.engine.participants)
            
            # 刷新显示
            self.refresh_participants()
            
    def delete_participant(self) -> None:
        """删除参与者"""
        # 获取选中项
        selected = self.participants_table.get_selected()
        if not selected:
            messagebox.showinfo("提示", "请先选择要删除的参与者")
            return
            
        # 确认删除
        if not messagebox.askyesno("确认", "确定要删除选中的参与者吗？"):
            return
            
        # 获取选中的参与者
        participants_to_delete = []
        for selected_id in selected:
            values = self.participants_table.get_item_values(selected_id)
            
            # 查找对应的参与者对象
            for p in self.engine.participants:
                if p.name == values[0] and p.id == values[1]:
                    participants_to_delete.append(p)
                    break
                    
        # 删除参与者
        for p in participants_to_delete:
            self.engine.participants.remove(p)
            
        # 保存数据
        self.data_manager.save_participants(self.engine.participants)
        
        # 刷新显示
        self.refresh_participants()
        
        # 更新状态
        self.update_status_info()
        
    def refresh_participants(self) -> None:
        """刷新参与者表格"""
        # 清空表格
        self.participants_table.clear()
        
        # 添加参与者数据
        for participant in self.engine.participants:
            # 设置标签
            tags = ("winner",) if participant.is_winner else ()
            
            # 添加到表格
            self.participants_table.insert(
                [participant.name, participant.id, participant.department],
                tags
            )
            
        # 自动调整列宽，确保所有内容可见
        self.participants_table.adjust_column_widths(max_width=250)
        
    def import_participants(self) -> None:
        """导入参与者"""
        # 选择文件
        file_path = FileHandler.select_file("选择参与者文件")
        if not file_path:
            return
            
        # 根据文件类型导入
        data = []
        extension = os.path.splitext(file_path)[1].lower()
        
        try:
            if extension == ".csv":
                data = FileHandler.import_csv(file_path)
            elif extension in (".xlsx", ".xls"):
                data = FileHandler.import_excel(file_path)
            elif extension == ".txt":
                data = FileHandler.import_txt(file_path)
            else:
                messagebox.showerror("错误", "不支持的文件格式")
                return
                
            if not data:
                messagebox.showinfo("提示", "文件中没有数据")
                return
                
            # 创建参与者对象
            count = 0
            for item in data:
                # 获取字段值
                name = item.get("name", item.get("姓名", ""))
                id_val = item.get("id", item.get("编号", ""))
                department = item.get("department", item.get("部门", ""))
                
                if name:
                    # 创建参与者对象
                    participant = Participant(
                        name=name,
                        id=id_val,
                        department=department
                    )
                    
                    # 添加到引擎
                    self.engine.participants.append(participant)
                    count += 1
                    
            # 保存数据
            self.data_manager.save_participants(self.engine.participants)
            
            # 刷新显示
            self.refresh_participants()
            
            # 更新状态
            self.update_status_info()
            
            # 显示导入结果
            messagebox.showinfo("导入成功", f"成功导入 {count} 个参与者")
            
        except Exception as e:
            messagebox.showerror("导入失败", f"导入参与者失败: {e}")
            
    def export_participants(self) -> None:
        """导出参与者"""
        # 检查是否有参与者
        if not self.engine.participants:
            messagebox.showinfo("提示", "没有参与者可导出")
            return
            
        # 选择保存文件
        file_path = FileHandler.select_save_file("保存参与者文件")
        if not file_path:
            return
            
        # 准备导出数据
        data = []
        for participant in self.engine.participants:
            data.append({
                "姓名": participant.name,
                "编号": participant.id,
                "部门": participant.department,
                "是否中奖": "是" if participant.is_winner else "否",
                "奖品": participant.prize_name or ""
            })
            
        # 根据文件类型导出
        extension = os.path.splitext(file_path)[1].lower()
        
        try:
            if extension == ".csv":
                FileHandler.export_csv(data, file_path)
            elif extension in (".xlsx", ".xls"):
                FileHandler.export_excel(data, file_path)
            else:
                # 默认导出为CSV
                if not file_path.endswith(".csv"):
                    file_path += ".csv"
                FileHandler.export_csv(data, file_path)
                
            messagebox.showinfo("导出成功", f"成功导出 {len(data)} 个参与者")
            
        except Exception as e:
            messagebox.showerror("导出失败", f"导出参与者失败: {e}")
            
    def clear_participants(self) -> None:
        """清空参与者"""
        # 确认清空
        if not messagebox.askyesno("确认", "确定要清空所有参与者吗？此操作不可恢复！"):
            return
            
        # 清空参与者
        self.engine.participants = []
        
        # 保存数据
        self.data_manager.save_participants(self.engine.participants)
        
        # 刷新显示
        self.refresh_participants()
        
        # 更新状态
        self.update_status_info()
        
    # 奖品管理方法
    def add_prize(self) -> None:
        """添加奖品"""
        fields = [
            {"name": "name", "label": "奖品名称", "type": "entry", "required": True},
            {"name": "count", "label": "奖品数量", "type": "spinbox", "from": 1, "to": 1000, "default": 1},
            {"name": "description", "label": "奖品描述", "type": "entry"}
        ]
        
        dialog = FormDialog(self.root, "添加奖品", fields, width=480, height=300)  # 调整对话框尺寸
        result = dialog.show()
        
        if result:
            # 创建奖品对象
            prize = Prize(
                name=result["name"],
                count=int(result["count"]),
                description=result["description"]
            )
            
            # 添加到引擎
            self.engine.prizes.append(prize)
            
            # 保存数据
            self.data_manager.save_prizes(self.engine.prizes)
            
            # 刷新显示
            self.refresh_prizes()
            
            # 更新状态
            self.update_status_info()
            
    def edit_prize(self) -> None:
        """编辑奖品"""
        # 获取选中项
        selected = self.prizes_table.get_selected()
        if not selected:
            messagebox.showinfo("提示", "请先选择要编辑的奖品")
            return
            
        # 获取选中的奖品
        selected_id = selected[0]
        values = self.prizes_table.get_item_values(selected_id)
        
        # 查找对应的奖品对象
        prize = None
        for p in self.engine.prizes:
            if p.name == values[0]:
                prize = p
                break
                
        if not prize:
            messagebox.showerror("错误", "找不到选中的奖品")
            return
            
        # 创建编辑对话框
        fields = [
            {"name": "name", "label": "奖品名称", "type": "entry", "default": prize.name, "required": True},
            {"name": "count", "label": "奖品数量", "type": "spinbox", "from": prize.count - prize.count + prize.remaining, "to": 1000, "default": prize.count},
            {"name": "description", "label": "奖品描述", "type": "entry", "default": prize.description}
        ]
        
        dialog = FormDialog(self.root, "编辑奖品", fields, width=400, height=250)
        result = dialog.show()
        
        if result:
            # 计算已抽出的数量
            drawn = prize.count - prize.remaining
            
            # 更新奖品对象
            prize.name = result["name"]
            prize.count = int(result["count"])
            prize.description = result["description"]
            
            # 确保remaining正确
            prize.remaining = prize.count - drawn
            if prize.remaining < 0:
                prize.remaining = 0
                
            # 保存数据
            self.data_manager.save_prizes(self.engine.prizes)
            
            # 刷新显示
            self.refresh_prizes()
            
    def delete_prize(self) -> None:
        """删除奖品"""
        # 获取选中项
        selected = self.prizes_table.get_selected()
        if not selected:
            messagebox.showinfo("提示", "请先选择要删除的奖品")
            return
            
        # 确认删除
        if not messagebox.askyesno("确认", "确定要删除选中的奖品吗？"):
            return
            
        # 获取选中的奖品
        prizes_to_delete = []
        for selected_id in selected:
            values = self.prizes_table.get_item_values(selected_id)
            
            # 查找对应的奖品对象
            for p in self.engine.prizes:
                if p.name == values[0]:
                    prizes_to_delete.append(p)
                    break
                    
        # 删除奖品
        for p in prizes_to_delete:
            self.engine.prizes.remove(p)
            
        # 保存数据
        self.data_manager.save_prizes(self.engine.prizes)
        
        # 刷新显示
        self.refresh_prizes()
        
        # 更新状态
        self.update_status_info()
        
    def refresh_prizes(self) -> None:
        """刷新奖品表格"""
        # 清空表格
        self.prizes_table.clear()
        
        # 添加奖品数据
        for prize in self.engine.prizes:
            self.prizes_table.insert([
                prize.name,
                prize.count,
                prize.remaining
            ])
            
        # 自动调整列宽，确保所有内容可见
        self.prizes_table.adjust_column_widths(max_width=250)
        
    def import_prizes(self) -> None:
        """导入奖品"""
        # 选择文件
        file_path = FileHandler.select_file("选择奖品文件")
        if not file_path:
            return
            
        # 根据文件类型导入
        data = []
        extension = os.path.splitext(file_path)[1].lower()
        
        try:
            if extension == ".csv":
                data = FileHandler.import_csv(file_path)
            elif extension in (".xlsx", ".xls"):
                data = FileHandler.import_excel(file_path)
            elif extension == ".txt":
                data = FileHandler.import_txt(file_path)
            else:
                messagebox.showerror("错误", "不支持的文件格式")
                return
                
            if not data:
                messagebox.showinfo("提示", "文件中没有数据")
                return
                
            # 创建奖品对象
            count = 0
            for item in data:
                # 获取字段值
                name = item.get("name", item.get("奖品名称", ""))
                count_val = item.get("count", item.get("数量", "1"))
                description = item.get("description", item.get("描述", ""))
                
                if name:
                    # 转换count为整数
                    try:
                        count_val = int(count_val)
                    except:
                        count_val = 1
                        
                    # 创建奖品对象
                    prize = Prize(
                        name=name,
                        count=count_val,
                        description=description
                    )
                    
                    # 添加到引擎
                    self.engine.prizes.append(prize)
                    count += 1
                    
            # 保存数据
            self.data_manager.save_prizes(self.engine.prizes)
            
            # 刷新显示
            self.refresh_prizes()
            
            # 更新状态
            self.update_status_info()
            
            # 显示导入结果
            messagebox.showinfo("导入成功", f"成功导入 {count} 个奖品")
            
        except Exception as e:
            messagebox.showerror("导入失败", f"导入奖品失败: {e}")
            
    def export_prizes(self) -> None:
        """导出奖品"""
        # 检查是否有奖品
        if not self.engine.prizes:
            messagebox.showinfo("提示", "没有奖品可导出")
            return
            
        # 选择保存文件
        file_path = FileHandler.select_save_file("保存奖品文件")
        if not file_path:
            return
            
        # 准备导出数据
        data = []
        for prize in self.engine.prizes:
            data.append({
                "奖品名称": prize.name,
                "数量": prize.count,
                "剩余": prize.remaining,
                "描述": prize.description,
                "已抽出": prize.count - prize.remaining
            })
            
        # 根据文件类型导出
        extension = os.path.splitext(file_path)[1].lower()
        
        try:
            if extension == ".csv":
                FileHandler.export_csv(data, file_path)
            elif extension in (".xlsx", ".xls"):
                FileHandler.export_excel(data, file_path)
            else:
                # 默认导出为CSV
                if not file_path.endswith(".csv"):
                    file_path += ".csv"
                FileHandler.export_csv(data, file_path)
                
            messagebox.showinfo("导出成功", f"成功导出 {len(data)} 个奖品")
            
        except Exception as e:
            messagebox.showerror("导出失败", f"导出奖品失败: {e}")
            
    def clear_prizes(self) -> None:
        """清空奖品"""
        # 确认清空
        if not messagebox.askyesno("确认", "确定要清空所有奖品吗？此操作不可恢复！"):
            return
            
        # 清空奖品
        self.engine.prizes = []
        
        # 保存数据
        self.data_manager.save_prizes(self.engine.prizes)
        
        # 刷新显示
        self.refresh_prizes()
        
        # 更新状态
        self.update_status_info()
        
    # 抽奖和点名功能
    def start_lottery(self) -> None:
        """开始抽奖"""
        if not self.engine.participants:
            messagebox.showinfo("提示", "请先添加参与者")
            return
        
        if not self.engine.prizes:
            messagebox.showinfo("提示", "请先添加奖品")
            return
        
        # 检查是否还有奖品可抽
        available_prizes = [p for p in self.engine.prizes if p.remaining > 0]
        if not available_prizes:
            messagebox.showinfo("提示", "所有奖品都已抽完")
            return
        
        # 检查是否有足够的参与者
        eligible_participants = [p for p in self.engine.participants if not p.is_winner]
        if not eligible_participants and not self.settings.get("allow_repeat", False):
            messagebox.showinfo("提示", "所有参与者都已中奖，请重置或允许重复中奖")
            return
        
        if self.is_drawing:
            return
        
        self.is_drawing = True
        
        # 更新主界面按钮状态
        self.lottery_button.configure(state=tk.DISABLED)
        self.stop_lottery_button.configure(state=tk.NORMAL)
        
        # 更新全屏模式下的按钮状态
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
            if hasattr(self, 'fs_lottery_button'):
                self.fs_lottery_button.configure(state=tk.DISABLED)
            if hasattr(self, 'fs_stop_button'):
                self.fs_stop_button.configure(state=tk.NORMAL)
        
        # 获取抽奖参数
        prize = self.engine.get_random_prize()
        if not prize:
            messagebox.showinfo("提示", "没有可用的奖品")
            self.is_drawing = False
            self.lottery_button.configure(state=tk.NORMAL)
            self.stop_lottery_button.configure(state=tk.DISABLED)
            return
        
        prize_name = prize.name
        allow_repeat = self.settings.get("allow_repeat", False)
        animation_speed = self.settings.get("animation_speed", 100)  # 毫秒
        
        # 播放音乐
        if self.settings.get("play_background_music", False):
            self.play_music(from_lottery=True)
        
        # 定义动画更新函数
        def update_display():
            if not self.is_drawing:
                # 停止动画，确定中奖者
                self.stop_lottery_animation(prize)
                return
            
            # 随机选择一个参与者
            participant = self.engine.get_random_participant(allow_repeat)
            self.lottery_display_label.configure(text=participant.name)
            
            # 如果在全屏模式下，同时更新全屏窗口
            if hasattr(self, 'fullscreen_window') and self.fullscreen_window and hasattr(self, 'fullscreen_display_label'):
                self.fullscreen_display_label.configure(text=participant.name)
            
            # 按照设定的速度继续更新
            self.root.after(animation_speed, update_display)
        
        # 显示抽奖项目
        self.lottery_display_label.configure(text=f"正在抽取 {prize_name} ...")
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window and hasattr(self, 'fullscreen_display_label'):
            self.fullscreen_display_label.configure(text=f"正在抽取 {prize_name} ...")
        
        # 延迟一段时间开始动画
        self.root.after(1000, update_display)

    def stop_manual_drawing(self) -> None:
        """停止手动抽奖/点名"""
        self.is_drawing = False
        
        # 根据当前模式更新按钮状态
        if hasattr(self, 'lottery_button'):
            self.lottery_button.configure(state=tk.NORMAL)
        if hasattr(self, 'stop_lottery_button'):
            self.stop_lottery_button.configure(state=tk.DISABLED)
        if hasattr(self, 'roll_button'):
            self.roll_button.configure(state=tk.NORMAL)
        if hasattr(self, 'stop_roll_button'):
            self.stop_roll_button.configure(state=tk.DISABLED)
        
        # 更新全屏模式下的按钮状态
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
            if hasattr(self, 'fs_lottery_button'):
                self.fs_lottery_button.configure(state=tk.NORMAL)
            if hasattr(self, 'fs_roll_button'):
                self.fs_roll_button.configure(state=tk.NORMAL)
            if hasattr(self, 'fs_stop_button'):
                self.fs_stop_button.configure(state=tk.DISABLED)
        
        # 在此方法中不记录历史，历史记录由start_roll中的update_display处理
        # 这样可以避免重复记录

    def clear_roll_history(self) -> None:
        """清空点名历史记录"""
        for item in self.roll_history_tree.get_children():
            self.roll_history_tree.delete(item)

    def export_roll_history(self) -> None:
        """导出点名历史记录"""
        if not self.roll_history_tree.get_children():
            messagebox.showinfo("提示", "没有可导出的历史记录")
            return
            
        # 获取保存路径
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV文件", "*.csv"), ("Excel文件", "*.xlsx"), ("所有文件", "*.*")],
            title="导出点名历史记录"
        )
        
        if not file_path:
            return
            
        try:
            # 获取所有记录
            records = []
            for item in self.roll_history_tree.get_children():
                records.append(self.roll_history_tree.item(item)["values"])
                
            # 根据文件类型导出
            if file_path.endswith(".csv"):
                with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.writer(f)
                    writer.writerow(["时间", "被点名人"])
                    writer.writerows(records)
            elif file_path.endswith(".xlsx"):
                df = pd.DataFrame(records, columns=["时间", "被点名人"])
                df.to_excel(file_path, index=False)
            else:
                messagebox.showerror("错误", "不支持的文件格式")
                return
                
            messagebox.showinfo("成功", "历史记录导出成功")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败：{str(e)}")

    def update_fullscreen_display(self, text=None, image=None):
        """更新全屏显示内容"""
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
            # 更新文本
            if text is not None and hasattr(self, 'fullscreen_display_label'):
                self.fullscreen_display_label.config(text=text)
                
            # 更新图片
            if image is not None and hasattr(self, 'fullscreen_image_label'):
                self.fullscreen_image_label.config(image=image)
                
    def show_roll_effect(self):
        """显示点名特效"""
        # 直接在点名显示标签上添加动画效果
        try:
            # 保存原来的字体和颜色
            original_font = self.roll_display_label.cget("font")
            original_fg = self.roll_display_label.cget("foreground")
            
            # 高亮显示
            self.roll_display_label.config(
                foreground="#3498db",  # 使用醒目的蓝色
                font=("Microsoft YaHei UI", 52, "bold")  # 稍微放大字体
            )
            
            # 如果在全屏模式下，也更新全屏窗口
            if hasattr(self, 'fullscreen_window') and self.fullscreen_window and hasattr(self, '_fullscreen_mode') and self._fullscreen_mode == "roll":
                if hasattr(self, 'fullscreen_display_label'):
                    self.fullscreen_display_label.config(
                        foreground="#3498db",
                        font=("Microsoft YaHei UI", 82, "bold")  # 全屏模式下使用更大字体
                    )
            
            # 定义动画函数
            def restore_after_delay():
                # 延迟后恢复原样
                self.roll_display_label.after(2000, lambda: self.roll_display_label.config(
                    foreground=original_fg,
                    font=original_font
                ))
                
                # 如果在全屏模式下，也恢复全屏窗口
                if hasattr(self, 'fullscreen_window') and self.fullscreen_window and hasattr(self, '_fullscreen_mode') and self._fullscreen_mode == "roll":
                    if hasattr(self, 'fullscreen_display_label'):
                        self.roll_display_label.after(2000, lambda: self.fullscreen_display_label.config(
                            foreground="#000000",
                            font=("Microsoft YaHei UI", 72, "bold")
                        ))
            
            # 执行动画
            restore_after_delay()
            
        except Exception as e:
            print(f"显示点名特效失败: {e}")
            
    # 视频相关方法
    def play_video(self) -> None:
        """播放视频"""
        # 视频目录
        video_dir = "videos"
        if not os.path.exists(video_dir):
            os.makedirs(video_dir, exist_ok=True)
            
        # 获取视频文件
        video_files = []
        for file in os.listdir(video_dir):
            if file.endswith((".mp4", ".avi", ".mkv", ".mov", ".flv", ".wmv")) and not file.startswith("."):
                video_files.append(os.path.join(video_dir, file))
                
        if not video_files:
            messagebox.showinfo("提示", "未找到可播放的视频文件，请先添加视频！")
            self.manage_video()
            return
            
        # 创建视频播放器窗口
        video_window = tk.Toplevel(self.root)
        video_window.title("视频播放选择")
        video_window.geometry("800x600")
        video_window.resizable(True, True)
        video_window.transient(self.root)  # 设置为模态对话框
        
        # 居中显示
        video_window.update_idletasks()
        width = video_window.winfo_width()
        height = video_window.winfo_height()
        x = (video_window.winfo_screenwidth() // 2) - (width // 2)
        y = (video_window.winfo_screenheight() // 2) - (height // 2)
        video_window.geometry(f"+{x}+{y}")
        
        # 创建主框架
        main_frame = ttk.Frame(video_window, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建标题
        title_label = ttk.Label(
            main_frame,
            text="选择要播放的视频",
            font=("Microsoft YaHei UI", 16, "bold"),
            anchor="center"
        )
        title_label.pack(pady=(0, 20))
        
        # 创建列表框显示视频
        listbox_frame = ttk.Frame(main_frame)
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 视频列表标签
        list_label = ttk.Label(
            listbox_frame,
            text="可用视频文件:",
            font=("Microsoft YaHei UI", 12)
        )
        list_label.pack(anchor=tk.W, pady=(0, 10))
        
        # 创建表格显示视频文件
        columns = ("文件名", "大小", "修改时间")
        video_tree = ttk.Treeview(
            listbox_frame,
            columns=columns,
            show="headings",
            height=12
        )
        
        # 设置列宽和对齐方式
        video_tree.heading("文件名", text="文件名")
        video_tree.heading("大小", text="大小")
        video_tree.heading("修改时间", text="修改时间")
        
        video_tree.column("文件名", width=300, anchor="w")
        video_tree.column("大小", width=100, anchor="center")
        video_tree.column("修改时间", width=180, anchor="center")
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=video_tree.yview)
        video_tree.config(yscrollcommand=scrollbar.set)
        
        # 放置表格和滚动条
        video_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 添加视频文件到表格
        file_data = []
        for file_path in video_files:
            file_name = os.path.basename(file_path)
            # 获取文件大小
            try:
                file_size = os.path.getsize(file_path)
                if file_size < 1024:
                    size_str = f"{file_size} B"
                elif file_size < 1024 * 1024:
                    size_str = f"{file_size/1024:.1f} KB"
                elif file_size < 1024 * 1024 * 1024:
                    size_str = f"{file_size/(1024*1024):.1f} MB"
                else:
                    size_str = f"{file_size/(1024*1024*1024):.2f} GB"
            except:
                size_str = "未知"
                
            # 获取修改时间
            try:
                mod_time = os.path.getmtime(file_path)
                time_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mod_time))
            except:
                time_str = "未知"
                
            file_data.append((file_path, file_name, size_str, time_str))
            video_tree.insert("", tk.END, values=(file_name, size_str, time_str))
        
        # 如果有视频文件，默认选中第一个
        if file_data:
            video_tree.selection_set(video_tree.get_children()[0])
            
        # 预览区域
        preview_frame = ttk.LabelFrame(main_frame, text="视频信息")
        preview_frame.pack(fill=tk.X, pady=15, padx=10)
        
        preview_info = ttk.Label(
            preview_frame,
            text="选择视频以查看详细信息",
            font=("Microsoft YaHei UI", 11),
            padding=15
        )
        preview_info.pack(fill=tk.X)
        
        # 更新预览信息
        def update_preview(event=None):
            selected = video_tree.selection()
            if not selected:
                preview_info.config(text="选择视频以查看详细信息")
                return
                
            item = video_tree.item(selected[0])
            file_name = item["values"][0]
            size = item["values"][1]
            mod_time = item["values"][2]
            
            # 查找完整路径
            file_path = None
            for data in file_data:
                if data[1] == file_name:
                    file_path = data[0]
                    break
                    
            if file_path:
                # 获取文件扩展名
                extension = os.path.splitext(file_path)[1].lower()
                preview_info.config(
                    text=f"文件名: {file_name}\n"
                         f"文件大小: {size}\n"
                         f"修改时间: {mod_time}\n"
                         f"文件类型: {extension[1:].upper()} 视频文件"
                )
            else:
                preview_info.config(text="无法获取文件信息")
        
        # 绑定选择事件
        video_tree.bind("<<TreeviewSelect>>", update_preview)
        
        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=20)
        
        # 播放选中视频
        def play_selected():
            selected = video_tree.selection()
            if not selected:
                messagebox.showinfo("提示", "请先选择要播放的视频")
                return
                
            # 获取选中的视频文件名
            item = video_tree.item(selected[0])
            file_name = item["values"][0]
            
            # 查找完整路径
            file_path = None
            for data in file_data:
                if data[1] == file_name:
                    file_path = data[0]
                    break
                    
            if not file_path:
                messagebox.showerror("错误", "无法获取视频文件路径")
                return
                
            # 关闭选择窗口
            video_window.destroy()
            
            # 播放视频
            try:
                # 使用系统默认播放器播放
                if sys.platform.startswith('win'):
                    os.startfile(file_path)
                else:
                    # Linux或Mac系统
                    if sys.platform == "darwin":  # macOS
                        subprocess.call(["open", file_path])
                    else:  # linux
                        subprocess.call(["xdg-open", file_path])
                        
                messagebox.showinfo("视频播放", "视频正在使用系统默认播放器播放，请在播放完毕后关闭播放器窗口。")
            except Exception as e:
                messagebox.showerror("播放失败", f"无法播放视频: {e}")
        
        # 添加播放按钮
        play_button = ttk.Button(
            button_frame,
            text="播放选中视频",
            command=play_selected,
            padding=10
        )
        play_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # 管理视频按钮
        manage_button = ttk.Button(
            button_frame,
            text="管理视频",
            command=lambda: [video_window.destroy(), self.manage_video()],
            padding=10
        )
        manage_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # 关闭按钮
        close_button = ttk.Button(
            button_frame,
            text="关闭",
            command=video_window.destroy,
            padding=10
        )
        close_button.pack(side=tk.RIGHT)
        
        # 提示用户如何使用VLC
        vlc_frame = ttk.Frame(main_frame)
        vlc_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        vlc_label = ttk.Label(
            vlc_frame,
            text="提示：要获得更好的视频播放体验，建议安装VLC播放器，它可以播放几乎所有视频格式。",
            wraplength=780,
            justify="center",
            font=("Microsoft YaHei UI", 10)
        )
        vlc_label.pack(pady=5)
        
        # 下载VLC按钮
        def open_vlc_website():
            webbrowser.open("https://www.videolan.org/vlc/")
        
        vlc_button = ttk.Button(
            vlc_frame,
            text="下载VLC播放器",
            command=open_vlc_website,
            padding=5
        )
        vlc_button.pack()
        
        # 设置双击播放
        video_tree.bind("<Double-1>", lambda e: play_selected())
    
    def stop_video(self) -> None:
        """停止播放视频"""
        # 由于我们使用系统播放器，不能直接控制它
        messagebox.showinfo("提示", "请手动关闭视频播放窗口来停止播放。")
    
    def manage_video(self) -> None:
        """视频管理"""
        # 创建视频管理对话框
        video_dialog = tk.Toplevel(self.root)
        video_dialog.title("视频管理")
        video_dialog.geometry("800x680")  # 增加窗口大小
        video_dialog.transient(self.root)  # 设置为模态对话框
        video_dialog.grab_set()
        video_dialog.resizable(True, True)  # 允许用户调整窗口大小
        
        # 居中显示
        video_dialog.update_idletasks()
        width = video_dialog.winfo_width()
        height = video_dialog.winfo_height()
        x = (video_dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (video_dialog.winfo_screenheight() // 2) - (height // 2)
        video_dialog.geometry(f"+{x}+{y}")
        
        # 创建主框架
        main_frame = ttk.Frame(video_dialog, padding=20)  # 增加内边距
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建标签框架
        video_frame = ttk.LabelFrame(main_frame, text="视频文件列表")
        video_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))  # 增加间距
        
        # 创建列表框
        video_listbox = tk.Listbox(video_frame, selectmode=tk.SINGLE, height=18, font=("Microsoft YaHei UI", 11))  # 增加高度和字体大小
        video_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=15, pady=15)  # 增加内边距
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(video_frame, orient=tk.VERTICAL, command=video_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=15)
        video_listbox.config(yscrollcommand=scrollbar.set)
        
        # 加载视频文件列表
        video_dir = "videos"
        if not os.path.exists(video_dir):
            os.makedirs(video_dir, exist_ok=True)
        
        # 获取视频文件
        video_files = []
        for file in os.listdir(video_dir):
            if file.endswith((".mp4", ".avi", ".mkv", ".mov", ".flv", ".wmv")) and not file.startswith("."):
                video_files.append(file)
        
        # 按字母排序
        video_files.sort()
        
        # 显示视频文件
        for file in video_files:
            video_listbox.insert(tk.END, file)
        
        # 创建视频信息框架
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 显示视频数量信息
        video_count_var = tk.StringVar(value=f"共 {len(video_files)} 个视频文件")
        video_count_label = ttk.Label(info_frame, textvariable=video_count_var, font=("Microsoft YaHei UI", 11))
        video_count_label.pack(side=tk.LEFT, padx=5)
        
        # 显示选中视频信息的变量
        selected_video_info = tk.StringVar(value="未选择视频")
        selected_info_label = ttk.Label(info_frame, textvariable=selected_video_info, font=("Microsoft YaHei UI", 11))
        selected_info_label.pack(side=tk.RIGHT, padx=5)
        
        # 添加视频功能
        def add_video():
            # 获取视频文件
            file_path = filedialog.askopenfilename(
                title="选择视频文件",
                filetypes=[("视频文件", "*.mp4 *.avi *.mkv *.mov *.flv *.wmv"), ("所有文件", "*.*")]
            )
            
            if not file_path:
                return
            
            # 获取文件名
            file_name = os.path.basename(file_path)
            
            # 复制文件到视频目录
            target_path = os.path.join(video_dir, file_name)
            try:
                shutil.copy2(file_path, target_path)
                
                # 更新列表
                video_listbox.insert(tk.END, file_name)
                video_files.append(file_name)
                video_count_var.set(f"共 {len(video_files)} 个视频文件")
                messagebox.showinfo("添加成功", f"视频文件 {file_name} 添加成功")
            except Exception as e:
                messagebox.showerror("添加失败", f"添加视频文件失败: {e}")
        
        # 删除视频功能
        def delete_video():
            # 获取选中的视频文件
            selected = video_listbox.curselection()
            if not selected:
                messagebox.showinfo("提示", "请先选择要删除的视频文件")
                return
            
            # 获取文件名
            file_name = video_listbox.get(selected[0])
            
            # 确认删除
            if not messagebox.askyesno("确认删除", f"确定要删除视频文件 {file_name} 吗？"):
                return
            
            # 删除文件
            file_path = os.path.join(video_dir, file_name)
            try:
                os.remove(file_path)
                
                # 更新列表
                video_listbox.delete(selected[0])
                if file_name in video_files:
                    video_files.remove(file_name)
                video_count_var.set(f"共 {len(video_files)} 个视频文件")
                selected_video_info.set("未选择视频")
                messagebox.showinfo("删除成功", f"视频文件 {file_name} 删除成功")
            except Exception as e:
                messagebox.showerror("删除失败", f"删除视频文件失败: {e}")
        
        # 播放选中视频
        def play_selected_video():
            # 获取选中的视频文件
            selected = video_listbox.curselection()
            if not selected:
                messagebox.showinfo("提示", "请先选择要播放的视频文件")
                return
            
            # 获取文件名
            file_name = video_listbox.get(selected[0])
            
            # 播放视频
            file_path = os.path.join(video_dir, file_name)
            try:
                # 使用系统默认播放器播放
                if sys.platform.startswith('win'):
                    os.startfile(file_path)
                else:
                    # Linux或Mac系统
                    if sys.platform == "darwin":  # macOS
                        subprocess.call(["open", file_path])
                    else:  # linux
                        subprocess.call(["xdg-open", file_path])
                        
                messagebox.showinfo("视频播放", "视频正在使用系统默认播放器播放，请在播放完毕后关闭播放器窗口。")
                video_dialog.focus_set()  # 将焦点设回视频管理窗口
            except Exception as e:
                messagebox.showerror("播放失败", f"无法播放视频: {e}")
        
        # 获取视频文件信息
        def get_video_info():
            # 获取选中的视频文件
            selected = video_listbox.curselection()
            if not selected:
                selected_video_info.set("未选择视频")
                return
            
            # 获取文件名
            file_name = video_listbox.get(selected[0])
            
            # 获取文件信息
            file_path = os.path.join(video_dir, file_name)
            try:
                # 获取文件大小
                file_size = os.path.getsize(file_path)
                if file_size < 1024:
                    size_str = f"{file_size} B"
                elif file_size < 1024 * 1024:
                    size_str = f"{file_size/1024:.1f} KB"
                elif file_size < 1024 * 1024 * 1024:
                    size_str = f"{file_size/(1024*1024):.1f} MB"
                else:
                    size_str = f"{file_size/(1024*1024*1024):.2f} GB"
                
                # 获取修改时间
                mtime = os.path.getmtime(file_path)
                mtime_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime))
                
                # 更新信息显示
                selected_video_info.set(f"{file_name} ({size_str}) - {mtime_str}")
            except Exception as e:
                selected_video_info.set(f"获取信息失败: {e}")
        
        # 绑定选择事件
        video_listbox.bind("<<ListboxSelect>>", lambda e: get_video_info())
        
        # 创建按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=15)
        
        # 添加按钮 - 使用更大尺寸的按钮
        button_padding = 10
        
        if BOOTSTRAP_AVAILABLE:
            ttk.Button(button_frame, text="添加视频", command=add_video, bootstyle="primary", padding=button_padding).pack(side=tk.LEFT, padx=10)
            ttk.Button(button_frame, text="删除视频", command=delete_video, bootstyle="danger", padding=button_padding).pack(side=tk.LEFT, padx=10)
            ttk.Button(button_frame, text="播放视频", command=play_selected_video, bootstyle="success", padding=button_padding).pack(side=tk.LEFT, padx=10)
        else:
            ttk.Button(button_frame, text="添加视频", command=add_video).pack(side=tk.LEFT, padx=10)
            ttk.Button(button_frame, text="删除视频", command=delete_video).pack(side=tk.LEFT, padx=10)
            ttk.Button(button_frame, text="播放视频", command=play_selected_video).pack(side=tk.LEFT, padx=10)
        
        # 创建说明文本框架
        help_frame = ttk.LabelFrame(main_frame, text="使用说明")
        help_frame.pack(fill=tk.X, expand=False, pady=(0, 15))
        
        # 说明文本
        help_text = (
            "使用说明：\n"
            "1. 添加视频：添加本地视频文件到程序，支持MP4、AVI、MKV等常见格式\n"
            "2. 删除视频：从程序中删除选中的视频文件\n"
            "3. 播放视频：使用系统默认播放器播放选中的视频\n"
            "4. 视频播放器会在单独的窗口中打开，关闭播放器窗口即可停止播放\n"
            "5. 建议视频分辨率不超过1080p，以确保流畅播放"
        )
        
        # 使用更宽松的布局，使文本完全显示
        help_label = ttk.Label(help_frame, text=help_text, justify=tk.LEFT, font=("Microsoft YaHei UI", 11))
        help_label.pack(fill=tk.X, padx=15, pady=15)
        
        # 创建关闭按钮框架
        close_frame = ttk.Frame(main_frame)
        close_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 关闭按钮
        if BOOTSTRAP_AVAILABLE:
            ttk.Button(
                close_frame,
                text="关闭",
                command=video_dialog.destroy,
                bootstyle="secondary",
                padding=button_padding
            ).pack(side=tk.RIGHT)
        else:
            ttk.Button(
                close_frame,
                text="关闭",
                command=video_dialog.destroy
            ).pack(side=tk.RIGHT)

    # Web服务相关方法
    def toggle_web_server(self) -> None:
        """切换Web服务状态"""
        if not self.web_server_available:
            messagebox.showinfo(
                "提示", 
                "Web服务不可用，请先安装依赖：\npip install flask flask-cors"
            )
            self.web_server_var.set(False)
            return
            
        if self.web_server_var.get():
            # 启动Web服务
            success = self.web_server.start()
            if success:
                server_url = self.web_server.get_server_url()
                messagebox.showinfo(
                    "Web服务已启动", 
                    f"Web服务已成功启动！\n\n您可以通过以下地址访问：\n{server_url}"
                )
                # 更新状态栏
                self.update_status_info()
            else:
                messagebox.showerror("错误", "启动Web服务失败")
                self.web_server_var.set(False)
        else:
            # 停止Web服务
            self.web_server.stop()
            messagebox.showinfo("提示", "Web服务已停止")
            # 更新状态栏
            self.update_status_info()
            
    def open_web_settings(self) -> None:
        """打开Web服务设置"""
        if not self.web_server_available:
            messagebox.showinfo(
                "提示", 
                "Web服务不可用，请先安装依赖：\npip install flask flask-cors"
            )
            return
            
        # 读取当前设置
        current_port = self.settings.get("web_server", {}).get("port", 8080)
        
        # 创建表单
        fields = [
            {"name": "port", "label": "Web服务端口", "type": "spinbox", "from": 1024, "to": 65535, "default": current_port}
        ]
        
        dialog = FormDialog(self.root, "Web服务设置", fields, width=400, height=200)
        result = dialog.show()
        
        if result:
            # 更新设置
            if "web_server" not in self.settings:
                self.settings["web_server"] = {}
                
            self.settings["web_server"]["port"] = int(result["port"])
            
            # 保存设置
            self.save_settings()
            
            # 如果Web服务正在运行，需要重启
            if self.web_server_var.get():
                messagebox.showinfo("提示", "设置已更新，需要重启Web服务才能生效")

    def open_web_browser(self) -> None:
        """打开浏览器访问Web服务"""
        if not self.web_server_available:
            messagebox.showinfo(
                "提示", 
                "Web服务不可用，请先安装依赖：\npip install flask flask-cors"
            )
            return
            
        if not self.web_server.is_running:
            if messagebox.askyesno("提示", "Web服务尚未启动，要立即启动吗？"):
                self.web_server_var.set(True)
                self.toggle_web_server()
            else:
                return
                
        # 获取服务器URL
        server_url = self.web_server.get_server_url()
        if server_url:
            # 打开浏览器
            import webbrowser
            webbrowser.open(server_url)
        else:
            messagebox.showerror("错误", "无法获取Web服务地址")

    def toggle_fullscreen(self) -> None:
        """切换全屏模式，只显示抽奖/点名区域"""
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
            self.exit_fullscreen()
        else:
            self.enter_fullscreen()
        
    def enter_fullscreen(self) -> None:
        """进入全屏模式，创建独立窗口显示抽奖/点名区域"""
        # 如果已经有全屏窗口，先销毁
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
            self.fullscreen_window.destroy()
            
        # 获取当前选中的标签页
        if hasattr(self, 'tab_control'):
            current_tab = self.tab_control.select()
            if current_tab == str(self.roll_tab):
                self._fullscreen_mode = "roll"
                self.logger.info("全屏模式为点名模式")
            else:
                self._fullscreen_mode = "lottery"
                self.logger.info("全屏模式为抽奖模式")
        else:
            self._fullscreen_mode = "lottery"  # 默认为抽奖模式
        
        # 创建新的全屏窗口
        self.fullscreen_window = tk.Toplevel(self.root)
        self.fullscreen_window.title("抽奖/点名全屏显示")
        
        # 设置全屏
        self.fullscreen_window.attributes('-fullscreen', True)
        
        # 绑定Escape键退出全屏
        self.fullscreen_window.bind("<Escape>", lambda e: self.exit_fullscreen())
        self.fullscreen_window.bind("<F11>", lambda e: self.exit_fullscreen())
        self.fullscreen_window.protocol("WM_DELETE_WINDOW", self.exit_fullscreen)
        
        # 创建主框架
        main_frame = ttk.Frame(self.fullscreen_window, padding=30)
        main_frame.pack(fill=tk.BOTH, expand=True)
        self.fs_main_frame = main_frame  # 存储主框架的引用
        
        # 创建标题和关闭按钮区域
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 创建标题
        if hasattr(self, '_fullscreen_mode') and self._fullscreen_mode == "roll":
            title_text = "随机点名"
        else:
            title_text = "抽奖活动"
            
        title = ttk.Label(
            header_frame,
            text=title_text,
            font=("Microsoft YaHei UI", 36, "bold"),
            anchor="center"
        )
        title.pack(side=tk.LEFT, pady=(20, 10), expand=True)
        
        # 添加关闭按钮 - 使其更加醒目
        close_btn_style = "danger.TButton" if BOOTSTRAP_AVAILABLE else ""
        close_btn = ttk.Button(
            header_frame,
            text="关闭全屏 (ESC/F11)",
            command=self.exit_fullscreen,
            style=close_btn_style,
            padding=10
        )
        close_btn.pack(side=tk.RIGHT, pady=(20, 10), padx=10)
        
        # 创建显示区域
        display_frame = ttk.Frame(main_frame)
        display_frame.pack(fill=tk.BOTH, expand=True, pady=20)
        
        # 设置背景 - 使用固定大小
        screen_width = self.fullscreen_window.winfo_screenwidth()
        screen_height = self.fullscreen_window.winfo_screenheight()
        
        # 设置背景大小为屏幕的75%宽度和60%高度
        display_width = int(screen_width * 0.75)
        display_height = int(screen_height * 0.6)
        
        if BOOTSTRAP_AVAILABLE:
            display_bg = ttk.Frame(
                display_frame, 
                style="light.TFrame", 
                padding=30,
                width=display_width,
                height=display_height
            )
        else:
            display_bg = ttk.Frame(
                display_frame, 
                padding=30, 
                relief="solid", 
                borderwidth=1,
                width=display_width,
                height=display_height
            )
        
        display_bg.pack(fill=tk.BOTH, expand=True)
        # 阻止自动大小调整
        display_bg.pack_propagate(False)
        
        # 显示标签 - 使用成员变量保存引用
        self.fullscreen_display_label = ttk.Label(
            display_bg,
            text=self.lottery_display_label.cget("text") if hasattr(self, "lottery_display_label") and self._fullscreen_mode == "lottery" else (
                self.roll_display_label.cget("text") if hasattr(self, "roll_display_label") and self._fullscreen_mode == "roll" else "准备就绪"
            ),
            font=("Microsoft YaHei UI", 72, "bold"),
            wraplength=int(display_width * 0.85),  # 设置文本自动换行，宽度为display_width的85%
            justify="center",
            anchor="center"
        )
        self.fullscreen_display_label.pack(fill=tk.BOTH, expand=True)
        
        # 创建按钮区域
        btn_frame = ttk.Frame(main_frame, padding=10)
        btn_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 根据当前模式添加按钮
        if hasattr(self, "_fullscreen_mode") and self._fullscreen_mode == "roll":
            # 点名模式
            if BOOTSTRAP_AVAILABLE:
                roll_btn = ttk.Button(
                    btn_frame,
                    text="开始点名",
                    command=self.start_roll,
                    bootstyle="info",
                    width=20,
                    padding=15
                )
                stop_btn = ttk.Button(
                    btn_frame,
                    text="停止",
                    command=self.stop_manual_drawing,
                    bootstyle="danger",
                    width=20,
                    padding=15,
                    state=tk.DISABLED if not self.is_drawing else tk.NORMAL
                )
                reset_btn = ttk.Button(
                    btn_frame,
                    text="重置",
                    command=self.reset_roll,
                    bootstyle="warning",
                    width=20,
                    padding=15
                )
            else:
                roll_btn = ttk.Button(
                    btn_frame,
                    text="开始点名",
                    command=self.start_roll,
                    width=20
                )
                stop_btn = ttk.Button(
                    btn_frame,
                    text="停止",
                    command=self.stop_manual_drawing,
                    width=20,
                    state=tk.DISABLED if not self.is_drawing else tk.NORMAL
                )
                reset_btn = ttk.Button(
                    btn_frame,
                    text="重置",
                    command=self.reset_roll,
                    width=20
                )
                
            roll_btn.pack(side=tk.LEFT, padx=20, expand=True)
            stop_btn.pack(side=tk.LEFT, padx=20, expand=True)
            reset_btn.pack(side=tk.RIGHT, padx=20, expand=True)
            
            # 保存全屏按钮引用以便更新状态
            self.fs_roll_button = roll_btn
            self.fs_stop_button = stop_btn
        else:
            # 抽奖模式
            self._fullscreen_mode = "lottery"
            
            if BOOTSTRAP_AVAILABLE:
                lottery_btn = ttk.Button(
                    btn_frame,
                    text="开始抽奖",
                    command=self.start_lottery,
                    bootstyle="success",
                    width=20,
                    padding=15
                )
                stop_btn = ttk.Button(
                    btn_frame,
                    text="停止",
                    command=self.stop_manual_drawing,
                    bootstyle="danger",
                    width=20,
                    padding=15,
                    state=tk.DISABLED if not self.is_drawing else tk.NORMAL
                )
                reset_btn = ttk.Button(
                    btn_frame,
                    text="重置",
                    command=self.reset_lottery,
                    bootstyle="warning",
                    width=20,
                    padding=15
                )
            else:
                lottery_btn = ttk.Button(
                    btn_frame,
                    text="开始抽奖",
                    command=self.start_lottery,
                    width=20
                )
                stop_btn = ttk.Button(
                    btn_frame,
                    text="停止",
                    command=self.stop_manual_drawing,
                    width=20,
                    state=tk.DISABLED if not self.is_drawing else tk.NORMAL
                )
                reset_btn = ttk.Button(
                    btn_frame,
                    text="重置",
                    command=self.reset_lottery,
                    width=20
                )
                
            lottery_btn.pack(side=tk.LEFT, padx=20, expand=True)
            stop_btn.pack(side=tk.LEFT, padx=20, expand=True)
            reset_btn.pack(side=tk.RIGHT, padx=20, expand=True)
            
            # 保存全屏按钮引用以便更新状态
            self.fs_lottery_button = lottery_btn
            self.fs_stop_button = stop_btn
        
        # 创建底部状态栏
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        # 使状态提示更加简洁方正，去掉所有分隔符
        mode_text = "点名" if self._fullscreen_mode == "roll" else "抽奖"
        status_var = tk.StringVar(value=f"全屏{mode_text}模式  按ESC或F11键退出  点击上方按钮退出全屏")
        status_label = ttk.Label(
            status_frame,
            textvariable=status_var,
            anchor=tk.E,
            font=("Microsoft YaHei UI", 10)
        )
        status_label.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # 更新全屏状态
        self.fullscreen_var.set(True)
        
    def exit_fullscreen(self) -> None:
        """退出全屏模式"""
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
            # 销毁全屏窗口
            self.fullscreen_window.destroy()
            self.fullscreen_window = None
            
        # 更新全屏状态
        self.fullscreen_var.set(False)
        
    def start_lottery_fullscreen(self) -> None:
        """在全屏模式下启动抽奖功能"""
        self._fullscreen_mode = "lottery"
        self.enter_fullscreen()
        
    def start_roll_fullscreen(self) -> None:
        """在全屏模式下启动点名功能"""
        self._fullscreen_mode = "roll"
        self.enter_fullscreen()

    def on_window_configure(self, event=None):
        """窗口大小变化事件处理"""
        # 检测窗口是否最大化
        if event and event.widget == self.root:
            # 检查窗口状态
            if self.root.winfo_width() == self.root.winfo_screenwidth() and \
               self.root.winfo_height() == self.root.winfo_screenheight():
                self.is_maximized = True
            else:
                self.is_maximized = False

    # 演示数据相关方法
    def import_demo_participants(self) -> None:
        """导入示例参与者"""
        # 定义示例参与者
        demo_participants = [
            {"name": "张三", "id": "001", "department": "市场部"},
            {"name": "李四", "id": "002", "department": "技术部"},
            {"name": "王五", "id": "003", "department": "销售部"},
            {"name": "赵六", "id": "004", "department": "行政部"},
            {"name": "钱七", "id": "005", "department": "市场部"},
            {"name": "孙八", "id": "006", "department": "技术部"},
            {"name": "周九", "id": "007", "department": "销售部"},
            {"name": "吴十", "id": "008", "department": "行政部"},
            {"name": "郑十一", "id": "009", "department": "市场部"},
            {"name": "王十二", "id": "010", "department": "技术部"}
        ]
        
        # 提示用户确认
        if not messagebox.askyesno("确认", "确定要导入示例参与者数据吗？"):
            return
            
        # 导入参与者
        count = 0
        for item in demo_participants:
            # 创建参与者对象
            participant = Participant(
                name=item["name"],
                id=item["id"],
                department=item["department"]
            )
            
            # 添加到引擎
            self.engine.participants.append(participant)
            count += 1
            
        # 保存数据
        self.data_manager.save_participants(self.engine.participants)
        
        # 刷新显示
        self.refresh_participants()
        
        # 更新状态
        self.update_status_info()
        
        # 显示导入结果
        messagebox.showinfo("导入成功", f"成功导入 {count} 个示例参与者")
        
    def import_demo_prizes(self) -> None:
        """导入示例奖品"""
        # 定义示例奖品
        demo_prizes = [
            {"name": "一等奖", "count": 1, "description": "iPhone 15 Pro"},
            {"name": "二等奖", "count": 3, "description": "Apple Watch Series 9"},
            {"name": "三等奖", "count": 5, "description": "AirPods Pro"},
            {"name": "优秀奖", "count": 10, "description": "纪念礼品"}
        ]
        
        # 提示用户确认
        if not messagebox.askyesno("确认", "确定要导入示例奖品数据吗？"):
            return
            
        # 导入奖品
        count = 0
        for item in demo_prizes:
            # 创建奖品对象
            prize = Prize(
                name=item["name"],
                count=item["count"],
                description=item["description"]
            )
            
            # 添加到引擎
            self.engine.prizes.append(prize)
            count += 1
            
        # 保存数据
        self.data_manager.save_prizes(self.engine.prizes)
        
        # 刷新显示
        self.refresh_prizes()
        
        # 更新状态
        self.update_status_info()
        
        # 显示导入结果
        messagebox.showinfo("导入成功", f"成功导入 {count} 个示例奖品")

    def reset_lottery(self) -> None:
        """重置抽奖状态"""
        # 确认重置
        if not messagebox.askyesno("确认", "确定要重置抽奖状态吗？这将清空所有抽奖结果！"):
            return
            
        # 重置参与者状态
        for participant in self.engine.participants:
            participant.is_winner = False
            participant.prize_name = None
            
        # 重置奖品状态
        for prize in self.engine.prizes:
            prize.remaining = prize.count
            
        # 清空结果
        self.engine.results = []
        
        # 保存数据
        self.data_manager.save_participants(self.engine.participants)
        self.data_manager.save_prizes(self.engine.prizes)
        self.data_manager.save_results(self.engine.results)
        
        # 刷新显示
        self.refresh_participants()
        self.refresh_prizes()
        self.refresh_results()
        
        # 更新状态
        self.update_status_info()
        
        # 更新显示文本
        if hasattr(self, 'lottery_display_label'):
            self.lottery_display_label.config(text="准备就绪")
        
        # 清除图片
        self.prize_image = None
        if hasattr(self, 'prize_image_label'):
            self.prize_image_label.config(image="")

    def export_results(self) -> None:
        """导出抽奖结果"""
        # 检查是否有结果
        if not self.engine.results:
            messagebox.showinfo("提示", "没有抽奖结果可导出")
            return
            
        # 选择保存文件
        file_path = FileHandler.select_save_file("保存抽奖结果")
        if not file_path:
            return
            
        # 准备导出数据
        data = []
        for result in self.engine.results:
            data.append({
                "奖项": result.prize.name if result.prize else "",
                "获奖者": result.winner.name if result.winner else "",
                "编号": result.winner.id if result.winner else "",
                "部门": result.winner.department if result.winner else "",
                "抽奖时间": result.timestamp
            })
            
        # 根据文件类型导出
        extension = os.path.splitext(file_path)[1].lower()
        
        try:
            if extension == ".csv":
                FileHandler.export_csv(data, file_path)
            elif extension in (".xlsx", ".xls"):
                FileHandler.export_excel(data, file_path)
            else:
                # 默认导出为CSV
                if not file_path.endswith(".csv"):
                    file_path += ".csv"
                FileHandler.export_csv(data, file_path)
                
            messagebox.showinfo("导出成功", f"成功导出 {len(data)} 条抽奖结果")
            
        except Exception as e:
            messagebox.showerror("导出失败", f"导出抽奖结果失败: {e}")

    def reset_roll(self) -> None:
        """重置点名状态"""
        # 确认重置
        if not messagebox.askyesno("确认", "确定要重置点名状态吗？"):
            return
            
        # 清空点名结果
        self.roll_result = None
        
        # 更新点名标签
        self.roll_display_label.config(text="准备就绪")
        
        # 如果在全屏模式下，也更新全屏显示
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window and hasattr(self, '_fullscreen_mode') and self._fullscreen_mode == "roll":
            if hasattr(self, 'fullscreen_display_label'):
                self.fullscreen_display_label.config(text="准备就绪")

    # 音乐相关方法
    def play_music(self, from_lottery=False) -> None:
        """播放背景音乐
        
        Args:
            from_lottery: 是否从抽奖/点名功能调用
        """
        # 检查是否安装了pygame
        if not pygame.mixer.get_init():
            if not from_lottery:  # 只在非抽奖场景显示提示
                messagebox.showinfo("提示", "未安装pygame模块，无法播放音乐")
            return
        
        # 如果当前没有选择音乐
        if not self.current_music:
            if from_lottery:  # 抽奖场景中静默返回
                return
            else:  # 直接调用时才打开管理界面
                self.manage_music()
                return
            
        # 停止当前播放的音乐
        self.stop_music()
        
        try:
            # 加载并播放音乐
            pygame.mixer.music.load(self.current_music)
            pygame.mixer.music.play(-1)  # -1表示循环播放
            self.is_music_playing = True
            
            # 更新状态栏
            self.update_status_info()
        except Exception as e:
            if not from_lottery:  # 只在非抽奖场景显示错误
                messagebox.showerror("播放失败", f"无法播放音乐: {e}")
            
    def stop_music(self) -> None:
        """停止播放音乐"""
        if not pygame.mixer.get_init():
            return
            
        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
            self.is_music_playing = False
            
            # 更新状态栏
            self.update_status_info()
        except Exception:
            pass
    
    def manage_music(self) -> None:
        """管理背景音乐"""
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("音乐管理")
        dialog.geometry("600x500")
        dialog.minsize(500, 400)
        dialog.resizable(True, True)
        
        # 设置模态
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 创建框架
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill="both", expand=True)
        
        # 创建音乐列表
        ttk.Label(frame, text="可用音乐列表:").pack(anchor="w", pady=(0, 5))
        
        # 创建列表框
        music_list = tk.Listbox(frame, selectmode="browse", height=15)
        music_list.pack(fill="both", expand=True, pady=10)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(music_list, orient="vertical", command=music_list.yview)
        scrollbar.pack(side="right", fill="y")
        music_list.config(yscrollcommand=scrollbar.set)
        
        # 加载音乐列表
        if not os.path.exists("music"):
            os.makedirs("music")
            
        music_files = []
        for file in os.listdir("music"):
            if file.endswith((".mp3", ".wav", ".ogg")):
                music_files.append(file)
                music_list.insert("end", file)
                
        # 如果有当前音乐，选中它
        if self.current_music:
            music_name = os.path.basename(self.current_music)
            if music_name in music_files:
                index = music_files.index(music_name)
                music_list.select_set(index)
                music_list.see(index)
        
        # 创建按钮框架
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=(10, 0))
        
        # 添加音乐
        def add_music():
            file_path = filedialog.askopenfilename(
                title="选择音乐文件",
                filetypes=[
                    ("音乐文件", "*.mp3 *.wav *.ogg"),
                    ("所有文件", "*.*")
                ]
            )
            
            if not file_path:
                return
                
            # 复制音乐文件到music目录
            music_name = os.path.basename(file_path)
            dest_path = os.path.join("music", music_name)
            
            try:
                shutil.copy(file_path, dest_path)
                music_list.insert("end", music_name)
                music_files.append(music_name)
                messagebox.showinfo("添加成功", f"已添加音乐: {music_name}")
            except Exception as e:
                messagebox.showerror("添加失败", f"无法添加音乐: {e}")
        
        # 删除音乐
        def remove_music():
            selection = music_list.curselection()
            if not selection:
                messagebox.showinfo("提示", "请先选择要删除的音乐")
                return
                
            music_name = music_list.get(selection[0])
            if not messagebox.askyesno("确认", f"确定要删除音乐 {music_name} 吗?"):
                return
                
            music_path = os.path.join("music", music_name)
            
            try:
                # 如果正在播放，先停止
                if self.current_music == music_path and self.is_music_playing:
                    self.stop_music()
                    self.current_music = None
                
                # 删除文件
                os.remove(music_path)
                music_list.delete(selection[0])
                music_files.remove(music_name)
                messagebox.showinfo("删除成功", f"已删除音乐: {music_name}")
            except Exception as e:
                messagebox.showerror("删除失败", f"无法删除音乐: {e}")
        
        # 试听音乐
        def preview_music():
            selection = music_list.curselection()
            if not selection:
                messagebox.showinfo("提示", "请先选择要试听的音乐")
                return
                
            music_name = music_list.get(selection[0])
            music_path = os.path.join("music", music_name)
            
            # 停止当前播放的音乐
            self.stop_music()
            
            try:
                # 加载并播放音乐
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.play()
                messagebox.showinfo("试听中", f"正在播放: {music_name}")
            except Exception as e:
                messagebox.showerror("播放失败", f"无法播放音乐: {e}")
        
        # 确认选择
        def confirm_music():
            selection = music_list.curselection()
            if not selection:
                messagebox.showinfo("提示", "请先选择音乐")
                return
                
            music_name = music_list.get(selection[0])
            self.current_music = os.path.join("music", music_name)
            
            # 自动播放选择的音乐
            self.play_music(from_lottery=False)
            
            dialog.destroy()
        
        # 添加按钮
        ttk.Button(btn_frame, text="添加音乐", command=add_music).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="删除音乐", command=remove_music).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="试听", command=preview_music).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="选择并播放", command=confirm_music).pack(side="right")
        
        # 确保在关闭对话框时停止试听
        def on_dialog_close():
            # 如果只是在试听，不是正式播放，则停止音乐
            if self.current_music and not self.is_music_playing:
                self.stop_music()
            dialog.destroy()
            
        dialog.protocol("WM_DELETE_WINDOW", on_dialog_close)
        
        # 显示对话框
        dialog.wait_window()
    
    def play_win_sound(self) -> None:
        """播放中奖音效"""
        if not pygame.mixer.get_init():
            return
            
        # 预设的中奖音效路径
        sound_file = "sounds/win.wav"
        
        # 检查文件是否存在
        if not os.path.exists(sound_file):
            return
            
        try:
            # 加载并播放音效
            sound = pygame.mixer.Sound(sound_file)
            sound.play()
        except Exception:
            pass
    
    def show_help(self) -> None:
        """显示使用说明"""
        help_text = """
幸运抽奖系统使用说明

1. 基本功能
   - 抽奖：选择奖项和人数后点击"开始抽奖"
   - 点名：随机选择一位参与者，点击"开始点名"
   - 重置：清空当前抽奖/点名结果
   
2. 数据管理
   - 导入参与者：支持从Excel或CSV文件导入参与者数据
   - 导出结果：将抽奖结果导出为Excel或CSV文件
   - 手动编辑：可手动添加/编辑参与者和奖品
   
3. 抽奖设置
   - 允许重复中奖：设置同一人是否可多次中奖
   - 抽奖动画速度：调整抽奖动画速度
   
4. 视觉和音效
   - 背景音乐：可在抽奖时播放背景音乐
   - 中奖特效：显示中奖特效和播放音效
   - 全屏显示：将抽奖/点名区域全屏显示
   
5. Web服务
   - 远程访问：启动Web服务后可通过浏览器远程访问
        """
        
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("使用说明")
        dialog.geometry("600x500")
        dialog.minsize(500, 400)
        dialog.resizable(True, True)
        
        # 设置模态
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 创建滚动文本区域
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill="both", expand=True)
        
        # 创建文本区
        text = tk.Text(frame, wrap="word", padx=10, pady=10)
        text.pack(side="left", fill="both", expand=True)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        scrollbar.pack(side="right", fill="y")
        text.config(yscrollcommand=scrollbar.set)
        
        # 插入帮助文本
        text.insert("1.0", help_text)
        text.config(state="disabled")  # 设为只读
        
        # 按钮框架
        btn_frame = ttk.Frame(dialog, padding=(20, 0, 20, 20))
        btn_frame.pack(fill="x")
        
        # 关闭按钮
        ttk.Button(btn_frame, text="关闭", command=dialog.destroy).pack(side="right")
        
        # 显示对话框
        dialog.wait_window()
    
    def show_about(self) -> None:
        """显示关于信息"""
        about_text = f"""
幸运抽奖系统

版本: {self.settings.get('version', '1.0.0')}
开发者: 团队协作开发
技术支持: support@example.com

功能特点:
- 支持多种奖项设置
- 丰富的动画和音效
- 数据导入导出
- Web远程访问
- 响应式界面设计

感谢使用本软件！
        """
        
        # 显示消息框
        messagebox.showinfo("关于", about_text)

    def purchase_license(self) -> None:
        """显示购买激活码信息"""
        license_text = """
感谢您使用幸运抽奖系统！

本软件为免费试用版，部分高级功能需要激活码才能使用。
购买激活码可以解锁以下功能：

- 无限制的参与者数量
- 自定义动画和特效
- Web服务远程访问
- 数据导出为Excel格式
- 全屏抽奖/点名模式
- 优先技术支持

如需购买激活码，请联系：
电话: 400-123-4567
邮箱: sales@example.com
网站: https://www.example.com/lottery

价格: ¥199/永久授权
        """
        
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("购买激活码")
        dialog.geometry("500x450")
        dialog.minsize(450, 400)
        dialog.resizable(True, True)
        
        # 设置模态
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 创建框架
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill="both", expand=True)
        
        # 创建文本区
        text = tk.Text(frame, wrap="word", padx=10, pady=10)
        text.pack(side="left", fill="both", expand=True)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        scrollbar.pack(side="right", fill="y")
        text.config(yscrollcommand=scrollbar.set)
        
        # 插入文本
        text.insert("1.0", license_text)
        text.config(state="disabled")  # 设为只读
        
        # 按钮框架
        btn_frame = ttk.Frame(dialog, padding=(20, 0, 20, 20))
        btn_frame.pack(fill="x")
        
        # 添加按钮
        def open_website():
            # 打开购买网站
            webbrowser.open("https://www.example.com/lottery")
            
        ttk.Button(btn_frame, text="访问购买网站", command=open_website).pack(side="left")
        ttk.Button(btn_frame, text="关闭", command=dialog.destroy).pack(side="right")
        
        # 显示对话框
        dialog.wait_window()
        
    def activate_license(self) -> None:
        """激活软件许可证"""
        # 检查是否已激活
        if self.license_manager.is_activated():
            messagebox.showinfo("提示", "软件已经激活，无需重复激活。")
            return
            
        # 创建激活对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("激活软件")
        dialog.geometry("500x300")
        dialog.resizable(True, True)
        
        # 设置模态
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 创建主框架
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill="both", expand=True)
        
        # 信息提示
        ttk.Label(
            frame, 
            text="请输入您购买的激活码以激活软件:",
            font=("Microsoft YaHei UI", 11)
        ).pack(anchor="w", pady=(0, 10))
        
        # 创建输入框架
        input_frame = ttk.Frame(frame)
        input_frame.pack(fill="x", pady=10)
        
        # 姓名输入
        name_frame = ttk.Frame(input_frame)
        name_frame.pack(fill="x", pady=5)
        
        ttk.Label(name_frame, text="您的姓名:").pack(side="left")
        name_var = tk.StringVar()
        name_entry = ttk.Entry(name_frame, textvariable=name_var, width=30)
        name_entry.pack(side="left", padx=10)
        
        # 邮箱输入
        email_frame = ttk.Frame(input_frame)
        email_frame.pack(fill="x", pady=5)
        
        ttk.Label(email_frame, text="您的邮箱:").pack(side="left")
        email_var = tk.StringVar()
        email_entry = ttk.Entry(email_frame, textvariable=email_var, width=30)
        email_entry.pack(side="left", padx=10)
        
        # 激活码输入
        code_frame = ttk.Frame(input_frame)
        code_frame.pack(fill="x", pady=5)
        
        ttk.Label(code_frame, text="激活码:").pack(side="left")
        code_var = tk.StringVar()
        code_entry = ttk.Entry(code_frame, textvariable=code_var, width=30)
        code_entry.pack(side="left", padx=10)
        
        # 提示信息
        note_label = ttk.Label(
            frame, 
            text="注: 激活码与您的姓名和邮箱绑定，请确保填写正确。",
            foreground="gray"
        )
        note_label.pack(anchor="w", pady=10)
        
        # 按钮框架
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=(20, 0))
        
        # 激活按钮操作
        def do_activate():
            name = name_var.get().strip()
            email = email_var.get().strip()
            code = code_var.get().strip()
            
            if not name:
                messagebox.showerror("错误", "请输入您的姓名")
                return
                
            if not email:
                messagebox.showerror("错误", "请输入您的邮箱")
                return
                
            if not code:
                messagebox.showerror("错误", "请输入激活码")
                return
                
            # 尝试激活
            result = self.license_manager.activate(name, email, code)
            
            if result:
                messagebox.showinfo("激活成功", "软件已成功激活，感谢您的支持！")
                dialog.destroy()
                # 更新状态栏
                self.update_status_info()
            else:
                messagebox.showerror("激活失败", "激活码无效或已被使用，请检查后重试。")
                
        # 添加按钮
        ttk.Button(btn_frame, text="激活", command=do_activate).pack(side="right", padx=(10, 0))
        ttk.Button(btn_frame, text="取消", command=dialog.destroy).pack(side="right")
        
        # 设置初始焦点
        name_entry.focus_set()
        
        # 显示对话框
        dialog.wait_window()

    def check_update(self) -> None:
        """检查软件更新"""
        # 当前版本
        current_version = self.settings.get("version", "1.0.0")
        
        # 模拟检查更新
        messagebox.showinfo(
            "检查更新", 
            f"当前版本: {current_version}\n\n"
            f"已经是最新版本！\n\n"
            f"如需手动检查更新，请访问官方网站。"
        )

    def on_allow_repeat_change(self) -> None:
        """允许重复中奖设置变化处理"""
        # 更新抽奖引擎的设置
        self.engine.allow_repeat = self.allow_repeat_var.get()
        
        # 更新设置
        if "lottery" not in self.settings:
            self.settings["lottery"] = {}
        self.settings["lottery"]["allow_repeat"] = self.allow_repeat_var.get()
        
        # 保存设置
        self.save_settings()
        
    def on_animation_speed_change(self, value) -> None:
        """动画速度设置变化处理"""
        try:
            # 更新抽奖动画速度
            self.animation_speed = int(float(value))
            
            # 更新设置
            if "lottery" not in self.settings:
                self.settings["lottery"] = {}
            self.settings["lottery"]["animation_speed"] = self.animation_speed
            
            # 保存设置
            self.save_settings()
        except Exception as e:
            print(f"更新动画速度失败: {e}")

    def clear_results(self) -> None:
        """清空抽奖结果"""
        # 确认操作
        if not messagebox.askyesno("确认", "确定要清空所有抽奖结果吗？此操作不可恢复！"):
            return
            
        # 清空结果
        self.engine.results = []
        
        # 保存数据
        self.data_manager.save_results(self.engine.results)
        
        # 刷新显示
        self.refresh_results()
        
        # 提示用户
        messagebox.showinfo("成功", "已清空所有抽奖结果")

    def refresh_results(self) -> None:
        """刷新抽奖结果显示"""
        # 清空结果表格
        self.results_table.clear()
        
        # 调整列宽以显示完整内容
        self.results_table.tree.column("prize", width=150, minwidth=120)
        self.results_table.tree.column("winner", width=120, minwidth=100)
        self.results_table.tree.column("winner_id", width=100, minwidth=80)
        self.results_table.tree.column("timestamp", width=180, minwidth=150)
        
        # 如果没有结果，显示提示
        if not self.engine.results:
            self.results_table.insert(["暂无抽奖结果", "", "", ""])
            return
        
        # 添加结果到表格
        for result in self.engine.results:
            prize_name = result.prize.name if result.prize else ""
            winner_name = result.winner.name if result.winner else ""
            winner_id = result.winner.id if result.winner else ""
            timestamp = result.timestamp
            
            self.results_table.insert([prize_name, winner_name, winner_id, timestamp])
            
        # 自动调整列宽，确保所有内容可见
        self.results_table.adjust_column_widths(max_width=250)

    def save_settings(self) -> None:
        """保存设置"""
        try:
            # 将当前设置保存到文件
            self.data_manager.save_settings(self.settings)
            print("设置已保存")
        except Exception as e:
            print(f"保存设置失败: {e}")
            messagebox.showerror("错误", f"保存设置失败: {e}")

    def play_roll_sound(self) -> None:
        """播放点名音效"""
        if not pygame.mixer.get_init():
            return
            
        # 预设的点名音效路径
        sound_file = "sounds/roll.wav"
        
        # 检查文件是否存在
        if not os.path.exists(sound_file):
            return
            
        try:
            # 加载并播放音效
            sound = pygame.mixer.Sound(sound_file)
            sound.play()
        except Exception:
            pass

    def show_win_effect(self):
        """显示中奖特效"""
        # 直接在抽奖显示标签上添加动画效果
        try:
            # 检查是否有lottery_display_label属性
            if not hasattr(self, 'lottery_display_label'):
                return
            
            # 保存原来的字体和颜色
            original_font = self.lottery_display_label.cget("font")
            original_fg = self.lottery_display_label.cget("foreground")
            
            # 高亮显示
            self.lottery_display_label.config(
                font=("Arial", 36, "bold"),
                foreground="#e74c3c"  # 红色
            )
            
            # 同时更新全屏界面显示(如果存在)
            if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
                if hasattr(self, 'fullscreen_display_label'):
                    self.fullscreen_display_label.config(
                        font=("Arial", 48, "bold"),
                        foreground="#e74c3c"  # 红色
                    )
            
            # 延迟后恢复原样
            def restore_after_delay():
                self.lottery_display_label.config(
                    font=original_font,
                    foreground=original_fg
                )
                
                # 同时恢复全屏界面显示(如果存在)
                if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
                    if hasattr(self, 'fullscreen_display_label'):
                        self.fullscreen_display_label.config(
                            font=("Arial", 36),
                            foreground=""
                        )
            
            # 3秒后恢复
            self.root.after(3000, restore_after_delay)
            
        except Exception as e:
            self.logger.error(f"显示中奖特效出错: {e}")
            # 特效显示失败不影响抽奖结果

    def start_roll(self) -> None:
        """开始点名"""
        # 先切换到点名选项卡
        try:
            if hasattr(self, 'tab_control') and hasattr(self, 'roll_tab'):
                # 强制切换到点名选项卡
                self.tab_control.select(self.roll_tab)
                self.logger.info("切换到点名选项卡")
                # 更新UI以确保选项卡切换生效
                self.root.update()
        except Exception as e:
            self.logger.error(f"切换到点名选项卡时出错: {e}")
        
        if not self.engine.participants:
            messagebox.showinfo("提示", "请先添加参与者")
            return
            
        if self.is_drawing:
            return
            
        self.is_drawing = True
        self.roll_button.configure(state=tk.DISABLED)
        self.stop_roll_button.configure(state=tk.NORMAL)
        
        # 更新全屏模式下的按钮状态
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
            if hasattr(self, 'fs_roll_button'):
                self.fs_roll_button.configure(state=tk.DISABLED)
            if hasattr(self, 'fs_stop_button'):
                self.fs_stop_button.configure(state=tk.NORMAL)
        
        # 添加变量跟踪是否已经记录过当前结果
        self._current_roll_recorded = False
        
        def update_display():
            if not self.is_drawing:
                # 只有当停止点名且尚未记录当前结果时，才记录历史
                if not getattr(self, '_current_roll_recorded', True):
                    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    participant = self.engine.get_participant_by_name(self.roll_display_label.cget("text"))
                    if participant:
                        # 获取序号（当前记录数+1）
                        index = len(self.roll_history_tree.get_children()) + 1
                        self.roll_history_tree.insert("", 0, values=(
                            index,
                            current_time,
                            participant.name,
                            participant.department or "",
                            participant.id or ""
                        ))
                        # 设置已记录标志
                        self._current_roll_recorded = True
                        
                        # 显示点名特效
                        self.show_roll_effect()
                return
                
            # 随机选择一个参与者
            participant = random.choice(self.engine.participants)
            
            # 确保名字适合显示区域
            display_name = participant.name
            max_name_length = 15  # 最大显示长度
            if len(display_name) > max_name_length:
                display_name = display_name[:max_name_length-2] + ".."
                
            self.roll_display_label.configure(text=display_name)
            
            # 如果在全屏模式下，同时更新全屏窗口
            if hasattr(self, 'fullscreen_window') and self.fullscreen_window and hasattr(self, 'fullscreen_display_label'):
                self.fullscreen_display_label.configure(text=display_name)
            
            # 每次开始新的选择都重置记录状态
            self._current_roll_recorded = False
            
            # 继续更新
            self.root.after(100, update_display)
        
        # 开始更新显示
        update_display()

    def create_results_section(self) -> None:
        """创建结果展示区域
        注意：该方法保留用于兼容，实际抽奖结果展示已移至抽奖标签页内
        """
        # 此部分功能已移至抽奖标签页中的create_lottery_tab_content方法
        pass

    def format_result_text(self, winner_name, prize_name):
        """
        格式化抽奖结果文本，确保适合显示区域
        
        Args:
            winner_name: 获奖者姓名
            prize_name: 奖品名称
            
        Returns:
            格式化后的结果文本
        """
        # 检查名称长度，如果过长则截断
        max_name_length = 15
        if len(winner_name) > max_name_length:
            winner_name = winner_name[:max_name_length-2] + ".."
            
        max_prize_length = 20
        if len(prize_name) > max_prize_length:
            prize_name = prize_name[:max_prize_length-2] + ".."
            
        return f"恭喜！\n\n{winner_name}\n\n获得 {prize_name}"
        
    def stop_lottery_animation(self, prize):
        """停止抽奖动画并显示结果
        
        Args:
            prize: 当前抽取的奖品
        """
        # 进行实际抽奖
        allow_repeat = self.settings.get("allow_repeat", False)
        winners_count = self.settings.get("winners_count", 1)
        
        # 获取当前参与者的名称
        current_name = self.lottery_display_label.cget("text")
        
        # 如果有匹配的参与者，直接使用该参与者
        current_participant = self.engine.get_participant_by_name(current_name)
        
        if current_participant:
            # 创建抽奖结果
            result = DrawResult(
                prize=prize,
                winner=current_participant,
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            
            # 记录该参与者为中奖
            current_participant.is_winner = True
            current_participant.prize_name = prize.name
            
            # 减少奖品剩余数量，确保不为负数
            if prize.remaining > 0:
                prize.remaining -= 1
            else:
                prize.remaining = 0
            
            # 添加到结果列表
            self.engine.results.append(result)
            
            # 播放中奖音效
            self.play_win_sound()
            
            # 显示中奖特效
            self.show_win_effect()
            
            # 构建结果显示文本
            result_text = self.format_result_text(current_participant.name, prize.name)
            self.lottery_display_label.configure(text=result_text)
            
            # 如果在全屏模式下，同时更新全屏窗口
            if hasattr(self, 'fullscreen_window') and self.fullscreen_window and hasattr(self, 'fullscreen_display_label'):
                self.fullscreen_display_label.configure(text=result_text)
            
            # 保存数据
            self.data_manager.save_participants(self.engine.participants)
            self.data_manager.save_prizes(self.engine.prizes)
            self.data_manager.save_results(self.engine.results)
            
            # 刷新结果表格
            self.refresh_results()
            # 刷新参与者表格
            self.refresh_participants()
            # 刷新奖品表格
            self.refresh_prizes()
        else:
            # 如果没有匹配的参与者，显示错误信息
            error_text = "未能找到匹配的参与者"
            self.lottery_display_label.configure(text=error_text)
            if hasattr(self, 'fullscreen_window') and self.fullscreen_window and hasattr(self, 'fullscreen_display_label'):
                self.fullscreen_display_label.configure(text=error_text)
        
        # 停止背景音乐（如果需要）
        if not self.settings.get("keep_music_playing", False):
            self.stop_music()

    def show_color_selector(self, for_lottery=True):
        """
        显示颜色选择器，用于更改抽奖或点名文本颜色
        
        Args:
            for_lottery: 是否为抽奖文本颜色(True)或点名文本颜色(False)
        """
        from tkinter import colorchooser
        
        # 获取当前颜色
        current_color = self.lottery_display_label.cget("foreground") if for_lottery else self.roll_display_label.cget("foreground")
        if not current_color or current_color == "":
            current_color = "#000000"  # 默认黑色
            
        # 显示颜色选择对话框
        color = colorchooser.askcolor(
            title="选择文本颜色", 
            initialcolor=current_color
        )
        
        # 如果用户选择了颜色
        if color and color[1]:
            selected_color = color[1]
            
            if for_lottery:
                # 更新抽奖文本颜色
                self.lottery_display_label.configure(foreground=selected_color)
                # 保存到设置中
                self.settings["lottery_text_color"] = selected_color
            else:
                # 更新点名文本颜色
                self.roll_display_label.configure(foreground=selected_color)
                # 保存到设置中
                self.settings["roll_text_color"] = selected_color
                
            # 保存设置
            self.save_settings()
            
            # 提示用户
            messagebox.showinfo("颜色已更改", f"{'抽奖' if for_lottery else '点名'}文本颜色已更改为 {selected_color}")
    
    def create_display_settings_menu(self):
        """创建显示设置菜单项"""
        # 创建显示设置菜单
        display_menu = tk.Menu(self.menu, tearoff=0)
        
        # 添加显示设置菜单项
        display_menu.add_command(label="抽奖文本颜色", command=lambda: self.show_color_selector(True))
        display_menu.add_command(label="点名文本颜色", command=lambda: self.show_color_selector(False))
        display_menu.add_separator()
        display_menu.add_command(label="重置文本颜色", command=self.reset_text_colors)
        
        # 添加到设置菜单
        self.settings_menu.add_cascade(label="显示设置", menu=display_menu)
        
    def reset_text_colors(self):
        """重置文本颜色为默认"""
        default_color = "#000000"  # 默认黑色
        
        # 更新抽奖文本颜色
        self.lottery_display_label.configure(foreground=default_color)
        # 更新点名文本颜色
        self.roll_display_label.configure(foreground=default_color)
        
        # 保存到设置中
        self.settings["lottery_text_color"] = default_color
        self.settings["roll_text_color"] = default_color
        
        # 保存设置
        self.save_settings()
        
        # 提示用户
        messagebox.showinfo("颜色已重置", "文本颜色已重置为默认")
        
    def apply_text_colors(self):
        """应用保存的文本颜色设置"""
        # 应用抽奖文本颜色
        lottery_color = self.settings.get("lottery_text_color", "#000000")
        self.lottery_display_label.configure(foreground=lottery_color)
        
        # 应用点名文本颜色
        roll_color = self.settings.get("roll_text_color", "#000000")
        self.roll_display_label.configure(foreground=roll_color)