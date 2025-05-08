import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from .base_dialog import BaseDialog

class AddParticipantDialog(BaseDialog):
    def __init__(self, parent, edit_mode=False, initial_data=None):
        super().__init__(parent, "添加参与者", 400, 300)  # 加大窗口尺寸
        
        self.edit_mode = edit_mode
        self.initial_data = initial_data
        
        # 标题
        title_label = ttk.Label(
            self.main_frame,
            text="编辑参与者" if edit_mode else "添加新参与者",
            font=("Microsoft YaHei UI", 14, "bold"),
            style="Dialog.TLabel"
        )
        title_label.pack(pady=(0, 30))
        
        # 输入区域容器
        input_frame = ttk.Frame(self.main_frame, width=360)
        input_frame.pack(fill=tk.BOTH, expand=True, padx=40)
        input_frame.grid_columnconfigure(1, weight=1)
        
        # 姓名输入
        ttk.Label(
            input_frame, 
            text="姓名:",
            width=8,
            style="Dialog.TLabel"
        ).grid(row=0, column=0, sticky="e", pady=(0, 20))
        
        self.name_entry = ttk.Entry(
            input_frame,
            width=15,  # 缩短输入框宽度
            style="Dialog.TEntry"
        )
        self.name_entry.grid(row=0, column=1, sticky="w", pady=(0, 20), padx=(10, 0))
        
        # 编号输入
        ttk.Label(
            input_frame,
            text="编号:",
            width=8,
            style="Dialog.TLabel"
        ).grid(row=1, column=0, sticky="e")
        
        self.id_entry = ttk.Entry(
            input_frame,
            width=15,  # 缩短输入框宽度
            style="Dialog.TEntry"
        )
        self.id_entry.grid(row=1, column=1, sticky="w", padx=(10, 0))
        
        # 按钮区域
        btn_frame = ttk.Frame(self.main_frame)
        btn_frame.pack(side=tk.BOTTOM, pady=30)
        
        ttk.Button(
            btn_frame,
            text="确定",
            style="Dialog.TButton",
            bootstyle="primary",
            command=self.confirm,
            width=12
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="取消",
            style="Dialog.TButton",
            command=self.destroy,
            width=12
        ).pack(side=tk.LEFT, padx=5)
        
        if edit_mode and initial_data:
            self.name_entry.insert(0, initial_data['name'])
            self.id_entry.insert(0, initial_data['id'])
        
    def confirm(self):
        name = self.name_entry.get().strip()
        id = self.id_entry.get().strip()
        
        if not name:
            messagebox.showerror("错误", "请输入姓名")
            return
            
        self.result = {"name": name, "id": id}
        self.destroy()

class AddPrizeDialog(BaseDialog):
    def __init__(self, parent, edit_mode=False, initial_data=None):
        super().__init__(parent, "添加奖项", 400, 350)  # 加大窗口尺寸
        
        self.edit_mode = edit_mode
        self.initial_data = initial_data
        
        # 标题
        title_label = ttk.Label(
            self.main_frame,
            text="编辑奖项" if edit_mode else "添加新奖项",
            font=("Microsoft YaHei UI", 14, "bold"),
            style="Dialog.TLabel"
        )
        title_label.pack(pady=(0, 30))
        
        # 输入区域容器
        input_frame = ttk.Frame(self.main_frame, width=360)
        input_frame.pack(fill=tk.BOTH, expand=True, padx=40)
        input_frame.grid_columnconfigure(1, weight=1)
        
        # 奖项名称
        ttk.Label(
            input_frame,
            text="奖项名称:",
            width=8,
            style="Dialog.TLabel"
        ).grid(row=0, column=0, sticky="e", pady=(0, 20))
        
        self.name_entry = ttk.Entry(
            input_frame,
            width=15,  # 统一宽度
            style="Dialog.TEntry"
        )
        self.name_entry.grid(row=0, column=1, sticky="w", pady=(0, 20), padx=(10, 0))
        
        # 数量
        ttk.Label(
            input_frame,
            text="数量:",
            width=8,
            style="Dialog.TLabel"
        ).grid(row=1, column=0, sticky="e", pady=(0, 20))
        
        self.count_spinbox = ttk.Spinbox(
            input_frame,
            from_=1,
            to=999,
            width=15,  # 统一宽度
            style="Dialog.TEntry"
        )
        self.count_spinbox.grid(row=1, column=1, sticky="w", pady=(0, 20), padx=(10, 0))
        
        # 概率
        ttk.Label(
            input_frame,
            text="概率(%):",
            width=8,
            style="Dialog.TLabel"
        ).grid(row=2, column=0, sticky="e")
        
        self.prob_spinbox = ttk.Spinbox(
            input_frame,
            from_=0,
            to=100,
            width=15,  # 统一宽度
            style="Dialog.TEntry"
        )
        self.prob_spinbox.grid(row=2, column=1, sticky="w", padx=(10, 0))

        # 按钮区域
        btn_frame = ttk.Frame(self.main_frame)
        btn_frame.pack(side=tk.BOTTOM, pady=30)
        
        ttk.Button(
            btn_frame,
            text="确定",
            style="Dialog.TButton",
            bootstyle="primary",
            command=self.confirm,
            width=12
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="取消",
            style="Dialog.TButton",
            command=self.destroy,
            width=12
        ).pack(side=tk.LEFT, padx=5)
        
        if edit_mode and initial_data:
            self.name_entry.insert(0, initial_data['name'])
            self.count_spinbox.set(initial_data['count'])
            self.prob_spinbox.set(initial_data['probability'])

    def confirm(self):
        name = self.name_entry.get().strip()
        try:
            count = int(self.count_spinbox.get())
            probability = float(self.prob_spinbox.get())
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")
            return
            
        if not name:
            messagebox.showerror("错误", "请输入奖项名称")
            return
            
        if probability < 0 or probability > 100:
            messagebox.showerror("错误", "概率必须在0-100之间")
            return
            
        self.result = {
            "name": name,
            "count": count,
            "probability": probability
        }
        self.destroy()

class DataManagerDialog(BaseDialog):
    def __init__(self, parent, lottery_system):
        super().__init__(parent, "数据管理", 600, 500)
        self.lottery_system = lottery_system
        
        # 创建标签页
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 参与者列表页
        self.participants_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.participants_frame, text="参与者列表")
        
        # 奖项列表页
        self.prizes_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.prizes_frame, text="奖项列表")
        
        self.setup_participants_view()
        self.setup_prizes_view()
        
    def setup_participants_view(self):
        # 创建表格上方的统计信息
        info_frame = ttk.Frame(self.participants_frame)
        info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.participant_count = ttk.Label(
            info_frame,
            text=f"参与者总数: {len(self.lottery_system.participants)}人",
            style="Dialog.TLabel"
        )
        self.participant_count.pack(side=tk.LEFT)
        
        # 工具栏
        toolbar = ttk.Frame(self.participants_frame)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(
            toolbar,
            text="添加",
            bootstyle="success-outline",
            command=self.add_participant
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="编辑",
            bootstyle="info-outline",
            command=self.edit_participant
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="删除",
            bootstyle="danger-outline",
            command=self.delete_selected_participant
        ).pack(side=tk.LEFT, padx=2)
        
        # 创建表格
        columns = ("姓名", "编号")
        self.participants_tree = ttk.Treeview(
            self.participants_frame,
            columns=columns,
            show="headings",
            height=15,
            selectmode="extended"  # 允许多选
        )
        
        for col in columns:
            self.participants_tree.heading(col, text=col)
            self.participants_tree.column(col, width=150)
            
        self.participants_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(
            self.participants_frame,
            orient=tk.VERTICAL,
            command=self.participants_tree.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.participants_tree.configure(yscrollcommand=scrollbar.set)
        
        # 添加右键菜单
        self.participant_menu = tk.Menu(self, tearoff=0)
        self.participant_menu.add_command(label="编辑", command=self.edit_participant)
        self.participant_menu.add_command(label="删除", command=self.delete_selected_participant)
        
        self.participants_tree.bind("<Button-3>", self.show_participant_menu)
        self.participants_tree.bind("<Double-1>", lambda e: self.edit_participant())
        
        # 加载数据
        self.load_participants()
        
    def setup_prizes_view(self):
        # 创建表格上方的统计信息
        info_frame = ttk.Frame(self.prizes_frame)
        info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.prize_count = ttk.Label(
            info_frame,
            text=f"奖项总数: {len(self.lottery_system.prizes)}个",
            style="Dialog.TLabel"
        )
        self.prize_count.pack(side=tk.LEFT)
        
        # 工具栏
        toolbar = ttk.Frame(self.prizes_frame)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(
            toolbar,
            text="添加",
            bootstyle="success-outline",
            command=self.add_prize
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="编辑",
            bootstyle="info-outline",
            command=self.edit_prize
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="删除",
            bootstyle="danger-outline",
            command=self.delete_selected_prize
        ).pack(side=tk.LEFT, padx=2)
        
        # 创建表格
        columns = ("奖项名称", "数量", "概率(%)", "剩余")
        self.prizes_tree = ttk.Treeview(
            self.prizes_frame,
            columns=columns,
            show="headings",
            height=15,
            selectmode="extended"  # 允许多选
        )
        
        for col in columns:
            self.prizes_tree.heading(col, text=col)
            self.prizes_tree.column(col, width=100)
            
        self.prizes_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(
            self.prizes_frame,
            orient=tk.VERTICAL,
            command=self.prizes_tree.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.prizes_tree.configure(yscrollcommand=scrollbar.set)
        
        # 添加右键菜单
        self.prize_menu = tk.Menu(self, tearoff=0)
        self.prize_menu.add_command(label="编辑", command=self.edit_prize)
        self.prize_menu.add_command(label="删除", command=self.delete_selected_prize)
        
        self.prizes_tree.bind("<Button-3>", self.show_prize_menu)
        self.prizes_tree.bind("<Double-1>", lambda e: self.edit_prize())
        
        # 加载数据
        self.load_prizes()
        
    def load_participants(self):
        self.participants_tree.delete(*self.participants_tree.get_children())
        for p in self.lottery_system.participants:
            self.participants_tree.insert("", tk.END, values=(p['name'], p['id']))
            
    def load_prizes(self):
        self.prizes_tree.delete(*self.prizes_tree.get_children())
        for p in self.lottery_system.prizes:
            self.prizes_tree.insert("", tk.END, values=(
                p['name'], p['count'], p['probability'], p['remaining']
            ))
            
    def refresh_counts(self):
        """刷新统计数据"""
        self.participant_count.config(
            text=f"参与者总数: {len(self.lottery_system.participants)}人"
        )
        self.prize_count.config(
            text=f"奖项总数: {len(self.lottery_system.prizes)}个"
        )
        
    def delete_selected_participant(self):
        selected = self.participants_tree.selection()
        if not selected:
            return
            
        if messagebox.askyesno("确认", "确定要删除选中的参与者吗？"):
            for item in selected:
                values = self.participants_tree.item(item)['values']
                self.lottery_system.remove_participant(values[0])
                self.participants_tree.delete(item)
            self.refresh_counts()
                
    def delete_selected_prize(self):
        selected = self.prizes_tree.selection()
        if not selected:
            return
            
        if messagebox.askyesno("确认", "确定要删除选中的奖项吗？"):
            for item in selected:
                values = self.prizes_tree.item(item)['values']
                self.lottery_system.remove_prize(values[0])
                self.prizes_tree.delete(item)
                
    def show_participant_menu(self, event):
        if self.participants_tree.selection():
            self.participant_menu.post(event.x_root, event.y_root)
            
    def show_prize_menu(self, event):
        if self.prizes_tree.selection():
            self.prize_menu.post(event.x_root, event.y_root)
            
    def edit_participant(self):
        selected = self.participants_tree.selection()
        if not selected:
            return
            
        item = selected[0]
        values = self.participants_tree.item(item)['values']
        dialog = AddParticipantDialog(self, edit_mode=True, initial_data={
            'name': values[0],
            'id': values[1]
        })
        self.wait_window(dialog)
        
        if hasattr(dialog, 'result'):
            self.lottery_system.update_participant(values[0], dialog.result)
            self.participants_tree.item(item, values=(
                dialog.result['name'],
                dialog.result['id']
            ))
            
    def edit_prize(self):
        selected = self.prizes_tree.selection()
        if not selected:
            return
            
        item = selected[0]
        values = self.prizes_tree.item(item)['values']
        dialog = AddPrizeDialog(self, edit_mode=True, initial_data={
            'name': values[0],
            'count': values[1],
            'probability': values[2]
        })
        self.wait_window(dialog)
        
        if hasattr(dialog, 'result'):
            self.lottery_system.update_prize(values[0], dialog.result)
            self.prizes_tree.item(item, values=(
                dialog.result['name'],
                dialog.result['count'],
                dialog.result['probability'],
                dialog.result['count']  # 新添加的奖项，剩余数量等于总数量
            ))
            
    def add_participant(self):
        dialog = AddParticipantDialog(self)
        self.wait_window(dialog)
        if hasattr(dialog, 'result'):
            self.lottery_system.add_participant(
                dialog.result['name'],
                dialog.result['id']
            )
            self.load_participants()
            
    def add_prize(self):
        dialog = AddPrizeDialog(self)
        self.wait_window(dialog)
        if hasattr(dialog, 'result'):
            self.lottery_system.add_prize(
                dialog.result['name'],
                dialog.result['count'],
                dialog.result['probability']
            )
            self.load_prizes()
