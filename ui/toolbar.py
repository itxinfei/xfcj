import tkinter as tk
import ttkbootstrap as ttk
from tkinter import filedialog, messagebox
import pandas as pd
import json
from .dialogs import AddParticipantDialog, AddPrizeDialog, DataManagerDialog

class ToolBar:
    def __init__(self, master, main_window):
        self.master = master
        self.main_window = main_window
        self.setup_toolbar()
        
    def setup_toolbar(self):
        self.toolbar = ttk.Frame(self.master)
        self.toolbar.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        
        # 左侧文件操作按钮组
        self.file_frame = ttk.LabelFrame(self.toolbar, text="文件操作", padding=5)
        self.file_frame.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            self.file_frame,
            text="导入名单",
            bootstyle="info-outline",
            width=10,
            command=self.import_participants
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            self.file_frame,
            text="导出结果",
            bootstyle="info-outline",
            width=10,
            command=self.export_results
        ).pack(side=tk.LEFT, padx=2)
        
        # 中间管理按钮组
        self.manage_frame = ttk.LabelFrame(self.toolbar, text="数据管理", padding=5)
        self.manage_frame.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            self.manage_frame,
            text="添加参与者",
            bootstyle="success-outline",
            width=10,
            command=self.add_participant
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            self.manage_frame,
            text="添加奖项",
            bootstyle="success-outline",
            width=10,
            command=self.add_prize
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            self.manage_frame,
            text="数据管理",
            bootstyle="info-outline",
            width=10,
            command=self.open_data_manager
        ).pack(side=tk.LEFT, padx=2)
        
        # 右侧抽奖控制按钮组
        self.control_frame = ttk.LabelFrame(self.toolbar, text="抽奖控制", padding=5)
        self.control_frame.pack(side=tk.RIGHT, padx=5)
        
        self.start_btn = ttk.Button(
            self.control_frame,
            text="开始抽奖",
            bootstyle="primary",
            width=10,
            command=self.start_lottery
        )
        self.start_btn.pack(side=tk.LEFT, padx=2)
        
        self.stop_btn = ttk.Button(
            self.control_frame,
            text="停止",
            bootstyle="danger-outline",
            width=10,
            command=self.stop_lottery,
            state="disabled"
        )
        self.stop_btn.pack(side=tk.LEFT, padx=2)

    def import_participants(self):
        try:
            file_path = filedialog.askopenfilename(
                title="选择名单文件",
                filetypes=[
                    ("Excel文件", "*.xlsx"),
                    ("CSV文件", "*.csv"),
                    ("所有文件", "*.*")
                ]
            )
            if file_path:
                if file_path.endswith('.xlsx'):
                    df = pd.read_excel(file_path)
                else:
                    df = pd.read_csv(file_path, encoding='utf-8')
                    
                if self.main_window.load_participants(df):
                    messagebox.showinfo("成功", "成功导入参与者名单！")
                    self.main_window.update_status(f"已导入 {len(df)} 名参与者")
        except Exception as e:
            messagebox.showerror("错误", f"导入失败：{str(e)}")

    def export_results(self):
        try:
            file_path = filedialog.asksaveasfilename(
                title="保存抽奖结果",
                defaultextension=".xlsx",
                filetypes=[
                    ("Excel文件", "*.xlsx"),
                    ("JSON文件", "*.json"),
                    ("所有文件", "*.*")
                ]
            )
            if file_path:
                self.main_window.export_results(file_path)
                messagebox.showinfo("成功", "抽奖结果已成功导出！")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败：{str(e)}")

    def add_participant(self):
        dialog = AddParticipantDialog(self.master)
        self.master.wait_window(dialog)
        if hasattr(dialog, 'result'):
            self.main_window.add_participant(dialog.result)
            self.main_window.update_status("已添加参与者: " + dialog.result['name'])

    def add_prize(self):
        dialog = AddPrizeDialog(self.master)
        self.master.wait_window(dialog)
        if hasattr(dialog, 'result'):
            self.main_window.add_prize(dialog.result)
            self.main_window.update_status("已添加奖项: " + dialog.result['name'])

    def open_data_manager(self):
        """打开数据管理器"""
        dialog = DataManagerDialog(self.master, self.main_window.lottery_system)
        self.master.wait_window(dialog)

    def start_lottery(self):
        if not self.main_window.can_start_lottery():
            messagebox.showwarning(
                "提示", 
                "请先确保:\n1. 已添加参与者\n2. 已添加奖项"
            )
            return
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.main_window.start_lottery()

    def stop_lottery(self):
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.main_window.stop_lottery()
