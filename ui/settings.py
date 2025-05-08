import tkinter as tk
import ttkbootstrap as ttk
from tkinter import messagebox
import json
import os
from .base_dialog import BaseDialog

class SettingsDialog(BaseDialog):
    def __init__(self, parent):
        super().__init__(parent, "系统设置", 500, 400)
        
        frame = ttk.Frame(self, padding="20")
        frame.pack(fill="both", expand=True)
        
        self.settings = self.load_settings()
        self.setup_ui(frame)
        
    def setup_ui(self, parent):
        notebook = ttk.Notebook(parent)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 基础设置页
        basic_frame = self.create_basic_frame(notebook)
        notebook.add(basic_frame, text="基础设置")
        
        # 主题设置页
        theme_frame = self.create_theme_frame(notebook)
        notebook.add(theme_frame, text="主题设置")
        
        # 动画设置页
        animation_frame = self.create_animation_frame(notebook)
        notebook.add(animation_frame, text="动画设置")
        
        # 数据设置页
        data_frame = self.create_data_frame(notebook)
        notebook.add(data_frame, text="数据设置")
        
        # 保存按钮
        ttk.Button(
            parent,
            text="保存设置",
            command=self.save_settings,
            bootstyle="primary"
        ).pack(side=tk.BOTTOM, pady=10)
        
    def create_basic_frame(self, parent):
        frame = ttk.Frame(parent, padding=10)
        
        # 软件名称设置
        name_frame = ttk.LabelFrame(frame, text="软件名称", padding=10)
        name_frame.pack(fill=tk.X, pady=5)
        
        self.name_var = tk.StringVar(value=self.settings.get("software_name", "抽奖软件"))
        ttk.Entry(name_frame, textvariable=self.name_var).pack(fill=tk.X)
        
        return frame
        
    def create_theme_frame(self, parent):
        frame = ttk.Frame(parent, padding=10)
        
        themes = ['litera', 'darkly', 'cosmo', 'flatly', 'journal']
        self.theme_var = tk.StringVar(value=self.settings.get("theme", "litera"))
        
        for theme in themes:
            ttk.Radiobutton(
                frame,
                text=theme.capitalize(),
                value=theme,
                variable=self.theme_var
            ).pack(anchor=tk.W, pady=2)
            
        return frame
        
    def create_animation_frame(self, parent):
        frame = ttk.Frame(parent, padding=10)
        
        # 动画速度设置
        speed_frame = ttk.LabelFrame(frame, text="动画速度", padding=10)
        speed_frame.pack(fill=tk.X, pady=5)
        
        self.speed_var = tk.IntVar(value=self.settings.get("animation_speed", 50))
        ttk.Scale(
            speed_frame,
            from_=10,
            to=200,
            variable=self.speed_var,
            orient=tk.HORIZONTAL
        ).pack(fill=tk.X)
        
        return frame
        
    def create_data_frame(self, parent):
        frame = ttk.Frame(parent, padding=10)
        
        # 自动备份设置
        backup_frame = ttk.LabelFrame(frame, text="数据备份", padding=10)
        backup_frame.pack(fill=tk.X, pady=5)
        
        self.auto_backup = tk.BooleanVar(value=self.settings.get("auto_backup", True))
        ttk.Checkbutton(
            backup_frame,
            text="启用自动备份",
            variable=self.auto_backup
        ).pack(anchor=tk.W)
        
        return frame
        
    def load_settings(self):
        try:
            with open("data/settings.json", "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {
                "software_name": "抽奖软件",
                "theme": "litera",
                "animation_speed": 50,
                "auto_backup": True
            }
            
    def save_settings(self):
        self.settings.update({
            "software_name": self.name_var.get(),
            "theme": self.theme_var.get(),
            "animation_speed": self.speed_var.get(),
            "auto_backup": self.auto_backup.get()
        })
        os.makedirs("data", exist_ok=True)
        with open("data/settings.json", "w", encoding="utf-8") as f:
            json.dump(self.settings, f, ensure_ascii=False, indent=2)
        self.master.title(self.settings["software_name"])
        self.destroy()
