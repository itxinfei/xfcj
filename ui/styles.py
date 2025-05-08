import ttkbootstrap as ttk

class StyleManager:
    def __init__(self):
        self.style = ttk.Style()
        self.configure_styles()
    
    def configure_styles(self):
        # 配置主题色
        self.style.configure(
            "TLabel",
            font=("Microsoft YaHei UI", 10),
            padding=5
        )
        
        self.style.configure(
            "TButton",
            font=("Microsoft YaHei UI", 10),
            padding=10
        )
        
        # 自定义按钮样式
        self.style.configure(
            "Primary.TButton",
            background="#0d6efd",
            foreground="white"
        )
        
        # 表格样式
        self.style.configure(
            "Treeview",
            rowheight=30,
            font=("Microsoft YaHei UI", 9)
        )
