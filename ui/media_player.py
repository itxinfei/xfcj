import tkinter as tk
import ttkbootstrap as ttk
from tkinter import filedialog
import vlc
import json
import os
from datetime import timedelta

class MediaPlayer(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()
        self.playlist = []
        self.current_index = -1
        self.is_playing = False
        self.setup_ui()
        self.load_playlist()

    def setup_ui(self):
        # 播放列表
        self.playlist_frame = ttk.Frame(self)
        self.playlist_tree = ttk.Treeview(
            self.playlist_frame,
            columns=("名称", "时长", "路径"),
            show="headings",
            style="playlist.Treeview"
        )
        self.playlist_tree.heading("名称", text="文件名")
        self.playlist_tree.heading("时长", text="时长")
        self.playlist_tree.heading("路径", text="路径")
        
        # 播放控制
        self.control_frame = ttk.Frame(self)
        self.prev_btn = ttk.Button(
            self.control_frame,
            text="⏮",
            style="prev.TButton",
            command=self.play_previous
        )
        self.play_btn = ttk.Button(
            self.control_frame,
            text="▶",
            style="play.TButton",
            command=self.toggle_play
        )
        self.next_btn = ttk.Button(
            self.control_frame,
            text="⏭",
            style="next.TButton",
            command=self.play_next
        )
        
        # 进度显示
        self.time_frame = ttk.Frame(self.control_frame)
        self.current_time = ttk.Label(
            self.time_frame,
            text="00:00",
            style="media-time.TLabel"
        )
        self.total_time = ttk.Label(
            self.time_frame,
            text="00:00",
            style="media-time.TLabel"
        )
        self.progress = ttk.Scale(
            self.control_frame,
            from_=0,
            to=100,
            style="progress.TScale"
        )
        
        # 音量控制
        self.volume_frame = ttk.Frame(self.control_frame)
        self.volume_btn = ttk.Button(
            self.volume_frame,
            text="🔊",
            style="media.TButton"
        )
        self.volume = ttk.Scale(
            self.volume_frame,
            from_=0,
            to=100,
            style="volume.TScale"
        )
        
        # 布局
        self.playlist_frame.pack(fill=tk.BOTH, expand=True)
        self.playlist_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.control_frame.pack(fill=tk.X, padx=5, pady=5)
        self.prev_btn.pack(side=tk.LEFT, padx=2)
        self.play_btn.pack(side=tk.LEFT, padx=2)
        self.next_btn.pack(side=tk.LEFT, padx=2)
        
        self.time_frame.pack(side=tk.LEFT, padx=5)
        self.current_time.pack(side=tk.LEFT)
        ttk.Label(self.time_frame, text="/").pack(side=tk.LEFT)
        self.total_time.pack(side=tk.LEFT)
        
        self.progress.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        self.volume_frame.pack(side=tk.RIGHT, padx=5)
        self.volume_btn.pack(side=tk.LEFT)
        self.volume.pack(side=tk.LEFT, padx=2)

    def load_playlist(self):
        try:
            with open("data/playlist.json", "r", encoding="utf-8") as f:
                self.playlist = json.load(f)
                for item in self.playlist:
                    self.playlist_tree.insert("", "end", values=(
                        item["name"],
                        item["duration"],
                        item["path"]
                    ))
        except:
            pass

    def save_playlist(self):
        try:
            with open("data/playlist.json", "w", encoding="utf-8") as f:
                json.dump(self.playlist, f, indent=2, ensure_ascii=False)
        except:
            pass

    def play_previous(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.play_current()

    def play_next(self):
        if self.current_index < len(self.playlist) - 1:
            self.current_index += 1
            self.play_current()

    def play_current(self):
        item = self.playlist[self.current_index]
        media = self.instance.media_new(item["path"])
        self.player.set_media(media)
        self.player.play()
        self.is_playing = True
        self.play_btn.configure(text="⏸")
        self.update_progress()

    def toggle_play(self):
        if self.current_index < 0 and self.playlist:
            self.current_index = 0
            self.play_current()
        elif self.is_playing:
            self.player.pause()
            self.play_btn.configure(text="▶")
            self.is_playing = False
        else:
            self.player.play()
            self.play_btn.configure(text="⏸")
            self.is_playing = True

    def update_progress(self):
        if self.is_playing:
            try:
                position = self.player.get_position()
                current = self.player.get_time() // 1000
                duration = self.player.get_length() // 1000
                
                self.progress.set(position * 100)
                self.current_time.configure(
                    text=str(timedelta(seconds=current)).split(".")[0]
                )
                self.total_time.configure(
                    text=str(timedelta(seconds=duration)).split(".")[0]
                )
            except:
                pass
            self.after(1000, self.update_progress)
