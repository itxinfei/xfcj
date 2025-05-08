import tkinter as tk
import ttkbootstrap as ttk

class BaseDialog(tk.Toplevel):
    def __init__(self, parent, title, width=400, height=300):
        super().__init__(parent)
        self.title(title)
        
        # 设置窗口样式和位置
        self.width = width
        self.height = height
        x = parent.winfo_x() + (parent.winfo_width() - width) // 2
        y = parent.winfo_y() + (parent.winfo_height() - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        # 窗口属性
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        # 设置样式
        self.style = ttk.Style()
        self.style.configure("Dialog.TLabel", font=("Microsoft YaHei UI", 10))
        self.style.configure("Dialog.TButton", font=("Microsoft YaHei UI", 10))
        self.style.configure("Dialog.TEntry", font=("Microsoft YaHei UI", 10))
        
        # 创建主容器
        self.main_frame = ttk.Frame(self, padding=(20, 10))
        self.main_frame.pack(fill=tk.BOTH, expand=True)
