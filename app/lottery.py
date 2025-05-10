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
import logging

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
from .models import Participant, Prize, DrawResult, DataManager, House, HouseBuyer
from .utils import FileHandler, get_logger, AudioPlayer
from .components import DataTable, FormDialog, MessageDialog, ConfirmDialog, ScrollableFrame
from .license import LicenseManager


class LotteryApp:
    """抽奖应用主类"""
    
    def __init__(self, root, settings: Dict[str, Any]):
        """初始化抽奖应用

        Args:
            root: tkinter根窗口
            settings: 应用设置
        """
        self.root = root
        self.settings = settings
        
        # 初始化日志记录器
        self.logger = logging.getLogger(__name__)
        
        # 初始化数据管理器
        self.data_manager = DataManager()
        
        # 初始化抽奖引擎
        self.engine = LotteryEngine()
        
        # 初始化许可证管理器
        self.license_manager = LicenseManager()
        
        # 初始化状态变量
        self.is_drawing = False
        self.is_maximized = False
        
        # 初始化Web服务相关变量
        self.web_server = None
        self.web_server_active = tk.BooleanVar(value=False)
        self.web_server_available = False
        
        # 初始化音乐播放相关变量
        self.is_music_playing = False
        self.current_music = None
        self.music_files = []
        
        # 初始化动画速度变量
        self.animation_speed = tk.DoubleVar(value=10.0)
        
        # 初始化pygame
        try:
            pygame.mixer.init()
        except Exception as e:
            print(f"初始化音频系统失败: {e}")
        
        # 加载音乐文件
        self.load_music_files()
        
        # 创建菜单变量
        self.fullscreen_var = tk.BooleanVar(value=False)
        self.web_server_var = tk.BooleanVar(value=False)
        self.dark_mode_var = tk.BooleanVar(value=BOOTSTRAP_AVAILABLE)
        self.winners_count_var = tk.IntVar(value=1)
        self.allow_repeat_var = tk.BooleanVar(value=False)
        self.save_screenshot_var = tk.BooleanVar(value=False)
        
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
            
        # 设置引擎参数
        self.engine.allow_repeat = settings.get("lottery", {}).get("allow_repeat", False)
        
        # 抽奖动画变量
        self.animation_speed = settings.get("lottery", {}).get("animation_speed", 50)
        self.animation_duration = settings.get("lottery", {}).get("animation_duration", 3000)
        
        # 加载数据
        self.load_data()
        
        # 设置UI
        self.setup_ui()
        
        # 更新状态信息
        self.update_status_info()
        
        # 绑定窗口状态变化事件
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
        
        try:
            # 加载参与者
            participants = self.data_manager.load_participants()
            if participants:
                self.engine.participants = participants
                print(f"成功加载 {len(participants)} 个参与者")
            
            # 加载奖品
            prizes = self.data_manager.load_prizes()
            if prizes:
                self.engine.prizes = prizes
                print(f"成功加载 {len(prizes)} 个奖品")
            
            # 加载购房者
            buyers = self.data_manager.load_buyers()
            if buyers:
                self.engine.buyers = buyers
                print(f"成功加载 {len(buyers)} 个购房者")
            
            # 加载房源
            houses = self.data_manager.load_houses()
            if houses:
                self.engine.houses = houses
                print(f"成功加载 {len(houses)} 个房源")
            
            # 加载抽奖结果
            results = self.data_manager.load_results()
            if results:
                self.engine.results = results
                print(f"成功加载 {len(results)} 条抽奖结果")
                
            # 如果没有任何数据，创建示例数据
            if (not self.engine.participants or not self.engine.prizes or 
                not self.engine.buyers or not self.engine.houses):
                print("未找到完整数据，将创建示例数据")
                self.create_demo_data()
                
        except Exception as e:
            print(f"加载数据出错: {e}")
            # 创建示例数据
            self.create_demo_data()
            
        # 检查数据
        print(f"当前参与者数量: {len(self.engine.participants)}")
        
    def create_demo_data(self) -> None:
        """创建示例数据"""
        print("正在创建示例数据...")
        
        # 创建示例参与者
        if not self.engine.participants:
            demo_participants = [
                {"name": "张三", "id": "001", "department": "市场部"},
                {"name": "李四", "id": "002", "department": "技术部"},
                {"name": "王五", "id": "003", "department": "销售部"},
                {"name": "赵六", "id": "004", "department": "行政部"},
                {"name": "钱七", "id": "005", "department": "市场部"},
                {"name": "孙八", "id": "006", "department": "技术部"},
                {"name": "周九", "id": "007", "department": "销售部"},
                {"name": "吴十", "id": "008", "department": "行政部"}
            ]
            
            for item in demo_participants:
                participant = Participant.from_dict(item)
                self.engine.participants.append(participant)
            
            self.data_manager.save_participants(self.engine.participants)
            print(f"已创建 {len(demo_participants)} 个示例参与者")
        
        # 创建示例奖品
        if not self.engine.prizes:
            demo_prizes = [
                {"name": "一等奖", "id": "P001", "description": "豪华大礼包", "count": 1, "image": ""},
                {"name": "二等奖", "id": "P002", "description": "精美礼品", "count": 3, "image": ""},
                {"name": "三等奖", "id": "P003", "description": "纪念奖品", "count": 5, "image": ""}
            ]
            
            for item in demo_prizes:
                prize = Prize.from_dict(item)
                self.engine.prizes.append(prize)
            
            self.data_manager.save_prizes(self.engine.prizes)
            print(f"已创建 {len(demo_prizes)} 个示例奖品")
            
        # 创建示例购房者
        if not self.engine.buyers:
            demo_buyers = [
                {"id": "B001", "name": "陈一", "phone": "13800000001", "status": "待选房", "max_price": 1300000, "min_area": 85},
                {"id": "B002", "name": "林二", "phone": "13800000002", "status": "待选房", "max_price": 1700000, "min_area": 100},
                {"id": "B003", "name": "黄三", "phone": "13800000003", "status": "待选房", "max_price": 2000000, "min_area": 130},
                {"id": "B004", "name": "刘四", "phone": "13800000004", "status": "待选房", "max_price": 2500000, "min_area": 150},
                {"id": "B005", "name": "张五", "phone": "13800000005", "status": "待选房", "max_price": 1500000, "min_area": 80}
            ]
            
            for item in demo_buyers:
                buyer = HouseBuyer.from_dict(item)
                self.engine.buyers.append(buyer)
            
            self.data_manager.save_buyers(self.engine.buyers)
            print(f"已创建 {len(demo_buyers)} 个示例购房者")
            
        # 创建示例房源
        if not self.engine.houses:
            demo_houses = [
                {"id": "H001", "building": "A", "unit": "1", "floor": "1", "number": "101", "type": "两室一厅", "area": 89, "price": 1200000, "location": "东区", "tag": "南北通透", "status": "可选"},
                {"id": "H002", "building": "A", "unit": "1", "floor": "1", "number": "102", "type": "两室一厅", "area": 90, "price": 1250000, "location": "东区", "tag": "南北通透", "status": "可选"},
                {"id": "H003", "building": "A", "unit": "1", "floor": "2", "number": "201", "type": "三室一厅", "area": 120, "price": 1650000, "location": "东区", "tag": "花园景观", "status": "可选"},
                {"id": "H004", "building": "B", "unit": "1", "floor": "1", "number": "101", "type": "三室两厅", "area": 135, "price": 1850000, "location": "西区", "tag": "临湖", "status": "可选"},
                {"id": "H005", "building": "B", "unit": "1", "floor": "1", "number": "102", "type": "四室两厅", "area": 160, "price": 2200000, "location": "西区", "tag": "临湖", "status": "可选"}
            ]
            
            for item in demo_houses:
                house = House.from_dict(item)
                self.engine.houses.append(house)
            
            self.data_manager.save_houses(self.engine.houses)
            print(f"已创建 {len(demo_houses)} 个示例房源")
    
    def setup_ui(self) -> None:
        """设置UI"""
        # 如果使用ttkbootstrap，设置基本样式
        if BOOTSTRAP_AVAILABLE:
            style = ttk.Style()
                
            # 确保标签框架使用主题相关样式
            style.configure("TLabelframe", background="")
            style.configure("TLabelframe.Label", background="")
            # 自定义一个透明背景样式
            style.configure("Transparent.TLabelframe", background="")
            style.configure("Transparent.TLabelframe.Label", background="")
            # 所有Frame也设置为透明背景
            style.configure("TFrame", background="")
            
            # 自定义按钮样式，增大内边距和字体
            style.configure("TButton", padding=5, font=("Microsoft YaHei UI", 10))
            style.configure("primary.TButton", padding=5, font=("Microsoft YaHei UI", 10))
            style.configure("success.TButton", padding=5, font=("Microsoft YaHei UI", 10))
            style.configure("warning.TButton", padding=5, font=("Microsoft YaHei UI", 10))
            style.configure("danger.TButton", padding=5, font=("Microsoft YaHei UI", 10))
            
            # 自定义标签样式
            style.configure("TLabel", font=("Microsoft YaHei UI", 10))
        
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
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 添加抽奖设置区域
        self.create_lottery_settings()
        
        # 添加参与者管理区域
        self.create_participants_section()
        
        # 添加奖品管理区域
        self.create_prizes_section()
        
        # 添加抽奖区域
        self.create_lottery_section()
        
        # 添加状态栏
        self.status_var = tk.StringVar(value="就绪")
        self.status_bar = ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 更新状态信息
        self.update_status_info()
        
        # 应用保存的文本颜色设置
        if hasattr(self, 'lottery_display_label') and hasattr(self, 'roll_display_label'):
            self.apply_text_colors()
        
        # 运行后调整所有元素的背景色
        self.root.after(100, self.fix_all_backgrounds)
    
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
        """创建菜单"""
        self.menu = tk.Menu(self.root)
        self.root.config(menu=self.menu)
        
        # 文件菜单（移到第一位）
        file_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="文件", menu=file_menu)
        
        # 导入/导出子菜单
        import_export_menu = tk.Menu(file_menu, tearoff=0)
        file_menu.add_cascade(label="导入/导出", menu=import_export_menu)
        import_export_menu.add_command(label="导入参与者", command=self.import_participants)
        import_export_menu.add_command(label="导出参与者", command=self.export_participants)
        import_export_menu.add_separator()
        import_export_menu.add_command(label="导入奖品", command=self.import_prizes)
        import_export_menu.add_command(label="导出奖品", command=self.export_prizes)
        import_export_menu.add_separator()
        import_export_menu.add_command(label="导出抽奖结果", command=self.export_results)
        
        # 清空数据子菜单
        clear_menu = tk.Menu(file_menu, tearoff=0)
        file_menu.add_cascade(label="清空数据", menu=clear_menu)
        clear_menu.add_command(label="清空参与者", command=self.clear_participants)
        clear_menu.add_command(label="清空奖品", command=self.clear_prizes)
        clear_menu.add_command(label="清空抽奖结果", command=self.clear_results)
        
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.on_exit)
        
        # 功能菜单
        function_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="功能", menu=function_menu)
        
        # 抽奖子菜单
        lottery_menu = tk.Menu(function_menu, tearoff=0)
        function_menu.add_cascade(label="抽奖", menu=lottery_menu)
        lottery_menu.add_command(label="开始抽奖", command=self.start_lottery)
        lottery_menu.add_command(label="重置抽奖", command=self.reset_lottery)
        
        # 点名子菜单
        roll_menu = tk.Menu(function_menu, tearoff=0)
        function_menu.add_cascade(label="点名", menu=roll_menu)
        roll_menu.add_command(label="开始点名", command=self.start_roll)
        roll_menu.add_command(label="重置点名", command=self.reset_roll)
        
        # 购房抽签子菜单
        house_menu = tk.Menu(function_menu, tearoff=0)
        function_menu.add_cascade(label="购房抽签", menu=house_menu)
        house_menu.add_command(label="开始抽签", command=self.start_house_lottery)
        house_menu.add_command(label="重置抽签", command=self.reset_house_lottery)
        
        # 视图菜单
        view_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="视图", menu=view_menu)
        view_menu.add_command(label="全屏模式(F11)", command=self.toggle_fullscreen)
        
        # 主题子菜单
        theme_menu = tk.Menu(view_menu, tearoff=0)
        view_menu.add_cascade(label="主题", menu=theme_menu)
        
        # 添加主题选项
        for theme in ["默认", "暗黑", "亮色", "蓝色", "绿色"]:
            theme_menu.add_command(label=theme, command=lambda t=theme: self.change_theme(t))
        
        # 如果有ttkbootstrap，添加Bootstrap主题
        if BOOTSTRAP_AVAILABLE:
            theme_menu.add_separator()
            theme_menu.add_command(label="暗黑(Bootstrap)", command=lambda: self.change_theme("darkly"))
            theme_menu.add_command(label="亮色(Bootstrap)", command=lambda: self.change_theme("cosmo"))
            theme_menu.add_command(label="蓝色(Bootstrap)", command=lambda: self.change_theme("flatly"))
            theme_menu.add_command(label="深蓝(Bootstrap)", command=lambda: self.change_theme("superhero"))
            theme_menu.add_command(label="炫酷(Bootstrap)", command=lambda: self.change_theme("vapor"))
        
        # 多媒体菜单
        media_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="多媒体", menu=media_menu)
        
        # 音乐子菜单
        music_menu = tk.Menu(media_menu, tearoff=0)
        media_menu.add_cascade(label="音乐", menu=music_menu)
        music_menu.add_command(label="播放背景音乐", command=lambda: self.play_music(from_lottery=False))
        music_menu.add_command(label="停止音乐", command=self.stop_music)
        music_menu.add_command(label="下一首", command=self.play_next_music)
        music_menu.add_command(label="上一首", command=self.play_prev_music)
        music_menu.add_separator()
        music_menu.add_command(label="管理音乐文件", command=self.manage_music)
        
        # 视频子菜单
        video_menu = tk.Menu(media_menu, tearoff=0)
        media_menu.add_cascade(label="视频", menu=video_menu)
        video_menu.add_command(label="播放视频", command=self.play_video)
        video_menu.add_command(label="停止视频", command=self.stop_video)
        video_menu.add_separator()
        video_menu.add_command(label="管理视频文件", command=self.manage_video)
        
        # 设置菜单
        settings_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="设置", menu=settings_menu)
        
        # 语言设置
        language_menu = tk.Menu(settings_menu, tearoff=0)
        settings_menu.add_cascade(label="语言", menu=language_menu)
        for lang in ["中文", "English"]:
            language_menu.add_command(label=lang, command=lambda l=lang: self.change_language(l))
        
        # Web服务设置
        web_menu = tk.Menu(settings_menu, tearoff=0)
        settings_menu.add_cascade(label="Web服务", menu=web_menu)
        web_menu.add_checkbutton(
            label="启用Web服务", 
            command=self.toggle_web_server, 
            variable=self.web_server_active
        )
        web_menu.add_command(label="Web服务设置", command=self.open_web_settings)
        web_menu.add_command(label="在浏览器中打开", command=self.open_web_browser)
        
        settings_menu.add_separator()
        settings_menu.add_command(label="常规设置", command=self.open_settings)
        
        # 帮助菜单
        help_menu = tk.Menu(self.menu, tearoff=0)
        self.menu.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="使用说明", command=self.show_help)
        help_menu.add_command(label="检查更新", command=self.check_update)
        help_menu.add_separator()
        help_menu.add_command(label="关于", command=self.show_about)
        help_menu.add_command(label="购买激活码", command=self.purchase_license)
        help_menu.add_command(label="激活软件", command=self.activate_license)
        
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
        lottery_frame = ttk.LabelFrame(self.right_panel, text="抽奖/点名区域")
        lottery_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建功能按钮区域
        button_frame = ttk.Frame(lottery_frame)
        button_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 创建选项卡
        self.tab_control = ttk.Notebook(lottery_frame)
        self.tab_control.pack(fill=tk.BOTH, expand=True)
        
        # 创建抽奖选项卡
        self.lottery_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.lottery_tab, text="抽奖模式")
        
        # 创建点名选项卡
        self.roll_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.roll_tab, text="点名模式")
        
        # 创建购房抽签选项卡
        self.house_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.house_tab, text="购房抽签")
        
        # 创建抽奖选项卡内容
        self.create_lottery_tab_content(self.lottery_tab)
        
        # 创建点名选项卡内容
        self.create_roll_tab_content(self.roll_tab)
        
        # 创建购房抽签选项卡内容
        self.create_house_tab_content(self.house_tab)
        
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
    
    def create_house_tab_content(self, parent_frame):
        """创建购房抽签标签页内容"""
        # 创建主框架
        main_frame = ttk.Frame(parent_frame)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # 创建显示区域
        display_frame = ttk.Frame(main_frame)
        display_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # 创建显示标签
        self.house_display_label = ttk.Label(
            display_frame,
            text="准备开始购房摇号",
            font=("Microsoft YaHei UI", 24, "bold"),
            anchor="center",
            justify="center"
        )
        self.house_display_label.pack(fill=tk.BOTH, expand=True)
        
        # 创建控制区域
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 创建开始按钮
        self.start_house_button = ttk.Button(
            control_frame,
            text="开始抽签",
            command=self.start_house_lottery,
            width=15,
            padding=10
        )
        self.start_house_button.pack(side=tk.LEFT, padx=5)
        
        # 创建停止按钮
        self.stop_house_button = ttk.Button(
            control_frame,
            text="停止",
            command=self.stop_house_lottery,
            width=10,
            padding=10,
            state=tk.DISABLED
        )
        self.stop_house_button.pack(side=tk.LEFT, padx=5)
        
        # 创建重置按钮
        self.reset_house_button = ttk.Button(
            control_frame,
            text="重置",
            command=self.reset_house_lottery,
            width=10,
            padding=10
        )
        self.reset_house_button.pack(side=tk.LEFT, padx=5)
        
        # 创建全屏按钮
        self.house_fullscreen_button = ttk.Button(
            control_frame,
            text="全屏显示",
            command=self.start_house_fullscreen,
            width=10,
            padding=10
        )
        self.house_fullscreen_button.pack(side=tk.RIGHT, padx=5)
    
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
        
        # 音乐状态
        music_status = ""
        if self.is_music_playing and self.current_music:
            music_name = os.path.basename(self.current_music)
            music_status = f" | 正在播放: {music_name}"
        
        # 更新状态栏
        status_text = f"参与者: {p_count} | 奖品: {prize_count} | 许可证: {license_text}{web_status}{music_status}"
        self.status_var.set(status_text)
        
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
            
    def change_language(self, language: str = None) -> None:
        """
        切换语言
        
        Args:
            language: 目标语言，如果为None则保持当前语言
        """
        if language is None:
            return
            
        if language not in ["中文", "English"]:
            self.logger.warning(f"不支持的语言: {language}")
            return
            
        # 保存语言设置
        self.settings["language"] = language
        self.save_settings()
        
        # TODO: 实现语言切换逻辑
        self.logger.info(f"切换语言为: {language}")
        messagebox.showinfo("提示", f"已切换语言为: {language}\n需要重启应用以生效")
    
    def apply_theme(self, theme_name):
        """应用主题
        
        Args:
            theme_name: 主题名称
        """
        if not BOOTSTRAP_AVAILABLE:
            messagebox.showinfo("提示", "未安装ttkbootstrap，无法更改主题")
            return
        
        # 保存当前主题
        self.settings["theme"] = theme_name
        self.save_settings()
        
        # 设置文本颜色
        if theme_name in ["darkly", "superhero", "vapor", "cyborg", "solar"]:
            # 深色主题使用白色或浅色文字
            lottery_text_color = "#FFFFFF"
            roll_text_color = "#FFFFFF"
            bg_color = "#212529"
        else:
            # 浅色主题使用深色文字
            lottery_text_color = "#212529"
            roll_text_color = "#212529"
            bg_color = "#F8F9FA"
            
        # 设置抽奖区域背景和文字颜色
        if hasattr(self, 'lottery_display_label'):
            self.lottery_display_label.configure(foreground=lottery_text_color, background=bg_color)
            
        if hasattr(self, 'roll_display_label'):
            self.roll_display_label.configure(foreground=roll_text_color, background=bg_color)
            
        if hasattr(self, 'house_display_label'):
            self.house_display_label.configure(foreground=lottery_text_color, background=bg_color)
        
        # 更新设置
        self.settings["lottery_text_color"] = lottery_text_color
        self.settings["roll_text_color"] = roll_text_color
        self.save_settings()
        
        self.logger.info(f"成功应用主题: {theme_name}")
        
    def change_theme(self, theme=None) -> None:
        """更改主题设置
        
        Args:
            theme: 主题名称，如"light"或"dark"
        """
        if not BOOTSTRAP_AVAILABLE:
            messagebox.showinfo("提示", "未安装ttkbootstrap，无法更改主题")
            return
            
        themes = [
            "darkly", "superhero", "vapor", "cyborg", "solar",
            "flatly", "litera", "minty", "lumen", "sandstone",
            "yeti", "pulse", "cosmo", "united", "morph",
            "journal", "simplex", "cerculean"
        ]
        
        # 如果没有指定主题，显示主题选择对话框
        if theme is None:
            fields = [
                {"name": "theme", "label": "主题", "type": "combobox", "values": themes, "default": self.settings.get("theme", "darkly")}
            ]
            
            dialog = FormDialog(self.root, "主题设置", fields, width=450, height=250)
            result = dialog.show()
            
            if result:
                theme = result["theme"]
            else:
                return
        elif theme == "light":
            # 如果指定为light，使用flatly主题
            theme = "flatly"
        elif theme == "dark":
            # 如果指定为dark，使用darkly主题
            theme = "darkly"
            
        # 更新设置
        self.settings["theme"] = theme
        
        # 保存设置
        self.save_settings()
        
        # 应用主题
        self.apply_theme(theme)
        
        # 弹出提示
        messagebox.showinfo("提示", "主题设置已更改并应用")
        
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
        
        dialog = FormDialog(self.root, "添加参与者", fields, width=550, height=350)  # 增加窗口大小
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
        
        dialog = FormDialog(self.root, "编辑参与者", fields, width=550, height=350)  # 增加窗口大小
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
        
        dialog = FormDialog(self.root, "添加奖品", fields, width=550, height=350)  # 增加窗口大小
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
        
        dialog = FormDialog(self.root, "编辑奖品", fields, width=550, height=350)  # 增加窗口大小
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
        # 检查参与者列表
        if not self.engine.participants:
            messagebox.showinfo("提示", "请先添加参与者")
            self.show_participants_frame()
            return
        
        # 检查奖品列表
        if not self.engine.prizes:
            messagebox.showinfo("提示", "请先添加奖品")
            self.show_prizes_frame()
            return
        
        # 检查是否还有奖品可抽
        available_prizes = [p for p in self.engine.prizes if p.remaining > 0]
        if not available_prizes:
            messagebox.showinfo("提示", "所有奖品都已抽完")
            return
        
        # 检查是否有足够的参与者
        if not self.settings.get("lottery", {}).get("allow_repeat", False):
            eligible_participants = [p for p in self.engine.participants if not p.is_winner]
            if not eligible_participants:
                messagebox.showinfo("提示", "所有参与者都已中奖，请重置或允许重复中奖")
                return
        
        # 如果已在抽奖，则停止
        if self.is_drawing:
            self.stop_lottery()
            return
            
        # 设置抽奖状态
        self.is_drawing = True
        self.lottery_button.config(text="停止")
        self.stop_lottery_button.config(state=tk.NORMAL)
        
        # 获取一个奖品
        prize_obj = self.engine.get_random_prize()
            
        if not prize_obj:
            messagebox.showinfo("提示", "无法获取有效的奖品")
            self.stop_lottery()
            return
            
        # 播放音乐
        self.play_music(from_lottery=True)
        
        # 开始动画
        self.animate_lottery(prize_obj)
        
    def start_roll(self) -> None:
        """开始点名"""
        # 检查参与者列表
        if not self.engine.participants:
            messagebox.showinfo("提示", "请先添加参与者")
            self.show_participants_frame()
            return
            
        # 如果已在点名，则停止
        if self.is_drawing:
            self.stop_roll()
            return
            
        # 设置点名状态
        self.is_drawing = True
        self.roll_button.config(text="停止")
        
        # 播放音乐
        self.play_music(from_lottery=True)
        
        # 开始动画
        self.animate_roll()
        
    def start_house_lottery(self) -> None:
        """开始购房抽签"""
        if not self.engine.buyers:
            messagebox.showinfo("提示", "请先添加购房者信息")
            self.show_house_buyers_frame()
            return
            
        if not self.engine.houses:
            messagebox.showinfo("提示", "请先添加房源信息")
            self.show_houses_frame()
            return
            
        waiting_buyers = self.engine.get_waiting_buyers()
        if not waiting_buyers:
            messagebox.showinfo("提示", "所有购房者都已选房")
            return
            
        available_houses = self.engine.get_available_houses()
        if not available_houses:
            messagebox.showinfo("提示", "所有房源都已被选")
            return
            
        # 如果已在抽签，则停止
        if self.is_drawing:
            self.stop_house_lottery()
            return
            
        # 设置抽签状态
        self.is_drawing = True
        self.house_lottery_btn.config(text="停止")
        
        # 播放音乐
        self.play_music(from_lottery=True)
        
        # 开始动画
        self.animate_house_lottery()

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
                    # 保持全屏的字体大小和颜色不变，仅显示特效闪烁
                    original_fullscreen_foreground = self.fullscreen_display_label.cget("foreground")
                    if hasattr(self, '_fullscreen_font') and hasattr(self, '_fullscreen_color'):
                        self.fullscreen_display_label.config(
                            foreground="#3498db"  # 只改变颜色，保持字体一致
                        )
            
            # 定义动画函数
            def restore_after_delay():
                # 延迟后恢复原样
                self.roll_display_label.config(
                    foreground=original_fg,
                    font=original_font
                )
                
                # 如果在全屏模式下，也恢复全屏窗口
                if hasattr(self, 'fullscreen_window') and self.fullscreen_window and hasattr(self, '_fullscreen_mode') and self._fullscreen_mode == "roll":
                    if hasattr(self, 'fullscreen_display_label'):
                        # 恢复原来的全屏字体和颜色
                        if hasattr(self, '_fullscreen_font') and hasattr(self, '_fullscreen_color'):
                            self.fullscreen_display_label.config(
                                foreground=self._fullscreen_color
                            )
                        else:
                            self.fullscreen_display_label.config(
                                foreground="#000000"
                            )
            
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
        self.center_window(video_window)
        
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
        video_dialog.geometry("800x600")
        video_dialog.minsize(800, 600)
        video_dialog.resizable(True, True)
        video_dialog.transient(self.root)  # 设置为模态对话框
        video_dialog.grab_set()  # 阻止与其他窗口交互
        
        # 居中显示
        self.center_window(video_dialog)
        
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
        """进入全屏模式，创建独立窗口显示抽奖/点名/购房抽签区域"""
        # 如果已经有全屏窗口，先销毁
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
            self.fullscreen_window.destroy()
            
        # 获取当前选中的标签页
        if hasattr(self, 'tab_control'):
            current_tab = self.tab_control.select()
            if current_tab == str(self.roll_tab):
                self._fullscreen_mode = "roll"
                self.logger.info("全屏模式为点名模式")
            elif current_tab == str(self.house_tab):
                self._fullscreen_mode = "house"
                self.logger.info("全屏模式为购房抽签模式")
            else:
                self._fullscreen_mode = "lottery"
                self.logger.info("全屏模式为抽奖模式")
        else:
            self._fullscreen_mode = "lottery"  # 默认为抽奖模式
        
        # 创建新的全屏窗口
        self.fullscreen_window = tk.Toplevel(self.root)
        self.fullscreen_window.title("全屏显示")
        
        # 设置全屏
        self.fullscreen_window.attributes('-fullscreen', True)
        
        # 强制确保ESC键事件被捕获，通过绑定到顶层窗口及所有可以获得焦点的子控件
        def exit_fullscreen_handler(event):
            self.exit_fullscreen()
            return "break"  # 阻止事件传播
        
        # 绑定Escape键和F11键退出全屏
        self.fullscreen_window.bind("<Escape>", exit_fullscreen_handler)
        self.fullscreen_window.bind("<F11>", exit_fullscreen_handler)
        self.fullscreen_window.protocol("WM_DELETE_WINDOW", self.exit_fullscreen)
        
        # 确保窗口总是置顶
        self.fullscreen_window.attributes('-topmost', True)
        
        # 创建主框架
        main_frame = ttk.Frame(self.fullscreen_window, padding=30)
        main_frame.pack(fill=tk.BOTH, expand=True)
        self.fs_main_frame = main_frame  # 存储主框架的引用
        
        # 创建标题和关闭按钮区域
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 创建标题
        if hasattr(self, '_fullscreen_mode'):
            if self._fullscreen_mode == "roll":
                title_text = "随机点名"
            elif self._fullscreen_mode == "house":
                title_text = "购房摇号"
            else:
                title_text = "抽奖活动"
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
        
        # 设置背景大小为屏幕的80%宽度和70%高度，更大一些
        display_width = int(screen_width * 0.8)
        display_height = int(screen_height * 0.7)
        
        # 检查当前主题是否为深色
        is_dark_theme = False
        if BOOTSTRAP_AVAILABLE and hasattr(self, 'settings'):
            theme = self.settings.get("theme", "")
            is_dark_theme = theme in ["darkly", "superhero", "vapor", "cyborg", "solar"]
        
        # 根据主题选择合适的样式
        if BOOTSTRAP_AVAILABLE:
            if is_dark_theme:
                display_bg = ttk.Frame(
                    display_frame, 
                    style="dark.TFrame", 
                    padding=30,
                    width=display_width,
                    height=display_height
                )
            else:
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
        
        display_bg.pack(fill=tk.BOTH, expand=True, padx=(screen_width-display_width)//2)
        # 阻止自动大小调整
        display_bg.pack_propagate(False)
        
        # 统一的显示字体和颜色 - 根据主题设置合适的颜色
        display_font = ("Microsoft YaHei UI", 72, "bold")
        # 深色主题用白色文字，浅色主题用蓝色文字
        display_color = "#FFFFFF" if is_dark_theme else "#1E88E5"
        
        # 显示标签 - 使用成员变量保存引用
        if self._fullscreen_mode == "lottery":
            display_text = self.lottery_display_label.cget("text") if hasattr(self, "lottery_display_label") else "准备就绪"
        elif self._fullscreen_mode == "roll":
            display_text = self.roll_display_label.cget("text") if hasattr(self, "roll_display_label") else "准备就绪"
        elif self._fullscreen_mode == "house":
            display_text = self.house_display_label.cget("text") if hasattr(self, "house_display_label") else "准备开始购房摇号"
        else:
            display_text = "准备就绪"
            
        self.fullscreen_display_label = ttk.Label(
            display_bg,
            text=display_text,
            font=display_font,
            foreground=display_color,
            wraplength=int(display_width * 0.85),  # 设置文本自动换行，宽度为display_width的85%
            justify="center",
            anchor="center"
        )
        self.fullscreen_display_label.pack(fill=tk.BOTH, expand=True, pady=50)
        
        # 创建按钮区域
        btn_frame = ttk.Frame(main_frame, padding=10)
        btn_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 设置统一的按钮大小和样式
        btn_width = 20
        btn_padding = 15
        
        # 根据当前模式添加按钮
        if hasattr(self, "_fullscreen_mode"):
            if self._fullscreen_mode == "roll":
                # 点名模式
                if BOOTSTRAP_AVAILABLE:
                    roll_btn = ttk.Button(
                        btn_frame,
                        text="开始点名",
                        command=self.start_roll,
                        bootstyle="info",
                        width=btn_width,
                        padding=btn_padding
                    )
                    stop_btn = ttk.Button(
                        btn_frame,
                        text="停止",
                        command=self.stop_manual_drawing,
                        bootstyle="danger",
                        width=btn_width,
                        padding=btn_padding,
                        state=tk.DISABLED if not self.is_drawing else tk.NORMAL
                    )
                    reset_btn = ttk.Button(
                        btn_frame,
                        text="重置",
                        command=self.reset_roll,
                        bootstyle="warning",
                        width=btn_width,
                        padding=btn_padding
                    )
                else:
                    roll_btn = ttk.Button(
                        btn_frame,
                        text="开始点名",
                        command=self.start_roll,
                        width=btn_width
                    )
                    stop_btn = ttk.Button(
                        btn_frame,
                        text="停止",
                        command=self.stop_manual_drawing,
                        width=btn_width,
                        state=tk.DISABLED if not self.is_drawing else tk.NORMAL
                    )
                    reset_btn = ttk.Button(
                        btn_frame,
                        text="重置",
                        command=self.reset_roll,
                        width=btn_width
                    )
                    
                roll_btn.pack(side=tk.LEFT, padx=20, expand=True)
                stop_btn.pack(side=tk.LEFT, padx=20, expand=True)
                reset_btn.pack(side=tk.RIGHT, padx=20, expand=True)
                
                # 保存全屏按钮引用以便更新状态
                self.fs_roll_button = roll_btn
                self.fs_stop_button = stop_btn
            elif self._fullscreen_mode == "house":
                # 购房抽签模式
                if BOOTSTRAP_AVAILABLE:
                    house_btn = ttk.Button(
                        btn_frame,
                        text="开始购房抽签",
                        command=self.start_house_lottery_fullscreen,
                        bootstyle="success",
                        width=btn_width,
                        padding=btn_padding
                    )
                    stop_btn = ttk.Button(
                        btn_frame,
                        text="停止",
                        command=self.stop_manual_drawing,
                        bootstyle="danger",
                        width=btn_width,
                        padding=btn_padding,
                        state=tk.DISABLED if not self.is_drawing else tk.NORMAL
                    )
                    reset_btn = ttk.Button(
                        btn_frame,
                        text="重置",
                        command=self.reset_house_lottery,
                        bootstyle="warning",
                        width=btn_width,
                        padding=btn_padding
                    )
                else:
                    house_btn = ttk.Button(
                        btn_frame,
                        text="开始购房抽签",
                        command=self.start_house_lottery_fullscreen,
                        width=btn_width
                    )
                    stop_btn = ttk.Button(
                        btn_frame,
                        text="停止",
                        command=self.stop_manual_drawing,
                        width=btn_width,
                        state=tk.DISABLED if not self.is_drawing else tk.NORMAL
                    )
                    reset_btn = ttk.Button(
                        btn_frame,
                        text="重置",
                        command=self.reset_house_lottery,
                        width=btn_width
                    )
                    
                house_btn.pack(side=tk.LEFT, padx=20, expand=True)
                stop_btn.pack(side=tk.LEFT, padx=20, expand=True)
                reset_btn.pack(side=tk.RIGHT, padx=20, expand=True)
                
                # 保存全屏按钮引用以便更新状态
                self.fs_house_button = house_btn
                self.fs_stop_button = stop_btn
            else:
                # 抽奖模式
                if BOOTSTRAP_AVAILABLE:
                    lottery_btn = ttk.Button(
                        btn_frame,
                        text="开始抽奖",
                        command=self.start_lottery_fullscreen,
                        bootstyle="success",
                        width=btn_width,
                        padding=btn_padding
                    )
                    stop_btn = ttk.Button(
                        btn_frame,
                        text="停止",
                        command=self.stop_manual_drawing,
                        bootstyle="danger",
                        width=btn_width,
                        padding=btn_padding,
                        state=tk.DISABLED if not self.is_drawing else tk.NORMAL
                    )
                    reset_btn = ttk.Button(
                        btn_frame,
                        text="重置",
                        command=self.reset_lottery,
                        bootstyle="warning",
                        width=btn_width,
                        padding=btn_padding
                    )
                else:
                    lottery_btn = ttk.Button(
                        btn_frame,
                        text="开始抽奖",
                        command=self.start_lottery_fullscreen,
                        width=btn_width
                    )
                    stop_btn = ttk.Button(
                        btn_frame,
                        text="停止",
                        command=self.stop_manual_drawing,
                        width=btn_width,
                        state=tk.DISABLED if not self.is_drawing else tk.NORMAL
                    )
                    reset_btn = ttk.Button(
                        btn_frame,
                        text="重置",
                        command=self.reset_lottery,
                        width=btn_width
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
        mode_text = "点名" if self._fullscreen_mode == "roll" else ("购房摇号" if self._fullscreen_mode == "house" else "抽奖")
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
        
        # 保存当前字体和颜色设置，确保所有动画过程中保持一致
        self._fullscreen_font = display_font
        self._fullscreen_color = display_color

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
        # 如果已经在抽奖中，不做任何事情
        if self.is_drawing:
            return
        
        # 启动抽奖功能 - 直接调用主抽奖方法
        self.start_lottery()
        
        # 更新全屏模式下的按钮状态
        if hasattr(self, 'fs_lottery_button'):
            self.fs_lottery_button.configure(state=tk.DISABLED)
        if hasattr(self, 'fs_stop_button'):
            self.fs_stop_button.configure(state=tk.NORMAL)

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
            {"name": "一等奖", "id": "P001", "description": "豪华大礼包", "count": 1, "image": ""},
            {"name": "二等奖", "id": "P002", "description": "精美礼品", "count": 3, "image": ""},
            {"name": "三等奖", "id": "P003", "description": "纪念奖品", "count": 5, "image": ""}
        ]
        
        # 提示用户确认
        if not messagebox.askyesno("确认", "确定要导入示例奖品数据吗？"):
            return
            
        # 导入奖品
        count = 0
        for item in demo_prizes:
            # 创建奖品对象
            prize = Prize.from_dict(item)
            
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
        """播放音乐"""
        if not hasattr(self, 'music_files') or not self.music_files:
            self.load_music_files()
            if not self.music_files:
                if not from_lottery:
                    messagebox.showwarning("提示", "没有找到音乐文件，请先添加音乐")
                    self.manage_music()
                else:
                    # 从抽奖/点名调用时，不打开音乐管理对话框，只显示状态信息
                    if hasattr(self, 'music_status_var'):
                        self.music_status_var.set("音乐: 无可用音乐")
                return
        
        if not hasattr(self, 'current_music_index'):
            self.current_music_index = 0
        
        if not hasattr(self, 'current_music'):
            self.current_music = self.music_files[self.current_music_index]
        
        try:
            if not hasattr(self, 'pygame_mixer_init'):
                pygame.mixer.init()
                self.pygame_mixer_init = True
            
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
            
            pygame.mixer.music.load(self.current_music)
            pygame.mixer.music.play(-1 if from_lottery else 0)  # -1表示循环播放
            self.is_music_playing = True
            
            # 更新按钮状态
            if hasattr(self, 'music_btn'):
                self.music_btn.configure(state=tk.DISABLED)
            if hasattr(self, 'stop_music_btn'):
                self.stop_music_btn.configure(state=tk.NORMAL)
            
            # 更新音乐状态显示
            if hasattr(self, 'music_status_var'):
                music_name = os.path.basename(self.current_music)
                self.music_status_var.set(f"音乐: {music_name}")
            
        except Exception as e:
            messagebox.showerror("错误", f"播放音乐时出错：{str(e)}")
            self.stop_music()
    
    def stop_music(self) -> None:
        """停止播放音乐"""
        try:
            if hasattr(self, 'pygame_mixer_init') and pygame.mixer.get_init():
                pygame.mixer.music.stop()
            self.is_music_playing = False
            
            # 更新按钮状态
            if hasattr(self, 'music_btn'):
                self.music_btn.configure(state=tk.NORMAL)
            if hasattr(self, 'stop_music_btn'):
                self.stop_music_btn.configure(state=tk.DISABLED)
            
            # 更新音乐状态显示
            if hasattr(self, 'music_status_var'):
                self.music_status_var.set("音乐: 未播放")
                
        except Exception as e:
            messagebox.showerror("错误", f"停止音乐时出错：{str(e)}")
    
    def play_next_music(self) -> None:
        """播放下一首音乐"""
        if not hasattr(self, 'music_files') or not self.music_files:
            return
        
        if not hasattr(self, 'current_music_index'):
            self.current_music_index = 0
        else:
            self.current_music_index = (self.current_music_index + 1) % len(self.music_files)
        
        self.current_music = self.music_files[self.current_music_index]
        was_playing = self.is_music_playing
        self.stop_music()
        if was_playing:
            self.play_music()
    
    def play_prev_music(self) -> None:
        """播放上一首音乐"""
        if not hasattr(self, 'music_files') or not self.music_files:
            return
        
        if not hasattr(self, 'current_music_index'):
            self.current_music_index = 0
        else:
            self.current_music_index = (self.current_music_index - 1) % len(self.music_files)
        
        self.current_music = self.music_files[self.current_music_index]
        was_playing = self.is_music_playing
        self.stop_music()
        if was_playing:
            self.play_music()
    
    def load_music_files(self) -> None:
        """加载音乐文件列表"""
        if not hasattr(self, 'music_files'):
            self.music_files = []
        
        music_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")
        if not os.path.exists(music_dir):
            os.makedirs(music_dir)
        
        # 支持的音乐文件格式
        music_extensions = ('.mp3', '.wav', '.ogg')
        
        # 获取所有音乐文件
        self.music_files = [
            os.path.join(music_dir, f) 
            for f in os.listdir(music_dir) 
            if f.lower().endswith(music_extensions)
        ]
        
        # 按文件名排序
        self.music_files.sort()
    
    def manage_music(self) -> None:
        """管理音乐文件"""
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("音乐管理")
        dialog.geometry("600x400")
        self.center_window(dialog)
        
        # 创建主框架
        main_frame = ttk.Frame(dialog, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建列表框和滚动条
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.music_listbox = tk.Listbox(
            list_frame,
            selectmode=tk.SINGLE,
            yscrollcommand=scrollbar.set
        )
        self.music_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar.config(command=self.music_listbox.yview)
        
        # 刷新音乐列表
        self.load_music_files()
        for music_file in self.music_files:
            self.music_listbox.insert(tk.END, os.path.basename(music_file))
        
        # 创建按钮框架
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 添加按钮
        add_btn = ttk.Button(
            btn_frame,
            text="添加",
            command=self.add_music,
            width=10
        )
        add_btn.pack(side=tk.LEFT, padx=5)
        
        remove_btn = ttk.Button(
            btn_frame,
            text="删除",
            command=self.remove_music,
            width=10
        )
        remove_btn.pack(side=tk.LEFT, padx=5)
        
        preview_btn = ttk.Button(
            btn_frame,
            text="试听",
            command=self.preview_music,
            width=10
        )
        preview_btn.pack(side=tk.LEFT, padx=5)
        
        # 添加确定按钮
        confirm_btn = ttk.Button(
            main_frame,
            text="确定",
            command=lambda: self.confirm_music(dialog),
            width=10
        )
        confirm_btn.pack(side=tk.RIGHT)
        
        # 绑定关闭事件
        dialog.protocol("WM_DELETE_WINDOW", lambda: self.on_dialog_close(dialog))
        
        # 设置模态
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.focus_set()
        
    def add_music(self) -> None:
        """添加音乐文件"""
        file_types = [
            ("音乐文件", "*.mp3;*.wav;*.ogg"),
            ("MP3文件", "*.mp3"),
            ("WAV文件", "*.wav"),
            ("OGG文件", "*.ogg"),
            ("所有文件", "*.*")
        ]
        
        files = filedialog.askopenfilenames(
            title="选择音乐文件",
            filetypes=file_types
        )
        
        if files:
            music_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")
            if not os.path.exists(music_dir):
                os.makedirs(music_dir)
            
            for file in files:
                # 复制文件到music目录
                dest = os.path.join(music_dir, os.path.basename(file))
                try:
                    shutil.copy2(file, dest)
                    self.music_listbox.insert(tk.END, os.path.basename(file))
                except Exception as e:
                    messagebox.showerror("错误", f"添加音乐文件时出错：{str(e)}")
            
            # 重新加载音乐文件列表
            self.load_music_files()
    
    def remove_music(self) -> None:
        """删除音乐文件"""
        selection = self.music_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请先选择要删除的音乐文件")
            return
        
        file_name = self.music_listbox.get(selection[0])
        music_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")
        file_path = os.path.join(music_dir, file_name)
        
        try:
            os.remove(file_path)
            self.music_listbox.delete(selection[0])
            
            # 重新加载音乐文件列表
            self.load_music_files()
            
            # 如果删除的是当前播放的音乐，则停止播放
            if hasattr(self, 'current_music') and self.current_music == file_path:
                self.stop_music()
                
        except Exception as e:
            messagebox.showerror("错误", f"删除音乐文件时出错：{str(e)}")
    
    def preview_music(self) -> None:
        """试听音乐"""
        selection = self.music_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请先选择要试听的音乐文件")
            return
        
        file_name = self.music_listbox.get(selection[0])
        music_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")
        file_path = os.path.join(music_dir, file_name)
        
        # 保存当前播放状态
        was_playing = False
        current_music = None
        if hasattr(self, 'is_music_playing'):
            was_playing = self.is_music_playing
            current_music = self.current_music
        
        # 停止当前播放
        self.stop_music()
        
        # 播放选中的音乐
        self.current_music = file_path
        self.play_music()
        
        # 保存状态用于恢复
        self.preview_state = {
            'was_playing': was_playing,
            'current_music': current_music
        }
    
    def confirm_music(self, dialog) -> None:
        """确认音乐管理"""
        # 如果在试听，则停止
        if hasattr(self, 'preview_state'):
            self.stop_music()
            # 恢复之前的播放状态
            if self.preview_state['was_playing']:
                self.current_music = self.preview_state['current_music']
                self.play_music()
            delattr(self, 'preview_state')
        
        dialog.destroy()
    
    def on_dialog_close(self, dialog) -> None:
        """对话框关闭事件处理"""
        # 如果只是在试听，不是正式播放，则停止音乐
        if hasattr(self, 'preview_state'):
            self.stop_music()
            # 恢复之前的播放状态
            if self.preview_state['was_playing']:
                self.current_music = self.preview_state['current_music']
                self.play_music()
            delattr(self, 'preview_state')
        
        dialog.destroy()
    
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
        # dialog.geometry("900x800")  # 进一步增大窗口尺寸
        dialog.minsize(900, 800)  # 设置最小尺寸
        dialog.resizable(True, True)
        
        # 设置模态
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        self.center_window(dialog)
        
        # 创建滚动文本区域
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建文本区域
        text_area = tk.Text(
            frame,
            wrap=tk.WORD,
            font=("Microsoft YaHei UI", 12),
            padx=20,
            pady=20
        )
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(frame, command=text_area.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_area.configure(yscrollcommand=scrollbar.set)
        text_area.pack(fill=tk.BOTH, expand=True)
        
        # 添加帮助文本
        text_area.insert(tk.END, help_text)
        
        # 设置只读
        text_area.configure(state=tk.DISABLED)
        
        # 添加关闭按钮
        btn_frame = ttk.Frame(dialog, padding=10)
        btn_frame.pack(fill=tk.X, pady=(0, 20))
        
        close_btn = ttk.Button(
            btn_frame,
            text="关闭",
            command=dialog.destroy,
            padding=10,
            width=15
        )
        close_btn.pack(side=tk.RIGHT, padx=20, pady=10)

    def show_about(self) -> None:
        """显示关于信息"""
        about_text = f"""
幸运抽奖系统

版本: {self.settings.get('version', '1.0.0')}
开发者: 心飞为你飞
技术支持: 747011882@qq.com

功能特点:
- 支持多种奖项设置
- 丰富的动画和音效
- 数据导入导出
- Web远程访问
- 响应式界面设计

感谢使用本软件!
        """
        
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("关于")
        dialog.geometry("500x600")
        dialog.resizable(True, True)
        
        # 设置模态
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        self.center_window(dialog)
        
        # 创建主框架
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # 添加图标
        if hasattr(self, 'app_icon'):
            icon_label = ttk.Label(frame)
            icon_label.pack(pady=(0, 20))
            icon_label.configure(image=self.app_icon)
        
        # 添加关于文本
        text = tk.Text(
            frame, 
            wrap=tk.WORD, 
            width=40, 
            height=12,
            font=("Microsoft YaHei UI", 11),
            padx=15,
            pady=15
        )
        text.pack(fill=tk.BOTH, expand=True)
        text.insert(tk.END, about_text)
        text.configure(state=tk.DISABLED)  # 设为只读
        
        # 添加按钮
        btn_frame = ttk.Frame(dialog, padding=10)
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        
        close_btn = ttk.Button(
            btn_frame,
            text="关闭",
            command=dialog.destroy,
            padding=10,
            width=15
        )
        close_btn.pack(side=tk.RIGHT, padx=10)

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
                    # 保持全屏的字体不变，只改变颜色
                    original_fullscreen_foreground = self.fullscreen_display_label.cget("foreground")
                    if hasattr(self, '_fullscreen_font'):
                        self.fullscreen_display_label.config(
                            foreground="#e74c3c"  # 红色
                        )
                    else:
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
                        # 恢复到保存的全屏设置
                        if hasattr(self, '_fullscreen_font') and hasattr(self, '_fullscreen_color'):
                            self.fullscreen_display_label.config(
                                foreground=self._fullscreen_color
                            )
                        else:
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
        # 检查参与者列表
        if not self.engine.participants:
            messagebox.showinfo("提示", "请先添加参与者")
            self.show_participants_frame()
            return
            
        # 如果已在点名，则停止
        if self.is_drawing:
            self.stop_roll()
            return
            
        # 设置点名状态
        self.is_drawing = True
        self.roll_button.config(text="停止")
        
        # 播放音乐
        self.play_music()
        
        # 开始动画
        self.animate_roll()
        
    def create_results_section(self) -> None:
        """创建结果展示区域
        注意: 该方法保留用于兼容，实际抽奖结果展示已移至抽奖标签页内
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
            # 创建抽奖结果（确保时间戳是datetime对象而不是字符串）
            timestamp = datetime.now()
            result = DrawResult(
                prize=prize,
                winner=current_participant,
                timestamp=timestamp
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
            try:
                self.data_manager.save_participants(self.engine.participants)
                self.data_manager.save_prizes(self.engine.prizes)
                self.data_manager.save_results(self.engine.results)
            except Exception as e:
                self.logger.error(f"保存抽奖结果失败: {e}")
                messagebox.showwarning("警告", f"保存抽奖结果时出错: {e}")
            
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

    def create_toolbar(self):
        """创建工具栏"""
        # 创建工具栏
        self.toolbar_frame = ttk.Frame(self.root)
        self.toolbar_frame.pack(fill=tk.X, padx=5, pady=2)
        
        # 添加音乐控制区域
        self.music_control_frame = ttk.Frame(self.toolbar_frame)
        self.music_control_frame.pack(side=tk.RIGHT, padx=5)
        
        # 添加音乐状态标签
        self.music_status_var = tk.StringVar(value="音乐: 未播放")
        self.music_status_label = ttk.Label(
            self.music_control_frame,
            textvariable=self.music_status_var,
            foreground="#666666"
        )
        self.music_status_label.pack(side=tk.LEFT, padx=(0, 5))
        
        # 添加上一首按钮
        self.prev_music_btn = ttk.Button(
            self.music_control_frame, 
            text="上一首", 
            command=self.play_prev_music,
            width=6
        )
        self.prev_music_btn.pack(side=tk.LEFT, padx=2)
        
        # 添加播放/停止音乐按钮
        self.music_btn = ttk.Button(
            self.music_control_frame, 
            text="播放音乐", 
            command=lambda: self.play_music(from_lottery=False),
            width=8
        )
        self.music_btn.pack(side=tk.LEFT, padx=2)
        
        # 添加停止音乐按钮
        self.stop_music_btn = ttk.Button(
            self.music_control_frame, 
            text="停止", 
            command=self.stop_music,
            width=6,
            state=tk.DISABLED
        )
        self.stop_music_btn.pack(side=tk.LEFT, padx=2)
        
        # 添加下一首按钮
        self.next_music_btn = ttk.Button(
            self.music_control_frame, 
            text="下一首", 
            command=self.play_next_music,
            width=6
        )
        self.next_music_btn.pack(side=tk.LEFT, padx=2)
        
        # 添加全屏按钮
        self.toolbar_fullscreen_btn = ttk.Button(
            self.music_control_frame, 
            text="全屏 (F11)", 
            command=self.toggle_fullscreen,
            width=10
        )
        self.toolbar_fullscreen_btn.pack(side=tk.LEFT, padx=2)

    def start_house_lottery(self) -> None:
        """开始购房抽取"""
        if not self.engine.buyers:
            messagebox.showinfo("提示", "请先添加购房者信息")
            self.show_house_buyers_frame()
            return
            
        if not self.engine.houses:
            messagebox.showinfo("提示", "请先添加房源信息")
            self.show_houses_frame()
            return
            
        waiting_buyers = self.engine.get_waiting_buyers()
        if not waiting_buyers:
            messagebox.showinfo("提示", "所有购房者都已选房")
            return
            
        available_houses = self.engine.get_available_houses()
        if not available_houses:
            messagebox.showinfo("提示", "所有房源都已被选")
            return
            
        # 如果已在抽签，则停止
        if self.is_drawing:
            self.stop_house_lottery()
            return
            
        # 设置抽签状态
        self.is_drawing = True
        self.house_lottery_btn.config(text="停止")
        
        # 播放音乐
        self.play_music()
        
        # 开始动画
        self.animate_house_lottery()
        
    def reset_house_lottery(self) -> None:
        """重置购房抽取状态"""
        # 确认重置
        if not messagebox.askyesno("确认", "确定要重置购房抽取状态吗？"):
            return
            
        # 更新显示文本
        self.house_display_label.config(text="准备就绪")
        
        # 如果在全屏模式下，同时更新全屏窗口
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window and hasattr(self, 'fullscreen_display_label'):
            self.fullscreen_display_label.config(text="准备就绪")

    def center_window(self, window) -> None:
        """使窗口居中显示
        
        Args:
            window: 要居中显示的窗口
        """
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f"+{x}+{y}")

    def copy_to_clipboard(self, text):
        """复制文本到剪贴板
        
        Args:
            text: 要复制的文本
        """
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("提示", "已复制到剪贴板")

    def _do_activate(self, license_key, dialog):
        """执行激活过程
        
        Args:
            license_key: 激活码
            dialog: 激活对话框
        """
        if not license_key:
            messagebox.showerror("错误", "请输入激活码")
            return
            
        # 尝试激活
        result = self.license_manager.activate(license_key)
        
        if result:
            messagebox.showinfo("激活成功", "软件已成功激活，感谢您的支持！")
            dialog.destroy()
            # 更新状态栏
            self.update_status_info()
        else:
            messagebox.showerror("激活失败", "激活码无效或已过期，请检查后重试。")

    def purchase_license(self) -> None:
        """显示购买激活码信息"""
        license_text = """
感谢您使用幸运抽奖系统!

本软件为免费试用版，部分高级功能需要激活码才能使用。
购买激活码可以解锁以下功能:

- 无限制的参与者数量
- 自定义动画和特效
- Web服务远程访问
- 数据导出为Excel格式
- 全屏抽奖/点名模式
- 优先技术支持

如需购买激活码，请联系:
电话: 17671787093
邮箱: 747011882@qq.com
网站: https://www.gitee.com/itxinfei/

价格: ¥99/永久授权
        """
        
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("购买激活码")
        dialog.geometry("550x650")
        dialog.minsize(500, 400)
        dialog.resizable(True, True)
        
        # 设置模态
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        self.center_window(dialog)
        
        # 创建框架
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建文本区
        text_area = tk.Text(
            frame, 
            wrap=tk.WORD, 
            font=("Microsoft YaHei UI", 11),
            padx=15, 
            pady=15
        )
        text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=text_area.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_area.config(yscrollcommand=scrollbar.set)
        
        # 插入文本
        text_area.insert("1.0", license_text)
        text_area.config(state=tk.DISABLED)  # 设为只读
        
        # 按钮框架
        btn_frame = ttk.Frame(dialog, padding=10)
        btn_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 添加按钮
        def open_website():
            # 打开购买网站
            webbrowser.open("https://www.gitee.com/itxinfei/")
            
        website_btn = ttk.Button(
            btn_frame, 
            text="访问购买网站", 
            command=open_website,
            padding=10
        )
        website_btn.pack(side=tk.LEFT, padx=10)
        
        close_btn = ttk.Button(
            btn_frame, 
            text="关闭", 
            command=dialog.destroy,
            padding=10
        )
        close_btn.pack(side=tk.RIGHT, padx=10)
        
    def activate_license(self) -> None:
        """显示激活软件对话框"""
        # 创建对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("激活软件")
        dialog.geometry("400x300")
        dialog.minsize(400, 200)
        dialog.resizable(True, True)
        
        # 设置模态
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        self.center_window(dialog)
        
        # 创建框架
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # 添加说明标签
        ttk.Label(
            frame,
            text="请输入您的激活码:",
            font=("Microsoft YaHei UI", 11)
        ).pack(pady=(0, 10))
        
        # 添加激活码输入框
        license_var = tk.StringVar()
        license_entry = ttk.Entry(
            frame,
            textvariable=license_var,
            width=40,
            font=("Microsoft YaHei UI", 11)
        )
        license_entry.pack(pady=10, ipady=3)
        license_entry.focus()
        
        # 按钮框架
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(20, 0))
        
        # 添加按钮
        activate_btn = ttk.Button(
            btn_frame,
            text="激活",
            command=lambda: self._do_activate(license_var.get(), dialog),
            padding=10
        )
        activate_btn.pack(side=tk.LEFT, padx=10)
        
        close_btn = ttk.Button(
            btn_frame,
            text="取消",
            command=dialog.destroy,
            padding=10
        )
        close_btn.pack(side=tk.RIGHT, padx=10)
        
        # 绑定回车键
        dialog.bind("<Return>", lambda event: self._do_activate(license_var.get(), dialog))

    # 添加start_house_lottery_fullscreen方法
    def start_house_lottery_fullscreen(self) -> None:
        """在全屏模式下启动购房抽签功能"""
        # 如果已经在抽签中，不做任何事情
        if self.is_drawing:
            return
    
        # 启动购房抽签功能 - 直接调用主方法
        self.start_house_lottery()
    
        # 更新全屏模式下的按钮状态
        if hasattr(self, 'fs_lottery_button'):
            self.fs_lottery_button.configure(state=tk.DISABLED)
        if hasattr(self, 'fs_stop_button'):
            self.fs_stop_button.configure(state=tk.NORMAL)

    def start_house_fullscreen(self) -> None:
        """在全屏模式下启动购房抽签功能"""
        self._fullscreen_mode = "house"
        self.enter_fullscreen()

    def stop_house_lottery(self) -> None:
        """停止购房抽签并确定结果"""
        if not self.is_drawing:
            return
            
        # 停止动画
        self.is_drawing = False
        self.update_buttons_state()
        
        # 停止音乐
        self.stop_music()
        
        # 获取当前显示的结果
        if not hasattr(self, "house_display_label"):
            return
            
        display_text = self.house_display_label.cget("text")
        if not display_text:
            return
            
        # 解析显示文本
        lines = display_text.split("\n")
        if len(lines) < 6:
            return
            
        buyer_name = lines[0].split(": ")[1]
        buyer_id = lines[1].split(": ")[1]
        house_name = lines[2].split(": ")[1]
        
        # 查找对应的购房者和房源
        buyer = None
        for b in self.engine.buyers:
            if b.id_card == buyer_id:
                buyer = b
                break
                
        house = None
        for h in self.engine.houses:
            if h.full_name == house_name:
                house = h
                break
                
        if not buyer or not house:
            messagebox.showerror("错误", "无法找到对应的购房者或房源")
            return
            
        # 更新状态
        buyer.status = "已选房"
        house.status = "已售"
        
        # 创建抽签结果
        result = HouseLotteryResult(
            buyer=buyer,
            house=house,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        # 添加到结果列表
        self.engine.house_results.append(result)
        
        # 保存数据
        self.data_manager.save_houses(self.engine.houses)
        self.data_manager.save_buyers(self.engine.buyers)
        self.data_manager.save_house_results(self.engine.house_results)
        
        # 显示中奖效果
        self.show_win_effect()
        
        # 播放中奖音效
        self.play_win_sound()
        
        # 更新显示
        result_text = f"恭喜!\n\n"
        result_text += f"购房者: {buyer.name}\n"
        result_text += f"身份证: {buyer.id_card}\n"
        result_text += f"成功选中房源:\n"
        result_text += f"{house.full_name}\n"
        result_text += f"面积: {house.area}㎡\n"
        result_text += f"总价: {house.total_price}万元"
        
        if hasattr(self, "house_display_label"):
            self.house_display_label.configure(text=result_text)
        
        # 更新全屏显示
        if hasattr(self, "fullscreen_display_label"):
            self.fullscreen_display_label.configure(text=result_text)
            
        # 显示提示
        messagebox.showinfo("抽签结果", f"购房者 {buyer.name} 成功选中房源 {house.full_name}")
        
    def update_buttons_state(self) -> None:
        """更新按钮状态"""
        # 更新抽奖按钮状态
        if hasattr(self, 'lottery_button'):
            self.lottery_button.configure(state=tk.NORMAL if not self.is_drawing else tk.DISABLED)
        if hasattr(self, 'stop_button'):
            self.stop_button.configure(state=tk.DISABLED if not self.is_drawing else tk.NORMAL)
            
        # 更新点名按钮状态
        if hasattr(self, 'roll_button'):
            self.roll_button.configure(state=tk.NORMAL if not self.is_drawing else tk.DISABLED)
        if hasattr(self, 'stop_roll_button'):
            self.stop_roll_button.configure(state=tk.DISABLED if not self.is_drawing else tk.NORMAL)
            
        # 更新购房抽签按钮状态
        if hasattr(self, 'start_house_button'):
            self.start_house_button.configure(state=tk.NORMAL if not self.is_drawing else tk.DISABLED)
        if hasattr(self, 'stop_house_button'):
            self.stop_house_button.configure(state=tk.DISABLED if not self.is_drawing else tk.NORMAL)
            
        # 更新全屏按钮状态
        if hasattr(self, 'fs_lottery_button'):
            self.fs_lottery_button.configure(state=tk.NORMAL if not self.is_drawing else tk.DISABLED)
        if hasattr(self, 'fs_stop_button'):
            self.fs_stop_button.configure(state=tk.DISABLED if not self.is_drawing else tk.NORMAL)
        if hasattr(self, 'fs_roll_button'):
            self.fs_roll_button.configure(state=tk.NORMAL if not self.is_drawing else tk.DISABLED)
        if hasattr(self, 'fs_house_button'):
            self.fs_house_button.configure(state=tk.NORMAL if not self.is_drawing else tk.DISABLED)

    def animate_lottery(self, prize_obj: Prize) -> None:
        """
        抽奖动画
        
        Args:
            prize_obj: 奖品对象
        """
        if not self.is_drawing:
            self.stop_lottery()
            return
        
        # 获取随机参与者
        participant = self.engine.get_random_participant(
            self.settings.get("lottery", {}).get("allow_repeat", False)
        )
        
        if participant:
            if hasattr(self, "lottery_display_label"):
                self.lottery_display_label.configure(text=f"{participant.name} ({participant.department or ''})")
            
            # 更新界面
            self.root.update()
            
            # 继续动画
            animation_speed = 50  # 默认速度
            if hasattr(self, "animation_speed"):
                if hasattr(self.animation_speed, "get"):
                    animation_speed = int(self.animation_speed.get())
                elif isinstance(self.animation_speed, (int, float)):
                    animation_speed = int(self.animation_speed)
            
            self.root.after(animation_speed, lambda: self.animate_lottery(prize_obj))
        else:
            # 没有可用参与者，停止抽奖
            messagebox.showinfo("提示", "没有更多可用的参与者")
            self.stop_lottery()
            
    def animate_roll(self) -> None:
        """点名动画"""
        if not self.is_drawing:
            self.stop_roll()
            return
        
        # 获取随机参与者（允许重复）
        participant = self.engine.get_random_participant(True)
        
        if participant:
            if hasattr(self, "roll_display_label"):
                self.roll_display_label.configure(text=f"{participant.name} ({participant.department or ''})")
            
            # 更新界面
            self.root.update()
            
            # 继续动画
            animation_speed = 50  # 默认速度
            if hasattr(self, "animation_speed"):
                if hasattr(self.animation_speed, "get"):
                    animation_speed = int(self.animation_speed.get())
                elif isinstance(self.animation_speed, (int, float)):
                    animation_speed = int(self.animation_speed)
            
            self.root.after(animation_speed, self.animate_roll)
        else:
            # 没有可用参与者，停止点名
            messagebox.showinfo("提示", "没有参与者")
            self.stop_roll()
            
    def animate_house_lottery(self) -> None:
        """购房抽签动画"""
        if not self.is_drawing:
            self.stop_house_lottery()
            return
        
        # 获取随机购房者
        buyer = self.engine.get_random_buyer()
        
        if buyer:
            if hasattr(self, "house_display_label"):
                self.house_display_label.configure(text=f"{buyer.name} ({buyer.id or ''})")
            
            # 更新界面
            self.root.update()
            
            # 继续动画
            animation_speed = 50  # 默认速度
            if hasattr(self, "animation_speed"):
                if hasattr(self.animation_speed, "get"):
                    animation_speed = int(self.animation_speed.get())
                elif isinstance(self.animation_speed, (int, float)):
                    animation_speed = int(self.animation_speed)
            
            self.root.after(animation_speed, self.animate_house_lottery)
        else:
            # 没有可用购房者，停止抽签
            messagebox.showinfo("提示", "没有更多待选房的购房者")
            self.stop_house_lottery()
            
    def stop_lottery(self) -> None:
        """停止抽奖"""
        # 更改抽奖状态
        self.is_drawing = False
        
        if hasattr(self, "lottery_button"):
            self.lottery_button.config(text="开始抽奖")
        
        # 停止音乐
        self.stop_music()
        
        # 获取最终中奖者
        participant = self.engine.get_random_participant(
            self.settings.get("lottery", {}).get("allow_repeat", False)
        )
        
        if not participant:
            messagebox.showinfo("提示", "无法获取中奖者")
            return
        
        # 获取当前抽奖奖品    
        prize = None
        for p in self.engine.prizes:
            if p.remaining > 0:
                prize = p
                break
        
        if not prize:
            messagebox.showinfo("提示", "无法获取奖品信息")
            return
            
        # 执行抽奖
        winner, result = self.engine.draw(prize, self.settings.get("lottery", {}).get("allow_repeat", False))
        
        if winner and result:
            # 显示中奖信息
            if hasattr(self, "lottery_display_label"):
                self.lottery_display_label.configure(text=f"恭喜！{winner.name} 获得 {prize.name}！")
            
            messagebox.showinfo("恭喜", f"恭喜 {winner.name} 获得 {prize.name}！")
            
            # 更新结果表格
            self.refresh_results()
            
            # 更新状态信息
            self.update_status_info()
        else:
            messagebox.showinfo("提示", "抽奖失败，请重试")
            
    def stop_roll(self) -> None:
        """停止点名"""
        # 更改点名状态
        self.is_drawing = False
        
        if hasattr(self, "roll_button"):
            self.roll_button.config(text="开始点名")
        
        # 停止音乐
        self.stop_music()
        
        # 获取被点到的人
        if hasattr(self, "roll_display_label"):
            current_name = self.roll_display_label.cget("text")
            
            if current_name:
                # 添加到历史记录
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                department = ""
                
                # 查找部门
                for p in self.engine.participants:
                    if p.name == current_name:
                        department = p.department or ""
                        break
                
                # 如果存在roll_history_tree，添加记录
                if hasattr(self, "roll_history_tree"):
                    index = len(self.roll_history_tree.get_children()) + 1
                    self.roll_history_tree.insert("", 0, values=(
                        index,
                        timestamp,
                        current_name,
                        department,
                        ""  # ID字段可能为空
                    ))
                
                # 显示点名特效
                if hasattr(self, "show_roll_effect"):
                    self.show_roll_effect()
                    
    def stop_house_lottery(self) -> None:
        """停止购房抽签"""
        # 更改抽签状态
        self.is_drawing = False
        
        if hasattr(self, "house_lottery_button"):
            self.house_lottery_button.config(text="开始抽签")
        
        # 停止音乐
        self.stop_music()
        
        # 获取随机购房者和房源
        buyer = self.engine.get_random_buyer()
        house = self.engine.get_random_house()
        
        if buyer and house:
            # 执行抽签逻辑
            result = self.engine.house_draw(buyer, house)
            
            if result:
                # 显示抽签结果
                if hasattr(self, "house_display_label"):
                    self.house_display_label.configure(text=f"恭喜！{buyer.name} 选中 {house.name}！")
                
                messagebox.showinfo("抽签结果", f"恭喜 {buyer.name} 选中 {house.name}！")
                
                # 更新状态信息
                self.update_status_info()
            else:
                messagebox.showinfo("提示", "抽签失败，请重试")
        else:
            if not buyer:
                messagebox.showinfo("提示", "没有更多待选房的购房者")
            elif not house:
                messagebox.showinfo("提示", "没有可用房源")

    def show_participants_frame(self):
        """显示参与者管理区域"""
        if hasattr(self, 'tab_control'):
            # 如果有标签控件，则切换到参与者管理标签
            for index, tab in enumerate(self.tab_control.tabs()):
                if "参与者管理" in str(tab):
                    self.tab_control.select(index)
                    break
        
    def show_prizes_frame(self):
        """显示奖品管理区域"""
        if hasattr(self, 'tab_control'):
            # 如果有标签控件，则切换到奖品管理标签
            for index, tab in enumerate(self.tab_control.tabs()):
                if "奖品管理" in str(tab):
                    self.tab_control.select(index)
                    break
                    
    def show_house_buyers_frame(self):
        """显示购房者管理区域"""
        # 创建购房者管理对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("购房者管理")
        dialog.geometry("800x600")
        dialog.minsize(800, 600)
        dialog.resizable(True, True)
        
        # 设置模态
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        self.center_window(dialog)
        
        # 创建主框架
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建标题
        title_label = ttk.Label(
            main_frame,
            text="购房者管理",
            font=("Microsoft YaHei UI", 16, "bold"),
            anchor="center"
        )
        title_label.pack(pady=(0, 20))
        
        # 创建表格框架
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # 创建表格
        columns = ("编号", "姓名", "电话", "状态", "价格预期", "面积需求")
        buyers_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=15
        )
        
        # 设置列标题
        buyers_tree.heading("编号", text="编号")
        buyers_tree.heading("姓名", text="姓名")
        buyers_tree.heading("电话", text="电话")
        buyers_tree.heading("状态", text="状态")
        buyers_tree.heading("价格预期", text="价格预期(万)")
        buyers_tree.heading("面积需求", text="面积需求(㎡)")
        
        # 设置列宽
        buyers_tree.column("编号", width=100, anchor="center")
        buyers_tree.column("姓名", width=120, anchor="center")
        buyers_tree.column("电话", width=150, anchor="center")
        buyers_tree.column("状态", width=100, anchor="center")
        buyers_tree.column("价格预期", width=120, anchor="center")
        buyers_tree.column("面积需求", width=120, anchor="center")
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=buyers_tree.yview)
        buyers_tree.configure(yscrollcommand=scrollbar.set)
        
        # 放置表格和滚动条
        buyers_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 加载现有购房者数据
        for buyer in self.engine.buyers:
            buyers_tree.insert("", tk.END, values=(
                buyer.id,
                buyer.name,
                buyer.phone,
                buyer.status,
                buyer.max_price/10000 if hasattr(buyer, "max_price") else "",
                buyer.min_area if hasattr(buyer, "min_area") else ""
            ))
        
        # 创建按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=20)
        
        # 添加示例数据按钮
        def add_demo_buyers():
            demo_buyers = [
                {"id": "B001", "name": "陈一", "phone": "13800000001", "status": "待选房", "max_price": 1300000, "min_area": 85},
                {"id": "B002", "name": "林二", "phone": "13800000002", "status": "待选房", "max_price": 1700000, "min_area": 100},
                {"id": "B003", "name": "黄三", "phone": "13800000003", "status": "待选房", "max_price": 2000000, "min_area": 130},
                {"id": "B004", "name": "刘四", "phone": "13800000004", "status": "待选房", "max_price": 2500000, "min_area": 150},
                {"id": "B005", "name": "张五", "phone": "13800000005", "status": "待选房", "max_price": 1500000, "min_area": 80}
            ]
            
            # 确认添加
            if not messagebox.askyesno("确认", "确定要添加示例购房者数据吗？"):
                return
            
            try:
                # 清空表格
                for item in buyers_tree.get_children():
                    buyers_tree.delete(item)
                
                # 清空数据
                self.engine.buyers = []
                
                # 添加示例数据
                for item in demo_buyers:
                    buyer = HouseBuyer.from_dict(item)
                    self.engine.buyers.append(buyer)
                    
                    # 更新表格
                    buyers_tree.insert("", tk.END, values=(
                        buyer.id,
                        buyer.name,
                        buyer.phone,
                        buyer.status,
                        buyer.max_price/10000,
                        buyer.min_area
                    ))
                
                # 保存数据
                self.data_manager.save_buyers(self.engine.buyers)
                
                messagebox.showinfo("成功", f"已添加 {len(demo_buyers)} 个示例购房者")
                
            except Exception as e:
                messagebox.showerror("错误", f"添加示例数据失败: {e}")
        
        # 添加示例数据按钮
        ttk.Button(
            button_frame,
            text="添加示例数据",
            command=add_demo_buyers,
            padding=10
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        # 关闭按钮
        ttk.Button(
            button_frame,
            text="关闭",
            command=dialog.destroy,
            padding=10
        ).pack(side=tk.RIGHT, padx=10)
                
    def show_houses_frame(self):
        """显示房源管理区域"""
        # 创建房源管理对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("房源管理")
        dialog.geometry("850x600")
        dialog.minsize(850, 600)
        dialog.resizable(True, True)
        
        # 设置模态
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        self.center_window(dialog)
        
        # 创建主框架
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建标题
        title_label = ttk.Label(
            main_frame,
            text="房源管理",
            font=("Microsoft YaHei UI", 16, "bold"),
            anchor="center"
        )
        title_label.pack(pady=(0, 20))
        
        # 创建表格框架
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # 创建表格
        columns = ("编号", "名称", "类型", "面积", "价格", "楼层", "位置", "标签", "状态")
        houses_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=15
        )
        
        # 设置列标题
        for col in columns:
            houses_tree.heading(col, text=col)
        
        # 设置列宽
        houses_tree.column("编号", width=80, anchor="center")
        houses_tree.column("名称", width=120, anchor="center")
        houses_tree.column("类型", width=100, anchor="center")
        houses_tree.column("面积", width=80, anchor="center")
        houses_tree.column("价格", width=100, anchor="center")
        houses_tree.column("楼层", width=80, anchor="center")
        houses_tree.column("位置", width=80, anchor="center")
        houses_tree.column("标签", width=100, anchor="center")
        houses_tree.column("状态", width=80, anchor="center")
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=houses_tree.yview)
        houses_tree.configure(yscrollcommand=scrollbar.set)
        
        # 放置表格和滚动条
        houses_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 加载现有房源数据
        for house in self.engine.houses:
            houses_tree.insert("", tk.END, values=(
                house.id,
                house.full_name if hasattr(house, "full_name") else f"{house.building or ''}栋{house.floor or ''}",
                house.type,
                f"{house.area}㎡",
                f"{house.price/10000}万" if hasattr(house, "price") else "",
                house.floor,
                house.location,
                house.tag,
                house.status
            ))
        
        # 创建按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=20)
        
        # 添加房源函数
        def add_house():
            # 创建添加房源对话框
            add_dialog = tk.Toplevel(dialog)
            add_dialog.title("添加房源")
            add_dialog.geometry("450x500")
            add_dialog.resizable(True, True)
            add_dialog.transient(dialog)
            add_dialog.grab_set()
            
            # 居中显示
            self.center_window(add_dialog)
            
            # 创建表单框架
            form_frame = ttk.Frame(add_dialog, padding=20)
            form_frame.pack(fill=tk.BOTH, expand=True)
            
            # 创建表单字段
            fields = [
                {"name": "id", "label": "编号:", "type": "entry", "required": True},
                {"name": "building", "label": "楼栋:", "type": "entry", "required": True},
                {"name": "unit", "label": "单元:", "type": "entry"},
                {"name": "floor", "label": "楼层:", "type": "entry", "required": True},
                {"name": "number", "label": "房号:", "type": "entry"},
                {"name": "type", "label": "户型:", "type": "combobox", "values": ["一室一厅", "两室一厅", "三室一厅", "三室两厅", "四室两厅"]},
                {"name": "area", "label": "面积(㎡):", "type": "entry", "required": True},
                {"name": "price", "label": "价格(万):", "type": "entry", "required": True},
                {"name": "location", "label": "位置:", "type": "combobox", "values": ["东区", "西区", "南区", "北区", "中区"]},
                {"name": "tag", "label": "标签:", "type": "entry"},
                {"name": "status", "label": "状态:", "type": "combobox", "values": ["可选", "已选", "锁定"]}
            ]
            
            entry_widgets = {}
            
            # 创建表单控件
            for i, field in enumerate(fields):
                field_frame = ttk.Frame(form_frame)
                field_frame.pack(fill=tk.X, pady=10)
                
                label = ttk.Label(
                    field_frame,
                    text=field["label"],
                    width=10,
                    anchor="e"
                )
                label.pack(side=tk.LEFT, padx=(0, 10))
                
                if field["type"] == "entry":
                    var = tk.StringVar()
                    entry = ttk.Entry(
                        field_frame,
                        textvariable=var,
                        width=30
                    )
                    entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
                    entry_widgets[field["name"]] = var
                    
                elif field["type"] == "combobox":
                    var = tk.StringVar()
                    combo = ttk.Combobox(
                        field_frame,
                        textvariable=var,
                        values=field["values"],
                        width=28
                    )
                    combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
                    entry_widgets[field["name"]] = var
                    
                    # 设置默认值
                    if field["values"]:
                        var.set(field["values"][0])
                
                # 如果是必填字段，添加星号标记
                if field.get("required", False):
                    req_label = ttk.Label(
                        field_frame,
                        text="*",
                        foreground="red"
                    )
                    req_label.pack(side=tk.LEFT, padx=5)
            
            # 添加提交按钮函数
            def submit():
                # 获取表单值
                values = {name: var.get() for name, var in entry_widgets.items()}
                
                # 验证必填字段
                required_fields = ["id", "building", "floor", "area", "price"]
                missing_fields = [f for f in required_fields if not values[f]]
                if missing_fields:
                    field_names = {
                        "id": "编号", "building": "楼栋", "floor": "楼层", 
                        "area": "面积", "price": "价格"
                    }
                    missing_field_names = [field_names.get(f, f) for f in missing_fields]
                    messagebox.showerror("错误", f"{', '.join(missing_field_names)}为必填项")
                    return
                
                # 创建房源对象
                try:
                    house_id = values["id"]
                    building = values["building"]
                    unit = values["unit"]
                    floor = values["floor"]
                    number = values["number"]
                    house_type = values["type"]
                    area = float(values["area"])
                    price = float(values["price"]) * 10000  # 转换为元
                    location = values["location"]
                    tag = values["tag"]
                    status = values["status"]
                    
                    house = House(
                        id=house_id,
                        building=building,
                        unit=unit,
                        floor=floor,
                        number=number,
                        type=house_type,
                        area=area,
                        price=price,
                        location=location,
                        tag=tag,
                        status=status
                    )
                    
                    # 添加到引擎
                    self.engine.houses.append(house)
                    
                    # 保存数据
                    self.data_manager.save_houses(self.engine.houses)
                    
                    # 更新表格
                    houses_tree.insert("", tk.END, values=(
                        house.id,
                        house.full_name,
                        house.type,
                        f"{house.area}㎡",
                        f"{house.price/10000}万",
                        house.floor,
                        house.location,
                        house.tag,
                        house.status
                    ))
                    
                    # 关闭对话框
                    add_dialog.destroy()
                    
                except Exception as e:
                    messagebox.showerror("错误", f"添加房源失败: {e}")
            
            # 添加按钮框架
            btn_frame = ttk.Frame(form_frame)
            btn_frame.pack(fill=tk.X, pady=(20, 0))
            
            # 提交按钮
            submit_btn = ttk.Button(
                btn_frame,
                text="提交",
                command=submit,
                padding=10
            )
            submit_btn.pack(side=tk.LEFT, padx=(0, 10))
            
            # 取消按钮
            cancel_btn = ttk.Button(
                btn_frame,
                text="取消",
                command=add_dialog.destroy,
                padding=10
            )
            cancel_btn.pack(side=tk.RIGHT)
        
        # 删除房源函数
        def delete_house():
            # 获取选中项
            selected = houses_tree.selection()
            if not selected:
                messagebox.showinfo("提示", "请先选择要删除的房源")
                return
            
            # 确认删除
            if not messagebox.askyesno("确认", "确定要删除选中的房源吗？"):
                return
            
            try:
                # 遍历选中项
                for item_id in selected:
                    item = houses_tree.item(item_id)
                    house_id = item["values"][0]
                    
                    # 查找对应的房源
                    for i, house in enumerate(self.engine.houses):
                        if house.id == house_id:
                            self.engine.houses.pop(i)
                            break
                    
                    # 从表格中删除
                    houses_tree.delete(item_id)
                
                # 保存数据
                self.data_manager.save_houses(self.engine.houses)
                
            except Exception as e:
                messagebox.showerror("错误", f"删除房源失败: {e}")
        
        # 添加按钮
        ttk.Button(
            button_frame,
            text="添加房源",
            command=add_house,
            padding=10
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        # 删除按钮
        ttk.Button(
            button_frame,
            text="删除房源",
            command=delete_house,
            padding=10
        ).pack(side=tk.LEFT)
        
        # 添加示例数据按钮
        def add_demo_houses():
            demo_houses = [
                {"id": "H001", "building": "A", "unit": "1", "floor": "1", "number": "101", "type": "两室一厅", "area": 89, "price": 1200000, "location": "东区", "tag": "南北通透", "status": "可选"},
                {"id": "H002", "building": "A", "unit": "1", "floor": "1", "number": "102", "type": "两室一厅", "area": 90, "price": 1250000, "location": "东区", "tag": "南北通透", "status": "可选"},
                {"id": "H003", "building": "A", "unit": "1", "floor": "2", "number": "201", "type": "三室一厅", "area": 120, "price": 1650000, "location": "东区", "tag": "花园景观", "status": "可选"},
                {"id": "H004", "building": "B", "unit": "1", "floor": "1", "number": "101", "type": "三室两厅", "area": 135, "price": 1850000, "location": "西区", "tag": "临湖", "status": "可选"},
                {"id": "H005", "building": "B", "unit": "1", "floor": "1", "number": "102", "type": "四室两厅", "area": 160, "price": 2200000, "location": "西区", "tag": "临湖", "status": "可选"}
            ]
            
            # 确认添加
            if not messagebox.askyesno("确认", "确定要添加示例房源数据吗？"):
                return
            
            try:
                # 清空表格
                for item in houses_tree.get_children():
                    houses_tree.delete(item)
                
                # 清空数据
                self.engine.houses = []
                
                # 添加示例数据
                for item in demo_houses:
                    house = House.from_dict(item)
                    self.engine.houses.append(house)
                    
                    # 更新表格
                    houses_tree.insert("", tk.END, values=(
                        house.id,
                        house.full_name,
                        house.type,
                        f"{house.area}㎡",
                        f"{house.price/10000}万",
                        house.floor,
                        house.location,
                        house.tag,
                        house.status
                    ))
                
                # 保存数据
                self.data_manager.save_houses(self.engine.houses)
                
                messagebox.showinfo("成功", f"已添加 {len(demo_houses)} 个示例房源")
                
            except Exception as e:
                messagebox.showerror("错误", f"添加示例数据失败: {e}")
        
        # 添加示例数据按钮
        ttk.Button(
            button_frame,
            text="添加示例数据",
            command=add_demo_houses,
            padding=10
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        # 关闭按钮
        ttk.Button(
            button_frame,
            text="关闭",
            command=dialog.destroy,
            padding=10
        ).pack(side=tk.RIGHT, padx=10)