import tkinter as tk
import ttkbootstrap as ttk
from ui.main_window import MainWindow
import json
import os

def load_settings():
    try:
        with open("data/settings.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {"software_name": "抽奖软件"}

def main():
    settings = load_settings()
    root = ttk.Window(
        title=settings.get("software_name", "抽奖软件"),
        themename=settings.get("theme", "superhero"),  # 使用深色主题
        resizable=(True, True)
    )
    
    # 设置窗口图标
    try:
        root.iconbitmap("assets/lottery.ico")
    except:
        pass
        
    # 设置窗口初始大小和位置（居中显示）
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    window_width = int(screen_width * 0.8)
    window_height = int(screen_height * 0.8)
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    # 应用主题样式
    style = ttk.Style()
    style.configure("TLabel", font=("Microsoft YaHei UI", 10))
    style.configure("TButton", font=("Microsoft YaHei UI", 10), padding=5)
    style.configure("Toolbar.TButton", font=("Microsoft YaHei UI", 9))
    style.configure("Title.TLabel", font=("Microsoft YaHei UI", 24, "bold"))
    style.configure("Status.TLabel", font=("Microsoft YaHei UI", 9))
    
    # 配置CRUD按钮基础样式
    style.configure("success.TButton", font=("Microsoft YaHei UI", 9), padding=2)
    style.configure("warning.TButton", font=("Microsoft YaHei UI", 9), padding=2)
    style.configure("danger.TButton", font=("Microsoft YaHei UI", 9), padding=2)
    
    # 配置音视频管理样式
    style.configure("media.TButton", font=("Microsoft YaHei UI", 9), padding=2)
    style.configure("primary.TButton", font=("Microsoft YaHei UI", 9), padding=2)
    style.configure("info.TButton", font=("Microsoft YaHei UI", 9), padding=2)
    style.configure("secondary.TButton", font=("Microsoft YaHei UI", 9), padding=2)
    
    # 配置媒体播放器样式
    style.configure("player.TFrame", padding=5)
    style.configure("controls.TFrame", padding=3)
    style.configure("player.TLabel", font=("Microsoft YaHei UI", 9))
    style.configure("time.TLabel", font=("Microsoft YaHei UI", 8))
    
    # 配置列表和标签样式
    style.configure("playlist.Treeview", rowheight=25, font=("Microsoft YaHei UI", 9))
    style.configure("playlist.Treeview.Heading", font=("Microsoft YaHei UI", 9, "bold"))
    style.configure("media-time.TLabel", font=("Microsoft YaHei UI", 8))
    
    # 配置按钮悬停效果
    style.map("TButton",
        background=[("active", "!disabled", style.lookup("TButton", "selectbackground"))],
        foreground=[("active", "!disabled", style.lookup("TButton", "selectforeground"))]
    )
    
    # 配置系统相关样式
    style.configure("settings.TFrame", padding=5)
    style.configure("settings.TLabel", font=("Microsoft YaHei UI", 10))
    style.configure("settings.TEntry", font=("Microsoft YaHei UI", 10))
    style.configure("settings.TCombobox", font=("Microsoft YaHei UI", 10))
    
    # 配置主窗口样式
    style.configure("main.TFrame", padding=10)
    style.configure("dialog.TFrame", padding=10)
    style.configure("content.TFrame", padding=5)
    
    # 配置标签和显示样式
    style.configure("display.TLabel", font=("Microsoft YaHei UI", 36, "bold"))
    style.configure("result.TLabel", font=("Microsoft YaHei UI", 24))
    
    # 设置窗口最小尺寸
    root.minsize(800, 600)
    
    app = MainWindow(root, settings)
    root.mainloop()

if __name__ == "__main__":
    main()



