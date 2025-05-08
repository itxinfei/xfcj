import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
import json
import os
import pygame
import cv2
from threading import Thread

class MediaManagerWindow:
    def __init__(self, parent):
        self.window = ttk.Toplevel(parent)
        self.window.title("媒体管理")
        self.window.geometry("800x600")
        pygame.mixer.init()  # 初始化音频播放器
        self.setup_ui()
        self.load_media_list()
        self.current_video = None
        self.is_playing = False

    def setup_ui(self):
        # 创建标签页控件
        self.notebook = ttk.Notebook(self.window)
        
        # 音乐管理页
        self.music_frame = ttk.Frame(self.notebook)
        self.music_tree = ttk.Treeview(
            self.music_frame, 
            columns=("name", "path"),
            show="headings"
        )
        self.music_tree.heading("name", text="音乐名称")
        self.music_tree.heading("path", text="文件路径")
        
        # 音乐控制按钮
        self.music_btn_frame = ttk.Frame(self.music_frame)
        ttk.Button(
            self.music_btn_frame, 
            text="添加音乐",
            style="success.TButton",
            command=self.add_music
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            self.music_btn_frame,
            text="播放音乐",
            style="info.TButton", 
            command=self.play_music
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            self.music_btn_frame,
            text="删除音乐",
            style="danger.TButton",
            command=self.delete_music
        ).pack(side=tk.LEFT, padx=5)
        
        # 视频管理页
        self.video_frame = ttk.Frame(self.notebook)
        self.video_tree = ttk.Treeview(
            self.video_frame,
            columns=("name", "path"),
            show="headings"
        )
        self.video_tree.heading("name", text="视频名称")
        self.video_tree.heading("path", text="文件路径")
        
        # 视频控制按钮
        self.video_btn_frame = ttk.Frame(self.video_frame)
        ttk.Button(
            self.video_btn_frame,
            text="添加视频",
            style="success.TButton",
            command=self.add_video
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            self.video_btn_frame,
            text="播放视频",
            style="info.TButton",
            command=self.play_video
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            self.video_btn_frame,
            text="删除视频",
            style="danger.TButton",
            command=self.delete_video
        ).pack(side=tk.LEFT, padx=5)
        
        # 布局
        self.music_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.music_btn_frame.pack(fill=tk.X, padx=5, pady=5)
        self.video_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.video_btn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.notebook.add(self.music_frame, text="音乐管理")
        self.notebook.add(self.video_frame, text="视频管理")
        self.notebook.pack(fill=tk.BOTH, expand=True)

    def add_music(self):
        files = filedialog.askopenfilenames(
            title="选择音乐文件",
            filetypes=[("音乐文件", "*.mp3 *.wav")]
        )
        for file in files:
            name = os.path.basename(file)
            self.music_tree.insert("", "end", values=(name, file))
        self.save_media_list()

    def play_music(self):
        selected = self.music_tree.selection()
        if not selected:
            return
        
        path = self.music_tree.item(selected[0])["values"][1]
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.play()
        except Exception as e:
            print(f"播放音乐失败: {e}")

    def delete_music(self):
        selected = self.music_tree.selection()
        for item in selected:
            self.music_tree.delete(item)
        self.save_media_list()

    def add_video(self):
        files = filedialog.askopenfilenames(
            title="选择视频文件",
            filetypes=[("视频文件", "*.mp4 *.avi")]
        )
        for file in files:
            name = os.path.basename(file)
            self.video_tree.insert("", "end", values=(name, file))
        self.save_media_list()

    def play_video(self):
        selected = self.video_tree.selection()
        if not selected:
            return
            
        path = self.video_tree.item(selected[0])["values"][1]
        
        def play_video_thread():
            cap = cv2.VideoCapture(path)
            while cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    cv2.imshow('Video Player', frame)
                    if cv2.waitKey(25) & 0xFF == ord('q'):
                        break
                else:
                    break
            cap.release()
            cv2.destroyAllWindows()
        
        Thread(target=play_video_thread, daemon=True).start()

    def delete_video(self):
        selected = self.video_tree.selection()
        for item in selected:
            self.video_tree.delete(item)
        self.save_media_list()

    def load_media_list(self):
        try:
            with open("data/media_list.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                for music in data.get("music", []):
                    self.music_tree.insert("", "end", values=(music["name"], music["path"]))
                for video in data.get("video", []):
                    self.video_tree.insert("", "end", values=(video["name"], video["path"]))
        except:
            pass

    def save_media_list(self):
        data = {
            "music": [],
            "video": []
        }
        for item in self.music_tree.get_children():
            values = self.music_tree.item(item)["values"]
            data["music"].append({"name": values[0], "path": values[1]})
        for item in self.video_tree.get_children():
            values = self.video_tree.item(item)["values"]
            data["video"].append({"name": values[0], "path": values[1]})
            
        os.makedirs("data", exist_ok=True)
        with open("data/media_list.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
