import tkinter as tk
import ttkbootstrap as ttk
import cv2
from PIL import Image, ImageTk
import threading
import time

class VideoDisplay(ttk.Frame):
    def __init__(self, master, video_source=0, width=None, height=None):
        super().__init__(master)
        self.video_source = video_source
        self.width = width
        self.height = height
        
        # 创建视频显示标签
        self.video_label = ttk.Label(self)
        self.video_label.pack(expand=True)
        
        # 视频控制变量
        self.is_playing = False
        self.video_thread = None
        
    def start_video(self, video_source=None):
        """开始播放视频"""
        if video_source:
            self.video_source = video_source
        
        if not self.is_playing:
            self.is_playing = True
            self.video_thread = threading.Thread(target=self._update_frame)
            self.video_thread.daemon = True
            self.video_thread.start()
            
    def stop_video(self):
        """停止播放视频"""
        self.is_playing = False
        if self.video_thread:
            self.video_thread.join()
            
    def _update_frame(self):
        """更新视频帧"""
        cap = cv2.VideoCapture(self.video_source)
        
        while self.is_playing:
            ret, frame = cap.read()
            if ret:
                # 调整图像大小
                if self.width and self.height:
                    frame = cv2.resize(frame, (self.width, self.height))
                
                # 转换颜色空间
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = Image.fromarray(frame)
                photo = ImageTk.PhotoImage(image=image)
                
                # 更新显示
                self.video_label.configure(image=photo)
                self.video_label.image = photo
                
                time.sleep(0.03)  # 控制帧率
            else:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  # 循环播放
                
        cap.release()
