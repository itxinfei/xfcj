import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os
import math
from typing import Dict, Any, List
from datetime import datetime

# 尝试导入pygame用于音效
try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    print("pygame未安装，音效功能将被禁用")

class ThemeManager:
    """主题管理器 - 6种精美主题"""

    def __init__(self):
        self.current_theme = "现代简约"
        self.themes = {
            "现代简约": {
                "name": "现代简约",
                "bg_color": "#F8F9FA",
                "text_color": "#2C3E50",
                "winner_color": "#2c5aa0",  # 改为深蓝色
                "primary_color": "#3498DB",
                "secondary_color": "#95A5A6",
                "description": "清新专业的浅色调，适合日常使用"
            },
            "春节喜庆": {
                "name": "春节喜庆",
                "bg_color": "#FFF5F5",
                "text_color": "#8B0000",
                "winner_color": "#8B4513",  # 改为棕色，不用红色
                "primary_color": "#FF6347",
                "secondary_color": "#FFD700",
                "description": "温馨舒适的暖色系，适合春节活动"
            },
            "商务典雅": {
                "name": "商务典雅",
                "bg_color": "#F0F8FF",
                "text_color": "#1E3A8A",
                "winner_color": "#1E40AF",  # 改为深蓝色
                "primary_color": "#1E40AF",
                "secondary_color": "#60A5FA",
                "description": "专业大气的蓝色调，适合企业年会"
            },
            "温馨橙光": {
                "name": "温馨橙光",
                "bg_color": "#FFF8DC",
                "text_color": "#8B4513",
                "winner_color": "#FF8C00",
                "primary_color": "#FF7F50",
                "secondary_color": "#FFA500",
                "description": "舒适温暖的橙色系，适合中秋团圆"
            },
            "森林绿意": {
                "name": "森林绿意",
                "bg_color": "#F0FFF0",
                "text_color": "#006400",
                "winner_color": "#228B22",
                "primary_color": "#32CD32",
                "secondary_color": "#90EE90",
                "description": "清新自然的绿色调，适合环保主题"
            },
            "深邃夜空": {
                "name": "深邃夜空",
                "bg_color": "#1A1A2E",
                "text_color": "#E0E0E0",
                "winner_color": "#533483",
                "primary_color": "#16213E",
                "secondary_color": "#0F3460",
                "description": "优雅神秘的深色系，适合高端场合"
            }
        }

    def get_theme(self, theme_name: str = None) -> Dict[str, str]:
        if theme_name is None:
            theme_name = self.current_theme
        return self.themes.get(theme_name, self.themes["现代简约"])

    def set_theme(self, theme_name: str):
        if theme_name in self.themes:
            self.current_theme = theme_name

    def get_all_themes(self) -> List[str]:
        return list(self.themes.keys())

class AudioManager:
    """音效管理器"""

    def __init__(self):
        self.enabled = PYGAME_AVAILABLE
        self.volume = 0.7
        self.effects = {}

        if self.enabled:
            try:
                pygame.mixer.init()
                self._load_effects()
            except Exception as e:
                print(f"音效初始化失败: {e}")
                self.enabled = False

    def _load_effects(self):
        """加载音效文件"""
        effect_files = {
            "start": "assets/music/start.wav",
            "rolling": "assets/music/rolling.wav",
            "winner": "assets/music/winner.wav",
            "applause": "assets/music/applause.wav"
        }

        for name, filepath in effect_files.items():
            if os.path.exists(filepath):
                try:
                    self.effects[name] = pygame.mixer.Sound(filepath)
                except Exception as e:
                    print(f"加载音效 {name} 失败: {e}")

    def play_effect(self, effect_name: str):
        if self.enabled and effect_name in self.effects:
            try:
                sound = self.effects[effect_name]
                sound.set_volume(self.volume)
                sound.play()
            except Exception as e:
                print(f"播放音效失败: {e}")

    def set_volume(self, volume: float):
        self.volume = max(0.0, min(1.0, volume))

    def toggle_enabled(self):
        self.enabled = not self.enabled and PYGAME_AVAILABLE

# 简单的数据类
class Participant:
    def __init__(self, id=None, name="", department="", phone="", email="", create_time="", **kwargs):
        self.id = id or str(random.randint(1000, 9999))
        self.name = name
        self.department = department
        self.phone = phone
        self.email = email
        self.create_time = create_time

class Prize:
    def __init__(self, id=None, name="", description="", count=1, quantity=1, remaining=1,
                 value=0, category="", create_time="", **kwargs):
        self.id = id or str(random.randint(1000, 9999))
        self.name = name
        self.description = description
        self.count = count or quantity  # 兼容两种字段名
        self.quantity = quantity
        self.remaining = remaining
        self.value = value
        self.category = category
        self.create_time = create_time

class SimpleDataManager:
    def __init__(self):
        self.data_dir = "data"
        os.makedirs(self.data_dir, exist_ok=True)
        self.auto_save = True  # 启用自动保存
        self.backup_dir = os.path.join(self.data_dir, "backups")
        os.makedirs(self.backup_dir, exist_ok=True)

    def load_participants(self) -> List[Participant]:
        """加载参与者数据"""
        try:
            file_path = os.path.join(self.data_dir, "participants.json")
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return [Participant(**item) for item in data]
            else:
                # 返回默认数据
                return [
                    Participant(name="张三", department="技术部"),
                    Participant(name="李四", department="市场部"),
                    Participant(name="王五", department="人事部"),
                    Participant(name="赵六", department="财务部"),
                    Participant(name="钱七", department="技术部"),
                    Participant(name="孙八", department="市场部"),
                ]
        except Exception as e:
            print(f"加载参与者数据失败: {e}")
            return []

    def load_prizes(self) -> List[Prize]:
        """加载奖品数据"""
        try:
            file_path = os.path.join(self.data_dir, "prizes.json")
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return [Prize(**item) for item in data]
            else:
                # 返回默认数据
                return [
                    Prize(name="特等奖", description="iPad Pro", count=1),
                    Prize(name="一等奖", description="iPhone", count=2),
                    Prize(name="二等奖", description="小米手机", count=3),
                    Prize(name="三等奖", description="蓝牙耳机", count=5),
                    Prize(name="纪念奖", description="保温杯", count=10),
                ]
        except Exception as e:
            print(f"加载奖品数据失败: {e}")
            return []

    def save_participants(self, participants: List[Participant]):
        """保存参与者数据"""
        try:
            file_path = os.path.join(self.data_dir, "participants.json")
            data = [{"id": p.id, "name": p.name, "department": p.department, "phone": p.phone}
                   for p in participants]
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存参与者数据失败: {e}")

    def save_prizes(self, prizes: List[Prize]):
        """保存奖品数据"""
        try:
            file_path = os.path.join(self.data_dir, "prizes.json")
            data = [{"id": p.id, "name": p.name, "description": p.description, "count": p.count}
                   for p in prizes]
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存奖品数据失败: {e}")

    def auto_save_data(self, participants=None, prizes=None):
        """自动保存数据"""
        if not self.auto_save:
            return

        try:
            if participants is not None:
                self.save_participants(participants)
            if prizes is not None:
                self.save_prizes(prizes)
            print("数据已自动保存")
        except Exception as e:
            print(f"自动保存失败: {e}")

    def backup_data(self):
        """备份数据"""
        try:
            import shutil
            from datetime import datetime

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_folder = os.path.join(self.backup_dir, f"backup_{timestamp}")

            # 创建备份文件夹
            os.makedirs(backup_folder, exist_ok=True)

            # 备份数据文件
            for filename in ["participants.json", "prizes.json"]:
                src_file = os.path.join(self.data_dir, filename)
                if os.path.exists(src_file):
                    dst_file = os.path.join(backup_folder, filename)
                    shutil.copy2(src_file, dst_file)

            print(f"数据已备份到: {backup_folder}")
            return backup_folder

        except Exception as e:
            print(f"备份失败: {e}")
            return None

    def restore_from_backup(self, backup_folder):
        """从备份恢复数据"""
        try:
            import shutil

            for filename in ["participants.json", "prizes.json"]:
                backup_file = os.path.join(backup_folder, filename)
                if os.path.exists(backup_file):
                    dst_file = os.path.join(self.data_dir, filename)
                    shutil.copy2(backup_file, dst_file)

            print(f"数据已从备份恢复: {backup_folder}")
            return True

        except Exception as e:
            print(f"恢复失败: {e}")
            return False

    def get_backup_list(self):
        """获取备份列表"""
        try:
            backups = []
            if os.path.exists(self.backup_dir):
                for item in os.listdir(self.backup_dir):
                    backup_path = os.path.join(self.backup_dir, item)
                    if os.path.isdir(backup_path) and item.startswith("backup_"):
                        backups.append({
                            'name': item,
                            'path': backup_path,
                            'time': item.replace("backup_", "")
                        })
            return sorted(backups, key=lambda x: x['time'], reverse=True)
        except Exception as e:
            print(f"获取备份列表失败: {e}")
            return []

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
        self.data_manager = SimpleDataManager()
        print("数据管理器初始化完成")

        # 初始化主题和音效管理器
        self.theme_manager = ThemeManager()
        self.audio_manager = AudioManager()
        print(f"主题管理器初始化完成：当前主题={self.theme_manager.current_theme}")
        print(f"音效管理器初始化完成：音效状态={'启用' if self.audio_manager.enabled else '禁用'}")
        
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

            # 初始化中奖记录
            self.winner_history = set()  # 存储已中奖人员ID
            print("中奖记录初始化完成")

            # 初始化UI
            print("开始初始化用户界面...")
            self._setup_ui()
            print("用户界面初始化完成")

            # 设置快捷键
            self.setup_keyboard_shortcuts()
            self.setup_advanced_shortcuts()
            print("快捷键设置完成")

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
        
        # 使用PanedWindow创建可调节的分割面板
        self.paned_window = ttk.PanedWindow(self.main_container, orient=tk.HORIZONTAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True)

        # 左侧管理面板 - 固定宽度但可调节
        self.left_panel = ttk.Frame(self.paned_window, width=280)
        self.paned_window.add(self.left_panel, weight=0)
        print("左侧面板创建完成")

        # 右侧内容区域 - 自适应宽度，占2/3
        self.right_panel = ttk.Frame(self.paned_window)
        self.paned_window.add(self.right_panel, weight=2)  # 权重为2，左侧为0，确保右侧占2/3
        print("右侧面板创建完成")

        # 设置初始位置
        self.root.update_idletasks()
        window_width = self.root.winfo_width()
        self.paned_window.sashpos(0, int(window_width * 0.33))  # 设置分隔线位置在1/3处
        
        # 参与者管理
        print("开始创建参与者管理界面...")
        self._setup_participants_ui(self.left_panel)
        print("参与者管理界面创建完成")

        # 奖品管理
        print("开始创建奖品管理界面...")
        self._setup_prizes_ui(self.left_panel)
        print("奖品管理界面创建完成")

        # 抽奖历史记录
        print("开始创建历史记录界面...")
        self._setup_history_ui(self.left_panel)
        print("历史记录界面创建完成")

        # 开发者信息
        self._setup_developer_info(self.left_panel)

        # 抽奖主界面
        print("开始创建抽奖主界面...")
        self._setup_lottery_ui(self.right_panel)
        print("抽奖主界面创建完成")

        # 强制刷新
        self.root.update()
        print("UI初始化完成")

    def _setup_developer_info(self, parent):
        """设置开发者信息区域"""
        # 开发者信息框架
        dev_frame = ttk.LabelFrame(parent, text="💻 开发者信息", padding=8)
        dev_frame.pack(fill=tk.X, pady=(10, 0), side=tk.BOTTOM)

        # 开发者信息内容
        info_text = """🚀 专业抽奖系统 v4.3.0

👨‍💻 开发者：心飞为你飞
📧 联系方式：747011882@qq.com
🌟 专业定制开发服务
⚡ 持续更新优化中"""

        info_label = tk.Label(
            dev_frame,
            text=info_text,
            font=("Microsoft YaHei UI", 9),
            fg="#666666",
            justify=tk.LEFT,
            anchor="w"
        )
        info_label.pack(fill=tk.X, pady=2)

        # 版权信息
        copyright_label = tk.Label(
            dev_frame,
            text="© 2024 心飞为你飞 版权所有",
            font=("Microsoft YaHei UI", 8),
            fg="#888888",
            justify=tk.CENTER
        )
        copyright_label.pack(fill=tk.X, pady=(5, 0))

    def _setup_participants_ui(self, parent):
        """初始化参与者管理界面 - 优化布局"""
        # 参与者管理框架
        frame = ttk.LabelFrame(parent, text="👥 参与者管理", padding=10)
        frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 统计信息
        self.participant_info_frame = ttk.Frame(frame)
        self.participant_info_frame.pack(fill=tk.X, pady=(0, 10))

        self.participant_count_label = ttk.Label(
            self.participant_info_frame,
            text="总数: 0 人",
            font=("Microsoft YaHei UI", 10, "bold"),
            foreground="#2c3e50"
        )
        self.participant_count_label.pack(side=tk.LEFT)

        # 表格容器
        table_frame = ttk.Frame(frame)
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 参与者表格
        self.participants_table = ttk.Treeview(
            table_frame,
            columns=("no", "id", "name", "department", "phone"),
            show="headings",
            height=8
        )

        # 设置表头
        self.participants_table.heading("no", text="序号")
        self.participants_table.heading("id", text="编号")
        self.participants_table.heading("name", text="姓名")
        self.participants_table.heading("department", text="部门")
        self.participants_table.heading("phone", text="手机号")

        # 设置列宽
        self.participants_table.column("no", width=50, anchor="center")
        self.participants_table.column("id", width=60, anchor="center")
        self.participants_table.column("name", width=80, anchor="center")
        self.participants_table.column("department", width=80, anchor="center")
        self.participants_table.column("phone", width=100, anchor="center")

        # 绑定双击事件
        self.participants_table.bind('<Double-1>', lambda e: self.edit_participant())

        # 垂直滚动条
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical",
                                   command=self.participants_table.yview)
        self.participants_table.configure(yscrollcommand=v_scrollbar.set)

        # 布局表格和滚动条
        self.participants_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 设置表格样式
        self.participants_table.tag_configure('oddrow', background='#f8f9fa')
        self.participants_table.tag_configure('evenrow', background='#ffffff')

        # 操作按钮 - 现代化设计
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X)

        # 按钮样式
        btn_style = {"width": 8, "cursor": "hand2"}

        ttk.Button(btn_frame, text="➕ 添加", command=self.add_participant,
                  **btn_style).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="✏️ 编辑", command=self.edit_participant,
                  **btn_style).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="🗑️ 删除", command=self.delete_participant,
                  **btn_style).pack(side=tk.LEFT, padx=(0, 5))

        # 导入导出按钮
        ttk.Button(btn_frame, text="📥 导入", command=self.import_participants,
                  **btn_style).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(btn_frame, text="📤 导出", command=self.export_participants,
                  **btn_style).pack(side=tk.RIGHT, padx=(5, 0))
    def _setup_prizes_ui(self, parent):
        """初始化奖品管理界面 - 优化布局"""
        # 奖品管理框架
        frame = ttk.LabelFrame(parent, text="🏆 奖品管理", padding=10)
        frame.pack(fill=tk.BOTH, expand=True)

        # 统计信息
        self.prize_info_frame = ttk.Frame(frame)
        self.prize_info_frame.pack(fill=tk.X, pady=(0, 10))

        self.prize_count_label = ttk.Label(
            self.prize_info_frame,
            text="总数: 0 个",
            font=("Microsoft YaHei UI", 10, "bold"),
            foreground="#2c3e50"
        )
        self.prize_count_label.pack(side=tk.LEFT)

        # 表格容器
        table_frame = ttk.Frame(frame)
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 奖品表格
        self.prizes_table = ttk.Treeview(
            table_frame,
            columns=("no", "name", "quantity", "remaining", "value"),
            show="headings",
            height=6
        )

        # 设置表头
        self.prizes_table.heading("no", text="序号")
        self.prizes_table.heading("name", text="奖品名称")
        self.prizes_table.heading("quantity", text="总数")
        self.prizes_table.heading("remaining", text="剩余")
        self.prizes_table.heading("value", text="价值")

        # 设置列宽
        self.prizes_table.column("no", width=50, anchor="center")
        self.prizes_table.column("name", width=120, anchor="w")
        self.prizes_table.column("quantity", width=50, anchor="center")
        self.prizes_table.column("remaining", width=50, anchor="center")
        self.prizes_table.column("value", width=70, anchor="center")

        # 绑定双击事件
        self.prizes_table.bind('<Double-1>', lambda e: self.edit_prize())

        # 垂直滚动条
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical",
                                   command=self.prizes_table.yview)
        self.prizes_table.configure(yscrollcommand=v_scrollbar.set)

        # 布局表格和滚动条
        self.prizes_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 设置表格样式
        self.prizes_table.tag_configure('oddrow', background='#f8f9fa')
        self.prizes_table.tag_configure('evenrow', background='#ffffff')

        # 操作按钮 - 现代化设计
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X)

        # 按钮样式
        btn_style = {"width": 8, "cursor": "hand2"}

        ttk.Button(btn_frame, text="➕ 添加", command=self.add_prize,
                  **btn_style).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="✏️ 编辑", command=self.edit_prize,
                  **btn_style).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="🗑️ 删除", command=self.delete_prize,
                  **btn_style).pack(side=tk.LEFT, padx=(0, 5))

        # 导入导出按钮
        ttk.Button(btn_frame, text="📥 导入", command=self.import_prizes,
                  **btn_style).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(btn_frame, text="📤 导出", command=self.export_prizes,
                  **btn_style).pack(side=tk.RIGHT, padx=(5, 0))

    def _setup_lottery_ui(self, parent):
        """初始化抽奖主界面（完整版）"""
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 抽奖标签页
        print("创建抽奖标签页...")
        self.lottery_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.lottery_tab, text="抽奖模式")
        print("开始设置抽奖标签页内容...")
        self._setup_lottery_tab(self.lottery_tab)
        print("抽奖标签页设置完成")
        
        # 转盘抽奖标签页
        print("创建转盘抽奖标签页...")
        self.wheel_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.wheel_tab, text="🎡 转盘抽奖")
        self._setup_wheel_tab(self.wheel_tab)
        print("转盘抽奖标签页完成")

        # 九宫格抽奖标签页
        print("创建九宫格抽奖标签页...")
        self.grid_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.grid_tab, text="🎯 九宫格抽奖")
        self._setup_grid_tab(self.grid_tab)
        print("九宫格抽奖标签页完成")

        # 点名标签页
        self.roll_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.roll_tab, text="📋 点名模式")
        self._setup_roll_tab(self.roll_tab)

        # 购房抽签标签页
        print("创建购房抽签标签页...")
        self.house_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.house_tab, text="🏠 购房抽签")
        self._setup_house_tab(self.house_tab)
        print("购房抽签标签页完成")

    def _setup_lottery_tab(self, parent):
        """设置抽奖模式界面 - 增强版"""
        # 主框架
        main_frame = ttk.Frame(parent, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 顶部控制区域
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 20))

        # 抽奖设置区域
        settings_frame = ttk.LabelFrame(control_frame, text="抽奖设置", padding=15)
        settings_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        # 公司抬头设置
        company_frame = ttk.Frame(settings_frame)
        company_frame.pack(fill=tk.X, pady=5)
        ttk.Label(company_frame, text="公司抬头:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.company_name = tk.StringVar(value="公司抽奖活动")
        company_entry = ttk.Entry(company_frame, textvariable=self.company_name, width=15)
        company_entry.pack(side=tk.RIGHT)

        # 奖品选择
        prize_frame = ttk.Frame(settings_frame)
        prize_frame.pack(fill=tk.X, pady=5)
        ttk.Label(prize_frame, text="选择奖品:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)

        # 创建奖品下拉框
        self.prize_var = tk.StringVar()
        self.prize_combobox = ttk.Combobox(prize_frame, textvariable=self.prize_var,
                                          width=12, state="readonly")
        self.prize_combobox.pack(side=tk.RIGHT)

        # 绑定选择事件
        self.prize_combobox.bind('<<ComboboxSelected>>', self.on_prize_selected)

        # 抽取人数设置
        count_frame = ttk.Frame(settings_frame)
        count_frame.pack(fill=tk.X, pady=5)
        ttk.Label(count_frame, text="抽取人数:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.winner_count = tk.IntVar(value=1)
        count_spinbox = ttk.Spinbox(count_frame, from_=1, to=10, width=8, textvariable=self.winner_count)
        count_spinbox.pack(side=tk.RIGHT)

        # 防重复中奖设置（临时简化）
        try:
            self.no_repeat_winner = tk.BooleanVar(value=True)
            print("防重复中奖设置初始化完成")
        except Exception as e:
            print(f"防重复中奖设置失败: {e}")
            self.no_repeat_winner = tk.BooleanVar(value=False)

        # 字体大小设置
        font_frame = ttk.Frame(settings_frame)
        font_frame.pack(fill=tk.X, pady=5)
        ttk.Label(font_frame, text="字体大小:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.font_size = tk.IntVar(value=48)
        font_spinbox = ttk.Spinbox(font_frame, from_=20, to=80, width=8, textvariable=self.font_size,
                                  command=self.update_display_font)
        font_spinbox.pack(side=tk.RIGHT)

        # 滚动速度设置
        speed_frame = ttk.Frame(settings_frame)
        speed_frame.pack(fill=tk.X, pady=5)
        ttk.Label(speed_frame, text="滚动速度:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.scroll_speed = tk.IntVar(value=100)  # 毫秒
        speed_spinbox = ttk.Spinbox(speed_frame, from_=50, to=500, width=8, textvariable=self.scroll_speed)
        speed_spinbox.pack(side=tk.RIGHT)

        # 显示样式设置区域
        style_frame = ttk.LabelFrame(control_frame, text="显示样式", padding=15)
        style_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        # 背景颜色设置 - 默认白色
        bg_color_frame = ttk.Frame(style_frame)
        bg_color_frame.pack(fill=tk.X, pady=5)
        ttk.Label(bg_color_frame, text="背景颜色:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.bg_color = tk.StringVar(value="#ffffff")  # 改为白色背景
        bg_color_btn = tk.Button(bg_color_frame, text="选择", width=8,
                                command=self.choose_bg_color, bg=self.bg_color.get())
        bg_color_btn.pack(side=tk.RIGHT)
        self.bg_color_btn = bg_color_btn

        # 文字颜色设置 - 改为深色以配合白色背景
        text_color_frame = ttk.Frame(style_frame)
        text_color_frame.pack(fill=tk.X, pady=5)
        ttk.Label(text_color_frame, text="文字颜色:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.text_color = tk.StringVar(value="#2c3e50")  # 改为深色文字
        text_color_btn = tk.Button(text_color_frame, text="选择", width=8,
                                  command=self.choose_text_color, bg=self.text_color.get())
        text_color_btn.pack(side=tk.RIGHT)
        self.text_color_btn = text_color_btn

        # 中奖颜色设置 - 改为深蓝色，不使用红色
        winner_color_frame = ttk.Frame(style_frame)
        winner_color_frame.pack(fill=tk.X, pady=5)
        ttk.Label(winner_color_frame, text="中奖颜色:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.winner_color = tk.StringVar(value="#2c5aa0")  # 改为深蓝色
        winner_color_btn = tk.Button(winner_color_frame, text="选择", width=8,
                                    command=self.choose_winner_color, bg=self.winner_color.get())
        winner_color_btn.pack(side=tk.RIGHT)
        self.winner_color_btn = winner_color_btn

        # 文字大小设置
        try:
            font_size_frame = ttk.Frame(style_frame)
            font_size_frame.pack(fill=tk.X, pady=5)
            ttk.Label(font_size_frame, text="文字大小:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)

            self.display_font_size = tk.IntVar(value=48)  # 和全屏模式一样的字体大小
            font_size_scale = ttk.Scale(
                font_size_frame,
                from_=16,
                to=72,
                variable=self.display_font_size,
                orient=tk.HORIZONTAL,
                command=self.update_display_font_size
            )
            font_size_scale.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))

            # 文字大小数值显示和直接输入
            size_input_frame = ttk.Frame(font_size_frame)
            size_input_frame.pack(side=tk.RIGHT, padx=(5, 10))

            self.font_size_entry = tk.Entry(size_input_frame, width=4, justify=tk.CENTER)
            self.font_size_entry.pack(side=tk.LEFT)
            self.font_size_entry.insert(0, "48")
            self.font_size_entry.bind('<Return>', self.on_font_size_entry)
            self.font_size_entry.bind('<FocusOut>', self.on_font_size_entry)

            ttk.Label(size_input_frame, text="px").pack(side=tk.LEFT, padx=(2, 0))
            print("文字大小设置创建完成")
        except Exception as e:
            print(f"创建文字大小设置失败: {e}")
            self.display_font_size = tk.IntVar(value=32)

        # 文字样式设置（简化版）
        try:
            self.font_bold = tk.BooleanVar(value=True)
            self.font_italic = tk.BooleanVar(value=False)
            print("文字样式变量初始化完成")
        except Exception as e:
            print(f"创建文字样式设置失败: {e}")
            self.font_bold = tk.BooleanVar(value=True)
            self.font_italic = tk.BooleanVar(value=False)

        # 字体和显示设置（简化版）
        try:
            self.font_family = tk.StringVar(value="Microsoft YaHei UI")
            self.single_line_mode = tk.BooleanVar(value=False)  # 默认多行显示，更美观
            print("字体和显示设置变量初始化完成")
        except Exception as e:
            print(f"创建字体和显示设置失败: {e}")
            self.font_family = tk.StringVar(value="Microsoft YaHei UI")
            self.single_line_mode = tk.BooleanVar(value=True)

        print("文字设置控件创建完成")

        # 滚动效果设置
        effect_frame = ttk.Frame(style_frame)
        effect_frame.pack(fill=tk.X, pady=5)
        ttk.Label(effect_frame, text="滚动效果:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.scroll_effect = tk.StringVar(value="简单")
        effect_combo = ttk.Combobox(effect_frame, textvariable=self.scroll_effect, width=8,
                                   values=["简单", "旋转"], state="readonly")
        effect_combo.pack(side=tk.RIGHT)
        effect_combo.current(0)

        # 其他功能按钮区域
        other_frame = ttk.LabelFrame(control_frame, text="其他功能", padding=15)
        other_frame.pack(side=tk.RIGHT, fill=tk.Y)

        # 全屏显示按钮
        ttk.Button(other_frame, text="🖥 全屏显示", command=self.show_fullscreen,
                  width=12).pack(pady=2)

        # 保存结果按钮
        ttk.Button(other_frame, text="💾 保存结果", command=self.save_results,
                  width=12).pack(pady=2)

        # 重置系统按钮
        ttk.Button(other_frame, text="🔄 重置系统", command=self.reset_lottery,
                  width=12).pack(pady=2)

        # 中奖状态显示
        try:
            self.winner_status_label = ttk.Label(
                other_frame,
                text="防重复中奖已启用",
                font=("Microsoft YaHei UI", 8),
                foreground="#666666"
            )
            self.winner_status_label.pack(pady=(10, 0))

            # 定时更新中奖状态（延迟执行）
            self.root.after(2000, self.update_winner_status)
        except Exception as e:
            print(f"创建中奖状态显示失败: {e}")

        # 主显示区域 - 去掉边框，更简洁
        display_container = ttk.Frame(main_frame)
        display_container.pack(fill=tk.BOTH, expand=True, pady=(20, 0))

        # 公司抬头显示
        company_title_frame = ttk.Frame(display_container)
        company_title_frame.pack(fill=tk.X, pady=(0, 10))

        self.company_title_label = ttk.Label(
            company_title_frame,
            text=self.company_name.get(),
            font=("Microsoft YaHei UI", 16, "bold"),
            foreground="#2c3e50"
        )
        self.company_title_label.pack()

        # 显示区域标题 - 减少空间占用，大屏风格
        title_frame = ttk.Frame(display_container)
        title_frame.pack(fill=tk.X, pady=(0, 5))  # 减少标题区域的垂直空间

        ttk.Label(title_frame, text="🎯 抽奖结果",
                 font=("Microsoft YaHei UI", 12, "bold")).pack()  # 减小标题字体

        # 结果显示区域 - 全屏风格设计，黑色背景
        self.display_bg_frame = tk.Frame(display_container, bg='black', relief=tk.FLAT, bd=0)
        self.display_bg_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)  # 无边距，最大化显示区域

        # 配置网格权重，确保自适应
        self.display_bg_frame.grid_rowconfigure(0, weight=1)
        self.display_bg_frame.grid_columnconfigure(0, weight=1)

        # 优化抽奖结果显示 - 确保文字不被遮挡
        initial_text = f"🎉{self.company_name.get()}🎉\n\n点击'开始抽奖'开始"

        # 创建抽奖结果标签，支持字体设置
        try:
            # 获取字体设置，和全屏模式一样的字体大小
            font_size = self.display_font_size.get() if hasattr(self, 'display_font_size') else 48  # 和全屏模式一样
            font_family = self.font_family.get() if hasattr(self, 'font_family') else "Microsoft YaHei UI"

            # 构建字体样式
            font_style = []
            if hasattr(self, 'font_bold') and self.font_bold.get():
                font_style.append("bold")
            if hasattr(self, 'font_italic') and self.font_italic.get():
                font_style.append("italic")

            font_tuple = (font_family, font_size) + tuple(font_style)

            # 根据单行模式调整初始文本
            if hasattr(self, 'single_line_mode') and self.single_line_mode.get():
                display_text = initial_text.replace('\n', ' ').strip()
                wraplength = 0  # 不换行
            else:
                display_text = initial_text
                wraplength = 800  # 允许换行

            # 全屏风格：黑色背景，白色文字
            self.lottery_result = tk.Label(
                self.display_bg_frame,
                text=display_text,
                font=font_tuple,
                bg='black',  # 黑色背景，全屏风格
                fg='white',  # 白色文字，高对比度
                justify=tk.CENTER,
                wraplength=wraplength,
                anchor="center",
                relief=tk.FLAT,
                bd=0
            )
            self.lottery_result.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)  # 减少边距，增大显示区域
            print(f"抽奖结果标签创建成功，字体: {font_tuple}")

        except Exception as e:
            print(f"创建抽奖结果标签失败: {e}")
            # 创建一个简单的标签作为备用（全屏风格）
            self.lottery_result = tk.Label(
                self.display_bg_frame,
                text="抽奖系统",
                font=("Microsoft YaHei UI", 48, "bold"),
                bg="black",  # 黑色背景
                fg="white",  # 白色文字
                justify=tk.CENTER,
                wraplength=0
            )
            self.lottery_result.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)  # 减少边距，增大显示区域

        # 确保抽奖结果区域有足够空间
        self.display_bg_frame.grid_rowconfigure(0, weight=3)  # 给抽奖结果更多空间

        # 创建浮动控制按钮容器（全屏风格）
        self.floating_controls = tk.Frame(self.display_bg_frame, bg='black')  # 黑色背景
        self.floating_controls.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))  # 减少按钮区域的边距

        # 配置网格权重
        self.display_bg_frame.grid_rowconfigure(0, weight=1)  # 结果显示区域占主要空间
        self.display_bg_frame.grid_rowconfigure(1, weight=0)  # 按钮区域固定高度

        # 创建按钮容器，居中显示（全屏风格）
        button_container = tk.Frame(self.floating_controls, bg='black')  # 黑色背景
        button_container.pack(expand=True)

        # 开始抽奖按钮 - 紧凑样式，大屏风格
        self.start_btn = tk.Button(
            button_container,
            text="🎲 开始抽奖",
            command=self.start_lottery,
            font=("Microsoft YaHei UI", 12, "bold"),  # 减小按钮字体
            bg="#4CAF50",  # 绿色
            fg="white",
            relief=tk.FLAT,
            bd=0,
            padx=15,  # 减小按钮内边距
            pady=8,   # 减小按钮内边距
            cursor="hand2",
            activebackground="#45a049",
            activeforeground="white"
        )
        self.start_btn.pack(side=tk.LEFT, padx=8)  # 减小按钮间距

        # 停止抽奖按钮 - 紧凑样式，大屏风格
        self.stop_btn = tk.Button(
            button_container,
            text="⏹ 停止抽奖",
            command=self.stop_lottery,
            font=("Microsoft YaHei UI", 12, "bold"),  # 减小按钮字体
            bg="#f44336",  # 红色
            fg="white",
            relief=tk.FLAT,
            bd=0,
            padx=15,  # 减小按钮内边距
            pady=8,   # 减小按钮内边距
            cursor="hand2",
            state=tk.DISABLED,
            activebackground="#da190b",
            activeforeground="white"
        )
        self.stop_btn.pack(side=tk.LEFT, padx=10)

        # 添加按钮悬停效果
        self._add_button_hover_effects()

        # 绑定窗口大小变化事件
        self.root.bind('<Configure>', self.on_window_resize)

    def on_window_resize(self, event=None):
        """窗口大小变化时自动调整显示"""
        if event and event.widget != self.root:
            return

        # 延迟执行，避免频繁调用
        if hasattr(self, '_resize_timer'):
            self.root.after_cancel(self._resize_timer)
        self._resize_timer = self.root.after(100, self.adjust_display_size)

    def adjust_display_size(self):
        """自适应调整显示区域"""
        try:
            # 更新窗口信息
            self.root.update_idletasks()

            # 调整抽奖结果显示
            if hasattr(self, 'lottery_result') and self.lottery_result.winfo_exists():
                self.adjust_label_size(self.lottery_result)

            # 调整点名结果显示
            if hasattr(self, 'roll_result') and self.roll_result.winfo_exists():
                self.adjust_label_size(self.roll_result)

            # 调整购房抽签显示
            if hasattr(self, 'house_result') and self.house_result.winfo_exists():
                self.adjust_label_size(self.house_result)

        except Exception as e:
            # 忽略调整大小的错误，不影响主要功能
            pass

    def adjust_label_size(self, label):
        """调整标签的字体大小和换行"""
        try:
            # 获取标签的实际大小
            width = label.winfo_width()
            height = label.winfo_height()

            if width <= 10 or height <= 10:
                return

            # 获取文字内容
            text = label.cget('text')
            if not text:
                return

            # 计算换行长度
            wrap_length = max(200, int(width * 0.9))

            # 更新标签
            label.config(wraplength=wrap_length)

        except Exception as e:
            # 忽略错误
            pass

        # 删除状态栏

        # 初始化抽奖状态
        self.is_running = False

        # 初始化历史记录
        self.lottery_history = []

        # 初始化奖品下拉框
        self.update_prize_combobox()

    def _add_button_hover_effects(self):
        """添加按钮悬停效果"""
        def on_enter_start(event):
            if self.start_btn['state'] != tk.DISABLED:
                self.start_btn.config(bg="#45a049", relief=tk.RAISED, bd=2)

        def on_leave_start(event):
            if self.start_btn['state'] != tk.DISABLED:
                self.start_btn.config(bg="#4CAF50", relief=tk.FLAT, bd=0)

        def on_enter_stop(event):
            if self.stop_btn['state'] != tk.DISABLED:
                self.stop_btn.config(bg="#da190b", relief=tk.RAISED, bd=2)

        def on_leave_stop(event):
            if self.stop_btn['state'] != tk.DISABLED:
                self.stop_btn.config(bg="#f44336", relief=tk.FLAT, bd=0)

        # 绑定悬停事件
        self.start_btn.bind("<Enter>", on_enter_start)
        self.start_btn.bind("<Leave>", on_leave_start)
        self.stop_btn.bind("<Enter>", on_enter_stop)
        self.stop_btn.bind("<Leave>", on_leave_stop)

    def _setup_history_ui(self, parent):
        """设置抽奖历史记录界面"""
        # 历史记录框架
        history_frame = ttk.LabelFrame(parent, text="📋 抽奖历史", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        # 历史记录列表
        history_list_frame = ttk.Frame(history_frame)
        history_list_frame.pack(fill=tk.BOTH, expand=True)

        # 创建历史记录表格
        columns = ("no", "time", "winner", "prize")
        self.history_tree = ttk.Treeview(history_list_frame, columns=columns, show="headings", height=8)

        # 设置表头
        self.history_tree.heading("no", text="序号")
        self.history_tree.heading("time", text="时间")
        self.history_tree.heading("winner", text="中奖者")
        self.history_tree.heading("prize", text="奖品")

        # 设置列宽
        self.history_tree.column("no", width=50, anchor="center")
        self.history_tree.column("time", width=80, anchor="center")
        self.history_tree.column("winner", width=60, anchor="center")
        self.history_tree.column("prize", width=80, anchor="center")

        # 添加滚动条
        history_scrollbar = ttk.Scrollbar(history_list_frame, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=history_scrollbar.set)

        # 布局
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        history_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 设置表格样式
        self.history_tree.tag_configure('oddrow', background='#f8f9fa')
        self.history_tree.tag_configure('evenrow', background='#ffffff')

        # 底部按钮
        history_btn_frame = ttk.Frame(history_frame)
        history_btn_frame.pack(fill=tk.X, pady=(10, 0))

        # 清空历史按钮
        ttk.Button(history_btn_frame, text="清空历史",
                  command=self.clear_history, width=10).pack(side=tk.LEFT, padx=(0, 5))

        # 导出历史按钮
        ttk.Button(history_btn_frame, text="导出历史",
                  command=self.export_history, width=10).pack(side=tk.LEFT)

    def _setup_roll_tab(self, parent):
        """设置点名模式界面 - 美化版"""
        # 主框架
        main_frame = ttk.Frame(parent, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 控制区域
        control_frame = ttk.LabelFrame(main_frame, text="点名控制", padding=15)
        control_frame.pack(fill=tk.X, pady=(0, 20))

        # 点名按钮
        self.roll_start_btn = ttk.Button(
            control_frame,
            text="🎯 开始点名",
            command=self.start_roll_call,
            style="Info.TButton",
            width=15
        )
        self.roll_start_btn.pack(side=tk.LEFT, padx=10)

        # 停止点名按钮
        self.roll_stop_btn = ttk.Button(
            control_frame,
            text="⏹ 停止点名",
            command=self.stop_roll_call,
            style="Warning.TButton",
            width=15,
            state=tk.DISABLED
        )
        self.roll_stop_btn.pack(side=tk.LEFT, padx=10)

        # 显示区域 - 优化布局
        display_container = ttk.Frame(main_frame)
        display_container.pack(fill=tk.BOTH, expand=True, pady=(20, 0))

        # 显示区域标题
        title_frame = ttk.Frame(display_container)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(title_frame, text="🎯 点名结果",
                 font=("Microsoft YaHei UI", 14, "bold")).pack()

        # 结果显示区域
        display_bg_frame = tk.Frame(display_container, bg="#1a1a1a", relief=tk.FLAT, bd=0)
        display_bg_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 获取统一的字体设置
        font_size = self.display_font_size.get() if hasattr(self, 'display_font_size') else 48
        font_family = self.font_family.get() if hasattr(self, 'font_family') else "Microsoft YaHei UI"

        # 构建字体样式
        font_style = []
        if hasattr(self, 'font_bold') and self.font_bold.get():
            font_style.append("bold")
        if hasattr(self, 'font_italic') and self.font_italic.get():
            font_style.append("italic")

        font_tuple = (font_family, font_size) + tuple(font_style)

        # 根据单行模式调整初始文本
        if hasattr(self, 'single_line_mode') and self.single_line_mode.get():
            initial_text = "🎯点名系统 - 点击'开始点名'开始🎯"
            wraplength = 0
        else:
            initial_text = "🎯点名系统🎯\n\n点击'开始点名'开始"
            wraplength = 500

        self.roll_result = tk.Label(
            display_bg_frame,
            text=initial_text,
            font=font_tuple,
            bg="#1a1a1a",
            fg="#ffffff",
            justify=tk.CENTER,
            wraplength=wraplength
        )
        self.roll_result.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 初始化点名状态
        self.roll_running = False


    def update_display_font(self):
        """更新显示字体大小"""
        try:
            size = self.font_size.get()
            self.lottery_result.config(font=("Microsoft YaHei UI", size, "bold"))
            # 更新公司抬头
            if hasattr(self, 'company_title_label'):
                self.company_title_label.config(text=self.company_name.get())
        except:
            pass

    def choose_bg_color(self):
        """选择背景颜色"""
        try:
            from tkinter import colorchooser
            color = colorchooser.askcolor(color=self.bg_color.get())[1]
            if color:
                self.bg_color.set(color)
                self.bg_color_btn.config(bg=color)
                if hasattr(self, 'display_bg_frame'):
                    self.display_bg_frame.config(bg=color)
                if hasattr(self, 'lottery_result'):
                    self.lottery_result.config(bg=color)
                if hasattr(self, 'floating_controls'):
                    self.floating_controls.config(bg=color)
                    # 更新按钮容器背景
                    for child in self.floating_controls.winfo_children():
                        if isinstance(child, tk.Frame):
                            child.config(bg=color)
        except Exception as e:
            print(f"选择背景颜色失败: {e}")

    def choose_text_color(self):
        """选择文字颜色"""
        try:
            from tkinter import colorchooser
            color = colorchooser.askcolor(color=self.text_color.get())[1]
            if color:
                self.text_color.set(color)
                self.text_color_btn.config(bg=color)
                if hasattr(self, 'lottery_result'):
                    self.lottery_result.config(fg=color)
        except Exception as e:
            print(f"选择文字颜色失败: {e}")

    def choose_winner_color(self):
        """选择中奖颜色"""
        try:
            from tkinter import colorchooser
            color = colorchooser.askcolor(color=self.winner_color.get())[1]
            if color:
                self.winner_color.set(color)
                self.winner_color_btn.config(bg=color)
        except Exception as e:
            print(f"选择中奖颜色失败: {e}")

    def on_prize_selected(self, event=None):
        """奖品选择事件处理"""
        selected_prize = self.prize_var.get()
        if not selected_prize:
            return

        # 查找选中的奖品
        self.selected_prize = None
        for prize in self.prizes:
            if f"{prize.name} ({prize.count}个)" == selected_prize:
                self.selected_prize = prize
                break

        # 更新显示
        if self.selected_prize:
            self.lottery_result.config(
                text=f"已选择奖品: {self.selected_prize.name}\n\n点击'开始抽奖'开始",
                fg="#4488ff"
            )

    def update_prize_combobox(self):
        """更新奖品下拉框"""
        if not hasattr(self, 'prize_combobox'):
            return

        # 清空下拉框
        self.prize_combobox['values'] = []

        # 添加奖品
        prize_list = []
        for prize in self.prizes:
            if prize.count > 0:  # 只显示有剩余数量的奖品
                prize_list.append(f"{prize.name} ({prize.count}个)")

        if prize_list:
            self.prize_combobox['values'] = prize_list
            if not self.prize_var.get():  # 只在没有选择时设置默认值
                self.prize_combobox.current(0)  # 选择第一个奖品
                self.on_prize_selected()  # 触发选择事件
        else:
            self.prize_var.set("")

    def update_history_display(self):
        """更新历史记录显示"""
        if not hasattr(self, 'history_tree'):
            return

        # 清空表格
        self.history_tree.delete(*self.history_tree.get_children())

        # 显示最近的20条记录
        recent_history = self.lottery_history[-20:] if len(self.lottery_history) > 20 else self.lottery_history

        # 填充数据（倒序显示，最新的在上面）
        for i, record in enumerate(reversed(recent_history)):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            # 简化时间显示
            time_str = record['time'].split(' ')[1][:5]  # 只显示时:分
            self.history_tree.insert("", tk.END, values=(
                i + 1,  # 序号从1开始
                time_str,
                record['winner'],
                record['prize']
            ), tags=(tag,))

    def clear_history(self):
        """清空历史记录"""
        if messagebox.askyesno("确认", "确定要清空所有历史记录吗？"):
            self.lottery_history.clear()
            self.update_history_display()
            messagebox.showinfo("成功", "历史记录已清空")

    def export_history(self):
        """导出历史记录"""
        if not self.lottery_history:
            messagebox.showinfo("提示", "暂无历史记录")
            return

        filename = f"抽奖历史_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("抽奖历史记录\n")
                f.write("=" * 50 + "\n")
                for record in self.lottery_history:
                    f.write(f"时间: {record['time']}\n")
                    f.write(f"类型: {record['type']}\n")
                    f.write(f"中奖者: {record['winner']}\n")
                    f.write(f"奖品: {record['prize']}\n")
                    f.write(f"部门: {record['department']}\n")
                    f.write("-" * 30 + "\n")
            messagebox.showinfo("成功", f"历史记录已导出到 {filename}")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {e}")

    def start_lottery(self):
        """开始抽奖 - 带动画效果"""
        if not self.participants:
            messagebox.showwarning("警告", "没有可用的参与者")
            return

        if not self.prizes:
            messagebox.showwarning("警告", "没有可用的奖品")
            return

        # 开始抽奖动画
        self.is_running = True
        self.start_btn.config(state=tk.DISABLED, bg="#cccccc", cursor="")
        self.stop_btn.config(state=tk.NORMAL, bg="#f44336", cursor="hand2")

        # 播放开始音效
        self.audio_manager.play_effect("start")

        self.animate_lottery()

    def animate_lottery(self):
        """抽奖动画效果 - 稳定的滚动效果"""
        if self.is_running:
            # 随机显示参与者姓名
            participant = random.choice(self.participants)
            company_text = self.company_name.get()

            # 使用新的格式化方法
            effect = self.scroll_effect.get() if hasattr(self, 'scroll_effect') else "简单"
            base_text = self.get_formatted_rolling_text(participant.name, company_text, effect)

            # 保持稳定的文字颜色和格式，避免跳动
            stable_color = "#FFD700"  # 金色，在动画过程中保持稳定

            # 获取当前字体设置，确保格式一致
            size = self.display_font_size.get()
            family = self.font_family.get()
            font_style = []
            if self.font_bold.get():
                font_style.append("bold")
            if self.font_italic.get():
                font_style.append("italic")
            font_tuple = (family, size) + tuple(font_style)

            # 根据单行模式调整文本格式
            if self.single_line_mode.get():
                display_text = base_text.replace('\n', ' ').strip()
                wraplength = 0
            else:
                display_text = base_text
                wraplength = 800

            # 一次性设置所有属性，避免多次更新导致的跳动
            self.lottery_result.config(
                text=display_text,
                fg=stable_color,
                font=font_tuple,
                wraplength=wraplength
            )

            # 播放滚动音效（间隔播放，避免过于频繁）
            if hasattr(self, '_sound_counter'):
                self._sound_counter += 1
            else:
                self._sound_counter = 0

            if self._sound_counter % 5 == 0:  # 每5次动画播放一次音效，减少频率
                self.audio_manager.play_effect("rolling")

            # 使用设置的滚动速度
            speed = self.scroll_speed.get()
            self.root.after(speed, self.animate_lottery)

    def stop_lottery(self):
        """停止抽奖并显示结果"""
        if not self.is_running:
            return

        self.is_running = False
        self.start_btn.config(state=tk.NORMAL, bg="#4CAF50", cursor="hand2")
        self.stop_btn.config(state=tk.DISABLED, bg="#cccccc", cursor="")

        # 播放中奖音效
        self.audio_manager.play_effect("winner")

        # 重置音效计数器
        self._sound_counter = 0

        # 抽取结果 - 支持防重复中奖
        count = self.winner_count.get()

        # 获取可参与抽奖的人员
        available_participants = self.participants
        if self.no_repeat_winner.get() and hasattr(self, 'winner_history'):
            # 过滤掉已中奖的人员
            available_participants = [
                p for p in self.participants
                if getattr(p, 'id', getattr(p, 'name', '')) not in self.winner_history
            ]

            if not available_participants:
                messagebox.showinfo("提示", "所有人员都已中奖！\n请重置中奖记录或关闭防重复中奖功能。")
                return

        count = min(count, len(available_participants))
        winners = random.sample(available_participants, count)

        # 记录中奖人员（如果启用防重复中奖）
        if self.no_repeat_winner.get() and hasattr(self, 'winner_history'):
            for winner in winners:
                winner_id = getattr(winner, 'id', getattr(winner, 'name', ''))
                self.winner_history.add(winner_id)

        # 使用选中的奖品
        prize = getattr(self, 'selected_prize', None)
        if not prize and self.prizes:
            prize = self.prizes[0]  # 默认使用第一个奖品

        # 显示结果 - 使用新的格式化方法
        company_text = self.company_name.get()
        prize_name = prize.name if prize else None

        if count == 1:
            # 单人中奖
            result_text = self.get_formatted_result_text(winners[0].name, prize_name, company_text)
        else:
            # 多人中奖
            winners_text = "、".join([w.name for w in winners[:3]])  # 最多显示3个人名
            if len(winners) > 3:
                winners_text += f" 等{len(winners)}人"
            result_text = self.get_formatted_result_text(winners_text, prize_name, company_text)

        # 使用和全屏模式一样的颜色设置
        winner_color = self.text_color.get() if hasattr(self, 'text_color') else 'white'
        bg_color = self.bg_color.get() if hasattr(self, 'bg_color') else 'black'

        # 应用结果显示，保持稳定的格式
        # 获取当前字体设置
        size = self.display_font_size.get()
        family = self.font_family.get()
        font_style = []
        if self.font_bold.get():
            font_style.append("bold")
        if self.font_italic.get():
            font_style.append("italic")
        font_tuple = (family, size) + tuple(font_style)

        # 根据单行模式调整文本格式
        if self.single_line_mode.get():
            display_text = result_text.replace('\n', ' ').strip()
            wraplength = 0
        else:
            display_text = result_text
            wraplength = 800

        # 一次性设置所有属性，避免多次更新导致的跳动
        self.lottery_result.config(
            text=display_text,
            fg=winner_color,
            bg=bg_color,
            font=font_tuple,
            wraplength=wraplength
        )

        # 强制刷新显示
        self.lottery_result.update_idletasks()

        print(f"抽奖结果显示: {result_text[:50]}...")  # 调试信息
        # 删除状态栏更新

        # 保存到历史记录
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        prize_name = prize.name if prize else "未知奖品"
        for winner in winners:
            history_record = {
                'time': timestamp,
                'type': '抽奖',
                'winner': winner.name,
                'prize': prize_name,
                'department': getattr(winner, 'department', ''),
                'count': count
            }
            self.lottery_history.append(history_record)

        # 更新历史记录显示
        self.update_history_display()

        # 更新奖品数量
        if prize:
            prize.count -= 1
            if prize.count <= 0:
                # 安全地移除奖品
                try:
                    self.prizes.remove(prize)
                except ValueError:
                    # 如果奖品不在列表中，尝试按名称查找并移除
                    self.prizes = [p for p in self.prizes if p.name != prize.name]
                self.refresh_prizes_table()

    def show_fullscreen(self):
        """全屏显示 - 专业抽奖软件风格"""
        # 检查是否已经有全屏窗口
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window.winfo_exists():
            self.fullscreen_window.focus_set()
            return

        # 获取当前活动标签页
        current_tab = self.notebook.index(self.notebook.select())

        # 创建全屏窗口
        self.fullscreen_window = tk.Toplevel(self.root)
        self.fullscreen_window.title("全屏抽奖")
        self.fullscreen_window.attributes('-fullscreen', True)
        self.fullscreen_window.configure(bg='black')

        # 获取屏幕尺寸
        screen_width = self.fullscreen_window.winfo_screenwidth()
        screen_height = self.fullscreen_window.winfo_screenheight()

        # 创建主容器 - 使用网格布局
        main_container = tk.Frame(self.fullscreen_window, bg='black')
        main_container.pack(fill=tk.BOTH, expand=True)
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_columnconfigure(0, weight=1)

        # 顶部标题
        title_frame = tk.Frame(main_container, bg='black', height=60)
        title_frame.grid(row=0, column=0, sticky="ew")
        title_frame.grid_propagate(False)

        title_text = "抽奖系统" if current_tab == 0 else "点名系统" if current_tab == 1 else "购房抽签系统"
        title_label = tk.Label(
            title_frame,
            text=f"🎯 {title_text} - 全屏模式",
            font=("Microsoft YaHei UI", 24, "bold"),
            fg="white",
            bg="black"
        )
        title_label.pack(side=tk.LEFT, padx=20)

        # 退出按钮
        exit_btn = tk.Button(
            title_frame,
            text="退出全屏",
            font=("Microsoft YaHei UI", 12),
            bg="#333333",
            fg="white",
            command=lambda: self.fullscreen_window.destroy(),
            relief=tk.FLAT,
            padx=15
        )
        exit_btn.pack(side=tk.RIGHT, padx=20)

        # 中间显示区域
        display_frame = tk.Frame(main_container, bg='black')
        display_frame.grid(row=1, column=0, sticky="nsew")

        # 创建显示标签 - 使用用户设置的颜色和字体
        company_text = self.company_name.get()
        bg_color = self.bg_color.get() if hasattr(self, 'bg_color') else 'black'
        text_color = self.text_color.get() if hasattr(self, 'text_color') else 'white'
        font_size = self.font_size.get() if hasattr(self, 'font_size') else 96  # 增大全屏模式字体

        self.fs_display_label = tk.Label(
            display_frame,
            text=f"🎉 {company_text}\n\n准备开始抽奖...",
            font=("Microsoft YaHei UI", font_size, "bold"),
            fg=text_color,
            bg=bg_color,
            justify=tk.CENTER,
            wraplength=int(screen_width * 0.8)
        )
        self.fs_display_label.pack(expand=True, fill=tk.BOTH)

        # 底部控制区域 - 调整高度和位置
        control_frame = tk.Frame(main_container, bg='black', height=120)
        control_frame.grid(row=2, column=0, sticky="ew", pady=(0, 20))  # 添加底部间距
        control_frame.grid_propagate(False)

        # 创建居中的按钮容器 - 向上移动
        button_container = tk.Frame(control_frame, bg='black')
        button_container.pack(expand=True, pady=(10, 0))  # 向上移动按钮

        # 根据当前标签页创建不同的控制按钮
        if current_tab == 0:  # 抽奖模式
            # 开始抽奖按钮
            self.fs_start_btn = tk.Button(
                button_container,
                text="🚀 开始抽奖",
                font=("Microsoft YaHei UI", 18, "bold"),
                bg="#4488ff",
                fg="white",
                command=self.fs_start_lottery,
                relief=tk.FLAT,
                width=15,
                height=2,
                cursor="hand2"
            )
            self.fs_start_btn.pack(side=tk.LEFT, padx=20)

            # 停止抽奖按钮
            self.fs_stop_btn = tk.Button(
                button_container,
                text="⏹ 停止抽奖",
                font=("Microsoft YaHei UI", 18, "bold"),
                bg="#00ff00",
                fg="black",
                command=self.fs_stop_lottery,
                relief=tk.FLAT,
                width=15,
                height=2,
                state=tk.DISABLED,
                cursor="hand2"
            )
            self.fs_stop_btn.pack(side=tk.LEFT, padx=20)

        elif current_tab == 1:  # 点名模式
            # 开始点名按钮
            self.fs_start_btn = tk.Button(
                button_container,
                text="🎯 开始点名",
                font=("Microsoft YaHei UI", 18, "bold"),
                bg="#4488ff",
                fg="white",
                command=self.fs_start_roll,
                relief=tk.FLAT,
                width=15,
                height=2,
                cursor="hand2"
            )
            self.fs_start_btn.pack(side=tk.LEFT, padx=20)

            # 停止点名按钮
            self.fs_stop_btn = tk.Button(
                button_container,
                text="⏹ 停止点名",
                font=("Microsoft YaHei UI", 18, "bold"),
                bg="#00ff00",
                fg="black",
                command=self.fs_stop_roll,
                relief=tk.FLAT,
                width=15,
                height=2,
                state=tk.DISABLED,
                cursor="hand2"
            )
            self.fs_stop_btn.pack(side=tk.LEFT, padx=20)

        else:  # 购房抽签模式
            # 开始抽签按钮
            self.fs_start_btn = tk.Button(
                button_container,
                text="🏠 开始抽签",
                font=("Microsoft YaHei UI", 18, "bold"),
                bg="#4488ff",
                fg="white",
                command=self.fs_start_house,
                relief=tk.FLAT,
                width=15,
                height=2,
                cursor="hand2"
            )
            self.fs_start_btn.pack(side=tk.LEFT, padx=20)

            # 停止抽签按钮
            self.fs_stop_btn = tk.Button(
                button_container,
                text="⏹ 停止抽签",
                font=("Microsoft YaHei UI", 18, "bold"),
                bg="#00ff00",
                fg="black",
                command=self.fs_stop_house,
                relief=tk.FLAT,
                width=15,
                height=2,
                state=tk.DISABLED,
                cursor="hand2"
            )
            self.fs_stop_btn.pack(side=tk.LEFT, padx=20)

        # 绑定Esc键退出
        self.fullscreen_window.bind('<Escape>', lambda e: self.fullscreen_window.destroy())

        # 设置焦点
        self.fullscreen_window.focus_set()

    def fs_start_lottery(self):
        """全屏模式下开始抽奖"""
        if not self.participants:
            tk.messagebox.showwarning("警告", "没有可用的参与者")
            return

        self.is_running = True
        self.fs_start_btn.config(state=tk.DISABLED)
        self.fs_stop_btn.config(state=tk.NORMAL)

        self.fs_animate_lottery()

    def fs_animate_lottery(self):
        """全屏模式抽奖动画 - 简洁三行显示"""
        if self.is_running and hasattr(self, 'fs_display_label'):
            participant = random.choice(self.participants)
            company_text = self.company_name.get()

            # 使用简单的文字滚动效果，不使用闪烁
            color = self.text_color.get()

            # 简洁的三行显示格式
            effect = self.scroll_effect.get() if hasattr(self, 'scroll_effect') else "简单"
            if effect == "旋转":
                # 简单的旋转符号，不闪烁
                rotate_symbols = ["◐", "◑", "◒", "◓"]
                if not hasattr(self, '_fs_rotate_index'):
                    self._fs_rotate_index = 0
                symbol = rotate_symbols[self._fs_rotate_index % len(rotate_symbols)]
                self._fs_rotate_index += 1
                base_text = f"{company_text}\n{participant.name}\n{symbol} 抽奖中... {symbol}"
            else:
                # 默认效果 - 简洁三行显示
                base_text = f"{company_text}\n{participant.name}\n正在抽奖..."

            self.fs_display_label.config(text=base_text, fg=color)

            # 同步更新主窗口
            self.lottery_result.config(text=base_text, fg=color)

            # 使用设置的滚动速度
            speed = self.scroll_speed.get() if hasattr(self, 'scroll_speed') else 100
            self.fullscreen_window.after(speed, self.fs_animate_lottery)

    def fs_stop_lottery(self):
        """全屏模式下停止抽奖"""
        if not self.is_running:
            return

        self.is_running = False
        self.fs_start_btn.config(state=tk.NORMAL)
        self.fs_stop_btn.config(state=tk.DISABLED)

        # 抽取结果
        count = self.winner_count.get()
        count = min(count, len(self.participants))
        winners = random.sample(self.participants, count)

        # 使用选中的奖品
        prize = getattr(self, 'selected_prize', None)
        if not prize and self.prizes:
            prize = self.prizes[0]  # 默认使用第一个奖品

        # 显示结果 - 全屏模式也使用简洁的三行显示格式
        company_text = self.company_name.get()
        if count == 1:
            # 单人中奖 - 三行简洁显示
            prize_text = f"获得 {prize.name}" if prize else "恭喜中奖"
            result_text = f"{company_text}\n{winners[0].name}\n{prize_text}"
        else:
            # 多人中奖 - 简洁显示
            winners_text = "、".join([w.name for w in winners[:3]])  # 最多显示3个人名
            if len(winners) > 3:
                winners_text += f" 等{len(winners)}人"
            prize_text = f"获得 {prize.name}" if prize else "恭喜中奖"
            result_text = f"{company_text}\n{winners_text}\n{prize_text}"

        # 使用用户设置的颜色
        winner_color = self.winner_color.get()
        bg_color = self.bg_color.get()
        font_size = self.font_size.get()

        # 更新全屏显示
        self.fs_display_label.config(text=result_text, fg=winner_color)

        # 同步更新主窗口
        self.lottery_result.config(
            text=result_text,
            fg=winner_color,
            font=("Microsoft YaHei UI", font_size, "bold"),
            bg=bg_color
        )

        # 保存到历史记录
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        prize_name = prize.name if prize else "无奖品"
        for winner in winners:
            history_record = {
                'time': timestamp,
                'type': '全屏抽奖',
                'winner': winner.name,
                'prize': prize_name,
                'department': getattr(winner, 'department', ''),
                'count': count
            }
            self.lottery_history.append(history_record)

        # 更新历史记录显示
        self.update_history_display()

        # 更新奖品数量
        if prize:
            prize.count -= 1
            if prize.count <= 0:
                # 安全地移除奖品
                try:
                    self.prizes.remove(prize)
                except ValueError:
                    # 如果奖品不在列表中，尝试按名称查找并移除
                    self.prizes = [p for p in self.prizes if p.name != prize.name]
                self.refresh_prizes_table()

    def fs_start_roll(self):
        """全屏模式下开始点名"""
        if not self.participants:
            tk.messagebox.showwarning("警告", "没有可用的参与者")
            return

        self.roll_running = True
        self.fs_start_btn.config(state=tk.DISABLED)
        self.fs_stop_btn.config(state=tk.NORMAL)

        self.fs_animate_roll()

    def fs_animate_roll(self):
        """全屏模式点名动画"""
        if self.roll_running and hasattr(self, 'fs_display_label'):
            participant = random.choice(self.participants)
            self.fs_display_label.config(
                text=f"🎯 点名中... 🎯\n\n{participant.name}",
                fg="#4488ff"
            )
            # 同步更新主窗口
            self.roll_result.config(
                text=f"🎯 点名中... 🎯\n\n{participant.name}",
                fg="#4488ff"
            )
            self.fullscreen_window.after(150, self.fs_animate_roll)

    def fs_stop_roll(self):
        """全屏模式下停止点名"""
        if not self.roll_running:
            return

        self.roll_running = False
        self.fs_start_btn.config(state=tk.NORMAL)
        self.fs_stop_btn.config(state=tk.DISABLED)

        # 最终选择
        participant = random.choice(self.participants)
        result_text = f"🎯 被点名者 🎯\n\n{participant.name}\n\n部门: {participant.department}"

        # 更新全屏显示
        self.fs_display_label.config(text=result_text, fg="#00ff00")

        # 同步更新主窗口
        self.roll_result.config(text=result_text, fg="#00ff00")

        # 保存到历史记录
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        history_record = {
            'time': timestamp,
            'type': '全屏点名',
            'winner': participant.name,
            'prize': '无',
            'department': participant.department,
            'count': 1
        }
        self.lottery_history.append(history_record)

        # 更新历史记录显示
        self.update_history_display()

    def fs_start_house(self):
        """全屏模式下开始购房抽签"""
        if not self.participants:
            tk.messagebox.showwarning("警告", "没有可用的购房者")
            return

        self.house_running = True
        self.fs_start_btn.config(state=tk.DISABLED)
        self.fs_stop_btn.config(state=tk.NORMAL)

        self.fs_animate_house()

    def fs_animate_house(self):
        """全屏模式购房抽签动画"""
        if self.house_running and hasattr(self, 'fs_display_label'):
            participant = random.choice(self.participants)
            self.fs_display_label.config(
                text=f"🏠 抽签中... 🏠\n\n{participant.name}",
                fg="#ff8800"
            )
            # 同步更新主窗口
            self.house_result.config(
                text=f"🏠 抽签中... 🏠\n\n{participant.name}",
                fg="#ff8800"
            )
            self.fullscreen_window.after(120, self.fs_animate_house)

    def fs_stop_house(self):
        """全屏模式下停止购房抽签"""
        if not self.house_running:
            return

        self.house_running = False
        self.fs_start_btn.config(state=tk.NORMAL)
        self.fs_stop_btn.config(state=tk.DISABLED)

        # 最终选择
        winner = random.choice(self.participants)
        result_text = f"🏠 中签者 🏠\n\n{winner.name}\n\n编号: {winner.id}"

        # 更新全屏显示
        self.fs_display_label.config(text=result_text, fg="#00ff00")

        # 同步更新主窗口
        self.house_result.config(text=result_text, fg="#00ff00")

        # 保存到历史记录
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        history_record = {
            'time': timestamp,
            'type': '全屏抽签',
            'winner': winner.name,
            'prize': '房源',
            'department': getattr(winner, 'department', ''),
            'count': 1
        }
        self.lottery_history.append(history_record)

        # 更新历史记录显示
        self.update_history_display()

    def update_font_size(self):
        """更新字体大小"""
        try:
            size = self.font_size.get()
            if hasattr(self, 'lottery_result'):
                self.lottery_result.config(font=("Microsoft YaHei UI", size, "bold"))
                # 重新调整显示大小
                self.root.after(100, self.adjust_display_size)
        except:
            pass

    # 删除旧的历史记录窗口方法

    def save_results(self):
        """保存抽奖结果"""
        if not self.lottery_history:
            messagebox.showinfo("提示", "暂无抽奖历史记录")
            return

        filename = f"抽奖结果_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("抽奖历史记录\n")
                f.write("=" * 50 + "\n")
                for record in self.lottery_history:
                    f.write(f"时间: {record['time']}\n")
                    f.write(f"类型: {record['type']}\n")
                    f.write(f"中奖者: {record['winner']}\n")
                    f.write(f"奖品: {record['prize']}\n")
                    f.write(f"部门: {record['department']}\n")
                    f.write(f"人数: {record['count']}\n")
                    f.write("-" * 30 + "\n")
            messagebox.showinfo("成功", f"结果已保存到 {filename}")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {e}")

    def reset_lottery(self):
        """完整重置抽奖系统"""
        if messagebox.askyesno("确认", "确定要重置抽奖系统吗？\n这将重置所有数据到初始状态！"):
            try:
                # 1. 重置抽奖状态
                self.is_running = False
                if hasattr(self, 'start_btn'):
                    self.start_btn.config(state=tk.NORMAL, bg="#4CAF50", cursor="hand2")
                if hasattr(self, 'stop_btn'):
                    self.stop_btn.config(state=tk.DISABLED, bg="#cccccc", cursor="")

                # 2. 重置奖品数据到初始状态
                print("重置奖品数据...")
                for prize in self.prizes:
                    # 恢复奖品的剩余数量到初始数量
                    if hasattr(prize, 'quantity'):
                        prize.remaining = prize.quantity
                    elif hasattr(prize, 'count'):
                        prize.remaining = prize.count

                # 3. 清空抽奖历史记录
                print("清空抽奖历史...")
                self.lottery_history = []

                # 4. 重置中奖记录（防重复中奖）
                print("重置中奖记录...")
                if hasattr(self, 'winner_history'):
                    self.winner_history.clear()

                # 5. 重置显示界面
                print("重置显示界面...")
                company_text = self.company_name.get() if hasattr(self, 'company_name') else "抽奖活动"

                # 根据单行模式格式化重置文本
                if hasattr(self, 'single_line_mode') and self.single_line_mode.get():
                    text = f"🎉{company_text} - 点击'开始抽奖'开始🎉"
                else:
                    text = f"🎉{company_text}🎉\n\n点击'开始抽奖'开始"

                if hasattr(self, 'lottery_result'):
                    text_color = self.text_color.get() if hasattr(self, 'text_color') else "#2c3e50"
                    bg_color = self.bg_color.get() if hasattr(self, 'bg_color') else "#ffffff"

                    self.lottery_result.config(text=text, fg=text_color, bg=bg_color)

                    # 应用当前字体设置
                    self.apply_font_settings()

                # 6. 刷新所有表格显示
                print("刷新表格显示...")
                self.refresh_participants_table()
                self.refresh_prizes_table()
                self.update_history_display()

                # 7. 播放重置音效
                if hasattr(self, 'audio_manager'):
                    self.audio_manager.play_effect("reset")

                print("系统重置完成")
                messagebox.showinfo("成功", "抽奖系统已重置到初始状态！")

            except Exception as e:
                print(f"重置系统失败: {e}")
                messagebox.showerror("错误", f"重置系统失败: {e}")

    def start_roll_call(self):
        """开始点名 - 带动画效果"""
        if not self.participants:
            messagebox.showwarning("警告", "没有可用的参与者")
            return

        # 开始点名动画
        self.roll_running = True
        self.roll_start_btn.config(state=tk.DISABLED)
        self.roll_stop_btn.config(state=tk.NORMAL)

        self.animate_roll_call()

    def animate_roll_call(self):
        """点名动画效果 - 优化版"""
        if self.roll_running:
            participant = random.choice(self.participants)
            company_text = self.company_name.get() if hasattr(self, 'company_name') else "点名系统"

            # 格式化点名文本，突出显示姓名
            if self.single_line_mode.get():
                text = f"🎯 {company_text} - 【{participant.name}】 - 点名中..."
            else:
                text = f"🎯 {company_text} 🎯\n\n【{participant.name}】\n\n点名中..."

            # 应用统一字体设置，使用醒目颜色突出显示
            self.apply_font_to_label(self.roll_result, text)
            self.roll_result.config(fg="#FFD700")  # 金色，更醒目

            # 150ms后继续动画
            self.root.after(150, self.animate_roll_call)

    def stop_roll_call(self):
        """停止点名并显示结果 - 优化版"""
        if not self.roll_running:
            return

        self.roll_running = False
        self.roll_start_btn.config(state=tk.NORMAL)
        self.roll_stop_btn.config(state=tk.DISABLED)

        # 播放音效
        self.audio_manager.play_effect("winner")

        # 最终选择
        participant = random.choice(self.participants)
        company_text = self.company_name.get() if hasattr(self, 'company_name') else "点名系统"

        # 格式化结果文本，突出显示姓名
        if self.single_line_mode.get():
            result_text = f"🎯 {company_text} - 被点名者 【{participant.name}】 - 部门: {getattr(participant, 'department', '未知')} 🎯"
        else:
            result_text = f"🎯 {company_text} 🎯\n\n被点名者\n【{participant.name}】\n\n部门: {getattr(participant, 'department', '未知')}"

        # 应用统一字体设置，使用绿色表示成功
        self.apply_font_to_label(self.roll_result, result_text)
        self.roll_result.config(fg="#00FF7F")  # 春绿色，更醒目

        # 保存到历史记录
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        history_record = {
            'time': timestamp,
            'type': '点名',
            'winner': participant.name,
            'prize': '无',
            'department': participant.department,
            'count': 1
        }
        self.lottery_history.append(history_record)

        # 更新历史记录显示
        self.update_history_display()

    def start_house_lottery(self):
        """开始购房抽签 - 带动画效果"""
        if not self.participants:
            messagebox.showwarning("警告", "没有可用的购房者")
            return

        # 开始抽签动画
        self.house_running = True
        self.house_start_btn.config(state=tk.DISABLED)
        self.house_stop_btn.config(state=tk.NORMAL)

        self.animate_house_lottery()

    def animate_house_lottery(self):
        """购房抽签动画效果"""
        if self.house_running:
            participant = random.choice(self.participants)
            self.house_result.config(
                text=f"🏠 抽签中... 🏠\n\n{participant.name}",
                fg="#ff8800"  # 亮橙色
            )
            # 120ms后继续动画
            self.root.after(120, self.animate_house_lottery)

    def stop_house_lottery(self):
        """停止抽签并显示结果"""
        if not self.house_running:
            return

        self.house_running = False
        self.house_start_btn.config(state=tk.NORMAL)
        self.house_stop_btn.config(state=tk.DISABLED)

        # 最终选择
        winner = random.choice(self.participants)
        result_text = f"🏠 中签者 🏠\n\n{winner.name}\n\n编号: {winner.id}"
        self.house_result.config(text=result_text, fg="#00ff00")

        # 保存到历史记录
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        history_record = {
            'time': timestamp,
            'type': '购房抽签',
            'winner': winner.name,
            'prize': '房源',
            'department': getattr(winner, 'department', ''),
            'count': 1
        }
        self.lottery_history.append(history_record)

        # 更新历史记录显示
        self.update_history_display()

    def add_participant(self):
        """添加新参与者"""
        self.show_participant_dialog()
        return

    def add_participant_old(self):
        """添加新参与者 - 完整信息对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("添加参与者")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        # 居中显示
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

        # 主框架
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_label = ttk.Label(main_frame, text="添加新参与者",
                               font=("Microsoft YaHei UI", 14, "bold"))
        title_label.pack(pady=(0, 20))

        # 输入字段
        fields = {}

        # 姓名
        name_frame = ttk.Frame(main_frame)
        name_frame.pack(fill=tk.X, pady=5)
        ttk.Label(name_frame, text="姓名*:", width=8).pack(side=tk.LEFT)
        fields['name'] = ttk.Entry(name_frame, font=("Microsoft YaHei UI", 10))
        fields['name'].pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))

        # 部门
        dept_frame = ttk.Frame(main_frame)
        dept_frame.pack(fill=tk.X, pady=5)
        ttk.Label(dept_frame, text="部门:", width=8).pack(side=tk.LEFT)
        fields['department'] = ttk.Entry(dept_frame, font=("Microsoft YaHei UI", 10))
        fields['department'].pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))

        # 手机号
        phone_frame = ttk.Frame(main_frame)
        phone_frame.pack(fill=tk.X, pady=5)
        ttk.Label(phone_frame, text="手机号:", width=8).pack(side=tk.LEFT)
        fields['phone'] = ttk.Entry(phone_frame, font=("Microsoft YaHei UI", 10))
        fields['phone'].pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))

        # 邮箱
        email_frame = ttk.Frame(main_frame)
        email_frame.pack(fill=tk.X, pady=5)
        ttk.Label(email_frame, text="邮箱:", width=8).pack(side=tk.LEFT)
        fields['email'] = ttk.Entry(email_frame, font=("Microsoft YaHei UI", 10))
        fields['email'].pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))

        # 提示信息
        hint_label = ttk.Label(main_frame, text="* 为必填项",
                              font=("Microsoft YaHei UI", 9), foreground="red")
        hint_label.pack(pady=(10, 0))

        # 按钮框架
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(20, 0))

        def save_participant():
            name = fields['name'].get().strip()
            if not name:
                messagebox.showwarning("警告", "请输入姓名")
                fields['name'].focus()
                return

            # 创建参与者对象
            participant = Participant(
                id=f"P{len(self.participants)+1:04d}",
                name=name,
                department=fields['department'].get().strip(),
                phone=fields['phone'].get().strip(),
                email=fields['email'].get().strip(),
                create_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            )

            # 添加到列表
            self.participants.append(participant)

            # 自动保存到文件
            self.data_manager.auto_save_data(participants=self.participants)

            # 刷新表格
            self.refresh_participants_table()

            # 关闭对话框
            dialog.destroy()

            messagebox.showinfo("成功", f"已添加参与者: {name}")

        def cancel():
            dialog.destroy()

        # 按钮
        ttk.Button(btn_frame, text="保存", command=save_participant,
                  style="Accent.TButton").pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(btn_frame, text="取消", command=cancel).pack(side=tk.RIGHT)

        # 设置焦点
        fields['name'].focus()

        # 绑定回车键
        dialog.bind('<Return>', lambda e: save_participant())

    def refresh_participants_table(self):
        """刷新参与者表格"""
        # 清空表格
        self.participants_table.delete(*self.participants_table.get_children())

        # 重新加载数据
        self.participants = self.data_manager.load_participants()

        # 填充表格
        for i, p in enumerate(self.participants):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.participants_table.insert("", tk.END, values=(
                i + 1,  # 序号从1开始
                p.id,
                p.name,
                p.department,
                p.phone
            ), tags=(tag,))

        # 更新统计信息
        if hasattr(self, 'participant_count_label'):
            self.participant_count_label.config(text=f"总数: {len(self.participants)} 人")

    def edit_participant(self):
        """编辑选中参与者"""
        selected = self.participants_table.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要编辑的参与者")
            return

        # 获取选中的参与者数据（跳过序号列）
        item_values = self.participants_table.item(selected[0])['values']
        participant_data = {
            "id": item_values[1],      # 序号后的第1列是ID
            "name": item_values[2],    # 第2列是姓名
            "department": item_values[3],  # 第3列是部门
            "phone": item_values[4] if len(item_values) > 4 else "",  # 第4列是手机号
        }

        # 显示编辑对话框
        self.show_participant_dialog(participant_data)

    def show_participant_dialog(self, edit_data=None):
        """显示参与者添加/编辑对话框"""
        is_edit = edit_data is not None
        title = "编辑参与者" if is_edit else "添加参与者"

        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("450x400")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        # 主框架
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_label = ttk.Label(main_frame, text=title,
                               font=("Microsoft YaHei UI", 16, "bold"),
                               foreground="#2c3e50")
        title_label.pack(pady=(0, 20))

        # 输入字段容器
        fields_frame = ttk.LabelFrame(main_frame, text="基本信息", padding=15)
        fields_frame.pack(fill=tk.X, pady=(0, 20))

        # 输入字段
        fields = [
            ("姓名 *", "name"),
            ("部门 *", "department"),
            ("手机号", "phone"),
        ]

        entries = {}
        for i, (label_text, field_name) in enumerate(fields):
            field_frame = ttk.Frame(fields_frame)
            field_frame.pack(fill=tk.X, pady=8)

            # 标签
            label = ttk.Label(field_frame, text=label_text, width=10, anchor="w")
            label.pack(side=tk.LEFT)

            # 输入框
            entry = ttk.Entry(field_frame, width=30, font=("Microsoft YaHei UI", 10))
            entry.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))

            # 设置初始值（编辑模式）
            if is_edit and field_name in edit_data:
                entry.insert(0, edit_data[field_name])

            entries[field_name] = entry

        # 设置焦点到第一个输入框
        entries["name"].focus()
        if is_edit:
            entries["name"].select_range(0, tk.END)

        # 提示信息
        tip_label = ttk.Label(main_frame, text="* 为必填项",
                             font=("Microsoft YaHei UI", 9),
                             foreground="#7f8c8d")
        tip_label.pack(anchor="w")

        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        def save_participant():
            # 获取输入值
            name = entries["name"].get().strip()
            department = entries["department"].get().strip()
            phone = entries["phone"].get().strip()

            # 验证必填项
            if not name:
                messagebox.showwarning("警告", "请输入参与者姓名")
                entries["name"].focus()
                return

            if not department:
                messagebox.showwarning("警告", "请输入所属部门")
                entries["department"].focus()
                return

            # 验证手机号格式（如果填写了）
            if phone and not phone.isdigit():
                messagebox.showwarning("警告", "手机号只能包含数字")
                entries["phone"].focus()
                return

            # 创建参与者数据
            participant_data = {
                "name": name,
                "department": department,
                "phone": phone,
            }

            try:
                if is_edit:
                    # 编辑模式
                    participant_data["id"] = edit_data["id"]
                    # 找到对应的参与者并更新
                    for i, p in enumerate(self.participants):
                        if p.id == edit_data["id"]:
                            self.participants[i] = Participant(
                                id=edit_data["id"],
                                name=name,
                                department=department,
                                phone=phone,
                                email=getattr(p, 'email', ''),
                                create_time=getattr(p, 'create_time', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                            )
                            break
                    self.data_manager.save_participants(self.participants)
                    messagebox.showinfo("成功", f"参与者信息已更新: {name}")
                else:
                    # 添加模式
                    participant = Participant(
                        id=f"P{len(self.participants)+1:04d}",
                        name=name,
                        department=department,
                        phone=phone,
                        email='',
                        create_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    )
                    self.participants.append(participant)
                    self.data_manager.auto_save_data(participants=self.participants)
                    messagebox.showinfo("成功", f"已添加参与者: {name}")

                # 刷新表格
                self.refresh_participants_table()

                # 关闭对话框
                dialog.destroy()

            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {str(e)}")

        def cancel():
            dialog.destroy()

        # 按钮
        save_btn = ttk.Button(button_frame, text="保存", command=save_participant,
                             width=12)
        save_btn.pack(side=tk.LEFT, padx=5)

        cancel_btn = ttk.Button(button_frame, text="取消", command=cancel,
                               width=12)
        cancel_btn.pack(side=tk.LEFT, padx=5)

        # 绑定快捷键
        dialog.bind('<Return>', lambda e: save_participant())
        dialog.bind('<Escape>', lambda e: cancel())

        # 居中显示
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

    def delete_participant(self):
        """删除选中参与者"""
        selected = self.participants_table.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的参与者")
            return
            
        if messagebox.askyesno("确认", "确定要删除选中的参与者吗？"):
            participant_id = self.participants_table.item(selected[0])['values'][1]  # 跳过序号列，取ID
            self.data_manager.delete_participant(participant_id)
            self.refresh_participants_table()

    def add_prize(self):
        """添加新奖品"""
        self.show_prize_dialog()
        return

    def add_prize_old(self):
        """添加新奖品 - 完整信息对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("添加奖品")
        dialog.geometry("450x350")
        dialog.transient(self.root)
        dialog.grab_set()

        # 居中显示
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

        # 主框架
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_label = ttk.Label(main_frame, text="添加新奖品",
                               font=("Microsoft YaHei UI", 14, "bold"))
        title_label.pack(pady=(0, 20))

        # 输入字段
        fields = {}

        # 奖品名称
        name_frame = ttk.Frame(main_frame)
        name_frame.pack(fill=tk.X, pady=5)
        ttk.Label(name_frame, text="奖品名称*:", width=10).pack(side=tk.LEFT)
        fields['name'] = ttk.Entry(name_frame, font=("Microsoft YaHei UI", 10))
        fields['name'].pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))

        # 奖品描述
        desc_frame = ttk.Frame(main_frame)
        desc_frame.pack(fill=tk.X, pady=5)
        ttk.Label(desc_frame, text="奖品描述:", width=10).pack(side=tk.LEFT)
        fields['description'] = ttk.Entry(desc_frame, font=("Microsoft YaHei UI", 10))
        fields['description'].pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))

        # 奖品数量
        count_frame = ttk.Frame(main_frame)
        count_frame.pack(fill=tk.X, pady=5)
        ttk.Label(count_frame, text="奖品数量*:", width=10).pack(side=tk.LEFT)
        fields['quantity'] = ttk.Spinbox(count_frame, from_=1, to=100, width=10,
                                        font=("Microsoft YaHei UI", 10))
        fields['quantity'].pack(side=tk.LEFT, padx=(10, 0))
        fields['quantity'].set("1")

        # 奖品价值
        value_frame = ttk.Frame(main_frame)
        value_frame.pack(fill=tk.X, pady=5)
        ttk.Label(value_frame, text="奖品价值:", width=10).pack(side=tk.LEFT)
        fields['value'] = ttk.Entry(value_frame, font=("Microsoft YaHei UI", 10))
        fields['value'].pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
        ttk.Label(value_frame, text="元").pack(side=tk.LEFT, padx=(5, 0))

        # 奖品类别
        category_frame = ttk.Frame(main_frame)
        category_frame.pack(fill=tk.X, pady=5)
        ttk.Label(category_frame, text="奖品类别:", width=10).pack(side=tk.LEFT)
        fields['category'] = ttk.Combobox(category_frame,
                                         values=["电子产品", "生活用品", "办公用品", "礼品卡", "其他"],
                                         font=("Microsoft YaHei UI", 10), state="readonly")
        fields['category'].pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
        fields['category'].set("其他")

        # 提示信息
        hint_label = ttk.Label(main_frame, text="* 为必填项",
                              font=("Microsoft YaHei UI", 9), foreground="red")
        hint_label.pack(pady=(10, 0))

        # 按钮框架
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(20, 0))

        def save_prize():
            name = fields['name'].get().strip()
            if not name:
                messagebox.showwarning("警告", "请输入奖品名称")
                fields['name'].focus()
                return

            try:
                quantity = int(fields['quantity'].get())
                if quantity <= 0:
                    raise ValueError()
            except ValueError:
                messagebox.showwarning("警告", "请输入有效的奖品数量")
                fields['quantity'].focus()
                return

            try:
                value = float(fields['value'].get()) if fields['value'].get().strip() else 0
            except ValueError:
                messagebox.showwarning("警告", "请输入有效的奖品价值")
                fields['value'].focus()
                return

            # 创建奖品对象
            prize = Prize(
                id=f"P{len(self.prizes)+1:03d}",
                name=name,
                description=fields['description'].get().strip(),
                quantity=quantity,
                remaining=quantity,
                value=value,
                category=fields['category'].get(),
                create_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            )

            # 添加到列表
            self.prizes.append(prize)

            # 自动保存到文件
            self.data_manager.auto_save_data(prizes=self.prizes)

            # 刷新表格
            self.refresh_prizes_table()

            # 关闭对话框
            dialog.destroy()

            messagebox.showinfo("成功", f"已添加奖品: {name}")

        def cancel():
            dialog.destroy()

        # 按钮
        ttk.Button(btn_frame, text="保存", command=save_prize,
                  style="Accent.TButton").pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(btn_frame, text="取消", command=cancel).pack(side=tk.RIGHT)

        # 设置焦点
        fields['name'].focus()

        # 绑定回车键
        dialog.bind('<Return>', lambda e: save_prize())

    def import_participants(self):
        """导入参与者 - 占位符"""
        messagebox.showinfo("提示", "导入参与者功能待实现")

    def export_participants(self):
        """导出参与者 - 占位符"""
        messagebox.showinfo("提示", "导出参与者功能待实现")

    def import_prizes(self):
        """导入奖品 - 占位符"""
        messagebox.showinfo("提示", "导入奖品功能待实现")

    def export_prizes(self):
        """导出奖品 - 占位符"""
        messagebox.showinfo("提示", "导出奖品功能待实现")

    def edit_prize(self):
        """编辑选中奖品"""
        selected = self.prizes_table.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要编辑的奖品")
            return

        # 获取选中的奖品数据（跳过序号列）
        item_values = self.prizes_table.item(selected[0])['values']
        prize_data = {
            "name": item_values[1],      # 序号后的第1列是名称
            "quantity": item_values[2],  # 第2列是数量
            "remaining": item_values[3], # 第3列是剩余
            "value": item_values[4].replace("¥", "") if len(item_values) > 4 else "0",  # 第4列是价值
        }

        # 显示编辑对话框
        self.show_prize_dialog(prize_data)

    def show_prize_dialog(self, edit_data=None):
        """显示奖品添加/编辑对话框"""
        is_edit = edit_data is not None
        title = "编辑奖品" if is_edit else "添加奖品"

        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("400x350")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        # 主框架
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_label = ttk.Label(main_frame, text=title,
                               font=("Microsoft YaHei UI", 16, "bold"),
                               foreground="#2c3e50")
        title_label.pack(pady=(0, 20))

        # 输入字段容器
        fields_frame = ttk.LabelFrame(main_frame, text="奖品信息", padding=15)
        fields_frame.pack(fill=tk.X, pady=(0, 20))

        # 输入字段
        fields = [
            ("奖品名称 *", "name"),
            ("奖品数量 *", "quantity"),
            ("奖品价值", "value"),
        ]

        entries = {}
        for i, (label_text, field_name) in enumerate(fields):
            field_frame = ttk.Frame(fields_frame)
            field_frame.pack(fill=tk.X, pady=8)

            # 标签
            label = ttk.Label(field_frame, text=label_text, width=12, anchor="w")
            label.pack(side=tk.LEFT)

            # 输入框
            if field_name in ["quantity", "value"]:
                # 数字输入框
                entry = ttk.Spinbox(field_frame, from_=0, to=9999, width=20,
                                   font=("Microsoft YaHei UI", 10))
            else:
                # 文本输入框
                entry = ttk.Entry(field_frame, width=25, font=("Microsoft YaHei UI", 10))

            entry.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))

            # 设置初始值（编辑模式）
            if is_edit and field_name in edit_data:
                if field_name == "quantity":
                    entry.set(edit_data["quantity"])
                elif field_name == "value":
                    entry.set(edit_data["value"])
                else:
                    entry.insert(0, edit_data[field_name])

            entries[field_name] = entry

        # 设置焦点到第一个输入框
        entries["name"].focus()
        if is_edit:
            entries["name"].select_range(0, tk.END)

        # 提示信息
        tip_label = ttk.Label(main_frame, text="* 为必填项",
                             font=("Microsoft YaHei UI", 9),
                             foreground="#7f8c8d")
        tip_label.pack(anchor="w")

        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        def save_prize():
            # 获取输入值
            name = entries["name"].get().strip()
            try:
                quantity = int(entries["quantity"].get())
                value = int(entries["value"].get() or 0)
            except ValueError:
                messagebox.showwarning("警告", "数量和价值必须是数字")
                return

            # 验证必填项
            if not name:
                messagebox.showwarning("警告", "请输入奖品名称")
                entries["name"].focus()
                return

            if quantity <= 0:
                messagebox.showwarning("警告", "奖品数量必须大于0")
                entries["quantity"].focus()
                return

            try:
                if is_edit:
                    # 编辑模式
                    # 找到对应的奖品并更新
                    for i, p in enumerate(self.prizes):
                        if p.name == edit_data["name"]:
                            self.prizes[i] = Prize(
                                name=name,
                                count=quantity,
                                value=value
                            )
                            break
                    self.data_manager.save_prizes(self.prizes)
                    messagebox.showinfo("成功", f"奖品信息已更新: {name}")
                else:
                    # 添加模式
                    prize = Prize(
                        name=name,
                        count=quantity,
                        value=value
                    )
                    self.prizes.append(prize)
                    self.data_manager.auto_save_data(prizes=self.prizes)
                    messagebox.showinfo("成功", f"已添加奖品: {name}")

                # 刷新表格
                self.refresh_prizes_table()

                # 关闭对话框
                dialog.destroy()

            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {str(e)}")

        def cancel():
            dialog.destroy()

        # 按钮
        save_btn = ttk.Button(button_frame, text="保存", command=save_prize,
                             width=12)
        save_btn.pack(side=tk.LEFT, padx=5)

        cancel_btn = ttk.Button(button_frame, text="取消", command=cancel,
                               width=12)
        cancel_btn.pack(side=tk.LEFT, padx=5)

        # 绑定快捷键
        dialog.bind('<Return>', lambda e: save_prize())
        dialog.bind('<Escape>', lambda e: cancel())

        # 居中显示
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

    def delete_prize(self):
        """删除选中奖品"""
        selected = self.prizes_table.selection()
        if not selected:
            messagebox.showwarning("警告", "请先选择要删除的奖品")
            return
            
        if messagebox.askyesno("确认", "确定要删除选中的奖品吗？"):
            prize_name = self.prizes_table.item(selected[0])['values'][1]  # 跳过序号列，取名称
            self.data_manager.delete_prize(prize_name)
            self.refresh_prizes_table()

    def refresh_prizes_table(self):
        """刷新奖品表格"""
        if not hasattr(self, 'prizes_table'):
            print("警告：奖品表格未初始化")
            return

        try:
            # 清空表格
            self.prizes_table.delete(*self.prizes_table.get_children())

            # 重新加载数据
            self.prizes = self.data_manager.load_prizes()

            # 填充表格
            for i, prize in enumerate(self.prizes):
                tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                self.prizes_table.insert("", tk.END, values=(
                    i + 1,  # 序号从1开始
                    prize.name,
                    getattr(prize, 'quantity', prize.count),
                    getattr(prize, 'remaining', prize.count),
                    f"¥{getattr(prize, 'value', 0)}"
                ), tags=(tag,))

            # 更新统计信息
            if hasattr(self, 'prize_count_label'):
                self.prize_count_label.config(text=f"总数: {len(self.prizes)} 个")

            # 更新奖品下拉框
            self.update_prize_combobox()

            print(f"奖品表格刷新完成，共{len(self.prizes)}个奖品")
                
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
        self.file_menu.add_command(label="备份数据", command=self.show_backup_manager)
        self.file_menu.add_command(label="恢复数据", command=self.show_restore_manager)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="退出", command=self.root.quit)
        menubar.add_cascade(label="文件", menu=self.file_menu)
        
        # 编辑菜单
        self.edit_menu = tk.Menu(menubar, tearoff=0)
        self.edit_menu.add_command(label="设置", command=self._open_settings)
        self.edit_menu.add_separator()
        self.edit_menu.add_command(label="📊 统计分析", command=self.show_statistics)
        self.edit_menu.add_command(label="📈 抽奖报告", command=self.generate_report)
        self.edit_menu.add_separator()
        self.edit_menu.add_command(label="重置数据", command=self._reset_data)
        menubar.add_cascade(label="编辑", menu=self.edit_menu)
        
        # 视图菜单
        self.view_menu = tk.Menu(menubar, tearoff=0)

        # 主题子菜单
        theme_menu = tk.Menu(self.view_menu, tearoff=0)
        for theme_name in self.theme_manager.get_all_themes():
            theme_menu.add_command(
                label=theme_name,
                command=lambda t=theme_name: self.apply_theme(t)
            )
        self.view_menu.add_cascade(label="🎨 主题", menu=theme_menu)

        self.view_menu.add_separator()
        self.view_menu.add_command(label="🎵 音效设置", command=self.show_audio_settings)
        self.view_menu.add_separator()

        # 原有的工具栏和状态栏选项（如果需要的话）
        # self.view_menu.add_checkbutton(label="工具栏", variable=self.toolbar_var)
        # self.view_menu.add_checkbutton(label="状态栏", variable=self.statusbar_var)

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

    def apply_theme(self, theme_name: str):
        """应用主题"""
        try:
            self.theme_manager.set_theme(theme_name)
            theme = self.theme_manager.get_theme()

            # 更新颜色变量
            if hasattr(self, 'bg_color'):
                self.bg_color.set(theme['bg_color'])
            if hasattr(self, 'text_color'):
                self.text_color.set(theme['text_color'])
            if hasattr(self, 'winner_color'):
                self.winner_color.set(theme['winner_color'])

            # 应用到界面元素
            self._apply_theme_to_widgets(theme)

            # 显示主题切换成功消息
            messagebox.showinfo("主题切换", f"已切换到 {theme_name} 主题")

        except Exception as e:
            messagebox.showerror("错误", f"主题切换失败: {e}")

    def _apply_theme_to_widgets(self, theme: Dict[str, str]):
        """将主题应用到界面组件"""
        try:
            # 更新抽奖结果显示
            if hasattr(self, 'lottery_result'):
                self.lottery_result.config(
                    bg=theme['bg_color'],
                    fg=theme['text_color']
                )

            # 更新显示背景
            if hasattr(self, 'display_bg_frame'):
                self.display_bg_frame.config(bg=theme['bg_color'])

            # 更新浮动控制按钮
            if hasattr(self, 'floating_controls'):
                self.floating_controls.config(bg=theme['bg_color'])

            # 更新颜色选择按钮
            if hasattr(self, 'bg_color_btn'):
                self.bg_color_btn.config(bg=theme['bg_color'])
            if hasattr(self, 'text_color_btn'):
                self.text_color_btn.config(bg=theme['text_color'])
            if hasattr(self, 'winner_color_btn'):
                self.winner_color_btn.config(bg=theme['winner_color'])

        except Exception as e:
            print(f"应用主题到组件失败: {e}")

    def show_audio_settings(self):
        """显示音效设置对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("🎵 音效设置")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        # 居中显示
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

        # 音效开关
        enable_frame = ttk.Frame(dialog)
        enable_frame.pack(fill=tk.X, padx=20, pady=10)

        ttk.Label(enable_frame, text="音效状态:", font=("Microsoft YaHei UI", 12)).pack(side=tk.LEFT)

        audio_enabled = tk.BooleanVar(value=self.audio_manager.enabled)
        enable_check = ttk.Checkbutton(
            enable_frame,
            text="启用音效" if PYGAME_AVAILABLE else "音效不可用(需要pygame)",
            variable=audio_enabled,
            state=tk.NORMAL if PYGAME_AVAILABLE else tk.DISABLED,
            command=lambda: self.audio_manager.toggle_enabled()
        )
        enable_check.pack(side=tk.RIGHT)

        # 音量控制
        volume_frame = ttk.Frame(dialog)
        volume_frame.pack(fill=tk.X, padx=20, pady=10)

        ttk.Label(volume_frame, text="音量:", font=("Microsoft YaHei UI", 12)).pack(side=tk.LEFT)

        volume_var = tk.DoubleVar(value=self.audio_manager.volume * 100)
        volume_scale = ttk.Scale(
            volume_frame,
            from_=0,
            to=100,
            variable=volume_var,
            orient=tk.HORIZONTAL,
            command=lambda v: self.audio_manager.set_volume(float(v) / 100)
        )
        volume_scale.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))

        # 音效测试按钮
        test_frame = ttk.Frame(dialog)
        test_frame.pack(fill=tk.X, padx=20, pady=20)

        ttk.Label(test_frame, text="音效测试:", font=("Microsoft YaHei UI", 12)).pack(anchor=tk.W)

        button_frame = ttk.Frame(test_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))

        test_buttons = [
            ("开始音效", "start"),
            ("滚动音效", "rolling"),
            ("中奖音效", "winner"),
            ("掌声音效", "applause")
        ]

        for i, (text, effect) in enumerate(test_buttons):
            btn = ttk.Button(
                button_frame,
                text=text,
                command=lambda e=effect: self.audio_manager.play_effect(e)
            )
            btn.grid(row=i//2, column=i%2, padx=5, pady=5, sticky="ew")

        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)

        # 关闭按钮
        close_btn = ttk.Button(
            dialog,
            text="关闭",
            command=dialog.destroy
        )
        close_btn.pack(pady=20)

    def setup_keyboard_shortcuts(self):
        """设置快捷键支持"""
        try:
            # F11 - 全屏切换
            self.root.bind('<F11>', lambda e: self.toggle_fullscreen())

            # 空格键 - 开始/停止抽奖
            self.root.bind('<space>', lambda e: self.toggle_lottery())

            # ESC - 退出全屏
            self.root.bind('<Escape>', lambda e: self.exit_fullscreen())

            # Ctrl+R - 重置抽奖
            self.root.bind('<Control-r>', lambda e: self.reset_lottery())

            # Ctrl+S - 保存结果
            self.root.bind('<Control-s>', lambda e: self.save_results())

            # Ctrl+T - 切换主题
            self.root.bind('<Control-t>', lambda e: self.show_theme_selector())

            # F1 - 显示帮助
            self.root.bind('<F1>', lambda e: self.show_shortcuts_help())

            # 设置焦点以接收键盘事件
            self.root.focus_set()

        except Exception as e:
            print(f"设置快捷键失败: {e}")

    def setup_advanced_shortcuts(self):
        """设置高级快捷键"""
        try:
            # 数据操作快捷键
            self.root.bind('<Control-o>', lambda e: self.quick_load())
            self.root.bind('<Control-b>', lambda e: self.quick_backup())
            self.root.bind('<Control-n>', lambda e: self.add_participant_dialog())
            self.root.bind('<Control-p>', lambda e: self.add_prize_dialog())

            # 界面操作快捷键
            self.root.bind('<Control-1>', lambda e: self.switch_to_tab(0))
            self.root.bind('<Control-2>', lambda e: self.switch_to_tab(1))
            self.root.bind('<Control-3>', lambda e: self.switch_to_tab(2))
            self.root.bind('<Control-4>', lambda e: self.switch_to_tab(3))

            print("高级快捷键设置完成")

        except Exception as e:
            print(f"设置高级快捷键失败: {e}")

    def quick_load(self):
        """快速加载 (Ctrl+O)"""
        try:
            self._load_file()
        except Exception as e:
            messagebox.showerror("错误", f"加载失败: {e}")

    def quick_backup(self):
        """快速备份 (Ctrl+B)"""
        try:
            backup_path = self.data_manager.backup_data()
            if backup_path:
                self.show_status_message(f"已备份到: {os.path.basename(backup_path)}", 3000)
            else:
                messagebox.showerror("错误", "备份失败")
        except Exception as e:
            messagebox.showerror("错误", f"备份失败: {e}")

    def switch_to_tab(self, tab_index):
        """切换到指定标签页 (Ctrl+数字)"""
        try:
            if hasattr(self, 'notebook') and self.notebook:
                if 0 <= tab_index < self.notebook.index("end"):
                    self.notebook.select(tab_index)
        except Exception as e:
            print(f"切换标签页失败: {e}")

    def show_status_message(self, message, duration=2000):
        """显示状态消息"""
        try:
            # 创建临时状态标签
            if not hasattr(self, 'status_label'):
                self.status_label = tk.Label(
                    self.root,
                    text="",
                    bg="#2ecc71",
                    fg="white",
                    font=("Microsoft YaHei UI", 10)
                )

            self.status_label.config(text=message)
            self.status_label.pack(side=tk.BOTTOM, fill=tk.X)

            # 自动隐藏
            self.root.after(duration, lambda: self.status_label.pack_forget())

        except Exception as e:
            print(f"显示状态消息失败: {e}")

    def show_backup_manager(self):
        """显示备份管理器"""
        try:
            dialog = tk.Toplevel(self.root)
            dialog.title("备份管理器")
            dialog.geometry("600x400")
            dialog.transient(self.root)
            dialog.grab_set()

            # 主框架
            main_frame = ttk.Frame(dialog, padding=20)
            main_frame.pack(fill=tk.BOTH, expand=True)

            # 标题
            title_label = tk.Label(main_frame, text="📦 数据备份管理",
                                 font=("Microsoft YaHei UI", 16, "bold"))
            title_label.pack(pady=(0, 20))

            # 当前状态
            status_frame = ttk.Frame(main_frame)
            status_frame.pack(fill=tk.X, pady=(0, 20))

            status_text = f"参与者: {len(self.participants)} 人  |  奖品: {len(self.prizes)} 个"
            status_label = tk.Label(status_frame, text=status_text,
                                  font=("Microsoft YaHei UI", 10))
            status_label.pack()

            # 备份列表
            list_frame = ttk.LabelFrame(main_frame, text="现有备份", padding=10)
            list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

            # 创建列表框
            listbox_frame = ttk.Frame(list_frame)
            listbox_frame.pack(fill=tk.BOTH, expand=True)

            backup_listbox = tk.Listbox(listbox_frame, font=("Microsoft YaHei UI", 10))
            backup_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=backup_listbox.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            backup_listbox.config(yscrollcommand=scrollbar.set)

            # 加载备份列表
            backups = self.data_manager.get_backup_list()
            for backup in backups:
                time_str = backup['time'].replace('_', ' ')
                backup_listbox.insert(tk.END, f"{time_str} - {backup['name']}")

            # 按钮区域
            btn_frame = ttk.Frame(main_frame)
            btn_frame.pack(fill=tk.X)

            # 创建新备份
            def create_backup():
                backup_path = self.data_manager.backup_data()
                if backup_path:
                    messagebox.showinfo("成功", f"备份已创建: {os.path.basename(backup_path)}")
                    dialog.destroy()
                    self.show_backup_manager()  # 刷新列表
                else:
                    messagebox.showerror("错误", "备份创建失败")

            ttk.Button(btn_frame, text="创建备份", command=create_backup).pack(side=tk.LEFT, padx=(0, 10))
            ttk.Button(btn_frame, text="关闭", command=dialog.destroy).pack(side=tk.RIGHT)

        except Exception as e:
            messagebox.showerror("错误", f"显示备份管理器失败: {e}")

    def show_restore_manager(self):
        """显示恢复管理器"""
        try:
            dialog = tk.Toplevel(self.root)
            dialog.title("数据恢复")
            dialog.geometry("600x400")
            dialog.transient(self.root)
            dialog.grab_set()

            # 主框架
            main_frame = ttk.Frame(dialog, padding=20)
            main_frame.pack(fill=tk.BOTH, expand=True)

            # 标题
            title_label = tk.Label(main_frame, text="🔄 数据恢复",
                                 font=("Microsoft YaHei UI", 16, "bold"))
            title_label.pack(pady=(0, 20))

            # 警告信息
            warning_label = tk.Label(main_frame,
                                   text="⚠️ 恢复数据将覆盖当前所有数据，请谨慎操作！",
                                   font=("Microsoft YaHei UI", 10),
                                   fg="#e74c3c")
            warning_label.pack(pady=(0, 20))

            # 备份列表
            list_frame = ttk.LabelFrame(main_frame, text="选择备份", padding=10)
            list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

            # 创建列表框
            listbox_frame = ttk.Frame(list_frame)
            listbox_frame.pack(fill=tk.BOTH, expand=True)

            backup_listbox = tk.Listbox(listbox_frame, font=("Microsoft YaHei UI", 10))
            backup_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=backup_listbox.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            backup_listbox.config(yscrollcommand=scrollbar.set)

            # 加载备份列表
            backups = self.data_manager.get_backup_list()
            for backup in backups:
                time_str = backup['time'].replace('_', ' ')
                backup_listbox.insert(tk.END, f"{time_str} - {backup['name']}")

            # 按钮区域
            btn_frame = ttk.Frame(main_frame)
            btn_frame.pack(fill=tk.X)

            # 恢复数据
            def restore_data():
                selection = backup_listbox.curselection()
                if not selection:
                    messagebox.showwarning("警告", "请选择要恢复的备份")
                    return

                if messagebox.askyesno("确认", "确定要恢复选中的备份吗？这将覆盖当前所有数据！"):
                    backup_index = selection[0]
                    backup = backups[backup_index]

                    if self.data_manager.restore_from_backup(backup['path']):
                        messagebox.showinfo("成功", "数据恢复成功！请重新加载数据。")
                        dialog.destroy()
                        # 重新加载数据
                        self._load_initial_data()
                        self.refresh_participants_table()
                        self.refresh_prizes_table()
                    else:
                        messagebox.showerror("错误", "数据恢复失败")

            ttk.Button(btn_frame, text="恢复数据", command=restore_data).pack(side=tk.LEFT, padx=(0, 10))
            ttk.Button(btn_frame, text="取消", command=dialog.destroy).pack(side=tk.RIGHT)

        except Exception as e:
            messagebox.showerror("错误", f"显示恢复管理器失败: {e}")

    def search_participants(self, keyword):
        """搜索参与者"""
        try:
            if not keyword:
                return self.participants

            keyword = keyword.lower()
            results = []
            for p in self.participants:
                if (keyword in p.name.lower() or
                    keyword in p.department.lower() or
                    keyword in p.phone.lower()):
                    results.append(p)
            return results
        except Exception as e:
            print(f"搜索参与者失败: {e}")
            return self.participants

    def search_prizes(self, keyword):
        """搜索奖品"""
        try:
            if not keyword:
                return self.prizes

            keyword = keyword.lower()
            results = []
            for p in self.prizes:
                if (keyword in p.name.lower() or
                    keyword in p.description.lower()):
                    results.append(p)
            return results
        except Exception as e:
            print(f"搜索奖品失败: {e}")
            return self.prizes

    def on_participant_search(self, *args):
        """参与者搜索事件"""
        try:
            keyword = self.participant_search_var.get()
            filtered_participants = self.search_participants(keyword)
            # 这里可以更新显示的参与者列表
            print(f"搜索到 {len(filtered_participants)} 个参与者")
        except Exception as e:
            print(f"参与者搜索事件处理失败: {e}")

    def on_prize_search(self, *args):
        """奖品搜索事件"""
        try:
            keyword = self.prize_search_var.get()
            filtered_prizes = self.search_prizes(keyword)
            # 这里可以更新显示的奖品列表
            print(f"搜索到 {len(filtered_prizes)} 个奖品")
        except Exception as e:
            print(f"奖品搜索事件处理失败: {e}")

    def toggle_lottery(self):
        """切换抽奖状态（开始/停止）"""
        if hasattr(self, 'is_running') and self.is_running:
            self.stop_lottery()
        else:
            self.start_lottery()

    def toggle_fullscreen(self):
        """切换全屏模式"""
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
            self.exit_fullscreen()
        else:
            self.enter_fullscreen()

    def exit_fullscreen(self):
        """退出全屏模式"""
        if hasattr(self, 'fullscreen_window') and self.fullscreen_window:
            self.fullscreen_window.destroy()
            self.fullscreen_window = None



    def save_results(self):
        """快速保存抽奖结果"""
        try:
            if hasattr(self, 'export_history'):
                self.export_history()
            else:
                messagebox.showinfo("提示", "暂无结果可保存")
        except Exception as e:
            print(f"保存结果失败: {e}")

    def show_theme_selector(self):
        """显示主题选择器"""
        try:
            dialog = tk.Toplevel(self.root)
            dialog.title("🎨 主题选择")
            dialog.geometry("500x400")
            dialog.resizable(False, False)
            dialog.transient(self.root)
            dialog.grab_set()

            # 居中显示
            dialog.update_idletasks()
            x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
            y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
            dialog.geometry(f"+{x}+{y}")

            # 主题列表
            themes_frame = ttk.Frame(dialog)
            themes_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

            ttk.Label(themes_frame, text="选择主题:", font=("Microsoft YaHei UI", 14, "bold")).pack(pady=(0, 15))

            # 创建主题按钮
            for i, theme_name in enumerate(self.theme_manager.get_all_themes()):
                theme = self.theme_manager.get_theme(theme_name)

                theme_frame = tk.Frame(themes_frame, relief=tk.RAISED, bd=1)
                theme_frame.pack(fill=tk.X, pady=5)

                # 主题预览
                preview_frame = tk.Frame(theme_frame, bg=theme['bg_color'], height=40)
                preview_frame.pack(fill=tk.X, padx=5, pady=5)

                tk.Label(
                    preview_frame,
                    text=theme_name,
                    bg=theme['bg_color'],
                    fg=theme['text_color'],
                    font=("Microsoft YaHei UI", 12, "bold")
                ).pack(expand=True)

                # 应用按钮
                apply_btn = ttk.Button(
                    theme_frame,
                    text=f"应用 {theme_name}",
                    command=lambda t=theme_name: [self.apply_theme(t), dialog.destroy()]
                )
                apply_btn.pack(pady=5)

            # 关闭按钮
            ttk.Button(dialog, text="关闭", command=dialog.destroy).pack(pady=10)

        except Exception as e:
            print(f"显示主题选择器失败: {e}")

    def show_shortcuts_help(self):
        """显示快捷键帮助"""
        help_text = """
🎯 抽奖系统快捷键

⌨️ 基本操作：
• 空格键 - 开始/停止抽奖
• F11 - 进入/退出全屏模式
• ESC - 退出全屏模式

💾 文件操作：
• Ctrl+S - 保存抽奖结果
• Ctrl+R - 重置抽奖状态

🎨 界面操作：
• Ctrl+T - 打开主题选择器
• F1 - 显示此帮助信息

💡 使用提示：
• 在抽奖过程中按空格键可以停止抽奖
• 全屏模式下所有快捷键仍然有效
• 可以随时切换主题而不影响抽奖进程
        """

        messagebox.showinfo("快捷键帮助", help_text.strip())

    def show_statistics(self):
        """显示统计分析窗口"""
        try:
            dialog = tk.Toplevel(self.root)
            dialog.title("📊 抽奖统计分析")
            dialog.geometry("700x500")
            dialog.resizable(True, True)
            dialog.transient(self.root)
            dialog.grab_set()

            # 居中显示
            dialog.update_idletasks()
            x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
            y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
            dialog.geometry(f"+{x}+{y}")

            # 创建笔记本控件
            notebook = ttk.Notebook(dialog)
            notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            # 基础统计页面
            basic_frame = ttk.Frame(notebook)
            notebook.add(basic_frame, text="📈 基础统计")

            self._create_basic_stats(basic_frame)

            # 部门统计页面
            dept_frame = ttk.Frame(notebook)
            notebook.add(dept_frame, text="🏢 部门统计")

            self._create_dept_stats(dept_frame)

            # 奖品统计页面
            prize_frame = ttk.Frame(notebook)
            notebook.add(prize_frame, text="🏆 奖品统计")

            self._create_prize_stats(prize_frame)

        except Exception as e:
            messagebox.showerror("错误", f"显示统计分析失败: {e}")

    def _create_basic_stats(self, parent):
        """创建基础统计页面"""
        # 统计信息
        stats_frame = ttk.LabelFrame(parent, text="基础数据", padding=15)
        stats_frame.pack(fill=tk.X, padx=10, pady=10)

        # 计算统计数据
        total_participants = len(self.participants) if hasattr(self, 'participants') else 0
        total_prizes = len(self.prizes) if hasattr(self, 'prizes') else 0
        total_history = len(self.lottery_history) if hasattr(self, 'lottery_history') else 0

        # 显示统计信息
        stats_text = f"""
📊 参与者总数: {total_participants} 人
🏆 奖品总数: {total_prizes} 个
📝 抽奖记录: {total_history} 次
        """

        tk.Label(stats_frame, text=stats_text.strip(), font=("Microsoft YaHei UI", 12), justify=tk.LEFT).pack(anchor=tk.W)

        # 中奖率统计
        if hasattr(self, 'lottery_history') and self.lottery_history:
            rate_frame = ttk.LabelFrame(parent, text="中奖统计", padding=15)
            rate_frame.pack(fill=tk.X, padx=10, pady=10)

            winners = set()
            for record in self.lottery_history:
                winners.add(record.get('winner', ''))

            win_rate = (len(winners) / total_participants * 100) if total_participants > 0 else 0

            rate_text = f"""
🎯 中奖人数: {len(winners)} 人
📊 中奖率: {win_rate:.1f}%
🔄 平均每人中奖: {total_history / len(winners):.1f} 次
            """

            tk.Label(rate_frame, text=rate_text.strip(), font=("Microsoft YaHei UI", 12), justify=tk.LEFT).pack(anchor=tk.W)

    def _create_dept_stats(self, parent):
        """创建部门统计页面"""
        if not hasattr(self, 'participants') or not self.participants:
            tk.Label(parent, text="暂无参与者数据", font=("Microsoft YaHei UI", 14)).pack(expand=True)
            return

        # 部门分布统计
        dept_frame = ttk.LabelFrame(parent, text="部门分布", padding=15)
        dept_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 统计各部门人数
        dept_count = {}
        for participant in self.participants:
            dept = getattr(participant, 'department', '未知部门')
            dept_count[dept] = dept_count.get(dept, 0) + 1

        # 创建表格显示
        columns = ("department", "count", "percentage")
        tree = ttk.Treeview(dept_frame, columns=columns, show="headings", height=10)

        tree.heading("department", text="部门")
        tree.heading("count", text="人数")
        tree.heading("percentage", text="占比")

        tree.column("department", width=200, anchor="center")
        tree.column("count", width=100, anchor="center")
        tree.column("percentage", width=100, anchor="center")

        total = len(self.participants)
        for dept, count in sorted(dept_count.items()):
            percentage = f"{count/total*100:.1f}%"
            tree.insert("", tk.END, values=(dept, count, percentage))

        tree.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(dept_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _create_prize_stats(self, parent):
        """创建奖品统计页面"""
        if not hasattr(self, 'prizes') or not self.prizes:
            tk.Label(parent, text="暂无奖品数据", font=("Microsoft YaHei UI", 14)).pack(expand=True)
            return

        # 奖品统计
        prize_frame = ttk.LabelFrame(parent, text="奖品统计", padding=15)
        prize_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 创建表格
        columns = ("name", "total", "remaining", "awarded")
        tree = ttk.Treeview(prize_frame, columns=columns, show="headings", height=10)

        tree.heading("name", text="奖品名称")
        tree.heading("total", text="总数量")
        tree.heading("remaining", text="剩余")
        tree.heading("awarded", text="已发放")

        tree.column("name", width=200, anchor="center")
        tree.column("total", width=100, anchor="center")
        tree.column("remaining", width=100, anchor="center")
        tree.column("awarded", width=100, anchor="center")

        for prize in self.prizes:
            total = getattr(prize, 'count', 0) or getattr(prize, 'quantity', 0)
            remaining = getattr(prize, 'remaining', total)
            awarded = total - remaining

            tree.insert("", tk.END, values=(
                getattr(prize, 'name', '未知奖品'),
                total,
                remaining,
                awarded
            ))

        tree.pack(fill=tk.BOTH, expand=True)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(prize_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def generate_report(self):
        """生成抽奖报告"""
        try:
            from datetime import datetime
            import os

            # 生成报告文件名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"抽奖报告_{timestamp}.txt"

            with open(filename, 'w', encoding='utf-8') as f:
                f.write("=" * 50 + "\n")
                f.write("🎯 抽奖系统统计报告\n")
                f.write("=" * 50 + "\n")
                f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

                # 基础统计
                f.write("📊 基础统计\n")
                f.write("-" * 30 + "\n")
                total_participants = len(self.participants) if hasattr(self, 'participants') else 0
                total_prizes = len(self.prizes) if hasattr(self, 'prizes') else 0
                total_history = len(self.lottery_history) if hasattr(self, 'lottery_history') else 0

                f.write(f"参与者总数: {total_participants} 人\n")
                f.write(f"奖品总数: {total_prizes} 个\n")
                f.write(f"抽奖记录: {total_history} 次\n\n")

                # 部门统计
                if hasattr(self, 'participants') and self.participants:
                    f.write("🏢 部门统计\n")
                    f.write("-" * 30 + "\n")
                    dept_count = {}
                    for participant in self.participants:
                        dept = getattr(participant, 'department', '未知部门')
                        dept_count[dept] = dept_count.get(dept, 0) + 1

                    for dept, count in sorted(dept_count.items()):
                        percentage = count/total_participants*100 if total_participants > 0 else 0
                        f.write(f"{dept}: {count} 人 ({percentage:.1f}%)\n")
                    f.write("\n")

                # 抽奖历史
                if hasattr(self, 'lottery_history') and self.lottery_history:
                    f.write("📝 抽奖历史\n")
                    f.write("-" * 30 + "\n")
                    for record in self.lottery_history:
                        f.write(f"时间: {record.get('time', '')}\n")
                        f.write(f"中奖者: {record.get('winner', '')}\n")
                        f.write(f"奖品: {record.get('prize', '')}\n")
                        f.write(f"部门: {record.get('department', '')}\n")
                        f.write("-" * 20 + "\n")

                f.write("\n报告生成完成！\n")
                f.write("开发者：心飞为你飞 (747011882@qq.com)\n")

            messagebox.showinfo("成功", f"报告已生成: {filename}")

        except Exception as e:
            messagebox.showerror("错误", f"生成报告失败: {e}")

    def update_display_font_size(self, value=None):
        """更新显示区域字体大小"""
        try:
            size = int(float(value)) if value else self.display_font_size.get()
            self.font_size_label.config(text=str(size))

            # 更新抽奖结果显示的字体
            if hasattr(self, 'lottery_result'):
                current_font = self.lottery_result.cget('font')
                if isinstance(current_font, str):
                    font_family = "Microsoft YaHei UI"
                else:
                    font_family = current_font[0] if current_font else "Microsoft YaHei UI"

                self.lottery_result.config(font=(font_family, size, "bold"))

            # 更新全屏显示的字体
            if hasattr(self, 'fs_display_label'):
                self.fs_display_label.config(font=("Microsoft YaHei UI", size, "bold"))

        except Exception as e:
            print(f"更新字体大小失败: {e}")

    def update_text_position(self, event=None):
        """更新文字位置"""
        try:
            if not hasattr(self, 'lottery_result'):
                return

            h_pos = self.text_h_position.get()
            v_pos = self.text_v_position.get()

            # 设置文字对齐方式
            if h_pos == "left":
                justify = tk.LEFT
                anchor = "w"
            elif h_pos == "right":
                justify = tk.RIGHT
                anchor = "e"
            else:  # center
                justify = tk.CENTER
                anchor = "center"

            # 更新标签配置
            self.lottery_result.config(justify=justify, anchor=anchor)

            # 更新网格位置
            if v_pos == "top":
                sticky = "new"
                pady = (20, 0)
            elif v_pos == "bottom":
                sticky = "sew"
                pady = (0, 20)
            else:  # center
                sticky = "nsew"
                pady = (20, 20)

            # 重新配置网格
            self.lottery_result.grid_configure(sticky=sticky, pady=pady)

        except Exception as e:
            print(f"更新文字位置失败: {e}")

    def reset_winner_history(self):
        """重置中奖记录"""
        try:
            if messagebox.askyesno("确认", "确定要重置所有中奖记录吗？\n重置后所有人员都可以重新参与抽奖。"):
                if hasattr(self, 'winner_history'):
                    self.winner_history.clear()
                messagebox.showinfo("成功", "中奖记录已重置！")
        except Exception as e:
            messagebox.showerror("错误", f"重置中奖记录失败: {e}")

    def get_winner_status_info(self):
        """获取中奖状态信息"""
        try:
            if not hasattr(self, 'winner_history') or not self.no_repeat_winner.get():
                return "防重复中奖功能已关闭"

            total_participants = len(self.participants) if hasattr(self, 'participants') else 0
            won_count = len(self.winner_history)
            available_count = total_participants - won_count

            return f"总人数: {total_participants}, 已中奖: {won_count}, 可参与: {available_count}"

        except Exception as e:
            return f"获取状态失败: {e}"

    def update_winner_status(self):
        """更新中奖状态显示"""
        try:
            if hasattr(self, 'winner_status_label'):
                status_text = self.get_winner_status_info()
                self.winner_status_label.config(text=status_text)

            # 每5秒更新一次状态
            self.root.after(5000, self.update_winner_status)
        except Exception as e:
            print(f"更新中奖状态失败: {e}")

    def _setup_wheel_tab(self, parent):
        """设置转盘抽奖界面 - 带转盘显示"""
        try:
            # 主框架
            main_frame = ttk.Frame(parent, padding=20)
            main_frame.pack(fill=tk.BOTH, expand=True)

            # 标题
            title_label = tk.Label(
                main_frame,
                text="🎡 转盘抽奖",
                font=("Microsoft YaHei UI", 20, "bold"),
                fg="#2c3e50"
            )
            title_label.pack(pady=(0, 10))

            # 说明文字
            info_label = tk.Label(
                main_frame,
                text="转盘抽奖：模拟真实转盘，随机选择幸运参与者",
                font=("Microsoft YaHei UI", 12),
                fg="#7f8c8d"
            )
            info_label.pack(pady=(0, 10))

            # 转盘容器
            wheel_container = tk.Frame(main_frame, bg="#f0f0f0", relief=tk.RAISED, bd=2)
            wheel_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

            # 转盘画布 - 简化但清晰的转盘
            self.wheel_canvas = tk.Canvas(
                wheel_container,
                width=500,
                height=500,
                bg="white",
                highlightthickness=0
            )
            self.wheel_canvas.pack(expand=True, pady=20)

            # 结果显示区域
            result_frame = tk.Frame(main_frame, bg="black", relief=tk.RAISED, bd=2)
            result_frame.pack(fill=tk.X, pady=(0, 10))

            self.wheel_result = tk.Label(
                result_frame,
                text="🎡 转盘抽奖 - 点击开始转动转盘 🎡",
                font=("Microsoft YaHei UI", 24, "bold"),
                bg="black",
                fg="white",
                justify=tk.CENTER
            )
            self.wheel_result.pack(pady=15)

            # 控制按钮
            btn_frame = tk.Frame(main_frame)
            btn_frame.pack(fill=tk.X)

            self.wheel_start_btn = tk.Button(
                btn_frame,
                text="🎡 开始转盘",
                command=self.start_wheel_lottery,
                font=("Microsoft YaHei UI", 14, "bold"),
                bg="#e74c3c",
                fg="white",
                relief=tk.FLAT,
                padx=30,
                pady=10,
                cursor="hand2"
            )
            self.wheel_start_btn.pack(side=tk.LEFT, padx=10)

            self.wheel_stop_btn = tk.Button(
                btn_frame,
                text="⏹ 停止转盘",
                command=self.stop_wheel_lottery,
                font=("Microsoft YaHei UI", 14, "bold"),
                bg="#95a5a6",
                fg="white",
                relief=tk.FLAT,
                padx=30,
                pady=10,
                cursor="hand2",
                state=tk.DISABLED
            )
            self.wheel_stop_btn.pack(side=tk.LEFT, padx=10)

            # 转盘状态
            self.wheel_running = False
            self.wheel_angle = 0

            # 绘制初始转盘
            self._draw_simple_wheel()

        except Exception as e:
            print(f"创建转盘抽奖界面失败: {e}")

    def _draw_simple_wheel(self):
        """绘制简单清晰的转盘"""
        try:
            if not hasattr(self, 'wheel_canvas'):
                return

            self.wheel_canvas.delete("all")

            # 转盘中心和半径
            center_x, center_y = 250, 250
            radius = 200

            # 获取参与者列表（最多8个显示在转盘上）
            participants = self.participants[:8] if len(self.participants) > 8 else self.participants
            if not participants:
                participants = [type('Participant', (), {'name': '暂无参与者'})()]

            # 计算每个扇形的角度
            angle_per_person = 360 / len(participants)

            # 简单清晰的颜色方案
            colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4",
                     "#FECA57", "#FF9FF3", "#54A0FF", "#5F27CD"]

            # 绘制扇形
            for i, participant in enumerate(participants):
                start_angle = i * angle_per_person + self.wheel_angle
                color = colors[i % len(colors)]

                # 绘制扇形
                self.wheel_canvas.create_arc(
                    center_x - radius, center_y - radius,
                    center_x + radius, center_y + radius,
                    start=start_angle, extent=angle_per_person,
                    fill=color, outline="white", width=3
                )

                # 绘制参与者姓名
                text_angle = math.radians(start_angle + angle_per_person / 2)
                text_x = center_x + (radius * 0.7) * math.cos(text_angle)
                text_y = center_y + (radius * 0.7) * math.sin(text_angle)

                # 绘制文字（带阴影效果）
                # 先绘制黑色阴影
                self.wheel_canvas.create_text(
                    text_x + 1, text_y + 1,
                    text=participant.name,
                    font=("Microsoft YaHei UI", 12, "bold"),
                    fill="black"
                )
                # 再绘制白色主文字
                self.wheel_canvas.create_text(
                    text_x, text_y,
                    text=participant.name,
                    font=("Microsoft YaHei UI", 12, "bold"),
                    fill="white"
                )

            # 绘制中心圆
            self.wheel_canvas.create_oval(
                center_x - 40, center_y - 40,
                center_x + 40, center_y + 40,
                fill="#2c3e50", outline="#FFD700", width=4
            )

            # 绘制中心文字
            self.wheel_canvas.create_text(
                center_x, center_y,
                text="转盘",
                font=("Microsoft YaHei UI", 14, "bold"),
                fill="white"
            )

            # 绘制指针
            self.wheel_canvas.create_polygon(
                center_x, center_y - radius - 20,
                center_x - 15, center_y - radius + 5,
                center_x + 15, center_y - radius + 5,
                fill="#e74c3c", outline="white", width=2
            )

            # 绘制转盘边框
            self.wheel_canvas.create_oval(
                center_x - radius - 5, center_y - radius - 5,
                center_x + radius + 5, center_y + radius + 5,
                outline="#2c3e50", width=5, fill=""
            )

        except Exception as e:
            print(f"绘制转盘失败: {e}")

    def start_wheel_lottery(self):
        """开始转盘抽奖 - 简化版"""
        try:
            if not self.participants:
                messagebox.showwarning("警告", "没有参与者数据！")
                return

            self.wheel_running = True
            self.wheel_start_btn.config(state=tk.DISABLED, bg="#95a5a6")
            self.wheel_stop_btn.config(state=tk.NORMAL, bg="#e74c3c")

            # 播放开始音效
            self.audio_manager.play_effect("start")

            # 开始转盘动画
            self._animate_wheel()

        except Exception as e:
            print(f"开始转盘抽奖失败: {e}")

    def _animate_wheel(self):
        """转盘动画 - 真实转动效果"""
        try:
            if self.wheel_running:
                # 转盘转动
                self.wheel_angle += 8  # 转动速度
                if self.wheel_angle >= 360:
                    self.wheel_angle = 0

                # 重新绘制转盘
                self._draw_simple_wheel()

                # 更新结果显示
                company_text = self.company_name.get() if hasattr(self, 'company_name') else "转盘抽奖"
                self.wheel_result.config(
                    text=f"🎡 {company_text} - 转盘转动中... 🎡",
                    fg="#FFD700"
                )

                # 继续动画
                self.root.after(50, self._animate_wheel)

        except Exception as e:
            print(f"转盘动画失败: {e}")

    def stop_wheel_lottery(self):
        """停止转盘抽奖 - 显示指针指向的结果"""
        try:
            self.wheel_running = False
            self.wheel_start_btn.config(state=tk.NORMAL, bg="#e74c3c")
            self.wheel_stop_btn.config(state=tk.DISABLED, bg="#95a5a6")

            # 播放中奖音效
            self.audio_manager.play_effect("winner")

            # 根据指针位置确定中奖者
            participants = self.participants[:8] if len(self.participants) > 8 else self.participants
            if participants:
                angle_per_person = 360 / len(participants)
                # 指针指向顶部（0度），计算当前指向的扇形
                current_angle = (360 - self.wheel_angle) % 360
                winner_index = int(current_angle / angle_per_person) % len(participants)
                winner = participants[winner_index]
            else:
                winner = random.choice(self.participants)

            prize = self.prizes[0] if self.prizes else None
            company_text = self.company_name.get() if hasattr(self, 'company_name') else "转盘抽奖"

            # 重新绘制转盘（停止状态）
            self._draw_simple_wheel()

            # 在转盘上高亮中奖者
            self._highlight_winner_on_wheel(winner)

            # 显示最终结果
            if prize:
                result_text = f"🎡 {company_text} - 转盘停止 - 恭喜 【{winner.name}】 获得 {prize.name} 🎡"
            else:
                result_text = f"🎡 {company_text} - 转盘停止 - 恭喜 【{winner.name}】 🎡"

            self.wheel_result.config(text=result_text, fg="#00FF7F")  # 绿色表示成功

            # 显示结果对话框
            dialog_text = f"🎡 转盘抽奖结果\n\n🎉 恭喜 {winner.name} 🎉"
            if prize:
                dialog_text += f"\n\n🏆 获得 {prize.name} 🏆"
            messagebox.showinfo("转盘抽奖结果", dialog_text)

            # 记录历史
            self._record_lottery_result(winner, prize, "转盘抽奖")

        except Exception as e:
            print(f"停止转盘抽奖失败: {e}")

    def _highlight_winner_on_wheel(self, winner):
        """在转盘上高亮显示中奖者"""
        try:
            # 在转盘中心显示中奖者
            center_x, center_y = 250, 250

            # 绘制高亮的中心圆
            self.wheel_canvas.create_oval(
                center_x - 50, center_y - 50,
                center_x + 50, center_y + 50,
                fill="#FFD700", outline="#e74c3c", width=4
            )

            # 显示中奖者姓名
            self.wheel_canvas.create_text(
                center_x, center_y - 10,
                text="中奖者",
                font=("Microsoft YaHei UI", 10, "bold"),
                fill="#e74c3c"
            )
            self.wheel_canvas.create_text(
                center_x, center_y + 10,
                text=winner.name,
                font=("Microsoft YaHei UI", 12, "bold"),
                fill="#e74c3c"
            )

        except Exception as e:
            print(f"高亮中奖者失败: {e}")

    def _setup_grid_tab(self, parent):
        """设置九宫格抽奖界面"""
        try:
            # 主框架
            main_frame = ttk.Frame(parent, padding=20)
            main_frame.pack(fill=tk.BOTH, expand=True)

            # 标题
            title_label = tk.Label(
                main_frame,
                text="🎯 九宫格抽奖",
                font=("Microsoft YaHei UI", 20, "bold"),
                fg="#2c3e50"
            )
            title_label.pack(pady=(0, 20))

            # 九宫格容器
            grid_frame = tk.Frame(main_frame, bg="#f8f9fa", relief=tk.RAISED, bd=2)
            grid_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

            # 创建3x3网格
            self.grid_buttons = []
            for i in range(3):
                row_buttons = []
                for j in range(3):
                    btn = tk.Button(
                        grid_frame,
                        text=f"格子{i*3+j+1}",
                        font=("Microsoft YaHei UI", 12, "bold"),
                        bg="#3498db",
                        fg="white",
                        relief=tk.RAISED,
                        bd=3,
                        width=12,
                        height=4
                    )
                    btn.grid(row=i, column=j, padx=5, pady=5, sticky="nsew")
                    row_buttons.append(btn)

                # 配置网格权重
                grid_frame.grid_rowconfigure(i, weight=1)
                self.grid_buttons.append(row_buttons)

            for j in range(3):
                grid_frame.grid_columnconfigure(j, weight=1)

            # 控制按钮
            btn_frame = tk.Frame(main_frame)
            btn_frame.pack(fill=tk.X)

            self.grid_start_btn = tk.Button(
                btn_frame,
                text="🎯 开始九宫格抽奖",
                command=self.start_grid_lottery,
                font=("Microsoft YaHei UI", 14, "bold"),
                bg="#9b59b6",
                fg="white",
                relief=tk.FLAT,
                padx=30,
                pady=10,
                cursor="hand2"
            )
            self.grid_start_btn.pack(side=tk.LEFT, padx=10)

            self.grid_stop_btn = tk.Button(
                btn_frame,
                text="⏹ 停止",
                command=self.stop_grid_lottery,
                font=("Microsoft YaHei UI", 14, "bold"),
                bg="#95a5a6",
                fg="white",
                relief=tk.FLAT,
                padx=30,
                pady=10,
                cursor="hand2",
                state=tk.DISABLED
            )
            self.grid_stop_btn.pack(side=tk.LEFT, padx=10)

            # 九宫格状态
            self.grid_running = False
            self.current_grid = 0

        except Exception as e:
            print(f"创建九宫格抽奖界面失败: {e}")

    def start_grid_lottery(self):
        """开始九宫格抽奖"""
        try:
            if not self.participants:
                messagebox.showwarning("警告", "没有参与者数据！")
                return

            self.grid_running = True
            self.grid_start_btn.config(state=tk.DISABLED, bg="#95a5a6")
            self.grid_stop_btn.config(state=tk.NORMAL, bg="#9b59b6")

            # 播放开始音效
            self.audio_manager.play_effect("start")

            # 开始九宫格动画
            self._animate_grid()

        except Exception as e:
            print(f"开始九宫格抽奖失败: {e}")

    def _animate_grid(self):
        """九宫格动画"""
        try:
            if self.grid_running:
                # 重置所有按钮颜色
                for i in range(3):
                    for j in range(3):
                        self.grid_buttons[i][j].config(bg="#3498db")

                # 高亮当前格子
                row, col = self.current_grid // 3, self.current_grid % 3
                self.grid_buttons[row][col].config(bg="#e74c3c")

                # 移动到下一个格子
                self.current_grid = (self.current_grid + 1) % 9

                # 继续动画
                self.root.after(200, self._animate_grid)

        except Exception as e:
            print(f"九宫格动画失败: {e}")

    def stop_grid_lottery(self):
        """停止九宫格抽奖"""
        try:
            self.grid_running = False
            self.grid_start_btn.config(state=tk.NORMAL, bg="#9b59b6")
            self.grid_stop_btn.config(state=tk.DISABLED, bg="#95a5a6")

            # 播放中奖音效
            self.audio_manager.play_effect("winner")

            # 随机选择中奖者
            winner = random.choice(self.participants)
            prize = self.prizes[0] if self.prizes else None

            # 最终高亮中奖格子
            final_grid = random.randint(0, 8)
            row, col = final_grid // 3, final_grid % 3

            # 重置所有按钮
            for i in range(3):
                for j in range(3):
                    self.grid_buttons[i][j].config(bg="#3498db")

            # 高亮中奖格子
            self.grid_buttons[row][col].config(bg="#f39c12", text=f"🎉\n{winner.name}")

            # 显示结果
            result_text = f"🎯 九宫格抽奖结果\n\n🎉 恭喜 {winner.name} 🎉"
            if prize:
                result_text += f"\n\n🏆 获得 {prize.name} 🏆"

            messagebox.showinfo("九宫格抽奖结果", result_text)

            # 记录历史
            self._record_lottery_result(winner, prize, "九宫格抽奖")

        except Exception as e:
            print(f"停止九宫格抽奖失败: {e}")

    def _record_lottery_result(self, winner, prize, lottery_type):
        """记录抽奖结果"""
        try:
            from datetime import datetime

            record = {
                'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'winner': winner.name,
                'prize': prize.name if prize else '无奖品',
                'department': getattr(winner, 'department', '未知部门'),
                'type': lottery_type
            }

            self.lottery_history.append(record)
            self.update_history_display()

            # 更新奖品剩余数量
            if prize and hasattr(prize, 'remaining'):
                prize.remaining = max(0, prize.remaining - 1)
                self.refresh_prizes_table()

        except Exception as e:
            print(f"记录抽奖结果失败: {e}")

    def update_display_font_size(self, value=None):
        """更新显示文字大小"""
        try:
            size = int(float(value)) if value else self.display_font_size.get()

            # 更新输入框显示
            if hasattr(self, 'font_size_entry'):
                self.font_size_entry.delete(0, tk.END)
                self.font_size_entry.insert(0, str(size))

            # 应用到所有显示标签
            self.apply_font_settings()

        except Exception as e:
            print(f"更新文字大小失败: {e}")

    def on_font_size_entry(self, event=None):
        """处理文字大小输入框"""
        try:
            size = int(self.font_size_entry.get())
            if 16 <= size <= 72:
                self.display_font_size.set(size)
                self.apply_font_settings()
            else:
                # 恢复有效值
                self.font_size_entry.delete(0, tk.END)
                self.font_size_entry.insert(0, str(self.display_font_size.get()))
                messagebox.showwarning("警告", "字体大小必须在16-72之间！")
        except ValueError:
            # 恢复有效值
            self.font_size_entry.delete(0, tk.END)
            self.font_size_entry.insert(0, str(self.display_font_size.get()))
            messagebox.showwarning("警告", "请输入有效的数字！")
        except Exception as e:
            print(f"处理字体大小输入失败: {e}")

    def update_display_font_style(self, event=None):
        """更新显示文字样式"""
        try:
            self.apply_font_settings()
        except Exception as e:
            print(f"更新文字样式失败: {e}")

    def update_display_format(self):
        """更新显示格式"""
        try:
            self.apply_font_settings()
        except Exception as e:
            print(f"更新显示格式失败: {e}")

    def apply_font_settings(self, target_label=None):
        """应用字体设置到指定标签或所有显示标签"""
        try:
            # 获取当前设置
            size = self.display_font_size.get()
            family = self.font_family.get()

            # 构建字体样式
            font_style = []
            if self.font_bold.get():
                font_style.append("bold")
            if self.font_italic.get():
                font_style.append("italic")

            font_tuple = (family, size) + tuple(font_style)

            # 如果指定了目标标签，只应用到该标签
            if target_label:
                labels = [target_label]
            else:
                # 应用到所有显示标签
                labels = []
                if hasattr(self, 'lottery_result'):
                    labels.append(self.lottery_result)
                if hasattr(self, 'roll_result'):
                    labels.append(self.roll_result)
                if hasattr(self, 'house_result'):
                    labels.append(self.house_result)

            for label in labels:
                if label and label.winfo_exists():
                    # 获取当前文本
                    current_text = label.cget("text")

                    # 根据单行模式调整文本格式
                    if self.single_line_mode.get():
                        # 单行显示：将换行符替换为空格
                        display_text = current_text.replace('\n', ' ').strip()
                        wraplength = 0
                    else:
                        # 多行显示：保持原格式
                        display_text = current_text
                        wraplength = 800

                    # 应用新的字体设置
                    label.config(
                        font=font_tuple,
                        text=display_text,
                        wraplength=wraplength
                    )

            print(f"字体设置已应用: {font_tuple}, 单行模式: {self.single_line_mode.get()}")

        except Exception as e:
            print(f"应用字体设置失败: {e}")

    def apply_font_to_label(self, label, text):
        """应用字体设置到指定标签并设置文本"""
        try:
            # 获取当前设置
            size = self.display_font_size.get()
            family = self.font_family.get()

            # 构建字体样式
            font_style = []
            if self.font_bold.get():
                font_style.append("bold")
            if self.font_italic.get():
                font_style.append("italic")

            font_tuple = (family, size) + tuple(font_style)

            # 根据单行模式调整文本格式
            if self.single_line_mode.get():
                display_text = text.replace('\n', ' ').strip()
                wraplength = 0
            else:
                display_text = text
                wraplength = 800

            # 应用设置
            label.config(
                font=font_tuple,
                text=display_text,
                wraplength=wraplength
            )

        except Exception as e:
            print(f"应用字体到标签失败: {e}")

    def get_formatted_result_text(self, winner_name, prize_name=None, company_name=None):
        """获取格式化的结果文本，突出显示中奖者姓名"""
        try:
            company = company_name or self.company_name.get()

            # 突出显示中奖者姓名
            highlighted_name = f"【{winner_name}】"

            if self.single_line_mode.get():
                # 单行显示格式 - 突出中奖者
                if prize_name:
                    text = f"🎉{company} - 恭喜{highlighted_name}获得{prize_name}🎉"
                else:
                    text = f"🎉{company} - 恭喜{highlighted_name}🎉"
            else:
                # 多行显示格式 - 和全屏模式一样的简洁格式
                if prize_name:
                    text = f"🎉{company}🎉\n\n恭喜{highlighted_name}\n\n🏆{prize_name}🏆"
                else:
                    text = f"🎉{company}🎉\n\n恭喜{highlighted_name}"

            return text

        except Exception as e:
            print(f"格式化结果文本失败: {e}")
            return f"恭喜 【{winner_name}】"

    def get_formatted_rolling_text(self, participant_name, company_name=None, effect="简单"):
        """获取格式化的滚动文本，突出显示当前参与者"""
        try:
            company = company_name or self.company_name.get()

            # 突出显示当前参与者，使用符号但不改变字体大小
            highlighted_name = f"【{participant_name}】"

            if self.single_line_mode.get():
                # 单行显示格式
                if effect == "旋转":
                    rotate_symbols = ["◐", "◑", "◒", "◓"]
                    if not hasattr(self, '_rotate_index'):
                        self._rotate_index = 0
                    symbol = rotate_symbols[self._rotate_index % len(rotate_symbols)]
                    self._rotate_index += 1
                    text = f"🎲 {company} - {highlighted_name} - {symbol} 抽奖中... {symbol}"
                else:
                    text = f"🎲 {company} - {highlighted_name} - 正在抽奖..."
            else:
                # 多行显示格式 - 和全屏模式一样的简洁格式
                if effect == "旋转":
                    rotate_symbols = ["◐", "◑", "◒", "◓"]
                    if not hasattr(self, '_rotate_index'):
                        self._rotate_index = 0
                    symbol = rotate_symbols[self._rotate_index % len(rotate_symbols)]
                    self._rotate_index += 1
                    text = f"🎉{company}🎉\n\n{highlighted_name}\n\n{symbol}正在抽奖...{symbol}"
                else:
                    text = f"🎉{company}🎉\n\n{highlighted_name}\n\n正在抽奖..."

            return text

        except Exception as e:
            print(f"格式化滚动文本失败: {e}")
            return f"【{participant_name}】 - 正在抽奖..."

    def _setup_house_tab(self, parent):
        """设置购房抽签界面"""
        try:
            # 主框架
            main_frame = ttk.Frame(parent, padding=20)
            main_frame.pack(fill=tk.BOTH, expand=True)

            # 标题
            title_label = tk.Label(
                main_frame,
                text="🏠 购房抽签",
                font=("Microsoft YaHei UI", 20, "bold"),
                fg="#2c3e50"
            )
            title_label.pack(pady=(0, 20))

            # 说明文字
            info_label = tk.Label(
                main_frame,
                text="购房抽签用于房源分配，每位参与者有平等机会",
                font=("Microsoft YaHei UI", 12),
                fg="#7f8c8d"
            )
            info_label.pack(pady=(0, 20))

            # 抽签结果显示区域
            result_frame = tk.Frame(main_frame, bg="#f8f9fa", relief=tk.RAISED, bd=2)
            result_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

            # 获取统一的字体设置
            font_size = self.display_font_size.get() if hasattr(self, 'display_font_size') else 48
            font_family = self.font_family.get() if hasattr(self, 'font_family') else "Microsoft YaHei UI"

            # 构建字体样式
            font_style = []
            if hasattr(self, 'font_bold') and self.font_bold.get():
                font_style.append("bold")
            if hasattr(self, 'font_italic') and self.font_italic.get():
                font_style.append("italic")

            font_tuple = (font_family, font_size) + tuple(font_style)

            # 根据单行模式调整初始文本
            if hasattr(self, 'single_line_mode') and self.single_line_mode.get():
                initial_text = "🏠 购房抽签 - 点击开始抽签 🏠"
                wraplength = 0
            else:
                initial_text = "🏠 购房抽签 🏠\n\n点击开始抽签"
                wraplength = 500

            # 抽签结果标签
            self.house_result = tk.Label(
                result_frame,
                text=initial_text,
                font=font_tuple,
                bg="#f8f9fa",
                fg="#2c3e50",
                justify=tk.CENTER,
                wraplength=wraplength
            )
            self.house_result.pack(expand=True, pady=50)

            # 控制按钮
            btn_frame = tk.Frame(main_frame)
            btn_frame.pack(fill=tk.X)

            self.house_start_btn = tk.Button(
                btn_frame,
                text="🏠 开始抽签",
                command=self.start_house_lottery,
                font=("Microsoft YaHei UI", 14, "bold"),
                bg="#27ae60",
                fg="white",
                relief=tk.FLAT,
                padx=30,
                pady=10,
                cursor="hand2"
            )
            self.house_start_btn.pack(side=tk.LEFT, padx=10)

            self.house_stop_btn = tk.Button(
                btn_frame,
                text="⏹ 停止抽签",
                command=self.stop_house_lottery,
                font=("Microsoft YaHei UI", 14, "bold"),
                bg="#95a5a6",
                fg="white",
                relief=tk.FLAT,
                padx=30,
                pady=10,
                cursor="hand2",
                state=tk.DISABLED
            )
            self.house_stop_btn.pack(side=tk.LEFT, padx=10)

            # 抽签状态
            self.house_running = False

        except Exception as e:
            print(f"创建购房抽签界面失败: {e}")

    def start_house_lottery(self):
        """开始购房抽签"""
        try:
            if not self.participants:
                messagebox.showwarning("警告", "没有参与者数据！")
                return

            self.house_running = True
            self.house_start_btn.config(state=tk.DISABLED, bg="#95a5a6")
            self.house_stop_btn.config(state=tk.NORMAL, bg="#e74c3c")

            # 播放开始音效
            self.audio_manager.play_effect("start")

            # 开始抽签动画
            self._animate_house_lottery()

        except Exception as e:
            print(f"开始购房抽签失败: {e}")

    def _animate_house_lottery(self):
        """购房抽签动画"""
        try:
            if self.house_running:
                # 随机显示参与者
                participant = random.choice(self.participants)
                company_text = self.company_name.get() if hasattr(self, 'company_name') else "购房抽签"

                # 格式化抽签文本，突出显示姓名
                if self.single_line_mode.get():
                    text = f"🏠 {company_text} - 【{participant.name}】 - 抽签中..."
                else:
                    text = f"🏠 {company_text} 🏠\n\n【{participant.name}】\n\n抽签中..."

                # 应用统一字体设置，使用醒目颜色
                self.apply_font_to_label(self.house_result, text)
                self.house_result.config(fg="#FFD700")  # 金色，更醒目

                # 继续动画
                self.root.after(150, self._animate_house_lottery)

        except Exception as e:
            print(f"购房抽签动画失败: {e}")

    def stop_house_lottery(self):
        """停止购房抽签"""
        try:
            self.house_running = False
            self.house_start_btn.config(state=tk.NORMAL, bg="#27ae60")
            self.house_stop_btn.config(state=tk.DISABLED, bg="#95a5a6")

            # 播放中奖音效
            self.audio_manager.play_effect("winner")

            # 随机选择中签者
            winner = random.choice(self.participants)
            company_text = self.company_name.get() if hasattr(self, 'company_name') else "购房抽签"

            # 格式化中签结果，突出显示姓名
            if self.single_line_mode.get():
                result_text = f"🏠 {company_text} - 恭喜 【{winner.name}】 中签 - 编号: {getattr(winner, 'id', '未知')} 🏠"
            else:
                result_text = f"🏠 {company_text} 🏠\n\n恭喜中签\n【{winner.name}】\n\n编号: {getattr(winner, 'id', '未知')}"

            # 应用统一字体设置，使用绿色表示成功
            self.apply_font_to_label(self.house_result, result_text)
            self.house_result.config(fg="#00FF7F")  # 春绿色，更醒目

            # 显示结果对话框
            messagebox.showinfo("购房抽签结果", f"🏠 中签者：{winner.name}\n📋 编号：{getattr(winner, 'id', '未知')}\n🏢 部门：{getattr(winner, 'department', '未知')}")

            # 记录历史
            self._record_lottery_result(winner, None, "购房抽签")

        except Exception as e:
            print(f"停止购房抽签失败: {e}")