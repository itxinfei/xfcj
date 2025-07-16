import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import random
import json
import os
from typing import Dict, Any, List
from datetime import datetime
import threading
import time

# 尝试导入音效库
try:
    import pygame
    AUDIO_AVAILABLE = True
except ImportError:
    try:
        import playsound
        AUDIO_AVAILABLE = True
    except ImportError:
        AUDIO_AVAILABLE = False

# 音效管理器
class AudioManager:
    def __init__(self):
        self.enabled = AUDIO_AVAILABLE
        self.volume = 0.7
        self.muted = False
        self.background_music = None
        self.sound_effects = {}

        if self.enabled:
            try:
                pygame.mixer.init()
            except:
                self.enabled = False

    def load_sound_effect(self, name, file_path):
        """加载音效文件"""
        if not self.enabled or not os.path.exists(file_path):
            return
        try:
            if 'pygame' in globals():
                self.sound_effects[name] = pygame.mixer.Sound(file_path)
        except:
            pass

    def play_effect(self, name):
        """播放音效"""
        if not self.enabled or self.muted or name not in self.sound_effects:
            return
        try:
            sound = self.sound_effects[name]
            sound.set_volume(self.volume)
            sound.play()
        except:
            pass

    def play_background_music(self, file_path):
        """播放背景音乐"""
        if not self.enabled or self.muted:
            return
        try:
            if 'pygame' in globals():
                pygame.mixer.music.load(file_path)
                pygame.mixer.music.set_volume(self.volume)
                pygame.mixer.music.play(-1)  # 循环播放
        except:
            pass

    def stop_background_music(self):
        """停止背景音乐"""
        if not self.enabled:
            return
        try:
            if 'pygame' in globals():
                pygame.mixer.music.stop()
        except:
            pass

    def set_volume(self, volume):
        """设置音量"""
        self.volume = max(0.0, min(1.0, volume))

    def set_muted(self, muted):
        """设置静音"""
        self.muted = muted

# 主题管理器
class ThemeManager:
    def __init__(self):
        self.themes = {
            "现代简约": {
                "name": "现代简约",
                "background_color": "#F8F9FA",
                "text_color": "#2C3E50",
                "primary_color": "#3498DB",
                "secondary_color": "#E74C3C",
                "accent_color": "#F39C12",
                "decorations": "✨🎯🎊⭐",
                "font_family": "Microsoft YaHei UI",
                "description": "简洁优雅的现代设计风格"
            },
            "春节喜庆": {
                "name": "春节喜庆",
                "background_color": "#FFF5F5",
                "text_color": "#C53030",
                "primary_color": "#E53E3E",
                "secondary_color": "#F56565",
                "accent_color": "#FBD38D",
                "decorations": "🧧🎆🐉🎊",
                "font_family": "Microsoft YaHei UI",
                "description": "温馨喜庆的春节氛围"
            },
            "商务典雅": {
                "name": "商务典雅",
                "background_color": "#F7FAFC",
                "text_color": "#2D3748",
                "primary_color": "#4299E1",
                "secondary_color": "#63B3ED",
                "accent_color": "#F6AD55",
                "decorations": "🎉🏆⭐🎯",
                "font_family": "Microsoft YaHei UI",
                "description": "专业典雅的商务风格"
            },
            "温馨橙光": {
                "name": "温馨橙光",
                "background_color": "#FFFAF0",
                "text_color": "#C05621",
                "primary_color": "#DD6B20",
                "secondary_color": "#ED8936",
                "accent_color": "#F6AD55",
                "decorations": "🌕🥮🏮🎑",
                "font_family": "Microsoft YaHei UI",
                "description": "温馨舒适的橙色调"
            },
            "森林绿意": {
                "name": "森林绿意",
                "background_color": "#F0FFF4",
                "text_color": "#22543D",
                "primary_color": "#38A169",
                "secondary_color": "#48BB78",
                "accent_color": "#68D391",
                "decorations": "🎄🎅⛄🎁",
                "font_family": "Microsoft YaHei UI",
                "description": "清新自然的绿色主题"
            },
            "深邃夜空": {
                "name": "深邃夜空",
                "background_color": "#1A202C",
                "text_color": "#E2E8F0",
                "primary_color": "#63B3ED",
                "secondary_color": "#90CDF4",
                "accent_color": "#BEE3F8",
                "decorations": "🌟💫⭐✨",
                "font_family": "Microsoft YaHei UI",
                "description": "神秘优雅的深色主题"
            }
        }
        self.current_theme = "现代简约"

    def get_theme(self, theme_name=None):
        """获取主题配置"""
        if theme_name is None:
            theme_name = self.current_theme
        return self.themes.get(theme_name, self.themes["现代简约"])

    def set_theme(self, theme_name):
        """设置当前主题"""
        if theme_name in self.themes:
            self.current_theme = theme_name
            return True
        return False

    def get_theme_names(self):
        """获取所有主题名称"""
        return list(self.themes.keys())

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

        # 初始化音效管理器
        self.audio_manager = AudioManager()
        print(f"音效管理器初始化完成：{'可用' if self.audio_manager.enabled else '不可用'}")

        # 初始化主题管理器
        self.theme_manager = ThemeManager()
        print("主题管理器初始化完成")

        # 设置快捷键
        self.setup_shortcuts()

        # 启动自动保存
        self.setup_auto_save()
        
        # 设置现代化主题样式
        style = ttk.Style()

        # 尝试使用更美观的主题
        available_themes = style.theme_names()
        preferred_themes = ["vista", "xpnative", "winnative", "clam", "alt", "default"]

        selected_theme = "clam"  # 默认主题
        for theme in preferred_themes:
            if theme in available_themes:
                selected_theme = theme
                break

        style.theme_use(selected_theme)

        # 自定义样式配置
        self.configure_modern_styles(style)

        print(f"主题设置完成：当前主题={selected_theme}")
        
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

    def configure_modern_styles(self, style):
        """配置现代化样式"""
        try:
            # 配置按钮样式
            style.configure("Modern.TButton",
                          padding=(10, 5),
                          font=("Microsoft YaHei UI", 10),
                          relief="flat")

            # 配置标签样式
            style.configure("Modern.TLabel",
                          font=("Microsoft YaHei UI", 10),
                          background="#f8f9fa")

            # 配置框架样式
            style.configure("Modern.TFrame",
                          background="#f8f9fa",
                          relief="flat")

            # 配置笔记本样式
            style.configure("Modern.TNotebook",
                          background="#f8f9fa",
                          tabposition="n")

            style.configure("Modern.TNotebook.Tab",
                          padding=(12, 8),
                          font=("Microsoft YaHei UI", 10))

            # 配置表格样式
            style.configure("Modern.Treeview",
                          background="white",
                          foreground="black",
                          rowheight=25,
                          fieldbackground="white",
                          font=("Microsoft YaHei UI", 9))

            style.configure("Modern.Treeview.Heading",
                          font=("Microsoft YaHei UI", 10, "bold"),
                          background="#e9ecef",
                          foreground="black")

            # 配置输入框样式
            style.configure("Modern.TEntry",
                          padding=5,
                          font=("Microsoft YaHei UI", 10))

            # 配置组合框样式
            style.configure("Modern.TCombobox",
                          padding=5,
                          font=("Microsoft YaHei UI", 10))

            print("现代化样式配置完成")

        except Exception as e:
            print(f"样式配置失败: {e}")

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
        
        # 基础窗口设置 - 增大初始尺寸以确保所有元素正常显示
        self.root.title("抽奖系统")
        self.root.geometry("1400x900")  # 增大窗口尺寸
        self.root.minsize(1200, 800)    # 增大最小尺寸
        
        # 检查并清理现有UI组件
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # 主容器 - 使用现代化样式
        self.main_container = ttk.Frame(self.root, style="Modern.TFrame")
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        print("主容器创建完成")

        # 使用PanedWindow创建可调节的分割面板
        self.paned_window = ttk.PanedWindow(self.main_container, orient=tk.HORIZONTAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True)

        # 左侧管理面板 - 固定宽度但可调节，使用现代化样式
        self.left_panel = ttk.Frame(self.paned_window, width=280, style="Modern.TFrame")
        self.paned_window.add(self.left_panel, weight=0)
        print("左侧面板创建完成")

        # 右侧内容区域 - 自适应宽度，占2/3，使用现代化样式
        self.right_panel = ttk.Frame(self.paned_window, style="Modern.TFrame")
        self.paned_window.add(self.right_panel, weight=2)  # 权重为2，左侧为0，确保右侧占2/3
        print("右侧面板创建完成")

        # 设置初始位置
        self.root.update_idletasks()
        window_width = self.root.winfo_width()
        self.paned_window.sashpos(0, int(window_width * 0.33))  # 设置分隔线位置在1/3处
        
        # 参与者管理
        self._setup_participants_ui(self.left_panel)
        
        # 奖品管理
        self._setup_prizes_ui(self.left_panel)

        # 抽奖历史记录
        self._setup_history_ui(self.left_panel)

        # 抽奖主界面
        self._setup_lottery_ui(self.right_panel)
        
        # 强制刷新
        self.root.update()
        print("UI初始化完成")

    def _setup_participants_ui(self, parent):
        """初始化参与者管理界面 - 优化布局"""
        # 参与者管理框架 - 使用现代化样式
        frame = ttk.LabelFrame(parent, text="👥 参与者管理", padding=10, style="Modern.TLabelframe")
        frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 统计信息 - 使用现代化样式
        self.participant_info_frame = ttk.Frame(frame, style="Modern.TFrame")
        self.participant_info_frame.pack(fill=tk.X, pady=(0, 10))

        self.participant_count_label = ttk.Label(
            self.participant_info_frame,
            text="总数: 0 人",
            font=("Microsoft YaHei UI", 10, "bold"),
            foreground="#2c3e50",
            style="Modern.TLabel"
        )
        self.participant_count_label.pack(side=tk.LEFT)

        # 表格容器 - 使用现代化样式
        table_frame = ttk.Frame(frame, style="Modern.TFrame")
        table_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # 参与者表格 - 使用现代化样式
        self.participants_table = ttk.Treeview(
            table_frame,
            columns=("id", "name", "department", "phone"),
            show="headings",
            height=8,
            style="Modern.Treeview"
        )

        # 设置表头
        self.participants_table.heading("id", text="编号")
        self.participants_table.heading("name", text="姓名")
        self.participants_table.heading("department", text="部门")
        self.participants_table.heading("phone", text="手机号")

        # 设置列宽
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
        btn_frame = ttk.Frame(frame, style="Modern.TFrame")
        btn_frame.pack(fill=tk.X)

        # 按钮样式 - 使用现代化样式
        btn_style = {"width": 8, "cursor": "hand2", "style": "Modern.TButton"}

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
            columns=("name", "quantity", "remaining", "value"),
            show="headings",
            height=6
        )

        # 设置表头
        self.prizes_table.heading("name", text="奖品名称")
        self.prizes_table.heading("quantity", text="总数")
        self.prizes_table.heading("remaining", text="剩余")
        self.prizes_table.heading("value", text="价值")

        # 设置列宽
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

        # 背景颜色设置
        bg_color_frame = ttk.Frame(style_frame)
        bg_color_frame.pack(fill=tk.X, pady=5)
        ttk.Label(bg_color_frame, text="背景颜色:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.bg_color = tk.StringVar(value="#F8F9FA")  # 浅灰白色背景
        bg_color_btn = tk.Button(bg_color_frame, text="选择", width=8,
                                command=self.choose_bg_color, bg=self.bg_color.get())
        bg_color_btn.pack(side=tk.RIGHT)
        self.bg_color_btn = bg_color_btn

        # 文字颜色设置
        text_color_frame = ttk.Frame(style_frame)
        text_color_frame.pack(fill=tk.X, pady=5)
        ttk.Label(text_color_frame, text="文字颜色:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.text_color = tk.StringVar(value="#2C3E50")  # 深蓝灰色文字
        text_color_btn = tk.Button(text_color_frame, text="选择", width=8,
                                  command=self.choose_text_color, bg=self.text_color.get())
        text_color_btn.pack(side=tk.RIGHT)
        self.text_color_btn = text_color_btn

        # 中奖颜色设置
        winner_color_frame = ttk.Frame(style_frame)
        winner_color_frame.pack(fill=tk.X, pady=5)
        ttk.Label(winner_color_frame, text="中奖颜色:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.winner_color = tk.StringVar(value="#00ff00")
        winner_color_btn = tk.Button(winner_color_frame, text="选择", width=8,
                                    command=self.choose_winner_color, bg=self.winner_color.get())
        winner_color_btn.pack(side=tk.RIGHT)
        self.winner_color_btn = winner_color_btn

        # 滚动效果设置
        effect_frame = ttk.Frame(style_frame)
        effect_frame.pack(fill=tk.X, pady=5)
        ttk.Label(effect_frame, text="滚动效果:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.scroll_effect = tk.StringVar(value="渐变")
        effect_combo = ttk.Combobox(effect_frame, textvariable=self.scroll_effect, width=8,
                                   values=["渐变", "跳动", "旋转", "彩虹"], state="readonly")
        effect_combo.pack(side=tk.RIGHT)
        effect_combo.current(0)

        # 文字设置区域
        text_frame = ttk.LabelFrame(control_frame, text="文字设置", padding=15)
        text_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        # 公司名称字体大小
        company_font_frame = ttk.Frame(text_frame)
        company_font_frame.pack(fill=tk.X, pady=5)
        ttk.Label(company_font_frame, text="公司字体:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.company_font_size = tk.IntVar(value=20)
        company_font_spinbox = ttk.Spinbox(company_font_frame, from_=16, to=40, width=8,
                                          textvariable=self.company_font_size,
                                          command=self.update_display_font)
        company_font_spinbox.pack(side=tk.RIGHT)

        # 活动标题设置
        activity_frame = ttk.Frame(text_frame)
        activity_frame.pack(fill=tk.X, pady=5)
        ttk.Label(activity_frame, text="活动标题:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.activity_title = tk.StringVar(value="抽奖活动")
        activity_entry = ttk.Entry(activity_frame, textvariable=self.activity_title, width=12)
        activity_entry.pack(side=tk.RIGHT)

        # 中奖提示文字
        winner_text_frame = ttk.Frame(text_frame)
        winner_text_frame.pack(fill=tk.X, pady=5)
        ttk.Label(winner_text_frame, text="中奖提示:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT)
        self.winner_text = tk.StringVar(value="恭喜中奖")
        winner_entry = ttk.Entry(winner_text_frame, textvariable=self.winner_text, width=12)
        winner_entry.pack(side=tk.RIGHT)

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

        # 设置按钮
        ttk.Button(other_frame, text="⚙️ 高级设置", command=self.show_advanced_settings,
                  width=12).pack(pady=2)

        # 音效设置按钮
        ttk.Button(other_frame, text="🎵 音效设置", command=self.show_audio_settings,
                  width=12).pack(pady=2)

        # 主题设置按钮
        ttk.Button(other_frame, text="🎨 主题设置", command=self.show_theme_settings,
                  width=12).pack(pady=2)

        # 关于软件按钮
        ttk.Button(other_frame, text="ℹ️ 关于软件", command=self.show_about_dialog,
                  width=12).pack(pady=2)

        # 主显示区域 - 去掉边框，更简洁
        display_container = ttk.Frame(main_frame)
        display_container.pack(fill=tk.BOTH, expand=True, pady=(20, 0))



        # 显示区域标题
        title_frame = ttk.Frame(display_container)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(title_frame, text="🎯 抽奖结果",
                 font=("Microsoft YaHei UI", 14, "bold")).pack()

        # 结果显示区域 - 自适应设计
        self.display_bg_frame = tk.Frame(display_container, bg=self.bg_color.get(), relief=tk.FLAT, bd=0)
        self.display_bg_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 配置网格权重，确保自适应
        self.display_bg_frame.grid_rowconfigure(0, weight=1)
        self.display_bg_frame.grid_columnconfigure(0, weight=1)

        # 简化初始显示文本
        company_text = self.company_name.get() or "公司"
        initial_text = f"{company_text}抽奖活动\n\n点击开始抽奖"

        self.lottery_result = tk.Label(
            self.display_bg_frame,
            text=initial_text,
            font=("Microsoft YaHei UI", self.font_size.get(), "bold"),
            bg=self.bg_color.get(),
            fg=self.text_color.get(),
            justify=tk.CENTER,
            wraplength=800,  # 设置合适的换行宽度
            anchor="center"
        )
        self.lottery_result.grid(row=0, column=0, sticky="nsew", padx=20, pady=(20, 10))

        # 配置网格权重
        self.display_bg_frame.grid_rowconfigure(0, weight=1)  # 结果显示区域占主要空间
        self.display_bg_frame.grid_rowconfigure(1, weight=0)  # 按钮区域固定高度

        # 直接在显示背景上创建按钮容器，无额外框架
        button_container = tk.Frame(self.display_bg_frame, bg=self.bg_color.get(), relief=tk.FLAT, bd=0)
        button_container.grid(row=1, column=0, pady=(0, 30))

        # 获取当前主题
        current_theme = self.theme_manager.get_theme()

        # 创建高大上的开始抽奖按钮
        self.start_btn = self.create_premium_button(
            button_container,
            text="🎯 开始抽奖",
            command=self.start_lottery,
            bg_color="#FF6B35",  # 活力橙色
            hover_color="#E55A2B",
            shadow_color="#D4491F",
            width=180,
            height=60
        )
        self.start_btn.pack(side=tk.LEFT, padx=20)

        # 创建高大上的停止抽奖按钮
        self.stop_btn = self.create_premium_button(
            button_container,
            text="⏹ 停止抽奖",
            command=self.stop_lottery,
            bg_color="#4ECDC4",  # 青绿色
            hover_color="#44B3AC",
            shadow_color="#3A9B95",
            width=180,
            height=60,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=20)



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

        # 应用默认主题以确保颜色正确
        self.apply_default_theme()

    def apply_default_theme(self):
        """应用默认主题颜色"""
        try:
            # 获取默认主题
            theme = self.theme_manager.get_theme()

            # 更新颜色变量
            self.bg_color.set(theme["background_color"])
            self.text_color.set(theme["text_color"])

            # 更新显示区域
            if hasattr(self, 'display_bg_frame'):
                self.display_bg_frame.configure(bg=theme["background_color"])
            if hasattr(self, 'lottery_result'):
                self.lottery_result.configure(bg=theme["background_color"], fg=theme["text_color"])

            # 更新按钮容器背景
            if hasattr(self, 'main_container'):
                self.main_container.configure(bg=theme["background_color"])

            print(f"默认主题已应用: 背景={theme['background_color']}, 文字={theme['text_color']}")

        except Exception as e:
            print(f"应用默认主题失败: {e}")
            # 使用安全的默认颜色
            self.bg_color.set("#F8F9FA")  # 浅灰白色背景
            self.text_color.set("#2C3E50")  # 深蓝灰色文字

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

    def _add_tooltip(self, widget, text):
        """
        为控件添加工具提示

        Args:
            widget: 要添加提示的控件
            text: 提示文本

        功能说明：
        - 创建简单的工具提示效果
        - 鼠标悬停时显示提示信息
        """
        def on_enter(event):
            # 这里可以实现更复杂的工具提示，暂时使用简单方式
            pass

        def on_leave(event):
            pass

        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    def _center_dialog(self, dialog, min_width=400, min_height=300):
        """
        居中显示对话框并自动调整大小

        Args:
            dialog: 对话框窗口对象
            min_width: 最小宽度
            min_height: 最小高度

        功能说明：
        - 根据内容自动调整对话框大小
        - 确保对话框在屏幕中央显示
        - 设置最小尺寸限制
        """
        # 更新布局以获取实际尺寸
        dialog.update_idletasks()

        # 获取实际需要的尺寸
        req_width = max(dialog.winfo_reqwidth(), min_width)
        req_height = max(dialog.winfo_reqheight(), min_height)

        # 获取屏幕尺寸
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()

        # 计算居中位置
        x = (screen_width - req_width) // 2
        y = (screen_height - req_height) // 2

        # 确保窗口不会超出屏幕边界
        x = max(0, min(x, screen_width - req_width))
        y = max(0, min(y, screen_height - req_height))

        # 设置窗口位置和大小
        dialog.geometry(f"{req_width}x{req_height}+{x}+{y}")

    def show_advanced_settings(self):
        """
        显示高级设置对话框

        功能说明：
        - 提供更多自定义选项
        - 允许用户调整各种界面参数
        - 支持保存和恢复设置
        """
        try:
            dialog = tk.Toplevel(self.root)
            dialog.title("高级设置")
            dialog.transient(self.root)
            dialog.grab_set()
            dialog.resizable(False, False)

            # 主框架
            main_frame = ttk.Frame(dialog, padding=20)
            main_frame.pack(fill=tk.BOTH, expand=True)

            # 标题
            title_label = ttk.Label(main_frame, text="⚙️ 高级设置",
                                   font=("Microsoft YaHei UI", 16, "bold"),
                                   foreground="#2c3e50")
            title_label.pack(pady=(0, 20))

            # 创建选项卡
            notebook = ttk.Notebook(main_frame)
            notebook.pack(fill=tk.BOTH, expand=True)

            # 显示设置选项卡
            display_frame = ttk.Frame(notebook)
            notebook.add(display_frame, text="显示设置")
            self._create_display_settings(display_frame)

            # 动画设置选项卡
            animation_frame = ttk.Frame(notebook)
            notebook.add(animation_frame, text="动画设置")
            self._create_animation_settings(animation_frame)

            # 文字设置选项卡
            text_frame = ttk.Frame(notebook)
            notebook.add(text_frame, text="文字设置")
            self._create_text_settings(text_frame)

            # 按钮框架
            button_frame = ttk.Frame(main_frame)
            button_frame.pack(pady=20)

            # 保存按钮
            save_btn = ttk.Button(button_frame, text="保存设置",
                                 command=lambda: self._save_advanced_settings(dialog),
                                 width=12)
            save_btn.pack(side=tk.LEFT, padx=5)

            # 重置按钮
            reset_btn = ttk.Button(button_frame, text="重置默认",
                                  command=self._reset_advanced_settings,
                                  width=12)
            reset_btn.pack(side=tk.LEFT, padx=5)

            # 取消按钮
            cancel_btn = ttk.Button(button_frame, text="取消",
                                   command=dialog.destroy,
                                   width=12)
            cancel_btn.pack(side=tk.LEFT, padx=5)

            # 居中显示
            self._center_dialog(dialog, min_width=500, min_height=400)

        except Exception as e:
            print(f"创建高级设置对话框时出错: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("错误", f"无法打开高级设置: {e}")

    def _create_display_settings(self, parent):
        """创建显示设置选项"""
        frame = ttk.LabelFrame(parent, text="显示选项", padding=15)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 窗口透明度
        opacity_frame = ttk.Frame(frame)
        opacity_frame.pack(fill=tk.X, pady=5)
        ttk.Label(opacity_frame, text="窗口透明度:").pack(side=tk.LEFT)
        self.window_opacity = tk.DoubleVar(value=1.0)
        opacity_scale = ttk.Scale(opacity_frame, from_=0.5, to=1.0,
                                 variable=self.window_opacity, orient=tk.HORIZONTAL)
        opacity_scale.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))

        # 显示边框
        border_frame = ttk.Frame(frame)
        border_frame.pack(fill=tk.X, pady=5)
        self.show_border = tk.BooleanVar(value=True)
        ttk.Checkbutton(border_frame, text="显示边框",
                       variable=self.show_border).pack(side=tk.LEFT)

        # 圆角边框
        rounded_frame = ttk.Frame(frame)
        rounded_frame.pack(fill=tk.X, pady=5)
        self.rounded_corners = tk.BooleanVar(value=False)
        ttk.Checkbutton(rounded_frame, text="圆角边框",
                       variable=self.rounded_corners).pack(side=tk.LEFT)

    def _create_animation_settings(self, parent):
        """创建动画设置选项"""
        frame = ttk.LabelFrame(parent, text="动画选项", padding=15)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 动画持续时间
        duration_frame = ttk.Frame(frame)
        duration_frame.pack(fill=tk.X, pady=5)
        ttk.Label(duration_frame, text="动画持续时间(秒):").pack(side=tk.LEFT)
        self.animation_duration = tk.IntVar(value=3)
        duration_spinbox = ttk.Spinbox(duration_frame, from_=1, to=10, width=8,
                                      textvariable=self.animation_duration)
        duration_spinbox.pack(side=tk.RIGHT)

        # 缓动效果
        easing_frame = ttk.Frame(frame)
        easing_frame.pack(fill=tk.X, pady=5)
        ttk.Label(easing_frame, text="缓动效果:").pack(side=tk.LEFT)
        self.easing_effect = tk.StringVar(value="线性")
        easing_combo = ttk.Combobox(easing_frame, textvariable=self.easing_effect,
                                   values=["线性", "缓入", "缓出", "缓入缓出"],
                                   state="readonly", width=12)
        easing_combo.pack(side=tk.RIGHT)

        # 启用音效
        sound_frame = ttk.Frame(frame)
        sound_frame.pack(fill=tk.X, pady=5)
        self.enable_sound = tk.BooleanVar(value=False)
        ttk.Checkbutton(sound_frame, text="启用音效",
                       variable=self.enable_sound).pack(side=tk.LEFT)

    def _create_text_settings(self, parent):
        """创建文字设置选项"""
        frame = ttk.LabelFrame(parent, text="文字选项", padding=15)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 字体族
        font_family_frame = ttk.Frame(frame)
        font_family_frame.pack(fill=tk.X, pady=5)
        ttk.Label(font_family_frame, text="字体族:").pack(side=tk.LEFT)
        self.font_family = tk.StringVar(value="Microsoft YaHei UI")
        font_combo = ttk.Combobox(font_family_frame, textvariable=self.font_family,
                                 values=["Microsoft YaHei UI", "SimHei", "Arial", "Times New Roman"],
                                 state="readonly", width=15)
        font_combo.pack(side=tk.RIGHT)

        # 文字阴影
        shadow_frame = ttk.Frame(frame)
        shadow_frame.pack(fill=tk.X, pady=5)
        self.text_shadow = tk.BooleanVar(value=False)
        ttk.Checkbutton(shadow_frame, text="文字阴影",
                       variable=self.text_shadow).pack(side=tk.LEFT)

        # 文字描边
        outline_frame = ttk.Frame(frame)
        outline_frame.pack(fill=tk.X, pady=5)
        self.text_outline = tk.BooleanVar(value=False)
        ttk.Checkbutton(outline_frame, text="文字描边",
                       variable=self.text_outline).pack(side=tk.LEFT)

        # 行间距
        spacing_frame = ttk.Frame(frame)
        spacing_frame.pack(fill=tk.X, pady=5)
        ttk.Label(spacing_frame, text="行间距:").pack(side=tk.LEFT)
        self.line_spacing = tk.IntVar(value=5)
        spacing_spinbox = ttk.Spinbox(spacing_frame, from_=0, to=20, width=8,
                                     textvariable=self.line_spacing)
        spacing_spinbox.pack(side=tk.RIGHT)

    def _save_advanced_settings(self, dialog):
        """保存高级设置"""
        try:
            # 应用窗口透明度
            if hasattr(self, 'window_opacity') and hasattr(self.root, 'attributes'):
                self.root.attributes('-alpha', self.window_opacity.get())

            # 更新字体设置
            self.update_display_font()

            # 显示成功消息
            messagebox.showinfo("成功", "设置已保存并应用！")
            dialog.destroy()

        except Exception as e:
            print(f"保存高级设置时出错: {e}")
            messagebox.showerror("错误", f"保存设置失败: {e}")

    def _reset_advanced_settings(self):
        """重置高级设置为默认值"""
        if messagebox.askyesno("确认", "确定要重置所有设置为默认值吗？"):
            try:
                # 重置所有变量为默认值（安全检查）
                if hasattr(self, 'window_opacity'):
                    self.window_opacity.set(1.0)
                if hasattr(self, 'show_border'):
                    self.show_border.set(True)
                if hasattr(self, 'rounded_corners'):
                    self.rounded_corners.set(False)
                if hasattr(self, 'animation_duration'):
                    self.animation_duration.set(3)
                if hasattr(self, 'easing_effect'):
                    self.easing_effect.set("线性")
                if hasattr(self, 'enable_sound'):
                    self.enable_sound.set(False)
                if hasattr(self, 'font_family'):
                    self.font_family.set("Microsoft YaHei UI")
                if hasattr(self, 'text_shadow'):
                    self.text_shadow.set(False)
                if hasattr(self, 'text_outline'):
                    self.text_outline.set(False)
                if hasattr(self, 'line_spacing'):
                    self.line_spacing.set(5)

                messagebox.showinfo("成功", "设置已重置为默认值！")

            except Exception as e:
                print(f"重置高级设置时出错: {e}")
                messagebox.showerror("错误", f"重置设置失败: {e}")

    def show_audio_settings(self):
        """显示音效设置对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("🎵 音效设置")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        # 主框架
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_label = ttk.Label(main_frame, text="🎵 音效设置",
                               font=("Microsoft YaHei UI", 16, "bold"))
        title_label.pack(pady=(0, 20))

        # 音效状态
        status_frame = ttk.LabelFrame(main_frame, text="音效状态", padding=15)
        status_frame.pack(fill=tk.X, pady=(0, 10))

        status_text = "音效系统可用" if self.audio_manager.enabled else "音效系统不可用（需要安装pygame）"
        status_color = "green" if self.audio_manager.enabled else "red"
        ttk.Label(status_frame, text=status_text, foreground=status_color).pack()

        if self.audio_manager.enabled:
            # 音量控制
            volume_frame = ttk.LabelFrame(main_frame, text="音量控制", padding=15)
            volume_frame.pack(fill=tk.X, pady=(0, 10))

            ttk.Label(volume_frame, text="音量:").pack(side=tk.LEFT)
            volume_var = tk.DoubleVar(value=self.audio_manager.volume * 100)
            volume_scale = ttk.Scale(volume_frame, from_=0, to=100, variable=volume_var,
                                   orient=tk.HORIZONTAL, command=lambda v: self.audio_manager.set_volume(float(v)/100))
            volume_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)

            mute_var = tk.BooleanVar(value=self.audio_manager.muted)
            ttk.Checkbutton(volume_frame, text="静音", variable=mute_var,
                           command=lambda: self.audio_manager.set_muted(mute_var.get())).pack(side=tk.RIGHT)

            # 背景音乐
            music_frame = ttk.LabelFrame(main_frame, text="背景音乐", padding=15)
            music_frame.pack(fill=tk.X, pady=(0, 10))

            music_file_var = tk.StringVar()
            ttk.Entry(music_frame, textvariable=music_file_var, width=40).pack(side=tk.LEFT, padx=(0, 5))
            ttk.Button(music_frame, text="选择文件",
                      command=lambda: self.select_music_file(music_file_var)).pack(side=tk.LEFT, padx=5)
            ttk.Button(music_frame, text="播放",
                      command=lambda: self.play_background_music(music_file_var.get())).pack(side=tk.LEFT, padx=5)
            ttk.Button(music_frame, text="停止",
                      command=self.audio_manager.stop_background_music).pack(side=tk.LEFT, padx=5)

            # 音效测试
            effects_frame = ttk.LabelFrame(main_frame, text="音效测试", padding=15)
            effects_frame.pack(fill=tk.BOTH, expand=True)

            effects = [
                ("开始抽奖", "🚀"),
                ("滚动中", "🎲"),
                ("中奖了", "🎉"),
                ("掌声", "👏")
            ]

            for i, (name, icon) in enumerate(effects):
                effect_frame = ttk.Frame(effects_frame)
                effect_frame.pack(fill=tk.X, pady=2)

                ttk.Label(effect_frame, text=f"{icon} {name}").pack(side=tk.LEFT)
                ttk.Button(effect_frame, text="试听",
                          command=lambda n=name: self.test_sound_effect(n)).pack(side=tk.RIGHT)

        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="关闭", command=dialog.destroy).pack()

        # 居中显示
        self._center_dialog(dialog, min_width=500, min_height=400)

    def show_theme_settings(self):
        """显示主题设置对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("🎨 主题设置")
        dialog.geometry("600x500")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        # 主框架
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        title_label = ttk.Label(main_frame, text="🎨 主题设置",
                               font=("Microsoft YaHei UI", 16, "bold"))
        title_label.pack(pady=(0, 20))

        # 主题选择区域
        selection_frame = ttk.Frame(main_frame)
        selection_frame.pack(fill=tk.BOTH, expand=True)

        # 左侧主题列表
        list_frame = ttk.LabelFrame(selection_frame, text="选择主题", padding=15)
        list_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        selected_theme = tk.StringVar(value=self.theme_manager.current_theme)

        for theme_name in self.theme_manager.get_theme_names():
            ttk.Radiobutton(list_frame, text=theme_name, variable=selected_theme,
                           value=theme_name, command=lambda: self.update_theme_preview(selected_theme.get(), preview_frame)).pack(anchor=tk.W, pady=2)

        # 右侧主题预览
        preview_frame = ttk.LabelFrame(selection_frame, text="主题预览", padding=15)
        preview_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # 预览画布
        preview_canvas = tk.Canvas(preview_frame, width=300, height=200, bg="white")
        preview_canvas.pack(pady=10)

        # 主题详情
        details_text = tk.Text(preview_frame, height=8, width=40)
        details_text.pack(fill=tk.BOTH, expand=True)

        # 初始化预览
        self.update_theme_preview(selected_theme.get(), preview_frame, preview_canvas, details_text)

        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="应用主题",
                  command=lambda: self.apply_theme(selected_theme.get(), dialog)).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

        # 居中显示
        self._center_dialog(dialog, min_width=600, min_height=500)

    def show_about_dialog(self):
        """显示关于软件对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("关于软件")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)

        # 主框架
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 软件图标和标题
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 20))

        # 软件图标
        icon_label = ttk.Label(title_frame, text="🎯", font=("Arial", 48))
        icon_label.pack()

        # 软件名称
        name_label = ttk.Label(title_frame, text="专业抽奖系统",
                              font=("Microsoft YaHei UI", 18, "bold"))
        name_label.pack(pady=(10, 5))

        # 版本信息
        version_label = ttk.Label(title_frame, text="Version 3.2.0 Professional Edition",
                                 font=("Microsoft YaHei UI", 10))
        version_label.pack()

        # 分隔线
        separator = ttk.Separator(main_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=20)

        # 开发者信息
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=tk.X, pady=(0, 20))

        info_text = """开发者：心飞为你飞
联系方式：747011882@qq.com
开发时间：2025年7月

软件特色：
🎯 智能抽奖算法，确保公平透明
🎨 6种精美主题，适应不同场合
🎵 专业音效系统，增强现场氛围
🖥️ 全屏演示支持，适配LED大屏
📊 详细数据统计，支持多格式导出
👥 批量人员管理，支持Excel导入
🏆 多级奖品设置，库存智能管理
⚡ 现代化界面，操作简单直观

技术架构：
• 前端界面：Tkinter + ttkbootstrap
• 音效引擎：pygame 专业音效
• 数据存储：JSON 轻量级存储
• 主题系统：智能配色算法
• 模块设计：高内聚低耦合

适用场景：
企业年会、商务会议、学术会议
政府活动、各类庆典抽奖活动

版权声明：
Copyright © 2025 心飞为你飞
All rights reserved."""

        # 创建文本显示区域
        text_widget = tk.Text(info_frame, wrap=tk.WORD, height=15, width=50,
                             font=("Microsoft YaHei UI", 9))
        text_widget.insert(tk.END, info_text)
        text_widget.config(state=tk.DISABLED)

        # 添加滚动条
        scrollbar = ttk.Scrollbar(info_frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)

        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="确定", command=dialog.destroy).pack()

        # 居中显示
        self._center_dialog(dialog, min_width=500, min_height=600)

    def setup_shortcuts(self):
        """设置快捷键"""
        # F11 - 全屏切换
        self.root.bind('<F11>', lambda e: self.show_fullscreen())

        # Ctrl+S - 保存数据
        self.root.bind('<Control-s>', lambda e: self.save_all_data())

        # Ctrl+O - 导入参与者
        self.root.bind('<Control-o>', lambda e: self.import_participants())

        # Ctrl+E - 导出历史记录
        self.root.bind('<Control-e>', lambda e: self.export_history())

        # Space - 开始/停止抽奖
        self.root.bind('<space>', self.toggle_lottery)

        # Ctrl+T - 主题设置
        self.root.bind('<Control-t>', lambda e: self.show_theme_settings())

        # Ctrl+A - 音效设置
        self.root.bind('<Control-a>', lambda e: self.show_audio_settings())

        # F1 - 关于软件
        self.root.bind('<F1>', lambda e: self.show_about_dialog())

    def setup_auto_save(self):
        """设置自动保存"""
        def auto_save():
            try:
                self.save_all_data()
                print("自动保存完成")
            except Exception as e:
                print(f"自动保存失败: {e}")

            # 每5分钟自动保存一次
            self.root.after(300000, auto_save)

        # 启动自动保存
        self.root.after(300000, auto_save)  # 5分钟后开始

    def toggle_lottery(self, event=None):
        """切换抽奖状态（快捷键用）"""
        if self.is_running:
            self.stop_lottery()
        else:
            self.start_lottery()

    def save_all_data(self):
        """保存所有数据"""
        try:
            # 保存参与者数据
            self.data_manager.save_participants(self.participants)

            # 保存奖品数据
            self.data_manager.save_prizes(self.prizes)

            # 保存设置
            current_settings = {
                "company_name": self.company_name.get(),
                "activity_title": self.activity_title.get(),
                "current_theme": self.theme_manager.current_theme,
                "audio_volume": self.audio_manager.volume,
                "audio_muted": self.audio_manager.muted
            }

            with open("data/settings.json", "w", encoding="utf-8") as f:
                json.dump(current_settings, f, ensure_ascii=False, indent=2)

            return True
        except Exception as e:
            print(f"保存数据失败: {e}")
            return False

    def select_music_file(self, music_var):
        """选择背景音乐文件"""
        filename = filedialog.askopenfilename(
            title="选择背景音乐",
            filetypes=[("音频文件", "*.mp3 *.wav *.ogg"), ("所有文件", "*.*")]
        )
        if filename:
            music_var.set(filename)

    def play_background_music(self, file_path):
        """播放背景音乐"""
        if file_path and os.path.exists(file_path):
            self.audio_manager.play_background_music(file_path)
            messagebox.showinfo("音效", "背景音乐开始播放")
        else:
            messagebox.showwarning("警告", "请先选择音乐文件")

    def test_sound_effect(self, effect_name):
        """测试音效"""
        # 这里可以播放预设的音效文件
        messagebox.showinfo("音效测试", f"播放音效: {effect_name}")

    def update_theme_preview(self, theme_name, preview_frame, canvas=None, details_text=None):
        """更新主题预览"""
        theme = self.theme_manager.get_theme(theme_name)

        if canvas:
            # 更新预览画布
            canvas.delete("all")
            canvas.configure(bg=theme["background_color"])

            # 绘制示例文字
            canvas.create_text(150, 50, text="公司抽奖活动",
                             font=(theme["font_family"], 14, "bold"),
                             fill=theme["text_color"])
            canvas.create_text(150, 100, text="🎉 恭喜中奖 🎉",
                             font=(theme["font_family"], 12),
                             fill=theme["primary_color"])
            canvas.create_text(150, 130, text="张三",
                             font=(theme["font_family"], 16, "bold"),
                             fill=theme["accent_color"])
            canvas.create_text(150, 170, text=theme["decorations"],
                             font=("Arial", 16))

        if details_text:
            # 更新详情文本
            details_text.delete(1.0, tk.END)
            details = f"""主题: {theme['name']}

描述: {theme['description']}

配色方案:
• 背景色: {theme['background_color']}
• 文字色: {theme['text_color']}
• 主色调: {theme['primary_color']}
• 辅助色: {theme['secondary_color']}
• 强调色: {theme['accent_color']}

装饰元素: {theme['decorations']}
推荐字体: {theme['font_family']}"""
            details_text.insert(1.0, details)

    def apply_theme(self, theme_name, dialog):
        """应用主题"""
        if self.theme_manager.set_theme(theme_name):
            theme = self.theme_manager.get_theme(theme_name)

            # 应用主题到界面
            self.bg_color.set(theme["background_color"])
            self.text_color.set(theme["text_color"])

            # 更新显示区域
            if hasattr(self, 'display_bg_frame'):
                self.display_bg_frame.configure(bg=theme["background_color"])
            if hasattr(self, 'lottery_result'):
                self.lottery_result.configure(bg=theme["background_color"], fg=theme["text_color"])

            # 更新颜色按钮
            if hasattr(self, 'bg_color_btn'):
                self.bg_color_btn.configure(bg=theme["background_color"])
            if hasattr(self, 'text_color_btn'):
                self.text_color_btn.configure(bg=theme["text_color"])

            # 更新抽奖按钮颜色
            self.update_button_colors()

            messagebox.showinfo("成功", f"已应用主题: {theme_name}")
            if dialog:
                dialog.destroy()
        else:
            messagebox.showerror("错误", "应用主题失败")

    def create_modern_button(self, parent, text, command, bg_color, hover_color=None):
        """创建现代化按钮"""
        if hover_color is None:
            # 自动生成悬停颜色（稍微暗一点）
            hover_color = self.darken_color(bg_color, 0.1)

        button = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Microsoft YaHei UI", 16, "bold"),
            bg=bg_color,
            fg="white",
            relief=tk.FLAT,
            bd=0,
            padx=30,
            pady=15,
            cursor="hand2",
            activebackground=hover_color,
            activeforeground="white"
        )

        # 添加悬停效果
        def on_enter(e):
            button.config(bg=hover_color)

        def on_leave(e):
            if button['state'] != tk.DISABLED:
                button.config(bg=bg_color)

        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

        return button

    def darken_color(self, color, factor):
        """使颜色变暗"""
        try:
            # 移除#号
            color = color.lstrip('#')
            # 转换为RGB
            r = int(color[0:2], 16)
            g = int(color[2:4], 16)
            b = int(color[4:6], 16)

            # 变暗
            r = int(r * (1 - factor))
            g = int(g * (1 - factor))
            b = int(b * (1 - factor))

            # 转换回十六进制
            return f"#{r:02x}{g:02x}{b:02x}"
        except:
            return color

    def update_button_colors(self):
        """根据当前主题更新按钮颜色"""
        theme = self.theme_manager.get_theme()

        # 更新开始按钮
        if hasattr(self, 'start_btn'):
            self.start_btn.config(
                bg=theme["primary_color"],
                activebackground=self.darken_color(theme["primary_color"], 0.1)
            )

        # 更新停止按钮
        if hasattr(self, 'stop_btn'):
            self.stop_btn.config(
                bg=theme["secondary_color"],
                activebackground=self.darken_color(theme["secondary_color"], 0.1)
            )

        # 更新浮动控制容器背景
        if hasattr(self, 'floating_controls'):
            self.floating_controls.config(bg=theme["background_color"])

    def create_premium_button(self, parent, text, command, bg_color, hover_color, shadow_color, width=160, height=50, state=tk.NORMAL):
        """创建高大上的3D按钮"""
        # 创建按钮容器框架
        button_frame = tk.Frame(parent, bg=parent['bg'])

        # 创建阴影层（底层）
        shadow_btn = tk.Label(
            button_frame,
            text=text,
            font=("Microsoft YaHei UI", 18, "bold"),
            bg=shadow_color,
            fg="#FFFFFF",
            width=int(width/10),
            height=int(height/25),
            relief=tk.FLAT,
            bd=0
        )
        shadow_btn.place(x=3, y=3, width=width, height=height)

        # 创建主按钮（上层）
        main_btn = tk.Button(
            button_frame,
            text=text,
            command=command,
            font=("Microsoft YaHei UI", 18, "bold"),
            bg=bg_color,
            fg="white",
            relief=tk.FLAT,
            bd=0,
            cursor="hand2" if state != tk.DISABLED else "",
            state=state,
            activebackground=hover_color,
            activeforeground="white"
        )
        main_btn.place(x=0, y=0, width=width, height=height)

        # 添加渐变效果和悬停动画
        def on_enter(e):
            if main_btn['state'] != tk.DISABLED:
                main_btn.config(bg=hover_color)
                # 按钮按下效果
                main_btn.place(x=1, y=1, width=width, height=height)

        def on_leave(e):
            if main_btn['state'] != tk.DISABLED:
                main_btn.config(bg=bg_color)
                # 恢复原位置
                main_btn.place(x=0, y=0, width=width, height=height)

        def on_press(e):
            if main_btn['state'] != tk.DISABLED:
                # 按下时更深的位置
                main_btn.place(x=2, y=2, width=width, height=height)

        def on_release(e):
            if main_btn['state'] != tk.DISABLED:
                # 释放时回到悬停位置
                main_btn.place(x=1, y=1, width=width, height=height)

        # 绑定事件
        main_btn.bind("<Enter>", on_enter)
        main_btn.bind("<Leave>", on_leave)
        main_btn.bind("<Button-1>", on_press)
        main_btn.bind("<ButtonRelease-1>", on_release)

        # 设置容器大小
        button_frame.config(width=width+3, height=height+3)
        button_frame.pack_propagate(False)

        # 保存引用以便后续操作
        button_frame.main_btn = main_btn
        button_frame.shadow_btn = shadow_btn
        button_frame.bg_color = bg_color
        button_frame.hover_color = hover_color

        return button_frame

    def _setup_history_ui(self, parent):
        """设置抽奖历史记录界面"""
        # 历史记录框架
        history_frame = ttk.LabelFrame(parent, text="📋 抽奖历史", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        # 历史记录列表
        history_list_frame = ttk.Frame(history_frame)
        history_list_frame.pack(fill=tk.BOTH, expand=True)

        # 创建历史记录表格
        columns = ("time", "winner", "prize")
        self.history_tree = ttk.Treeview(history_list_frame, columns=columns, show="headings", height=8)

        # 设置表头
        self.history_tree.heading("time", text="时间")
        self.history_tree.heading("winner", text="中奖者")
        self.history_tree.heading("prize", text="奖品")

        # 设置列宽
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

        self.roll_result = tk.Label(
            display_bg_frame,
            text="🎯 点名系统\n\n点击'开始点名'开始",
            font=("Microsoft YaHei UI", 36, "bold"),
            bg="#1a1a1a",
            fg="#ffffff",
            justify=tk.CENTER,
            wraplength=500
        )
        self.roll_result.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 初始化点名状态
        self.roll_running = False

    def _setup_house_tab(self, parent):
        """设置购房抽签界面 - 美化版"""
        # 主框架
        main_frame = ttk.Frame(parent, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 控制区域
        control_frame = ttk.LabelFrame(main_frame, text="抽签控制", padding=15)
        control_frame.pack(fill=tk.X, pady=(0, 20))

        # 抽签按钮
        self.house_start_btn = ttk.Button(
            control_frame,
            text="🏠 开始抽签",
            command=self.start_house_lottery,
            style="Primary.TButton",
            width=15
        )
        self.house_start_btn.pack(side=tk.LEFT, padx=10)

        # 停止抽签按钮
        self.house_stop_btn = ttk.Button(
            control_frame,
            text="⏹ 停止抽签",
            command=self.stop_house_lottery,
            style="Secondary.TButton",
            width=15,
            state=tk.DISABLED
        )
        self.house_stop_btn.pack(side=tk.LEFT, padx=10)

        # 显示区域 - 优化布局
        display_container = ttk.Frame(main_frame)
        display_container.pack(fill=tk.BOTH, expand=True, pady=(20, 0))

        # 显示区域标题
        title_frame = ttk.Frame(display_container)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(title_frame, text="🏠 抽签结果",
                 font=("Microsoft YaHei UI", 14, "bold")).pack()

        # 结果显示区域
        display_bg_frame = tk.Frame(display_container, bg="#1a1a1a", relief=tk.FLAT, bd=0)
        display_bg_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.house_result = tk.Label(
            display_bg_frame,
            text="🏠 购房抽签系统\n\n点击'开始抽签'开始",
            font=("Microsoft YaHei UI", 36, "bold"),
            bg="#1a1a1a",
            fg="#ffffff",
            justify=tk.CENTER,
            wraplength=500
        )
        self.house_result.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 初始化抽签状态
        self.house_running = False
    def update_display_font(self):
        """
        更新显示字体大小和样式

        功能说明：
        - 更新主显示区域的字体大小
        - 更新公司抬头的字体和内容
        - 支持自定义字体族设置
        """
        try:
            # 获取字体设置
            size = self.font_size.get()
            font_family = getattr(self, 'font_family', tk.StringVar(value="Microsoft YaHei UI")).get()

            # 更新主显示区域字体
            self.lottery_result.config(font=(font_family, size, "bold"))



            # 重新生成简化的初始显示文本
            if not self.is_running:
                company_text = self.company_name.get() or "公司"
                initial_text = f"{company_text}抽奖活动\n\n点击开始抽奖"
                self.lottery_result.config(text=initial_text)

        except Exception as e:
            print(f"更新字体失败: {e}")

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
        """
        导出抽奖历史记录到文本文件

        功能说明：
        - 检查是否有历史记录可导出
        - 生成带时间戳的文件名
        - 将历史记录格式化写入文件
        - 显示导出结果提示

        文件格式：
        - 标题行和分隔线
        - 每条记录包含：时间、类型、中奖者、奖品、部门
        - 记录间用分隔线分开
        """
        # 检查是否有历史记录
        if not hasattr(self, 'lottery_history') or not self.lottery_history:
            messagebox.showinfo("提示", "暂无历史记录可导出")
            return

        # 生成文件名（包含当前时间戳）
        filename = f"抽奖历史_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

        try:
            # 写入历史记录到文件
            with open(filename, 'w', encoding='utf-8') as f:
                # 写入文件头
                f.write("=" * 60 + "\n")
                f.write("           抽奖系统历史记录导出文件\n")
                f.write("=" * 60 + "\n")
                f.write(f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"记录总数: {len(self.lottery_history)} 条\n")
                f.write("=" * 60 + "\n\n")

                # 写入每条历史记录
                for i, record in enumerate(self.lottery_history, 1):
                    f.write(f"记录 #{i:03d}\n")
                    f.write("-" * 30 + "\n")
                    f.write(f"时间: {record.get('time', '未知')}\n")
                    f.write(f"类型: {record.get('type', '未知')}\n")
                    f.write(f"中奖者: {record.get('winner', '未知')}\n")
                    f.write(f"奖品: {record.get('prize', '无')}\n")
                    f.write(f"部门: {record.get('department', '未知')}\n")
                    f.write(f"人数: {record.get('count', 1)}\n")
                    f.write("-" * 30 + "\n\n")

                # 写入文件尾
                f.write("=" * 60 + "\n")
                f.write("           导出完成\n")
                f.write("=" * 60 + "\n")

            # 显示成功消息
            messagebox.showinfo("导出成功",
                              f"历史记录已成功导出！\n\n"
                              f"文件名: {filename}\n"
                              f"记录数: {len(self.lottery_history)} 条\n"
                              f"文件位置: 当前目录")

        except Exception as e:
            # 显示错误消息
            error_msg = f"导出历史记录失败！\n\n错误信息: {str(e)}"
            messagebox.showerror("导出失败", error_msg)
            print(f"导出历史记录失败: {e}")  # 控制台日志

    def start_lottery(self):
        """开始抽奖 - 带动画效果"""
        if not self.participants:
            messagebox.showwarning("警告", "没有可用的参与者")
            return

        if not self.prizes:
            messagebox.showwarning("警告", "没有可用的奖品")
            return

        # 播放开始音效
        self.audio_manager.play_effect("start")

        # 开始抽奖动画
        self.is_running = True
        self.start_btn.main_btn.config(state=tk.DISABLED)
        self.start_btn.main_btn.config(bg="#CCCCCC", cursor="")
        self.start_btn.shadow_btn.config(bg="#AAAAAA")

        self.stop_btn.main_btn.config(state=tk.NORMAL)
        self.stop_btn.main_btn.config(bg=self.stop_btn.bg_color, cursor="hand2")

        self.animate_lottery()

    def animate_lottery(self):
        """
        简化的抽奖动画 - 取消闪烁效果，简洁显示
        """
        if self.is_running:
            # 随机显示参与者姓名
            participant = random.choice(self.participants)
            company_text = self.company_name.get() or "公司"

            # 简化显示文字 - 只显示必要信息
            display_text = f"{company_text}抽奖活动\n\n{participant.name}"

            # 使用固定的主题颜色，不再闪烁
            current_theme = self.theme_manager.get_theme()
            text_color = current_theme["text_color"]

            # 更新显示
            self.lottery_result.config(text=display_text, fg=text_color)

            # 使用设置的滚动速度
            speed = self.scroll_speed.get()
            self.root.after(speed, self.animate_lottery)

    def stop_lottery(self):
        """停止抽奖并显示结果"""
        if not self.is_running:
            return

        self.is_running = False
        self.start_btn.main_btn.config(state=tk.NORMAL)
        self.start_btn.main_btn.config(bg=self.start_btn.bg_color, cursor="hand2")
        self.start_btn.shadow_btn.config(bg="#D4491F")

        self.stop_btn.main_btn.config(state=tk.DISABLED)
        self.stop_btn.main_btn.config(bg="#CCCCCC", cursor="")
        self.stop_btn.shadow_btn.config(bg="#AAAAAA")

        # 播放中奖音效
        self.audio_manager.play_effect("win")

        # 抽取结果
        count = self.winner_count.get()
        count = min(count, len(self.participants))

        winners = random.sample(self.participants, count)

        # 使用选中的奖品
        prize = getattr(self, 'selected_prize', None)
        if not prize and self.prizes:
            prize = self.prizes[0]  # 默认使用第一个奖品

        # 简化结果显示
        company_text = self.company_name.get() or "公司"

        if count == 1:
            # 单人中奖 - 简洁显示
            result_text = f"{company_text}抽奖活动\n\n{winners[0].name}"
            if prize:
                result_text += f"\n\n{prize.name}"
        else:
            # 多人中奖 - 简洁显示
            result_text = f"{company_text}抽奖活动\n\n"
            for winner in winners:
                result_text += f"{winner.name}\n"
            if prize:
                result_text += f"\n{prize.name}"

        # 使用用户设置的颜色
        winner_color = self.winner_color.get()
        bg_color = self.bg_color.get()
        font_size = self.font_size.get()

        # 确保结果显示
        self.lottery_result.config(
            text=result_text,
            fg=winner_color,
            font=("Microsoft YaHei UI", font_size, "bold"),
            bg=bg_color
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
        font_size = self.font_size.get() if hasattr(self, 'font_size') else 72

        # 简化全屏初始文本
        initial_text = f"{company_text}抽奖活动\n\n准备开始抽奖"

        self.fs_display_label = tk.Label(
            display_frame,
            text=initial_text,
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

            # 导出历史记录按钮
            self.fs_export_btn = tk.Button(
                button_container,
                text="📊 导出记录",
                font=("Microsoft YaHei UI", 18, "bold"),
                bg="#ff8800",
                fg="white",
                command=self.export_history,
                relief=tk.FLAT,
                width=15,
                height=2,
                cursor="hand2"
            )
            self.fs_export_btn.pack(side=tk.LEFT, padx=20)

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

            # 导出历史记录按钮
            self.fs_export_btn = tk.Button(
                button_container,
                text="📊 导出记录",
                font=("Microsoft YaHei UI", 18, "bold"),
                bg="#ff8800",
                fg="white",
                command=self.export_history,
                relief=tk.FLAT,
                width=15,
                height=2,
                cursor="hand2"
            )
            self.fs_export_btn.pack(side=tk.LEFT, padx=20)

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

            # 导出历史记录按钮
            self.fs_export_btn = tk.Button(
                button_container,
                text="📊 导出记录",
                font=("Microsoft YaHei UI", 18, "bold"),
                bg="#ff8800",
                fg="white",
                command=self.export_history,
                relief=tk.FLAT,
                width=15,
                height=2,
                cursor="hand2"
            )
            self.fs_export_btn.pack(side=tk.LEFT, padx=20)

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
        """
        全屏模式抽奖动画 - 支持多种效果，优化文字布局

        功能说明：
        - 与普通模式保持一致的动画效果
        - 优化文字布局，每行独立显示
        - 同步更新主窗口显示
        """
        if self.is_running and hasattr(self, 'fs_display_label'):
            participant = random.choice(self.participants)
            company_text = self.company_name.get()
            activity_text = self.activity_title.get()

            # 优化文字布局 - 每行独立
            base_text = f"{company_text}\n{activity_text}\n\n正在抽奖中...\n\n{participant.name}"

            # 根据选择的效果应用不同的动画
            effect = self.scroll_effect.get() if hasattr(self, 'scroll_effect') else "渐变"
            if effect == "渐变":
                colors = ["#ff6b6b", "#4ecdc4", "#45b7d1", "#96ceb4", "#feca57", "#ff9ff3"]
                color = random.choice(colors)
            elif effect == "跳动":
                jump_symbols = ["↑", "↓", "←", "→", "↗", "↘", "↖", "↙"]
                symbol = random.choice(jump_symbols)
                base_text = f"{company_text}\n{activity_text}\n\n{symbol} 正在抽奖中... {symbol}\n\n{participant.name}"
                color = "#4488ff"
            elif effect == "旋转":
                rotate_symbols = ["◐", "◑", "◒", "◓", "◴", "◵", "◶", "◷"]
                symbol = random.choice(rotate_symbols)
                base_text = f"{company_text}\n{activity_text}\n\n{symbol} 正在抽奖中... {symbol}\n\n{participant.name}"
                color = "#ff8800"
            elif effect == "彩虹":
                rainbow_colors = ["#ff0000", "#ff8000", "#ffff00", "#00ff00", "#0080ff", "#8000ff"]
                color = random.choice(rainbow_colors)
            else:
                color = self.text_color.get()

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

        # 显示结果 - 优化文字布局
        company_text = self.company_name.get()
        activity_text = self.activity_title.get()
        winner_text = self.winner_text.get()

        if count == 1:
            # 单人中奖显示格式
            result_text = f"{company_text}\n{activity_text}\n\n🎉 {winner_text} 🎉\n\n{winners[0].name}"
            if prize:
                result_text += f"\n\n🏆 获得奖品\n{prize.name}"
        else:
            # 多人中奖显示格式
            result_text = f"{company_text}\n{activity_text}\n\n🎉 {winner_text}名单 🎉\n\n"
            for i, winner in enumerate(winners, 1):
                result_text += f"{i}. {winner.name}\n"
            if prize:
                result_text += f"\n🏆 奖品: {prize.name}"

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
        """重置抽奖系统"""
        if messagebox.askyesno("确认", "确定要重置抽奖系统吗？"):
            self.is_running = False
            self.start_btn.main_btn.config(state=tk.NORMAL)
            self.start_btn.main_btn.config(bg=self.start_btn.bg_color, cursor="hand2")
            self.start_btn.shadow_btn.config(bg="#D4491F")

            self.stop_btn.main_btn.config(state=tk.DISABLED)
            self.stop_btn.main_btn.config(bg="#CCCCCC", cursor="")
            self.stop_btn.shadow_btn.config(bg="#AAAAAA")

            # 使用用户设置的颜色和公司名称
            company_text = self.company_name.get()
            activity_text = self.activity_title.get()
            text = f"{company_text}\n{activity_text}\n\n点击下方按钮开始抽奖"
            text_color = self.text_color.get()
            bg_color = self.bg_color.get()
            font_size = self.font_size.get()

            self.lottery_result.config(
                text=text,
                fg=text_color,
                bg=bg_color,
                font=("Microsoft YaHei UI", font_size, "bold")
            )

        self.refresh_prizes_table()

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
        """点名动画效果"""
        if self.roll_running:
            participant = random.choice(self.participants)
            self.roll_result.config(
                text=f"🎯 点名中... 🎯\n\n{participant.name}",
                fg="#4488ff"  # 亮蓝色
            )
            # 150ms后继续动画
            self.root.after(150, self.animate_roll_call)

    def stop_roll_call(self):
        """停止点名并显示结果"""
        if not self.roll_running:
            return

        self.roll_running = False
        self.roll_start_btn.config(state=tk.NORMAL)
        self.roll_stop_btn.config(state=tk.DISABLED)

        # 最终选择
        participant = random.choice(self.participants)
        result_text = f"🎯 被点名者 🎯\n\n{participant.name}\n\n部门: {participant.department}"
        self.roll_result.config(text=result_text, fg="#00ff00")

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

            # 保存到文件
            self.data_manager.save_participants(self.participants)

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

        # 获取选中的参与者数据
        item_values = self.participants_table.item(selected[0])['values']
        participant_data = {
            "id": item_values[0],
            "name": item_values[1],
            "department": item_values[2],
            "phone": item_values[3] if len(item_values) > 3 else "",
        }

        # 显示编辑对话框
        self.show_participant_dialog(participant_data)

    def show_participant_dialog(self, edit_data=None):
        """
        显示参与者添加/编辑对话框

        Args:
            edit_data: 编辑模式下的参与者数据字典，None表示添加模式

        功能说明：
        - 创建模态对话框用于添加或编辑参与者
        - 自动居中显示并调整合适大小
        - 提供数据验证和保存功能
        - 支持键盘快捷键操作
        """
        is_edit = edit_data is not None
        title = "编辑参与者信息" if is_edit else "添加新参与者"

        # 创建对话框窗口
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.transient(self.root)  # 设置为主窗口的子窗口
        dialog.grab_set()  # 设置为模态对话框
        dialog.resizable(False, False)  # 禁止调整大小

        # 设置窗口图标（如果有的话）
        try:
            dialog.iconbitmap(self.root.iconbitmap())
        except:
            pass  # 忽略图标设置错误

        # 创建主框架
        main_frame = ttk.Frame(dialog, padding=25)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 对话框标题
        title_label = ttk.Label(main_frame, text=title,
                               font=("Microsoft YaHei UI", 16, "bold"),
                               foreground="#2c3e50")
        title_label.pack(pady=(0, 25))

        # 输入字段容器
        fields_frame = ttk.LabelFrame(main_frame, text="📝 基本信息", padding=20)
        fields_frame.pack(fill=tk.X, pady=(0, 20))

        # 定义输入字段
        fields = [
            ("👤 姓名 *", "name", "请输入参与者姓名"),
            ("🏢 部门 *", "department", "请输入所属部门"),
            ("📱 手机号", "phone", "请输入手机号码（可选）"),
        ]

        entries = {}

        # 创建输入字段
        for i, (label_text, field_name, placeholder) in enumerate(fields):
            # 字段容器
            field_frame = ttk.Frame(fields_frame)
            field_frame.pack(fill=tk.X, pady=10)

            # 标签
            label = ttk.Label(field_frame, text=label_text,
                            width=12, anchor="w",
                            font=("Microsoft YaHei UI", 10))
            label.pack(side=tk.LEFT, padx=(0, 10))

            # 输入框
            entry = ttk.Entry(field_frame, width=25,
                            font=("Microsoft YaHei UI", 10))
            entry.pack(side=tk.RIGHT, fill=tk.X, expand=True)

            # 设置初始值（编辑模式）
            if is_edit and field_name in edit_data:
                entry.insert(0, str(edit_data[field_name]))

            # 添加占位符提示（通过工具提示实现）
            self._add_tooltip(entry, placeholder)

            entries[field_name] = entry

        # 设置焦点和选择
        entries["name"].focus()
        if is_edit:
            entries["name"].select_range(0, tk.END)

        # 提示信息
        tip_frame = ttk.Frame(main_frame)
        tip_frame.pack(fill=tk.X, pady=(10, 0))

        tip_label = ttk.Label(tip_frame, text="💡 标有 * 的字段为必填项",
                             font=("Microsoft YaHei UI", 9),
                             foreground="#7f8c8d")
        tip_label.pack(anchor="w")

        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=25)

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
                    self.data_manager.save_participants(self.participants)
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

        # 自动调整窗口大小并居中显示
        self._center_dialog(dialog, min_width=480, min_height=350)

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

            # 保存到文件
            self.data_manager.save_prizes(self.prizes)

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

        # 获取选中的奖品数据
        item_values = self.prizes_table.item(selected[0])['values']
        prize_data = {
            "name": item_values[0],
            "quantity": item_values[1],
            "remaining": item_values[2],
            "value": item_values[3].replace("¥", "") if len(item_values) > 3 else "0",
        }

        # 显示编辑对话框
        self.show_prize_dialog(prize_data)

    def show_prize_dialog(self, edit_data=None):
        """
        显示奖品添加/编辑对话框

        Args:
            edit_data: 编辑模式下的奖品数据字典，None表示添加模式

        功能说明：
        - 创建模态对话框用于添加或编辑奖品
        - 自动居中显示并调整合适大小
        - 提供数据验证和保存功能
        - 支持数字输入控件和文本输入控件
        """
        is_edit = edit_data is not None
        title = "编辑奖品信息" if is_edit else "添加新奖品"

        # 创建对话框窗口
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.transient(self.root)  # 设置为主窗口的子窗口
        dialog.grab_set()  # 设置为模态对话框
        dialog.resizable(False, False)  # 禁止调整大小

        # 设置窗口图标
        try:
            dialog.iconbitmap(self.root.iconbitmap())
        except:
            pass  # 忽略图标设置错误

        # 创建主框架
        main_frame = ttk.Frame(dialog, padding=25)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 对话框标题
        title_label = ttk.Label(main_frame, text=title,
                               font=("Microsoft YaHei UI", 16, "bold"),
                               foreground="#2c3e50")
        title_label.pack(pady=(0, 25))

        # 输入字段容器
        fields_frame = ttk.LabelFrame(main_frame, text="🏆 奖品信息", padding=20)
        fields_frame.pack(fill=tk.X, pady=(0, 20))

        # 定义输入字段
        fields = [
            ("🎁 奖品名称 *", "name", "请输入奖品名称"),
            ("🔢 奖品数量 *", "quantity", "请输入奖品数量"),
            ("💰 奖品价值", "value", "请输入奖品价值（元）"),
        ]

        entries = {}

        # 创建输入字段
        for i, (label_text, field_name, placeholder) in enumerate(fields):
            # 字段容器
            field_frame = ttk.Frame(fields_frame)
            field_frame.pack(fill=tk.X, pady=10)

            # 标签
            label = ttk.Label(field_frame, text=label_text,
                            width=14, anchor="w",
                            font=("Microsoft YaHei UI", 10))
            label.pack(side=tk.LEFT, padx=(0, 10))

            # 输入框
            if field_name in ["quantity", "value"]:
                # 数字输入框
                entry = ttk.Spinbox(field_frame, from_=0, to=9999, width=20,
                                   font=("Microsoft YaHei UI", 10))
            else:
                # 文本输入框
                entry = ttk.Entry(field_frame, width=25,
                                font=("Microsoft YaHei UI", 10))

            entry.pack(side=tk.RIGHT, fill=tk.X, expand=True)

            # 设置初始值（编辑模式）
            if is_edit and field_name in edit_data:
                if field_name in ["quantity", "value"]:
                    entry.set(str(edit_data[field_name]))
                else:
                    entry.insert(0, str(edit_data[field_name]))

            # 添加工具提示
            self._add_tooltip(entry, placeholder)

            entries[field_name] = entry

        # 提示信息
        tip_frame = ttk.Frame(main_frame)
        tip_frame.pack(fill=tk.X, pady=(10, 0))

        tip_label = ttk.Label(tip_frame, text="💡 标有 * 的字段为必填项",
                             font=("Microsoft YaHei UI", 9),
                             foreground="#7f8c8d")
        tip_label.pack(anchor="w")

        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=25)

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
                    self.data_manager.save_prizes(self.prizes)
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

        # 自动调整窗口大小并居中显示
        self._center_dialog(dialog, min_width=450, min_height=320)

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
        self.file_menu.add_command(label="退出", command=self.root.quit)
        menubar.add_cascade(label="文件", menu=self.file_menu)
        
        # 编辑菜单
        self.edit_menu = tk.Menu(menubar, tearoff=0)
        self.edit_menu.add_command(label="设置", command=self._open_settings)
        self.edit_menu.add_command(label="重置数据", command=self._reset_data)
        menubar.add_cascade(label="编辑", menu=self.edit_menu)
        
        # 删除视图菜单（移除工具栏和状态栏选项）
        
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