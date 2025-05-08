import tkinter as tk
import ttkbootstrap as ttk
from .media_manager import MediaManagerWindow
from .person_manager import PersonManager
from ui.settings import SettingsDialog
from models.lottery import LotterySystem
import pandas as pd
import random
from utils.media_player import MusicPlayer
from .video_display import VideoDisplay
from .settings_manager import SettingsManager
from .prize_manager import PrizeManager

class MainWindow:
    def __init__(self, root, settings=None):
        self.root = root
        self.settings = settings or {}
        self.lottery_settings = self.settings.get("lottery", {})
        self.lottery_system = LotterySystem()
        
        self.participants = []  # 参与者列表
        self.prizes = []       # 奖项列表
        self.is_drawing = False
        
        # 从设置中获取抽奖配置
        self.animation_speed = self.lottery_settings.get("animation_speed", 50)
        self.animation_duration = self.lottery_settings.get("animation_duration", 2000)
        self.winners_count = self.lottery_settings.get("winners_count", 1)
        self.allow_repeat = self.lottery_settings.get("allow_repeat", False)
        
        # 创建菜单栏
        self.menubar = tk.Menu(self.root)
        self.root.config(menu=self.menubar)
        
        # 系统菜单
        self.system_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="系统", menu=self.system_menu)
        
        # 系统设置子菜单
        self.settings_menu = tk.Menu(self.system_menu, tearoff=0)
        self.system_menu.add_cascade(label="系统设置", menu=self.settings_menu)
        self.settings_menu.add_command(label="软件设置", command=self.open_settings)
        self.settings_menu.add_command(label="语言设置", command=self.change_language)
        self.settings_menu.add_command(label="主题设置", command=self.change_theme)
        self.system_menu.add_separator()
        self.system_menu.add_command(label="退出", command=self.root.quit)
        
        # 抽奖菜单
        self.lottery_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="抽奖", menu=self.lottery_menu)
        self.lottery_menu.add_command(label="开始抽奖", command=self.start_lottery)
        self.lottery_menu.add_command(label="重置", command=self.reset_lottery)
        
        # 点名菜单
        self.roll_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="点名", menu=self.roll_menu)
        self.roll_menu.add_command(label="开始点名", command=self.start_roll)
        self.roll_menu.add_command(label="重置", command=self.reset_roll)
        
        # 人员菜单
        self.person_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="人员", menu=self.person_menu)
        self.person_menu.add_command(label="添加人员", command=self.add_person)
        self.person_menu.add_command(label="人员管理", command=self.manage_person)
        
        # 奖品菜单
        self.prize_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="奖品", menu=self.prize_menu)
        self.prize_menu.add_command(label="添加奖品", command=self.add_prize)
        self.prize_menu.add_command(label="奖品管理", command=self.manage_prize)
        
        # 音乐菜单
        self.music_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="音乐", menu=self.music_menu)
        self.music_menu.add_command(label="播放音乐", command=self.play_music)
        self.music_menu.add_command(label="停止播放", command=self.stop_music)
        self.music_menu.add_command(label="音乐管理", command=lambda: self.open_media_manager("music"))
        
        # 视频菜单
        self.video_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="视频", menu=self.video_menu)
        self.video_menu.add_command(label="播放视频", command=self.play_video)
        self.video_menu.add_command(label="停止播放", command=self.stop_video)
        self.video_menu.add_command(label="视频管理", command=lambda: self.open_media_manager("video"))
        
        # 帮助菜单
        self.help_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="帮助", menu=self.help_menu)
        self.help_menu.add_command(label="使用说明", command=self.show_help)
        self.help_menu.add_command(label="检查更新", command=self.check_update)
        self.help_menu.add_command(label="关于", command=self.show_about)
        
        # 设置UI
        self.setup_ui()
        
    def setup_ui(self):
        # 创建主框架
        self.main_frame = ttk.Frame(self.root, style="main.TFrame")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建抽奖/点名显示区域
        self.display_frame = ttk.Frame(self.main_frame, style="content.TFrame")
        self.display_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.display_label = ttk.Label(
            self.display_frame,
            text="准备就绪",
            style="display.TLabel",
            anchor="center"
        )
        self.display_label.pack(expand=True)
        
        # 创建状态栏
        self.status_bar = ttk.Label(
            self.root,
            text="就绪",
            style="Status.TLabel",
            anchor="w"
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=2)

    def update_status(self, text):
        if hasattr(self, 'status_bar'):
            self.status_bar.config(text=text)
        
    def append_result(self, result):
        pass
        
    def load_participants(self, data):
        try:
            for _, row in data.iterrows():
                name = str(row.get('姓名', ''))
                id = str(row.get('编号', ''))
                if name:
                    self.add_participant({"name": name, "id": id})
            return True
        except Exception as e:
            print(f"加载参与者数据错误: {e}")
            return False

    def export_results(self, filepath):
        # TODO: 实现导出功能
        pass

    def add_participant(self, participant):
        if participant and 'name' in participant:
            self.lottery_system.add_participant(
                participant['name'],
                participant.get('id', '')
            )
            self.update_status(f"已添加参与者: {participant['name']}")

    def add_prize(self, prize):
        if prize and 'name' in prize:
            self.lottery_system.add_prize(
                prize['name'],
                prize['count'],
                prize['probability']
            )
            self.update_status(f"已添加奖项: {prize['name']}")

    def can_start_lottery(self):
        """检查是否可以开始抽奖"""
        has_participants = len(self.lottery_system.participants) > 0
        has_prizes = len(self.lottery_system.prizes) > 0
        return has_participants and has_prizes

    def start_lottery(self):
        if not self.can_start_lottery():
            return
            
        # 播放抽奖音效
        self.music_player.play_music("assets/lottery.mp3")
        
        # 开始抽奖动画
        self.is_drawing = True
        self.animate_lottery()
        
        # 播放视频
        self.video_frame.start_video("assets/lottery.mp4")

    def animate_lottery(self):
        pass

    def stop_lottery(self):
        pass

    def reset_lottery(self):
        # 实现重置功能
        pass

    def play_music(self):
        # 实现音乐播放功能
        pass

    def stop_music(self):
        # 实现停止音乐功能
        pass

    def play_video(self):
        # 实现视频播放功能
        pass

    def stop_video(self):
        # 实现停止视频功能
        pass

    def open_settings(self):
        SettingsManager(self.root, self.settings)
    
    def change_language(self):
        # 语言设置功能待实现
        pass
        
    def change_theme(self):
        # 主题设置功能待实现
        pass

    def add_person(self):
        # 添加人员功能待实现
        pass

    def manage_person(self):
        PersonManager(self.root)

    def add_prize(self):
        # 添加奖品功能待实现
        pass

    def manage_prize(self):
        PrizeManager(self.root)

    def show_help(self):
        # 显示帮助功能待实现
        pass

    def check_update(self):
        # 检查更新功能待实现
        pass

    def show_about(self):
        # 显示关于功能待实现
        pass

    def open_media_manager(self, tab="music"):
        media_window = MediaManagerWindow(self.root)
        if tab == "video":
            media_window.notebook.select(1)  # 切换到视频标签页

    def on_window_configure(self, event=None):
        pass
