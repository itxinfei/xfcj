import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from tkinter import messagebox
from tkinter import filedialog
import random
import csv

class ParticipantFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        # 工具栏
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(
            toolbar,
            text="添加参与者",
            bootstyle="primary",
            command=self.add_participant
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            toolbar,
            text="导入名单",
            bootstyle="info",
            command=self.import_list
        ).pack(side=tk.LEFT, padx=5)
        
        # 参与者列表
        self.tree = ttk.Treeview(
            self,
            columns=("id", "name"),
            show="headings"
        )
        self.tree.heading("id", text="编号")
        self.tree.heading("name", text="姓名")
        self.tree.pack(fill=tk.BOTH, expand=True)
        
    def add_participant(self):
        pass
        
    def import_list(self):
        pass

class PrizeFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        # 奖项管理工具栏
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(
            toolbar,
            text="添加奖项",
            bootstyle="primary"
        ).pack(side=tk.LEFT, padx=5)
        
        # 奖项列表
        self.tree = ttk.Treeview(
            self,
            columns=("name", "count", "probability"),
            show="headings"
        )
        self.tree.heading("name", text="奖项名称")
        self.tree.heading("count", text="数量")
        self.tree.heading("probability", text="概率")
        self.tree.pack(fill=tk.BOTH, expand=True)

class ResultFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setup_ui()
        
    def setup_ui(self):
        # 工具栏
        toolbar = ttk.Frame(self)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(
            toolbar,
            text="导出结果",
            bootstyle="info",
            command=self.export_results
        ).pack(side=tk.LEFT, padx=5)
        
        # 结果列表
        columns = ("name", "id", "prize")
        self.tree = ttk.Treeview(
            self,
            columns=columns,
            show="headings",
            height=20
        )
        
        self.tree.heading("name", text="姓名")
        self.tree.heading("id", text="编号")
        self.tree.heading("prize", text="获奖奖项")
        
        self.tree.column("name", width=150)
        self.tree.column("id", width=100)
        self.tree.column("prize", width=200)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
    def update_results(self, results):
        self.tree.delete(*self.tree.get_children())
        for result in results:
            self.tree.insert("", tk.END, values=(
                result.name,
                result.id,
                result.prize
            ))
            
    def export_results(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        if file_path:
            try:
                results = []
                for item in self.tree.get_children():
                    values = self.tree.item(item)["values"]
                    results.append({
                        "name": values[0],
                        "id": values[1],
                        "prize": values[2]
                    })
                FileHandler.export_results(results, file_path)
                messagebox.showinfo("成功", "结果已导出")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")

class DrawFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.setup_ui()
        self.is_drawing = False
        self.animation_speed = 50  # 动画速度(毫秒)
        self.remaining_names = []
        
    def setup_ui(self):
        # 奖项选择区域
        prize_select = ttk.Frame(self)
        prize_select.pack(fill=tk.X, pady=10)
        
        ttk.Label(prize_select, text="选择奖项:").pack(side=tk.LEFT)
        self.prize_combobox = ttk.Combobox(prize_select, state="readonly", width=20)
        self.prize_combobox.pack(side=tk.LEFT, padx=5)
        
        # 结果显示区域
        self.result_frame = ttk.Frame(self)
        self.result_frame.pack(expand=True)
        
        self.result_label = ttk.Label(
            self.result_frame,
            text="等待抽奖...",
            font=("Microsoft YaHei UI", 36, "bold")
        )
        self.result_label.pack(pady=50)
        
        # 控制按钮
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=20)
        
        self.draw_button = ttk.Button(
            btn_frame,
            text="开始抽奖",
            bootstyle="success-outline",
            width=20,
            command=self.toggle_draw
        )
        self.draw_button.pack(side=tk.LEFT, padx=5)
        
        self.export_button = ttk.Button(
            btn_frame,
            text="导出结果",
            bootstyle="info-outline",
            width=20,
            command=self.export_results,
            state="disabled"
        )
        self.export_button.pack(side=tk.LEFT, padx=5)
        
    def toggle_draw(self):
        if not self.prize_combobox.get():
            messagebox.showwarning("提示", "请先选择奖项")
            return
            
        if not self.is_drawing:
            self.start_draw()
        else:
            self.stop_draw()
    
    def start_draw(self):
        self.is_drawing = True
        self.draw_button.configure(text="停止")
        self.prize_combobox.configure(state="disabled")
        self.remaining_names = [p.name for p in self.participants]
        self.animate_draw()
    
    def animate_draw(self):
        if self.is_drawing and self.remaining_names:
            name = random.choice(self.remaining_names)
            self.result_label.configure(text=name)
            self.after(self.animation_speed, self.animate_draw)
            
    def export_results(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(["姓名", "奖项"])
                    for result in self.results:
                        writer.writerow([result["name"], result["prize"]])
                messagebox.showinfo("成功", "结果已成功导出")
            except Exception as e:
                messagebox.showerror("错误", f"导出失败: {str(e)}")
