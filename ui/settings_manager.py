import tkinter as tk
import ttkbootstrap as ttk
import json
import os

class SettingsManager:
    def __init__(self, parent, settings):
        self.window = ttk.Toplevel(parent)
        self.window.title("系统设置")
        self.window.geometry("400x300")
        self.settings = settings
        self.setup_ui()
        
    def setup_ui(self):
        # 软件名称设置
        ttk.Label(self.window, text="软件名称:").pack(anchor=tk.W, padx=10, pady=5)
        self.name_entry = ttk.Entry(self.window)
        self.name_entry.insert(0, self.settings.get("software_name", "抽奖软件"))
        self.name_entry.pack(fill=tk.X, padx=10)
        
        # 主题选择
        ttk.Label(self.window, text="主题:").pack(anchor=tk.W, padx=10, pady=5)
        themes = ["superhero", "darkly", "solar", "cosmo", "flatly", "litera"]
        self.theme_combo = ttk.Combobox(self.window, values=themes)
        self.theme_combo.set(self.settings.get("theme", "superhero"))
        self.theme_combo.pack(fill=tk.X, padx=10)
        
        # 保存按钮
        ttk.Button(
            self.window,
            text="保存设置",
            style="primary.TButton",
            command=self.save_settings
        ).pack(pady=20)
    
    def save_settings(self):
        self.settings["software_name"] = self.name_entry.get()
        self.settings["theme"] = self.theme_combo.get()
        
        os.makedirs("data", exist_ok=True)
        with open("data/settings.json", "w", encoding="utf-8") as f:
            json.dump(self.settings, f, ensure_ascii=False, indent=2)
        
        self.window.destroy()
