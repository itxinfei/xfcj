import tkinter as tk
from tkinter import ttk, messagebox
import random
from typing import Dict, Any
from app.models import DataManager

class LotteryApp:
    def __init__(self, root, settings: Dict[str, Any]):
        """初始化抽奖应用（最终优化版）"""
        print("应用程序初始化开始...")
        self.root = root
        self.settings = settings
        print("应用程序初始化参数设置完成")
        self._initialized = False
        
        # 初始化菜单变量
        self.file_menu = None
        self.edit_menu = None
        self.help_menu = None
        
        # 基础设置
        print("正在进行窗口基础设置...")
        self.root.title("抽奖系统")
        
        # 定义样式常量
        self.STYLES = {
            "font": ("Arial", 12),
            "primary_color": "#2c3e50",
            "secondary_color": "#3498db",
            "hover_color": "#2980b9"
        }
        
        # 设置窗口最小尺寸
        self.root.minsize(800, 600)
        print(f"窗口设置完成：最小尺寸=800x600")
        
        # 初始化核心组件
        print("初始化核心组件...")
        self.data_manager = DataManager()
        print("数据管理器初始化完成")
        
        style = ttk.Style()
        style.theme_use("clam")
        print(f"主题设置完成：当前主题={style.theme_use()}")
        
        # 单次UI初始化流程
        if not self._initialized:
            # 加载数据
            print("开始加载参与者数据...")
            self.participants = self.data_manager.load_participants()
            print(f"加载完成：共{len(self.participants)}位参与者")
        
            print("开始加载奖品数据...")
            self.prizes = self.data_manager.load_prizes()
            print(f"加载完成：共{len(self.prizes)}个奖品")
            
            # 初始化UI
            print("开始初始化用户界面...")
            self._setup_ui()
            print("用户界面初始化完成")
            
            # 初始刷新
            print("开始初始数据刷新...")
            self.refresh_participants_table()
            self.refresh_prizes_table()
            print("初始数据刷新完成")
            
            self._initialized = True
        
    def _after_init(self):
        """初始化完成后处理"""
        print("应用程序初始化完成")
        print(f"加载参与者数量: {len(self.participants)}")
        print(f"加载奖品数量: {len(self.prizes)}")
        
        # 初始刷新表格
        self.refresh_participants_table()
        self.refresh_prizes_table()
        
        # 检查UI状态
        if hasattr(self, 'participants_table'):
            print("参与者表格初始化成功")
        if hasattr(self, 'prizes_table'):
            print("奖品表格初始化成功")
        
        # 初始化核心组件
        self._setup_ui()
        
        # 加载初始数据
        self._load_initial_data()

    def _setup_ui(self):
        """初始化用户界面（优化版）"""
        print("开始初始化UI...")
        
        # 基础窗口设置
        self.root.title("抽奖系统")
        self.root.geometry("1000x700")
        self.root.minsize(800, 600)
        
        # 检查并清理现有UI组件
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 主容器
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        print("主容器创建完成")
        
        # 左侧管理面板（单例）
        if not hasattr(self, 'left_panel'):
            self.left_panel = ttk.Frame(self.main_container, width=250)
            self.left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
            self.left_panel.config(relief=tk.RAISED, borderwidth=1)
            print("左侧面板创建完成")
        
        # 右侧内容区域（单例）
        if not hasattr(self, 'right_panel'):
            self.right_panel = ttk.Frame(self.main_container)
            self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
            print("右侧面板创建完成")
        
        # 参与者管理
        self._setup_participants_ui(self.left_panel)
        
        # 奖品管理
        self._setup_prizes_ui(self.left_panel)
        
        # 抽奖主界面
        self._setup_lottery_ui(self.right_panel)
        
        # 强制刷新
        self.root.update()
        print("UI初始化完成")

    def _setup_participants_ui(self, parent):
        """初始化参与者管理界面"""
        frame = ttk.LabelFrame(parent, text="参与者管理", padding=10)
        frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # 参与者表格
        self.participants_table = ttk.Treeview(
            frame,
            columns=("id", "name", "department"),
            show="headings",
            height=10
        )
        self.participants_table.heading("id", text="ID")
        self.participants_table.heading("name", text="姓名") 
        self.participants_table.heading("department", text="部门")
        
        # 设置列宽
        self.participants_table.column("id", width=100, anchor="center")
        self.participants_table.column("name", width=150, anchor="center")
        self.participants_table.column("department", width=150, anchor="center")
        
        # 添加滚动条
        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.participants_table.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=self.participants_table.xview)
        self.participants_table.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # 先放置表格
        self.participants_table.pack(fill=tk.BOTH, expand=True)
        # 再放置滚动条
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 设置表格样式
        self.participants_table.tag_configure('oddrow', background='#f2f2f2')
        self.participants_table.tag_configure('evenrow', background='#ffffff')
        
        # 操作按钮
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=5)

        # 创建居中的按钮容器
        btn_container = ttk.Frame(btn_frame)
        btn_container.pack(anchor=tk.CENTER)

        # 创建按钮
        btn_add = ttk.Button(btn_container, text="添加", command=self.add_participant)
        btn_edit = ttk.Button(btn_container, text="编辑", command=self.edit_participant)
        btn_delete = ttk.Button(btn_container, text="删除", command=self.delete_participant)

        # 设置按钮大小
        btn_add.config(width=10)
        btn_edit.config(width=10)
        btn_delete.config(width=10)

        # 按钮布局
        btn_add.pack(side=tk.LEFT, padx=2)
        btn_edit.pack(side=tk.LEFT, padx=2)
        btn_delete.pack(side=tk.LEFT, padx=2)
    def _setup_prizes_ui(self, parent):
        """初始化奖品管理界面"""
        frame = ttk.LabelFrame(parent, text="奖品管理", padding=10)
        frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # 奖品表格
        self.prizes_table = ttk.Treeview(
            frame,
            columns=("name", "count", "value"),
            show="headings",
            height=5
        )
        self.prizes_table.heading("name", text="奖品名称")
        self.prizes_table.heading("count", text="数量")
        self.prizes_table.heading("value", text="价值")

        # 设置列宽和对齐方式
        self.prizes_table.column("name", width=150, anchor="center")
        self.prizes_table.column("count", width=100, anchor="center")
        self.prizes_table.column("value", width=100, anchor="center")

        # 添加滚动条
        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.prizes_table.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=self.prizes_table.xview)
        self.prizes_table.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        # 先放置表格
        self.prizes_table.pack(fill=tk.BOTH, expand=True)
        # 再放置滚动条
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)

        # 设置表格样式
        self.prizes_table.tag_configure('oddrow', background='#f2f2f2')
        self.prizes_table.tag_configure('evenrow', background='#ffffff')
        
        # 操作按钮
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(btn_frame, text="添加", command=self.add_prize).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="编辑", command=self.edit_prize).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="删除", command=self.delete_prize).pack(side=tk.LEFT, padx=2)

    def _setup_lottery_ui(self, parent):
        """初始化抽奖主界面（完整版）"""
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 抽奖标签页
        self.lottery_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.lottery_tab, text="抽奖模式")
        self._setup_lottery_tab(self.lottery_tab)
        
        # 点名标签页
        self.roll_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.roll_tab, text="点名模式") 
        self._setup_roll_tab(self.roll_tab)
        
        # 购房抽签标签页
        self.house_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.house_tab, text="购房抽签")
        self._setup_house_tab(self.house_tab)

    def _setup_lottery_tab(self, parent):
        """设置抽奖模式界面"""
        # 主框架
        main_frame = ttk.Frame(parent, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 抽奖按钮
        btn_lottery = ttk.Button(
            main_frame,
            text="开始抽奖",
            command=self.start_lottery,
            style="Large.TButton"
        )
        btn_lottery.pack(pady=30)
        
        # 结果显示框架
        result_frame = ttk.Frame(main_frame, padding=10)
        result_frame.pack(pady=20, fill=tk.X)
        
        # 结果显示区域
        self.lottery_result = ttk.Label(
            result_frame,
            text="等待抽奖...",
            font=("Arial", 20, "bold"),
            style="Result.TLabel"
        )
        self.lottery_result.pack(pady=10)
    def _setup_roll_tab(self, parent):
        """设置点名模式界面"""
        # 点名按钮
        btn_roll = ttk.Button(
            parent,
            text="开始点名",
            command=self.start_roll_call
        )
        btn_roll.pack(pady=20)
        
        # 结果显示区域
        self.roll_result = ttk.Label(
            parent,
            text="等待点名...",
            font=("Arial", 16)
        )
        self.roll_result.pack(pady=10)

    def _setup_house_tab(self, parent):
        """设置购房抽签界面"""
        # 主框架
        main_frame = ttk.Frame(parent, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 抽签按钮
        btn_house = ttk.Button(
            main_frame,
            text="开始抽签",
            command=self.start_house_lottery,
            style="Large.TButton"
        )
        btn_house.pack(pady=30)
        
        # 结果显示框架
        result_frame = ttk.Frame(main_frame, padding=10)
        result_frame.pack(pady=20, fill=tk.X)
        
        # 结果显示区域
        self.house_result = ttk.Label(
            result_frame,
            text="等待抽签...",
            font=("Arial", 20, "bold"),
            style="Result.TLabel"
        )
        self.house_result.pack(pady=10)
    def start_lottery(self):
        """开始抽奖"""
        if not self.participants:
            messagebox.showwarning("警告", "没有可用的参与者")
            return
            
        if not self.prizes:
            messagebox.showwarning("警告", "没有可用的奖品")
            return
            
        winner = random.choice(self.participants)
        prize = random.choice(self.prizes)
        
        self.lottery_result.config(
            text=f"中奖者: {winner.name}\n奖品: {prize.name}"
        )
        
        # 更新奖品数量
        prize.count -= 1
        if prize.count <= 0:
            self.prizes.remove(prize)
        
        self.refresh_prizes_table()

    def start_roll_call(self):
        """开始点名"""
        if not self.participants:
            messagebox.showwarning("警告", "没有可用的参与者")
            return
            
        selected = random.choice(self.participants)
        self.roll_result.config(
            text=f"被点到: {selected.name}\n部门: {selected.department}"
        )

    def start_house_lottery(self):
        """开始购房抽签"""
        if not self.participants:
            messagebox.showwarning("警告", "没有可用的购房者")
            return
            
        winner = random.choice(self.participants)
        self.house_result.config(
            text=f"中签者: {winner.name}\n编号: {winner.id}"
        )

    def add_participant(self):
        """添加新参与者"""
        from tkinter.simpledialog import askstring
        name = askstring("添加参与者", "请输入姓名:")
        if name:
            department = askstring("添加参与者", "请输入部门:")
            if department:
                participant = {
                    "id": f"P{len(self.participants)+1:04d}",
                    "name": name,
                    "department": department
                }
                self.data_manager.add_participant(participant)
                self.refresh_participants_table()

    def refresh_participants_table(self):
        """刷新参与者表格"""
        self.participants_table.delete(*self.participants_table.get_children())
        for p in self.data_manager.load_participants():
            self.participants_table.insert("", tk.END, values=(
                p.id,
                p.name,
                p.department
            ))

    def edit_participant(self):
        """编辑选中参与者"""
        selected = self.participants_table.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要编辑的参与者")
            return
            
        participant_id = self.participants_table.item(selected[0])['values'][0]
        current_data = next(
            (p for p in self.data_manager.load_participants() if p["id"] == participant_id),
            None
        )
        
        if current_data:
            from tkinter.simpledialog import askstring
            new_name = askstring("编辑参与者", "姓名:", initialvalue=current_data["name"])
            if new_name:
                new_dept = askstring("编辑参与者", "部门:", initialvalue=current_data["department"])
                if new_dept:
                    updated = {
                        "id": participant_id,
                        "name": new_name,
                        "department": new_dept
                    }
                    self.data_manager.update_participant(updated)
                    self.refresh_participants_table()

    def delete_participant(self):
        """删除选中参与者"""
        selected = self.participants_table.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的参与者")
            return
            
        if messagebox.askyesno("确认", "确定要删除选中的参与者吗？"):
            participant_id = self.participants_table.item(selected[0])['values'][0]
            self.data_manager.delete_participant(participant_id)
            self.refresh_participants_table()

    def add_prize(self):
        """添加新奖品"""
        from tkinter.simpledialog import askstring
        name = askstring("添加奖品", "奖品名称:")
        if name:
            count = askstring("添加奖品", "奖品数量:")
            if count and count.isdigit():
                value = askstring("添加奖品", "奖品价值:")
                if value and value.isdigit():
                    prize = {
                        "name": name,
                        "count": int(count),
                        "value": int(value),
                        "remaining": int(count)
                    }
                    self.data_manager.add_prize(prize)
                    self.refresh_prizes_table()

    def edit_prize(self):
        """编辑选中奖品"""
        selected = self.prizes_table.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要编辑的奖品")
            return
            
        prize_name = self.prizes_table.item(selected[0])['values'][0]
        current_data = next(
            (p for p in self.data_manager.load_prizes() if p["name"] == prize_name),
            None
        )
        
        if current_data:
            from tkinter.simpledialog import askstring
            new_name = askstring("编辑奖品", "名称:", initialvalue=current_data["name"])
            if new_name:
                new_count = askstring("编辑奖品", "数量:", initialvalue=str(current_data["count"]))
                if new_count and new_count.isdigit():
                    new_value = askstring("编辑奖品", "价值:", initialvalue=str(current_data["value"]))
                    if new_value and new_value.isdigit():
                        updated = {
                            "name": new_name,
                            "count": int(new_count),
                            "value": int(new_value),
                            "remaining": int(new_count)
                        }
                        self.data_manager.update_prize(updated)
                        self.refresh_prizes_table()

    def delete_prize(self):
        """删除选中奖品"""
        selected = self.prizes_table.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的奖品")
            return
            
        if messagebox.askyesno("确认", "确定要删除选中的奖品吗？"):
            prize_name = self.prizes_table.item(selected[0])['values'][0]
            self.data_manager.delete_prize(prize_name)
            self.refresh_prizes_table()

    def refresh_prizes_table(self):
        """
        纯净的奖品表格刷新方法
        仅负责刷新表格数据，不包含任何UI构造代码
        
        功能：
        1. 清空现有表格数据
        2. 从数据管理器加载最新数据
        3. 刷新表格显示
        """
        if not hasattr(self, 'prizes_table'):
            print("警告：奖品表格未初始化")
            return
            
        try:
            print("开始刷新奖品表格...")
            
            # 清空现有数据
            self.prizes_table.delete(*self.prizes_table.get_children())
            
            # 加载并显示数据
            prizes = self.data_manager.load_prizes()
            print(f"加载到{len(prizes)}条奖品数据")
            
            for prize in prizes:
                self.prizes_table.insert("", tk.END, values=(
                    prize.name,
                    prize.count,
                    getattr(prize, 'value', 0)
                ))
                
            print("奖品表格刷新完成")
                
        except Exception as e:
            error_msg = f"刷新奖品表格失败: {str(e)}"
            print(error_msg)
            messagebox.showerror("错误", error_msg)

    def _create_menu_bar(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        
        # 文件菜单
        self.file_menu = tk.Menu(menubar, tearoff=0)
        self.file_menu.add_command(label="新建", command=self._new_file)
        self.file_menu.add_command(label="打开", command=self._open_file)
        self.file_menu.add_command(label="保存", command=self._save_file)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="退出", command=self.root.quit)
        menubar.add_cascade(label="文件", menu=self.file_menu)
        
        # 编辑菜单
        self.edit_menu = tk.Menu(menubar, tearoff=0)
        self.edit_menu.add_command(label="设置", command=self._open_settings)
        self.edit_menu.add_command(label="重置数据", command=self._reset_data)
        menubar.add_cascade(label="编辑", menu=self.edit_menu)
        
        # 视图菜单
        self.view_menu = tk.Menu(menubar, tearoff=0)
        self.view_menu.add_checkbutton(label="工具栏", variable=self.toolbar_var)
        self.view_menu.add_checkbutton(label="状态栏", variable=self.statusbar_var)
        menubar.add_cascade(label="视图", menu=self.view_menu)
        
        # 帮助菜单
        self.help_menu = tk.Menu(menubar, tearoff=0)
        self.help_menu.add_command(label="帮助文档", command=self._show_help)
        self.help_menu.add_command(label="关于", command=self._show_about)
        menubar.add_cascade(label="帮助", menu=self.help_menu)
        
        self.root.config(menu=menubar)

    def _new_file(self):
        """新建文件"""
        if messagebox.askyesno("新建", "确定要创建新文件吗？当前数据将丢失"):
            self.data_manager.reset_data()
            self.refresh_participants_table()
            self.refresh_prizes_table()

    def _open_file(self):
        """打开文件"""
        filepath = filedialog.askopenfilename(
            title="选择数据文件",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        if filepath:
            try:
                self.data_manager.load_from_file(filepath)
                self.refresh_participants_table()
                self.refresh_prizes_table()
            except Exception as e:
                messagebox.showerror("错误", f"加载文件失败: {str(e)}")

    def _save_file(self):
        """保存文件"""
        filepath = filedialog.asksaveasfilename(
            title="保存数据文件",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json")]
        )
        if filepath:
            try:
                self.data_manager.save_to_file(filepath)
                messagebox.showinfo("成功", "文件保存成功")
            except Exception as e:
                messagebox.showerror("错误", f"保存文件失败: {str(e)}")

    def _reset_data(self):
        """重置数据"""
        if messagebox.askyesno("重置", "确定要重置所有数据吗？"):
            self.data_manager.reset_data()
            self.refresh_participants_table()
            self.refresh_prizes_table()

    def _load_initial_data(self):
        """加载初始数据"""
        self.participants = self.data_manager.load_participants()
        self.prizes = self.data_manager.load_prizes()

    def generate_test_data(self):
        """生成测试用的参与者和奖品数据"""
        import random
        from tkinter import messagebox
        
        if not messagebox.askyesno("确认", "这将生成测试数据，可能会覆盖现有数据。继续吗？"):
            return

        # 生成测试参与者
        test_participants = [
            {"id": f"P{1000+i}", "name": f"测试人员{i}", "department": random.choice(["研发部", "市场部", "人事部"])}
            for i in range(1, 11)
        ]
        
        # 生成测试奖品
        test_prizes = [
            {"name": f"奖品{i}", "count": random.randint(5, 20), "value": random.randint(100, 1000)}
            for i in range(1, 6)
        ]

        # 保存测试数据
        self.data_manager.save_participants(test_participants)
        self.data_manager.save_prizes(test_prizes)
        
        # 刷新显示
        if hasattr(self, 'refresh_participants_table'):
            self.refresh_participants_table()
        if hasattr(self, 'refresh_prizes_table'):
            self.refresh_prizes_table()
        
        messagebox.showinfo("完成", "测试数据生成成功！")