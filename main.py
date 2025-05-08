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
    
    # 配置按钮悬停效果
    style.map("TButton",
        background=[("active", "!disabled", style.lookup("TButton", "selectbackground"))],
        foreground=[("active", "!disabled", style.lookup("TButton", "selectforeground"))]
    )
    
    # 设置窗口最小尺寸
    root.minsize(800, 600)
    
    app = MainWindow(root, settings)
    root.mainloop()

if __name__ == "__main__":
    main()
