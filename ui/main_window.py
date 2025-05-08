import tkinter as tk
import ttkbootstrap as ttk
from ui.settings import SettingsDialog
from .toolbar import ToolBar
from models.lottery import LotterySystem
import pandas as pd
import random
from utils.media_player import MusicPlayer
from .video_display import VideoDisplay

class MainWindow:
    def __init__(self, master, settings=None):
        self.master = master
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
        
        self.root = master
        
        # 创建工具栏
        self.toolbar = ToolBar(self.master, self)
        
        # 创建主容器
        self.main_container = ttk.Frame(self.master)
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 创建抽奖显示区域
        self.setup_draw_area()
        self.root.bind("<Configure>", self.on_window_configure)
        
        # 初始化音乐播放器
        self.music_player = MusicPlayer()
        
        # 设置UI
        self.setup_ui()
    
    def setup_draw_area(self):
        # 创建抽奖显示区域
        self.draw_area = ttk.Frame(self.main_container)
        self.draw_area.pack(fill=tk.BOTH, expand=True)
        
        # 创建抽奖显示容器
        display_container = ttk.Frame(self.draw_area)
        display_container.pack(expand=True)
        
        # 大号显示标签
        self.display_label = ttk.Label(
            display_container,
            text="准备开始抽奖...",
            font=("Microsoft YaHei UI", 48, "bold"),
            foreground="#2E86C1",
            justify="center",
            wraplength=800
        )
        self.display_label.pack(pady=50)
        
        # 抽奖控制按钮区域
        control_frame = ttk.Frame(display_container)
        control_frame.pack(pady=30)
        
        # 开始抽奖按钮
        self.start_btn = ttk.Button(
            control_frame,
            text="开始抽奖",
            bootstyle="primary",
            width=15,
            padding=10,
            command=self.start_lottery
        )
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        # 停止按钮
        self.stop_btn = ttk.Button(
            control_frame,
            text="停止",
            bootstyle="danger",
            width=15,
            padding=10,
            state="disabled",
            command=self.stop_lottery
        )
        self.stop_btn.pack(side=tk.LEFT, padx=10)
        
        # 结果显示区域
        self.result_frame = ttk.LabelFrame(
            self.draw_area,
            text="抽奖结果",
            padding=10
        )
        self.result_frame.pack(fill=tk.X, padx=50, pady=(0, 20))
        
        self.result_text = tk.Text(
            self.result_frame,
            height=4,
            font=("Microsoft YaHei UI", 12),
            wrap=tk.WORD,
            state="disabled"
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(
            self.result_frame,
            orient=tk.VERTICAL,
            command=self.result_text.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.result_text.configure(yscrollcommand=scrollbar.set)

    def setup_ui(self):
        # 添加视频显示区域
        self.video_frame = VideoDisplay(
            self.main_container,
            width=640,
            height=360
        )
        self.video_frame.pack(pady=20)
        
        # 添加音乐控制按钮
        music_control = ttk.Frame(self.main_container)
        music_control.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Button(
            music_control,
            text="播放音乐",
            command=lambda: self.music_player.play_music("assets/bgm.mp3")
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            music_control,
            text="停止音乐",
            command=self.music_player.stop_music
        ).pack(side=tk.LEFT, padx=5)

    def update_status(self, text):
        if hasattr(self, 'status_bar'):
            self.status_bar.config(text=text)
        
    def append_result(self, result):
        self.result_text.config(state="normal")
        self.result_text.insert("end", 
            f"{result['timestamp']} - {result['winner']['name']} 获得 {result['prize']}\n"
        )
        self.result_text.see("end")
        self.result_text.config(state="disabled")
        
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
        if not self.is_drawing:
            result = self.lottery_system.draw()
            if result:
                self.display_label.configure(
                    text=f"🎉 恭喜 {result['winner']['name']}\n获得 {result['prize']} 🎉"
                )
                self.append_result(result)
                self.update_status(f"已抽出 {result['prize']}")
            return
            
        names = [p['name'] for p in self.participants]
        if names:
            self.display_label.configure(
                text=f"抽奖中...\n{random.choice(names)}"
            )
            self.update_status("正在抽奖...")
            self.master.after(50, self.animate_lottery)

    def stop_lottery(self):
        self.is_drawing = False
        self.music_player.stop_music()
        self.video_frame.stop_video()
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")

    def open_settings(self):
        # 打开设置对话框
        pass

    def on_window_configure(self, event=None):
        pass
