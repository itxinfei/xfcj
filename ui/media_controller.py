import tkinter as tk
import ttkbootstrap as ttk
from tkinter import filedialog
import vlc
import os
import json

class MediaController(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, style="player.TFrame")
        self.vlc_instance = vlc.Instance()
        self.player = self.vlc_instance.media_player_new()
        self.current_media = None
        self.is_playing = False
        self.media_list = []
        
        self.setup_ui()
        self.load_media_list()

    def setup_ui(self):
        # 媒体列表
        self.list_frame = ttk.LabelFrame(self, text="媒体库")
        self.tree = ttk.Treeview(
            self.list_frame,
            columns=("名称", "类型", "路径"),
            show="headings",
            style="playlist.Treeview"
        )
        self.tree.heading("名称", text="文件名")
        self.tree.heading("类型", text="类型")
        self.tree.heading("路径", text="路径")
        
        # 控制按钮
        self.controls = ttk.Frame(self, style="controls.TFrame")
        self.add_btn = ttk.Button(
            self.controls,
            text="添加",
            style="primary.TButton",
            command=self.add_media
        )
        self.play_btn = ttk.Button(
            self.controls,
            text="播放",
            style="info.TButton",
            command=self.toggle_play
        )
        self.stop_btn = ttk.Button(
            self.controls,
            text="停止",
            style="secondary.TButton",
            command=self.stop
        )
        
        # 布局
        self.list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        self.controls.pack(fill=tk.X, pady=5)
        self.add_btn.pack(side=tk.LEFT, padx=5)
        self.play_btn.pack(side=tk.LEFT, padx=5)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

    def add_media(self):
        files = filedialog.askopenfilenames(
            title="选择媒体文件",
            filetypes=[
                ("媒体文件", "*.mp3 *.wav *.mp4 *.avi *.mkv *.flv *.mov"),
                ("音频文件", "*.mp3 *.wav *.ogg *.flac"),
                ("视频文件", "*.mp4 *.avi *.mkv *.flv *.mov"),
                ("所有文件", "*.*")
            ]
        )
        for file in files:
            name = os.path.basename(file)
            ext = os.path.splitext(file)[1].lower()
            type_ = "音频" if ext in (".mp3", ".wav", ".ogg", ".flac") else "视频"
            
            item = {"name": name, "type": type_, "path": file}
            self.media_list.append(item)
            self.tree.insert("", "end", values=(name, type_, file))
        
        self.save_media_list()

    def toggle_play(self):
        selected = self.tree.selection()
        if not selected:
            return
            
        path = self.tree.item(selected[0])["values"][2]
        if self.current_media != path:
            media = self.vlc_instance.media_new(path)
            self.player.set_media(media)
            self.current_media = path
            
        if self.is_playing:
            self.player.pause()
            self.play_btn.configure(text="播放")
        else:
            self.player.play()
            self.play_btn.configure(text="暂停")
            
        self.is_playing = not self.is_playing

    def stop(self):
        if self.current_media:
            self.player.stop()
            self.is_playing = False
            self.play_btn.configure(text="播放")
            self.current_media = None

    def load_media_list(self):
        try:
            with open("data/media_list.json", "r", encoding="utf-8") as f:
                self.media_list = json.load(f)
                for item in self.media_list:
                    self.tree.insert("", "end", values=(
                        item["name"],
                        item["type"],
                        item["path"]
                    ))
        except:
            pass

    def save_media_list(self):
        try:
            os.makedirs("data", exist_ok=True)
            with open("data/media_list.json", "w", encoding="utf-8") as f:
                json.dump(self.media_list, f, ensure_ascii=False, indent=2)
        except:
            pass
