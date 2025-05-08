import tkinter as tk
import ttkbootstrap as ttk

class WindowManager:
    def __init__(self, root):
        self.root = root
        self.windows = []
        
    def create_window(self, title, size=None, modal=False):
        """创建新窗口"""
        window = tk.Toplevel(self.root)
        window.title(title)
        
        if modal:
            window.transient(self.root)
            window.grab_set()
            
        if size:
            window.geometry(size)
            
        # 居中显示
        self.center_window(window)
        self.windows.append(window)
        return window
        
    def center_window(self, window):
        """将窗口居中显示"""
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f'+{x}+{y}')
        
    def close_all(self):
        """关闭所有子窗口"""
        for window in self.windows:
            if window.winfo_exists():
                window.destroy()
        self.windows.clear()
