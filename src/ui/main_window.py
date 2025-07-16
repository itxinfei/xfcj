"""
主窗口模块

应用程序的主界面
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Dict, Any, Optional, List
from pathlib import Path
import logging

try:
    import ttkbootstrap as ttk_bootstrap
    from ttkbootstrap.constants import *
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    ttk_bootstrap = None
    BOOTSTRAP_AVAILABLE = False

from .base import BaseWindow
from .components import ModernButton, ModernEntry, ModernListbox, StatusBar
from .dialogs import ParticipantDialog, PrizeDialog, SettingsDialog
from ..config import ConfigManager
from ..data import DataManager
from ..engine import LotteryEngine
from ..models import LotterySession, Participant, Prize, LotteryMode
from ..exceptions import LotteryError, DataError, ValidationError
from ..utils.screenshot import screenshot_manager
from ..license.license_manager import license_manager
from ..license.license_dialog import LicenseDialog, TrialExpiredDialog


class MainWindow(BaseWindow):
    """主窗口类"""
    
    def __init__(self, root: tk.Tk, config_manager: ConfigManager):
        """
        初始化主窗口
        
        Args:
            root: tkinter根窗口
            config_manager: 配置管理器
        """
        super().__init__(root, config_manager, "幸运抽奖系统 v2.0")
        
        # 核心组件
        self.data_manager = DataManager()
        self.current_session: Optional[LotterySession] = None
        self.lottery_engine: Optional[LotteryEngine] = None
        
        # UI组件
        self.notebook: Optional[ttk.Notebook] = None
        self.status_bar: Optional[StatusBar] = None
        
        # 参与者管理
        self.participants_listbox: Optional[ModernListbox] = None
        self.participant_count_var = tk.StringVar(value="参与者: 0")
        
        # 奖品管理
        self.prizes_listbox: Optional[ModernListbox] = None
        self.prize_count_var = tk.StringVar(value="奖品: 0")
        
        # 抽奖界面
        self.lottery_display_var = tk.StringVar(value="点击开始抽奖")
        self.lottery_running = False
        
        # 结果显示
        self.results_text: Optional[tk.Text] = None
        
        # 初始化界面
        try:
            print("🔧 开始设置UI...")
            self._setup_ui()
            print("✅ UI设置完成")
        except Exception as e:
            print(f"❌ UI设置失败: {e}")
            raise

        # 界面创建完成后检查许可证并加载默认会话
        try:
            print("🔧 准备检查许可证...")
            self.window.after(100, self._check_license_and_load)
            print("✅ 许可证检查任务已安排")
        except Exception as e:
            print(f"❌ 延迟加载会话失败: {e}")
            self.logger.error(f"延迟加载会话失败: {e}")
    
    def _setup_ui(self) -> None:
        """设置用户界面"""
        try:
            # 创建菜单栏
            print("  🔧 创建菜单栏...")
            self._create_menu()
            print("  ✅ 菜单栏创建完成")

            # 创建工具栏
            print("  🔧 创建工具栏...")
            self._create_toolbar()
            print("  ✅ 工具栏创建完成")

            # 创建主内容区域
            print("  🔧 创建主内容区域...")
            self._create_main_content()
            print("  ✅ 主内容区域创建完成")

            # 创建状态栏
            print("  🔧 创建状态栏...")
            self._create_status_bar()
            print("  ✅ 状态栏创建完成")

            # 绑定快捷键
            print("  🔧 绑定快捷键...")
            self._bind_shortcuts()
            print("  ✅ 快捷键绑定完成")

        except Exception as e:
            print(f"  ❌ UI设置过程中出错: {e}")
            raise
    
    def _create_menu(self) -> None:
        """创建菜单栏"""
        menubar = tk.Menu(self.window)
        self.window.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="新建会话", command=self._new_session, accelerator="Ctrl+N")
        file_menu.add_command(label="打开会话", command=self._open_session, accelerator="Ctrl+O")
        file_menu.add_command(label="保存会话", command=self._save_session, accelerator="Ctrl+S")
        file_menu.add_separator()
        file_menu.add_command(label="导入参与者", command=self._import_participants)
        file_menu.add_command(label="导入奖品", command=self._import_prizes)
        file_menu.add_command(label="导出结果", command=self._export_results)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self._on_closing, accelerator="Ctrl+Q")
        
        # 编辑菜单
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="编辑", menu=edit_menu)
        edit_menu.add_command(label="添加参与者", command=self._add_participant)
        edit_menu.add_command(label="添加奖品", command=self._add_prize)
        edit_menu.add_separator()
        edit_menu.add_command(label="清空参与者", command=self._clear_participants)
        edit_menu.add_command(label="清空奖品", command=self._clear_prizes)
        edit_menu.add_command(label="清空结果", command=self._clear_results)
        
        # 抽奖菜单
        lottery_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="抽奖", menu=lottery_menu)
        lottery_menu.add_command(label="开始抽奖", command=self._start_lottery, accelerator="Space")
        lottery_menu.add_command(label="停止抽奖", command=self._stop_lottery, accelerator="Escape")
        lottery_menu.add_command(label="重置抽奖", command=self._reset_lottery)
        
        # 工具菜单
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="工具", menu=tools_menu)
        tools_menu.add_command(label="测试截图", command=self._test_screenshot)
        tools_menu.add_separator()
        tools_menu.add_command(label="设置", command=self._open_settings)
        tools_menu.add_command(label="全屏模式", command=self._toggle_fullscreen, accelerator="F11")
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="许可证管理", command=self._show_license_manager)
        help_menu.add_separator()
        help_menu.add_command(label="关于", command=self._show_about)
    
    def _create_toolbar(self) -> None:
        """创建工具栏"""
        toolbar_frame = ttk.Frame(self.window)
        toolbar_frame.pack(fill=tk.X, padx=5, pady=2)
        
        # 会话操作按钮
        ModernButton(toolbar_frame, self.config_manager, "新建", 
                    command=self._new_session, style="primary").pack(side=tk.LEFT, padx=2)
        ModernButton(toolbar_frame, self.config_manager, "打开", 
                    command=self._open_session, style="secondary").pack(side=tk.LEFT, padx=2)
        ModernButton(toolbar_frame, self.config_manager, "保存", 
                    command=self._save_session, style="secondary").pack(side=tk.LEFT, padx=2)
        
        # 分隔符
        ttk.Separator(toolbar_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 抽奖操作按钮
        self.start_button = ModernButton(toolbar_frame, self.config_manager, "开始抽奖", 
                                       command=self._start_lottery, style="success")
        self.start_button.pack(side=tk.LEFT, padx=2)
        
        self.stop_button = ModernButton(toolbar_frame, self.config_manager, "停止抽奖", 
                                      command=self._stop_lottery, style="danger")
        self.stop_button.pack(side=tk.LEFT, padx=2)
        self.stop_button.button.configure(state=tk.DISABLED)
        
        # 分隔符
        ttk.Separator(toolbar_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 设置按钮
        ModernButton(toolbar_frame, self.config_manager, "设置", 
                    command=self._open_settings, style="info").pack(side=tk.RIGHT, padx=2)
    
    def _create_main_content(self) -> None:
        """创建主内容区域"""
        try:
            print("    🔧 创建笔记本控件...")
            # 简化主题判断，直接使用标准ttk
            self.notebook = ttk.Notebook(self.window)
            self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            print("    ✅ 笔记本控件创建完成")

            # 创建各个标签页（抽奖界面放在第一位）
            print("    🔧 创建抽奖标签页...")
            self._create_lottery_tab()
            print("    ✅ 抽奖标签页创建完成")

            print("    🔧 创建参与者标签页...")
            self._create_participants_tab()
            print("    ✅ 参与者标签页创建完成")

            print("    🔧 创建奖品标签页...")
            self._create_prizes_tab()
            print("    ✅ 奖品标签页创建完成")

            print("    🔧 创建结果标签页...")
            self._create_results_tab()
            print("    ✅ 结果标签页创建完成")

        except Exception as e:
            print(f"    ❌ 创建主内容区域失败: {e}")
            raise
    
    def _create_participants_tab(self) -> None:
        """创建参与者管理标签页"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="参与者管理")
        
        # 左侧：参与者列表
        left_frame = ttk.Frame(frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 标题和计数
        title_frame = ttk.Frame(left_frame)
        title_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(title_frame, text="参与者列表", font=("", 12, "bold")).pack(side=tk.LEFT)
        ttk.Label(title_frame, textvariable=self.participant_count_var).pack(side=tk.RIGHT)
        
        # 参与者列表
        self.participants_listbox = ModernListbox(left_frame, self.config_manager, height=20)
        self.participants_listbox.pack(fill=tk.BOTH, expand=True)
        
        # 右侧：操作按钮
        right_frame = ttk.Frame(frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        
        ttk.Label(right_frame, text="操作", font=("", 12, "bold")).pack(pady=(0, 10))
        
        ModernButton(right_frame, self.config_manager, "添加参与者", 
                    command=self._add_participant, style="primary").pack(fill=tk.X, pady=2)
        ModernButton(right_frame, self.config_manager, "编辑参与者", 
                    command=self._edit_participant, style="secondary").pack(fill=tk.X, pady=2)
        ModernButton(right_frame, self.config_manager, "删除参与者", 
                    command=self._delete_participant, style="danger").pack(fill=tk.X, pady=2)
        
        ttk.Separator(right_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ModernButton(right_frame, self.config_manager, "📥 导入测试数据",
                    command=self._import_test_data, style="info").pack(fill=tk.X, pady=2)
        ModernButton(right_frame, self.config_manager, "导入CSV",
                    command=self._import_participants, style="info").pack(fill=tk.X, pady=2)
        ModernButton(right_frame, self.config_manager, "清空列表",
                    command=self._clear_participants, style="warning").pack(fill=tk.X, pady=2)
    
    def _create_prizes_tab(self) -> None:
        """创建奖品管理标签页"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="奖品管理")
        
        # 左侧：奖品列表
        left_frame = ttk.Frame(frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 标题和计数
        title_frame = ttk.Frame(left_frame)
        title_frame.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(title_frame, text="奖品列表", font=("", 12, "bold")).pack(side=tk.LEFT)
        ttk.Label(title_frame, textvariable=self.prize_count_var).pack(side=tk.RIGHT)
        
        # 奖品列表
        self.prizes_listbox = ModernListbox(left_frame, self.config_manager, height=20)
        self.prizes_listbox.pack(fill=tk.BOTH, expand=True)
        
        # 右侧：操作按钮
        right_frame = ttk.Frame(frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        
        ttk.Label(right_frame, text="操作", font=("", 12, "bold")).pack(pady=(0, 10))
        
        ModernButton(right_frame, self.config_manager, "添加奖品", 
                    command=self._add_prize, style="primary").pack(fill=tk.X, pady=2)
        ModernButton(right_frame, self.config_manager, "编辑奖品", 
                    command=self._edit_prize, style="secondary").pack(fill=tk.X, pady=2)
        ModernButton(right_frame, self.config_manager, "删除奖品", 
                    command=self._delete_prize, style="danger").pack(fill=tk.X, pady=2)
        
        ttk.Separator(right_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        ModernButton(right_frame, self.config_manager, "导入CSV", 
                    command=self._import_prizes, style="info").pack(fill=tk.X, pady=2)
        ModernButton(right_frame, self.config_manager, "清空列表", 
                    command=self._clear_prizes, style="warning").pack(fill=tk.X, pady=2)
    
    def _create_lottery_tab(self) -> None:
        """创建抽奖界面标签页"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="抽奖界面")

        # 抽奖显示区域 - 简化布局
        display_frame = ttk.Frame(frame)
        display_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # 抽奖显示标签 - 增大字体，更醒目
        self.lottery_display_label = ttk.Label(
            display_frame,
            textvariable=self.lottery_display_var,
            font=("Microsoft YaHei UI", 32, "bold"),  # 从24增大到32
            anchor=tk.CENTER,
            justify=tk.CENTER,
            foreground="#2E86AB"  # 添加颜色
        )
        self.lottery_display_label.pack(expand=True)
        
        # 控制面板 - 美观布局
        control_frame = ttk.LabelFrame(frame, text="抽奖控制", padding="15")
        control_frame.pack(fill=tk.X, padx=20, pady=10)

        # 第一行：设置区域
        settings_row = ttk.Frame(control_frame)
        settings_row.pack(fill=tk.X, pady=(0, 15))

        # 抽奖模式
        mode_frame = ttk.Frame(settings_row)
        mode_frame.pack(side=tk.LEFT, padx=(0, 30))

        ttk.Label(mode_frame, text="抽奖模式:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT, padx=(0, 8))

        self.lottery_mode_var = tk.StringVar(value="随机抽奖")
        mode_mapping = {
            LotteryMode.RANDOM.value: "随机抽奖",
            LotteryMode.WEIGHTED.value: "权重抽奖",
            LotteryMode.SEQUENTIAL.value: "顺序抽奖"
        }

        mode_combo = ttk.Combobox(mode_frame, textvariable=self.lottery_mode_var,
                                 values=list(mode_mapping.values()),
                                 state="readonly", width=12, font=("Microsoft YaHei UI", 10))
        mode_combo.set("随机抽奖")
        mode_combo.pack(side=tk.LEFT)

        # 中奖人数
        count_frame = ttk.Frame(settings_row)
        count_frame.pack(side=tk.LEFT, padx=(0, 30))

        ttk.Label(count_frame, text="中奖人数:", font=("Microsoft YaHei UI", 10)).pack(side=tk.LEFT, padx=(0, 8))

        self.winner_count_var = tk.StringVar(value="1")
        count_spinbox = ttk.Spinbox(count_frame, from_=1, to=10, width=8,
                                   textvariable=self.winner_count_var, font=("Microsoft YaHei UI", 10))
        count_spinbox.pack(side=tk.LEFT)

        # 重复中奖选项
        repeat_frame = ttk.Frame(settings_row)
        repeat_frame.pack(side=tk.LEFT)

        self.allow_repeat_var = tk.BooleanVar(value=True)  # 默认允许重复中奖
        repeat_check = ttk.Checkbutton(repeat_frame, text="允许重复中奖",
                                      variable=self.allow_repeat_var,
                                      command=self._on_repeat_setting_changed)
        repeat_check.pack()

        # 第二行：按钮区域
        button_row = ttk.Frame(control_frame)
        button_row.pack(fill=tk.X)

        # 主要按钮
        self.lottery_start_btn = ModernButton(button_row, self.config_manager, "🎲 开始抽奖",
                                            command=self._start_lottery, style="success")
        self.lottery_start_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.lottery_stop_btn = ModernButton(button_row, self.config_manager, "⏹ 停止抽奖",
                                           command=self._stop_lottery, style="danger")
        self.lottery_stop_btn.pack(side=tk.LEFT, padx=(0, 10))
        self.lottery_stop_btn.button.configure(state=tk.DISABLED)

        # 辅助按钮
        reset_status_btn = ModernButton(button_row, self.config_manager, "🔄 重置状态",
                                      command=self._reset_participant_status, style="warning")
        reset_status_btn.pack(side=tk.RIGHT, padx=(10, 0))

        reset_btn = ModernButton(button_row, self.config_manager, "🗑 清空结果",
                               command=self._reset_lottery, style="warning")
        reset_btn.pack(side=tk.RIGHT, padx=(10, 0))

        fullscreen_btn = ModernButton(button_row, self.config_manager, "🖥 全屏抽奖",
                                    command=self._toggle_fullscreen, style="info")
        fullscreen_btn.pack(side=tk.RIGHT)
    
    def _create_results_tab(self) -> None:
        """创建结果显示标签页"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="抽奖结果")
        
        # 结果显示区域
        results_frame = ttk.Frame(frame)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 标题
        ttk.Label(results_frame, text="抽奖结果", font=("", 12, "bold")).pack(pady=(0, 5))
        
        # 文本框和滚动条
        text_frame = ttk.Frame(results_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        self.results_text = tk.Text(text_frame, wrap=tk.WORD, state=tk.DISABLED)
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.results_text.yview)
        self.results_text.configure(yscrollcommand=scrollbar.set)
        
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 操作按钮
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ModernButton(button_frame, self.config_manager, "导出结果", 
                    command=self._export_results, style="primary").pack(side=tk.LEFT, padx=5)
        ModernButton(button_frame, self.config_manager, "清空结果", 
                    command=self._clear_results, style="warning").pack(side=tk.LEFT, padx=5)
    
    def _create_status_bar(self) -> None:
        """创建状态栏"""
        self.status_bar = StatusBar(self.window, self.config_manager)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
    
    def _bind_shortcuts(self) -> None:
        """绑定快捷键"""
        # 文件操作快捷键
        self.window.bind('<Control-n>', lambda e: self._new_session())
        self.window.bind('<Control-o>', lambda e: self._open_session())
        self.window.bind('<Control-s>', lambda e: self._save_session())
        self.window.bind('<Control-q>', lambda e: self._on_closing())

        # 抽奖操作快捷键
        self.window.bind('<space>', lambda e: self._toggle_lottery())
        self.window.bind('<Return>', lambda e: self._confirm_action())
        self.window.bind('<Escape>', lambda e: self._handle_escape())

        # 界面控制快捷键
        self.window.bind('<F11>', lambda e: self._toggle_fullscreen())
        self.window.bind('<F5>', lambda e: self._refresh_ui())

        # 截图快捷键
        self.window.bind('<Control-p>', lambda e: self._manual_screenshot())

        # 数据管理快捷键
        self.window.bind('<Control-i>', lambda e: self._import_data())
        self.window.bind('<Control-e>', lambda e: self._export_data())

        # 设置快捷键
        self.window.bind('<Control-comma>', lambda e: self._open_settings())

        # 窗口关闭事件
        self.window.protocol("WM_DELETE_WINDOW", self._on_closing)

        # 设置焦点以确保快捷键生效
        self.window.focus_set()

    def _load_default_session(self) -> None:
        """加载默认会话"""
        try:
            # 尝试加载最近的会话
            sessions = self.data_manager.load_all_sessions()
            if sessions:
                self.current_session = sessions[-1]  # 最新的会话
            else:
                # 创建新会话
                self._new_session()

            # 同步重复中奖设置
            if hasattr(self, 'allow_repeat_var') and self.current_session:
                self.allow_repeat_var.set(self.current_session.allow_repeat_winners)

            self._refresh_ui()
            self.status_bar.set_status("会话已加载")

        except Exception as e:
            self.logger.error(f"加载默认会话失败: {e}")
            self._new_session()

    def _new_session(self) -> None:
        """创建新会话"""
        try:
            self.current_session = LotterySession(
                name=f"抽奖会话_{len(self.data_manager.load_all_sessions()) + 1}",
                description="新建的抽奖会话"
            )

            self.lottery_engine = LotteryEngine(self.current_session)
            self._refresh_ui()
            self.status_bar.set_status("新会话已创建")

        except Exception as e:
            self.logger.error(f"创建新会话失败: {e}")
            self.show_message("错误", f"创建新会话失败: {e}", "error")

    def _open_session(self) -> None:
        """打开会话"""
        try:
            sessions = self.data_manager.load_all_sessions()
            if not sessions:
                self.show_message("提示", "没有可用的会话", "info")
                return

            # 显示会话选择对话框
            from .dialogs import SessionSelectDialog
            dialog = SessionSelectDialog(self.window, self.config_manager, sessions)
            selected_session = dialog.show()

            if selected_session:
                self.current_session = selected_session
                self.lottery_engine = LotteryEngine(self.current_session)
                self._refresh_ui()
                self.status_bar.set_status(f"会话已打开: {selected_session.name}")

        except Exception as e:
            self.logger.error(f"打开会话失败: {e}")
            self.show_message("错误", f"打开会话失败: {e}", "error")

    def _save_session(self) -> None:
        """保存会话"""
        try:
            if not self.current_session:
                self.show_message("提示", "没有可保存的会话", "info")
                return

            self.data_manager.save_session(self.current_session)
            self.status_bar.set_status("会话已保存")

        except Exception as e:
            self.logger.error(f"保存会话失败: {e}")
            self.show_message("错误", f"保存会话失败: {e}", "error")

    def _add_participant(self) -> None:
        """添加参与者"""
        try:
            self.logger.info("开始添加参与者...")

            # 确保有活跃的会话
            if not self.current_session:
                self.logger.info("创建新会话...")
                self._new_session()

            self.logger.info("创建参与者对话框...")
            from .simple_dialogs import SimpleParticipantDialog
            dialog = SimpleParticipantDialog(self.window)

            self.logger.info("显示对话框...")
            participant = dialog.show()
            self.logger.info(f"对话框返回结果: {participant}")

            if participant:
                self.current_session.add_participant(participant)
                self._refresh_participants()
                self.status_bar.set_status(f"已添加参与者: {participant.name}")
                self.logger.info(f"成功添加参与者: {participant.name}")
            else:
                self.logger.info("用户取消了添加操作")

        except ValidationError as e:
            self.logger.error(f"验证错误: {e}")
            self.show_message("验证错误", str(e), "warning")
        except Exception as e:
            self.logger.error(f"添加参与者失败: {e}")
            import traceback
            self.logger.error(f"详细错误信息: {traceback.format_exc()}")
            self.show_message("错误", f"添加参与者失败: {e}", "error")

    def _edit_participant(self) -> None:
        """编辑参与者"""
        try:
            # 检查是否有活跃的会话
            if not self.current_session:
                self.show_message("提示", "请先创建会话", "info")
                return

            selection = self.participants_listbox.curselection()
            if not selection:
                self.show_message("提示", "请选择要编辑的参与者", "info")
                return

            index = selection[0]
            participant = self.current_session.participants[index]

            from .simple_dialogs import SimpleParticipantDialog
            dialog = SimpleParticipantDialog(self.window, participant)
            updated_participant = dialog.show()

            if updated_participant:
                self.current_session.participants[index] = updated_participant
                self._refresh_participants()
                self.status_bar.set_status(f"已更新参与者: {updated_participant.name}")

        except Exception as e:
            self.logger.error(f"编辑参与者失败: {e}")
            self.show_message("错误", f"编辑参与者失败: {e}", "error")

    def _delete_participant(self) -> None:
        """删除参与者"""
        try:
            # 检查是否有活跃的会话
            if not self.current_session:
                self.show_message("提示", "请先创建会话", "info")
                return

            selection = self.participants_listbox.curselection()
            if not selection:
                self.show_message("提示", "请选择要删除的参与者", "info")
                return

            index = selection[0]
            participant = self.current_session.participants[index]

            if self.ask_confirmation("确认删除", f"确定要删除参与者 {participant.name} 吗？"):
                del self.current_session.participants[index]
                self._refresh_participants()
                self.status_bar.set_status(f"已删除参与者: {participant.name}")

        except Exception as e:
            self.logger.error(f"删除参与者失败: {e}")
            self.show_message("错误", f"删除参与者失败: {e}", "error")

    def _clear_participants(self) -> None:
        """清空参与者"""
        try:
            if not self.current_session.participants:
                self.show_message("提示", "参与者列表已为空", "info")
                return

            if self.ask_confirmation("确认清空", "确定要清空所有参与者吗？"):
                self.current_session.participants.clear()
                self._refresh_participants()
                self.status_bar.set_status("参与者列表已清空")

        except Exception as e:
            self.logger.error(f"清空参与者失败: {e}")
            self.show_message("错误", f"清空参与者失败: {e}", "error")

    def _import_participants(self) -> None:
        """导入参与者"""
        try:
            file_path = filedialog.askopenfilename(
                title="选择参与者CSV文件",
                filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
            )

            if file_path:
                participants = self.data_manager.import_participants_from_csv(file_path)

                # 添加到当前会话
                for participant in participants:
                    try:
                        self.current_session.add_participant(participant)
                    except ValidationError:
                        # 跳过重复的参与者
                        pass

                self._refresh_participants()
                self.status_bar.set_status(f"已导入 {len(participants)} 个参与者")

        except Exception as e:
            self.logger.error(f"导入参与者失败: {e}")
            self.show_message("错误", f"导入参与者失败: {e}", "error")

    def _add_prize(self) -> None:
        """添加奖品"""
        try:
            self.logger.info("开始添加奖品...")

            # 确保有活跃的会话
            if not self.current_session:
                self.logger.info("创建新会话...")
                self._new_session()

            self.logger.info("创建奖品对话框...")
            from .simple_dialogs import SimplePrizeDialog
            dialog = SimplePrizeDialog(self.window)

            self.logger.info("显示对话框...")
            prize = dialog.show()
            self.logger.info(f"对话框返回结果: {prize}")

            if prize:
                self.current_session.add_prize(prize)
                self._refresh_prizes()
                self.status_bar.set_status(f"已添加奖品: {prize.name}")
                self.logger.info(f"成功添加奖品: {prize.name}")
            else:
                self.logger.info("用户取消了添加操作")

        except ValidationError as e:
            self.logger.error(f"验证错误: {e}")
            self.show_message("验证错误", str(e), "warning")
        except Exception as e:
            self.logger.error(f"添加奖品失败: {e}")
            import traceback
            self.logger.error(f"详细错误信息: {traceback.format_exc()}")
            self.show_message("错误", f"添加奖品失败: {e}", "error")

    def _edit_prize(self) -> None:
        """编辑奖品"""
        try:
            # 检查是否有活跃的会话
            if not self.current_session:
                self.show_message("提示", "请先创建会话", "info")
                return

            selection = self.prizes_listbox.curselection()
            if not selection:
                self.show_message("提示", "请选择要编辑的奖品", "info")
                return

            index = selection[0]
            prize = self.current_session.prizes[index]

            from .simple_dialogs import SimplePrizeDialog
            dialog = SimplePrizeDialog(self.window, prize)
            updated_prize = dialog.show()

            if updated_prize:
                self.current_session.prizes[index] = updated_prize
                self._refresh_prizes()
                self.status_bar.set_status(f"已更新奖品: {updated_prize.name}")

        except Exception as e:
            self.logger.error(f"编辑奖品失败: {e}")
            self.show_message("错误", f"编辑奖品失败: {e}", "error")

    def _delete_prize(self) -> None:
        """删除奖品"""
        try:
            # 检查是否有活跃的会话
            if not self.current_session:
                self.show_message("提示", "请先创建会话", "info")
                return

            selection = self.prizes_listbox.curselection()
            if not selection:
                self.show_message("提示", "请选择要删除的奖品", "info")
                return

            index = selection[0]
            prize = self.current_session.prizes[index]

            if self.ask_confirmation("确认删除", f"确定要删除奖品 {prize.name} 吗？"):
                del self.current_session.prizes[index]
                self._refresh_prizes()
                self.status_bar.set_status(f"已删除奖品: {prize.name}")

        except Exception as e:
            self.logger.error(f"删除奖品失败: {e}")
            self.show_message("错误", f"删除奖品失败: {e}", "error")

    def _clear_prizes(self) -> None:
        """清空奖品"""
        try:
            if not self.current_session.prizes:
                self.show_message("提示", "奖品列表已为空", "info")
                return

            if self.ask_confirmation("确认清空", "确定要清空所有奖品吗？"):
                self.current_session.prizes.clear()
                self._refresh_prizes()
                self.status_bar.set_status("奖品列表已清空")

        except Exception as e:
            self.logger.error(f"清空奖品失败: {e}")
            self.show_message("错误", f"清空奖品失败: {e}", "error")

    def _import_prizes(self) -> None:
        """导入奖品"""
        try:
            file_path = filedialog.askopenfilename(
                title="选择奖品CSV文件",
                filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
            )

            if file_path:
                prizes = self.data_manager.import_prizes_from_csv(file_path)

                # 添加到当前会话
                for prize in prizes:
                    try:
                        self.current_session.add_prize(prize)
                    except ValidationError:
                        # 跳过重复的奖品
                        pass

                self._refresh_prizes()
                self.status_bar.set_status(f"已导入 {len(prizes)} 个奖品")

        except Exception as e:
            self.logger.error(f"导入奖品失败: {e}")
            self.show_message("错误", f"导入奖品失败: {e}", "error")

    def _start_lottery(self) -> None:
        """开始抽奖"""
        try:
            if self.lottery_running:
                return

            # 检查使用限制
            if not self._check_usage_limit():
                return

            if not self.current_session:
                self.show_message("错误", "没有活跃的抽奖会话", "error")
                return

            # 检查参与者和奖品
            eligible_participants = self.current_session.get_eligible_participants()
            available_prizes = self.current_session.get_available_prizes()

            if not eligible_participants:
                self.show_message("错误", "没有符合条件的参与者", "error")
                return

            if not available_prizes:
                self.show_message("错误", "没有可用的奖品", "error")
                return

            # 更新抽奖模式（中文到英文映射）
            mode_mapping = {
                "随机抽奖": LotteryMode.RANDOM,
                "权重抽奖": LotteryMode.WEIGHTED,
                "顺序抽奖": LotteryMode.SEQUENTIAL
            }
            selected_mode = self.lottery_mode_var.get()
            self.current_session.mode = mode_mapping.get(selected_mode, LotteryMode.RANDOM)

            # 更新重复中奖设置
            self.current_session.allow_repeat_winners = self.allow_repeat_var.get()

            self.lottery_engine = LotteryEngine(self.current_session)

            # 开始抽奖动画
            self.lottery_running = True
            self._update_lottery_buttons()
            self._animate_lottery()

            self.status_bar.set_status("抽奖进行中...")

        except Exception as e:
            self.logger.error(f"开始抽奖失败: {e}")
            self.show_message("错误", f"开始抽奖失败: {e}", "error")
            self.lottery_running = False
            self._update_lottery_buttons()

    def _stop_lottery(self) -> None:
        """停止抽奖"""
        try:
            if not self.lottery_running:
                return

            self.lottery_running = False
            self._update_lottery_buttons()

            # 执行抽奖
            try:
                winner_count = int(self.winner_count_var.get() or "1")
                results = self.lottery_engine.draw_batch(winner_count)

                if results:
                    # 显示结果
                    self._display_lottery_results(results)
                    self._refresh_results()

                    # 保存会话
                    if self.config_manager.config.lottery.auto_save_results:
                        self._save_session()

                    self.status_bar.set_status(f"抽奖完成，共 {len(results)} 人中奖")
                else:
                    self.lottery_display_var.set("抽奖失败")
                    self.status_bar.set_status("抽奖失败")

            except ValueError:
                self.show_message("错误", "请输入有效的中奖人数", "error")
            except Exception as e:
                self.logger.error(f"抽奖执行失败: {e}")
                self.show_message("错误", f"抽奖执行失败: {e}", "error")

        except Exception as e:
            self.logger.error(f"停止抽奖失败: {e}")
            self.show_message("错误", f"停止抽奖失败: {e}", "error")

    def _reset_lottery(self) -> None:
        """重置抽奖"""
        try:
            if self.lottery_running:
                self._stop_lottery()

            if self.ask_confirmation("确认重置", "确定要重置抽奖吗？这将清空所有抽奖结果。"):
                if self.lottery_engine:
                    self.lottery_engine.reset_session()

                self.lottery_display_var.set("点击开始抽奖")
                self._refresh_ui()
                self.status_bar.set_status("抽奖已重置")

        except Exception as e:
            self.logger.error(f"重置抽奖失败: {e}")
            self.show_message("错误", f"重置抽奖失败: {e}", "error")

    def _animate_lottery(self) -> None:
        """抽奖动画"""
        if not self.lottery_running:
            return

        try:
            # 随机显示参与者姓名
            eligible_participants = self.current_session.get_eligible_participants()
            if eligible_participants:
                import random
                participant = random.choice(eligible_participants)
                self.lottery_display_var.set(participant.name)

            # 继续动画
            animation_speed = self.config_manager.config.lottery.animation_speed
            self.window.after(animation_speed, self._animate_lottery)

        except Exception as e:
            self.logger.error(f"抽奖动画失败: {e}")
            self.lottery_running = False
            self._update_lottery_buttons()

    def _display_lottery_results(self, results: List) -> None:
        """显示抽奖结果"""
        try:
            if len(results) == 1:
                # 单个中奖者 - 简单单行显示
                result = results[0]
                display_text = f"🎉 恭喜 {result.participant.name} 获得 {result.prize.name} 🎉"
            else:
                # 多个中奖者 - 简单列表显示
                winners = [f"{r.participant.name} 获得 {r.prize.name}" for r in results]
                display_text = "🎉 中奖名单：" + " | ".join(winners) + " 🎉"

            self.lottery_display_var.set(display_text)

            # 自动截图保存抽奖结果
            self._auto_screenshot_results(results)

        except Exception as e:
            self.logger.error(f"显示抽奖结果失败: {e}")

    def _auto_screenshot_results(self, results: List) -> None:
        """自动截图保存抽奖结果"""
        try:
            self.logger.info("开始自动截图...")

            if not screenshot_manager.is_available():
                self.logger.warning("截图功能不可用，跳过自动截图")
                self.status_bar.set_status("截图功能不可用")
                return

            self.logger.info("截图功能可用，准备截图...")
            # 延迟一点时间确保界面更新完成
            self.window.after(500, lambda: self._take_screenshot(results))

        except Exception as e:
            self.logger.error(f"自动截图失败: {e}")
            self.status_bar.set_status(f"截图失败: {e}")

    def _take_screenshot(self, results: List) -> None:
        """执行截图"""
        try:
            self.logger.info(f"开始执行截图，结果数量: {len(results)}")

            if len(results) == 1:
                # 单个中奖者
                result = results[0]
                winner_info = {
                    'name': result.participant.name,
                    'prize': result.prize.name,
                    'department': getattr(result.participant, 'department', ''),
                    'time': result.draw_time.strftime('%Y-%m-%d %H:%M:%S')
                }
                self.logger.info(f"单个中奖者截图: {winner_info['name']} - {winner_info['prize']}")
            else:
                # 多个中奖者
                winner_names = [r.participant.name for r in results]
                prize_names = [r.prize.name for r in results]
                winner_info = {
                    'name': '_'.join(winner_names[:3]) + (f'_等{len(winner_names)}人' if len(winner_names) > 3 else ''),
                    'prize': '_'.join(set(prize_names)),
                    'department': 'multiple',
                    'time': results[0].draw_time.strftime('%Y-%m-%d %H:%M:%S')
                }
                self.logger.info(f"多个中奖者截图: {len(winner_names)}人")

            # 截图保存
            self.logger.info("调用截图管理器...")
            screenshot_path = screenshot_manager.capture_lottery_result(self.window, winner_info)

            if screenshot_path:
                self.logger.info(f"抽奖结果截图已保存: {screenshot_path}")
                self.status_bar.set_status(f"截图已保存: {Path(screenshot_path).name}")
                # 显示成功消息
                self.show_message("截图成功", f"抽奖结果截图已保存到:\n{screenshot_path}", "info")
            else:
                self.logger.warning("截图保存失败")
                self.status_bar.set_status("截图保存失败")
                self.show_message("截图失败", "截图保存失败，请检查权限或重试", "warning")

        except Exception as e:
            self.logger.error(f"执行截图失败: {e}")
            self.status_bar.set_status(f"截图失败: {e}")
            self.show_message("截图错误", f"截图过程中出错: {e}", "error")

    def _fullscreen_screenshot(self, result) -> None:
        """全屏模式截图"""
        try:
            if not screenshot_manager.is_available():
                return

            # 延迟截图确保界面更新完成
            def take_fullscreen_shot():
                winner_info = {
                    'name': result.participant.name,
                    'prize': result.prize.name,
                    'department': getattr(result.participant, 'department', ''),
                    'time': result.draw_time.strftime('%Y-%m-%d %H:%M:%S'),
                    'mode': 'fullscreen'
                }

                # 截取全屏
                screenshot_path = screenshot_manager.capture_fullscreen(
                    f"fullscreen_lottery_{result.participant.name}_{result.draw_time.strftime('%Y%m%d_%H%M%S')}"
                )

                if screenshot_path:
                    self.logger.info(f"全屏抽奖截图已保存: {screenshot_path}")

            # 延迟1秒执行截图
            self.window.after(1000, take_fullscreen_shot)

        except Exception as e:
            self.logger.error(f"全屏截图失败: {e}")

    def _sync_fullscreen_result_to_main(self, result) -> None:
        """同步全屏抽奖结果到主窗口"""
        try:
            # 更新主窗口的抽奖显示
            display_text = f"🎉 恭喜 {result.participant.name} 获得 {result.prize.name} 🎉"
            self.lottery_display_var.set(display_text)

            # 刷新结果列表
            self._refresh_results()

            # 更新状态栏
            self.status_bar.set_status(f"全屏抽奖完成: {result.participant.name} 获得 {result.prize.name}")

            self.logger.info(f"全屏抽奖结果已同步到主窗口: {result.participant.name}")

        except Exception as e:
            self.logger.error(f"同步全屏结果失败: {e}")

    def _toggle_lottery(self) -> None:
        """切换抽奖状态（开始/停止）"""
        if self.lottery_running:
            self._stop_lottery()
        else:
            self._start_lottery()

    def _confirm_action(self) -> None:
        """确认当前操作"""
        # 如果有对话框打开，模拟确认按钮点击
        # 这里可以根据当前状态执行不同的确认操作
        if self.lottery_running:
            self._stop_lottery()
        else:
            self._start_lottery()

    def _handle_escape(self) -> None:
        """处理ESC键"""
        if self.lottery_running:
            self._stop_lottery()
        else:
            # 如果在全屏模式，退出全屏
            if self.window.attributes('-fullscreen'):
                self._toggle_fullscreen()

    def _manual_screenshot(self) -> None:
        """手动截图"""
        try:
            if not screenshot_manager.is_available():
                self.show_message("提示", "截图功能不可用", "warning")
                return

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_path = screenshot_manager.capture_window(
                self.window,
                f"manual_screenshot_{timestamp}"
            )

            if screenshot_path:
                self.show_message("成功", f"截图已保存到：\n{screenshot_path}", "info")
                self.status_bar.set_status(f"截图已保存: {Path(screenshot_path).name}")
            else:
                self.show_message("错误", "截图保存失败", "error")

        except Exception as e:
            self.logger.error(f"手动截图失败: {e}")
            self.show_message("错误", f"截图失败: {e}", "error")

    def _import_data(self) -> None:
        """导入数据快捷键"""
        # 这里可以打开导入对话框或执行导入操作
        self._import_participants()

    def _export_data(self) -> None:
        """导出数据快捷键"""
        # 这里可以打开导出对话框或执行导出操作
        self._export_results()

    def _open_settings(self) -> None:
        """打开设置对话框"""
        try:
            from .dialogs import SettingsDialog
            dialog = SettingsDialog(self.window, self.config_manager)
            dialog.show()
        except Exception as e:
            self.logger.error(f"打开设置失败: {e}")
            self.show_message("错误", f"打开设置失败: {e}", "error")

    def _export_results(self) -> None:
        """导出结果"""
        try:
            if not self.current_session or not self.current_session.results:
                self.show_message("提示", "没有可导出的结果", "info")
                return

            file_path = filedialog.asksaveasfilename(
                title="保存抽奖结果",
                defaultextension=".csv",
                filetypes=[("CSV文件", "*.csv"), ("Excel文件", "*.xlsx"), ("所有文件", "*.*")]
            )

            if file_path:
                self.data_manager.export_results_to_csv(self.current_session.results, file_path)
                self.status_bar.set_status(f"结果已导出到: {file_path}")

        except Exception as e:
            self.logger.error(f"导出结果失败: {e}")
            self.show_message("错误", f"导出结果失败: {e}", "error")

    def _clear_results(self) -> None:
        """清空结果"""
        try:
            if not self.current_session or not self.current_session.results:
                self.show_message("提示", "结果列表已为空", "info")
                return

            if self.ask_confirmation("确认清空", "确定要清空所有抽奖结果吗？"):
                self.current_session.results.clear()
                self._refresh_results()
                self.status_bar.set_status("抽奖结果已清空")

        except Exception as e:
            self.logger.error(f"清空结果失败: {e}")
            self.show_message("错误", f"清空结果失败: {e}", "error")

    def _open_settings(self) -> None:
        """打开设置"""
        try:
            dialog = SettingsDialog(self.window, self.config_manager)
            if dialog.show():
                # 设置已更新，刷新界面
                self._apply_theme()
                self.status_bar.set_status("设置已更新")

        except Exception as e:
            self.logger.error(f"打开设置失败: {e}")
            self.show_message("错误", f"打开设置失败: {e}", "error")

    def _check_license_and_load(self) -> None:
        """检查许可证并加载默认会话"""
        try:
            # 检查许可证状态
            is_valid, status_msg, details = license_manager.check_license()

            if is_valid:
                # 许可证有效，继续正常流程
                self._load_default_session()
                self.status_bar.set_status(f"许可证状态: {status_msg}")
            else:
                # 许可证无效，显示许可证对话框
                self._show_license_dialog()

        except Exception as e:
            self.logger.error(f"许可证检查失败: {e}")
            # 出错时允许继续使用
            self._load_default_session()

    def _show_license_dialog(self) -> None:
        """显示许可证对话框"""
        try:
            # 检查是否试用已过期
            is_valid, status_msg, details = license_manager.check_license()

            if "试用次数已用完" in status_msg or "试用已过期" in status_msg:
                # 显示试用过期对话框
                trial_dialog = TrialExpiredDialog(self.window)
                if not trial_dialog.show():
                    # 用户选择退出
                    self.window.quit()
                    return
            else:
                # 显示普通许可证对话框
                license_dialog = LicenseDialog(self.window, self._on_license_activated)
                license_dialog.show()

            # 加载默认会话
            self._load_default_session()

        except Exception as e:
            self.logger.error(f"显示许可证对话框失败: {e}")
            self._load_default_session()

    def _on_license_activated(self) -> None:
        """许可证激活成功回调"""
        self.status_bar.set_status("许可证激活成功！感谢您的支持！")
        self.show_message("成功", "许可证激活成功！\n感谢您购买专业抽奖系统！", "info")

    def _check_usage_limit(self) -> bool:
        """检查使用限制"""
        try:
            is_valid, status_msg, details = license_manager.check_license()

            if not is_valid:
                if "试用次数已用完" in status_msg or "试用已过期" in status_msg:
                    # 显示试用过期对话框
                    trial_dialog = TrialExpiredDialog(self.window)
                    return trial_dialog.show()
                else:
                    # 其他错误，显示许可证对话框
                    license_dialog = LicenseDialog(self.window, self._on_license_activated)
                    return license_dialog.show()

            # 记录使用次数（仅在试用期间）
            license_info = license_manager.get_license_info()
            if not license_info['is_activated']:
                license_manager.record_usage()
                # 更新状态栏显示剩余次数
                remaining = license_info['trial_limit'] - license_info['usage_count'] - 1
                self.status_bar.set_status(f"试用中，剩余 {remaining} 次使用")

            return True

        except Exception as e:
            self.logger.error(f"检查使用限制失败: {e}")
            return True  # 出错时允许使用

    def _show_license_manager(self) -> None:
        """显示许可证管理对话框"""
        try:
            license_dialog = LicenseDialog(self.window, self._on_license_activated)
            license_dialog.show()
        except Exception as e:
            self.logger.error(f"显示许可证管理失败: {e}")
            self.show_message("错误", f"显示许可证管理失败: {e}", "error")

    def _test_screenshot(self) -> None:
        """测试截图功能"""
        try:
            self.logger.info("开始测试截图功能...")

            # 检查截图功能是否可用
            if not screenshot_manager.is_available():
                self.show_message("截图不可用",
                                "截图功能不可用，可能的原因：\n"
                                "1. 未安装 Pillow 库\n"
                                "2. 未安装 pyautogui 库\n\n"
                                "请运行以下命令安装：\n"
                                "pip install Pillow pyautogui", "warning")
                return

            # 显示截图目录信息
            screenshots_dir = screenshot_manager.save_directory
            self.show_message("截图测试",
                            f"截图功能可用！\n\n"
                            f"截图保存目录：{screenshots_dir}\n"
                            f"目录是否存在：{'是' if screenshots_dir.exists() else '否'}\n\n"
                            f"点击确定后将进行测试截图...", "info")

            # 执行测试截图
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            screenshot_path = screenshot_manager.capture_window(
                self.window,
                f"test_screenshot_{timestamp}",
                add_watermark=True
            )

            if screenshot_path:
                self.logger.info(f"测试截图成功: {screenshot_path}")
                self.status_bar.set_status(f"测试截图已保存: {Path(screenshot_path).name}")

                # 询问是否打开截图文件
                result = messagebox.askyesno("截图成功",
                                           f"测试截图已保存到：\n{screenshot_path}\n\n"
                                           f"是否打开查看截图？")
                if result:
                    try:
                        import os
                        os.startfile(screenshot_path)  # Windows
                    except:
                        try:
                            import subprocess
                            subprocess.run(['open', screenshot_path])  # macOS
                        except:
                            try:
                                subprocess.run(['xdg-open', screenshot_path])  # Linux
                            except:
                                self.show_message("提示", f"请手动打开文件：\n{screenshot_path}", "info")
            else:
                self.logger.error("测试截图失败")
                self.show_message("截图失败", "测试截图失败，请检查权限或重试", "error")

        except Exception as e:
            self.logger.error(f"测试截图失败: {e}")
            self.show_message("错误", f"测试截图时出错: {e}", "error")

    def _toggle_fullscreen(self) -> None:
        """切换全屏抽奖模式"""
        try:
            # 创建全屏抽奖窗口
            self._show_fullscreen_lottery()

        except Exception as e:
            self.logger.error(f"打开全屏抽奖失败: {e}")
            self.show_message("错误", f"打开全屏抽奖失败: {e}", "error")

    def _show_fullscreen_lottery(self) -> None:
        """显示全屏抽奖界面"""
        # 创建全屏窗口
        fullscreen_window = tk.Toplevel(self.window)
        fullscreen_window.title("全屏抽奖")
        fullscreen_window.attributes('-fullscreen', True)
        fullscreen_window.configure(bg='#000000')

        # 绑定退出键
        fullscreen_window.bind('<Escape>', lambda e: self._close_fullscreen(fullscreen_window))
        fullscreen_window.bind('<F11>', lambda e: self._close_fullscreen(fullscreen_window))

        # 获取屏幕尺寸
        screen_width = fullscreen_window.winfo_screenwidth()
        screen_height = fullscreen_window.winfo_screenheight()

        # 主容器
        main_frame = tk.Frame(fullscreen_window, bg='#000000')
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 大标题
        title_label = tk.Label(
            main_frame,
            text="🎉 幸运抽奖 🎉",
            font=("Microsoft YaHei UI", 48, "bold"),
            fg='#FFD700',
            bg='#000000'
        )
        title_label.pack(pady=30)

        # 滚动名字显示区域
        scroll_frame = tk.Frame(main_frame, bg='#000000')
        scroll_frame.pack(fill=tk.BOTH, expand=True)

        # 创建多个滚动标签用于显示名字 - 增大字体
        self.scroll_labels = []
        for i in range(6):  # 减少到6个滚动标签，增大间距
            label = tk.Label(
                scroll_frame,
                text="",
                font=("Microsoft YaHei UI", 48, "bold"),  # 从36增大到48
                fg='#FFFFFF',
                bg='#000000'
            )
            label.place(x=-200, y=120 + i * 100)  # 增大间距从80到100
            self.scroll_labels.append(label)

        # 中央结果显示区域
        result_frame = tk.Frame(main_frame, bg='#000000')
        result_frame.pack(pady=50)

        # 第一行：中奖者姓名
        winner_var = tk.StringVar(value="按空格键开始抽奖")
        winner_label = tk.Label(
            result_frame,
            textvariable=winner_var,
            font=("Microsoft YaHei UI", 80, "bold"),  # 增大字体
            fg='#FFD700',
            bg='#000000'
        )
        winner_label.pack(pady=(0, 20))

        # 第二行：奖品名称
        prize_var = tk.StringVar(value="")
        prize_label = tk.Label(
            result_frame,
            textvariable=prize_var,
            font=("Microsoft YaHei UI", 60, "bold"),  # 稍小一些的字体
            fg='#FF6B6B',  # 使用不同颜色区分
            bg='#000000'
        )
        prize_label.pack()

        # 提示信息
        hint_label = tk.Label(
            main_frame,
            text="空格键：开始/停止抽奖  |  Esc/F11：退出全屏",
            font=("Microsoft YaHei UI", 20),
            fg='#CCCCCC',
            bg='#000000'
        )
        hint_label.pack(side=tk.BOTTOM, pady=20)

        # 抽奖状态
        lottery_running = False
        animation_job = None
        scroll_jobs = []

        # 滚动动画参数
        scroll_speed = 3  # 滚动速度
        scroll_interval = 50  # 滚动间隔(ms)

        def start_scroll_animation():
            """开始滚动动画"""
            nonlocal scroll_jobs

            if not self.current_session:
                return

            eligible_participants = self.current_session.get_eligible_participants()
            if not eligible_participants:
                return

            import random

            # 为每个标签启动滚动动画
            for i, label in enumerate(self.scroll_labels):
                # 随机选择一个参与者
                participant = random.choice(eligible_participants)
                label.configure(text=participant.name)

                # 设置随机的垂直位置
                y_pos = 100 + i * 80 + random.randint(-20, 20)
                label.place(x=-200, y=y_pos)

                # 启动这个标签的滚动
                scroll_label(label, screen_width, y_pos, i * 200)  # 错开启动时间

        def scroll_label(label, screen_width, y_pos, delay=0):
            """滚动单个标签"""
            def move_label(x_pos=0):
                if lottery_running:
                    label.place(x=x_pos, y=y_pos)

                    # 如果标签移出屏幕右侧，重新从左侧开始
                    if x_pos > screen_width + 200:
                        # 重新选择参与者和位置
                        if self.current_session:
                            eligible_participants = self.current_session.get_eligible_participants()
                            if eligible_participants:
                                import random
                                participant = random.choice(eligible_participants)
                                label.configure(text=participant.name)
                                new_y = y_pos + random.randint(-40, 40)
                                # 确保不超出屏幕范围
                                new_y = max(50, min(screen_height - 100, new_y))
                                fullscreen_window.after(scroll_interval, lambda: move_label(-200))
                                return

                    # 继续移动
                    fullscreen_window.after(scroll_interval, lambda: move_label(x_pos + scroll_speed))
                else:
                    # 停止时隐藏标签
                    label.place(x=-200, y=y_pos)

            # 延迟启动
            if delay > 0:
                fullscreen_window.after(delay, lambda: move_label(-200))
            else:
                move_label(-200)

        def stop_scroll_animation():
            """停止滚动动画"""
            nonlocal scroll_jobs

            # 清除所有滚动任务
            for job in scroll_jobs:
                try:
                    fullscreen_window.after_cancel(job)
                except:
                    pass
            scroll_jobs.clear()

            # 隐藏所有滚动标签
            for label in self.scroll_labels:
                label.place(x=-200, y=0)

        def start_fullscreen_lottery():
            nonlocal lottery_running, animation_job

            if lottery_running:
                # 停止抽奖
                lottery_running = False
                if animation_job:
                    fullscreen_window.after_cancel(animation_job)

                # 停止滚动动画
                stop_scroll_animation()

                # 执行抽奖
                try:
                    if self.current_session and self.lottery_engine:
                        result = self.lottery_engine.draw_single()
                        if result:
                            # 两行显示中奖结果
                            winner_var.set(f"🎊 恭喜 {result.participant.name} 🎊")
                            prize_var.set(f"获得 {result.prize.name}")
                            winner_label.configure(fg='#FFD700')
                            prize_label.configure(fg='#FF6B6B')

                            # 确保结果已添加到会话中
                            if result not in self.current_session.results:
                                self.current_session.add_result(result)

                            # 保存结果并刷新界面
                            self._refresh_results()
                            if self.config_manager.config.lottery.auto_save_results:
                                self._save_session()

                            # 全屏模式截图
                            self._fullscreen_screenshot(result)

                            # 更新主窗口显示
                            self._sync_fullscreen_result_to_main(result)
                        else:
                            winner_var.set("抽奖失败")
                            prize_var.set("请重试")
                            winner_label.configure(fg='#FF6B6B')
                            prize_label.configure(fg='#FF6B6B')
                    else:
                        winner_var.set("请先设置参与者和奖品")
                        prize_var.set("")
                        winner_label.configure(fg='#FF6B6B')
                except Exception as e:
                    winner_var.set("抽奖出错")
                    prize_var.set(str(e))
                    winner_label.configure(fg='#FF6B6B')
                    prize_label.configure(fg='#FF6B6B')
            else:
                # 开始抽奖
                if not self.current_session:
                    winner_var.set("请先创建抽奖会话")
                    prize_var.set("")
                    winner_label.configure(fg='#FF6B6B')
                    return

                eligible_participants = self.current_session.get_eligible_participants()
                available_prizes = self.current_session.get_available_prizes()

                if not eligible_participants:
                    winner_var.set("没有符合条件的参与者")
                    prize_var.set("")
                    winner_label.configure(fg='#FF6B6B')
                    return

                if not available_prizes:
                    winner_var.set("没有可用的奖品")
                    prize_var.set("")
                    winner_label.configure(fg='#FF6B6B')
                    return

                lottery_running = True
                winner_label.configure(fg='#FFFFFF')
                winner_var.set("抽奖进行中...")
                prize_var.set("请稍候...")
                from ..engine import LotteryEngine
                self.lottery_engine = LotteryEngine(self.current_session)

                # 启动滚动动画
                start_scroll_animation()
                animate_lottery()

        def animate_lottery():
            nonlocal animation_job
            if lottery_running:
                # 随机显示参与者姓名和奖品
                eligible_participants = self.current_session.get_eligible_participants()
                available_prizes = self.current_session.get_available_prizes()
                if eligible_participants and available_prizes:
                    import random
                    participant = random.choice(eligible_participants)
                    prize = random.choice(available_prizes)
                    winner_var.set(participant.name)
                    prize_var.set(prize.name)

                # 继续动画
                animation_job = fullscreen_window.after(50, animate_lottery)

        # 绑定空格键
        fullscreen_window.bind('<space>', lambda e: start_fullscreen_lottery())
        fullscreen_window.focus_set()

        self.status_bar.set_status("已进入全屏抽奖模式 (按Esc或F11退出)")

    def _close_fullscreen(self, fullscreen_window):
        """关闭全屏窗口"""
        try:
            # 停止所有动画
            if hasattr(self, 'scroll_labels'):
                for label in self.scroll_labels:
                    label.destroy()

            fullscreen_window.destroy()
            self.status_bar.set_status("已退出全屏抽奖模式")
        except Exception as e:
            self.logger.error(f"关闭全屏窗口失败: {e}")

    def _on_repeat_setting_changed(self) -> None:
        """重复中奖设置变更处理"""
        try:
            if self.current_session:
                self.current_session.allow_repeat_winners = self.allow_repeat_var.get()
                status = "允许" if self.allow_repeat_var.get() else "不允许"
                self.status_bar.set_status(f"已设置为{status}重复中奖")
                self.logger.info(f"重复中奖设置已更改为: {status}")
        except Exception as e:
            self.logger.error(f"更新重复中奖设置失败: {e}")

    def _import_test_data(self) -> None:
        """导入测试数据"""
        try:
            if self.ask_confirmation("导入测试数据", "这将创建25个参与者和12个奖品的测试数据，是否继续？"):
                self.logger.info("开始导入测试数据...")

                # 确保有活跃的会话
                if not self.current_session:
                    self._new_session()

                # 导入参与者数据
                from ..models import Participant, Prize, PrizeCategory

                # 创建测试参与者
                test_participants = [
                    # 技术部门
                    Participant(name="张三", department="技术部", phone="13800138001"),
                    Participant(name="李四", department="技术部", phone="13800138002"),
                    Participant(name="王五", department="技术部", phone="13800138003"),
                    Participant(name="赵六", department="技术部", phone="13800138004"),
                    Participant(name="钱七", department="技术部", phone="13800138005"),

                    # 市场部门
                    Participant(name="孙八", department="市场部", phone="13800138006"),
                    Participant(name="周九", department="市场部", phone="13800138007"),
                    Participant(name="吴十", department="市场部", phone="13800138008"),
                    Participant(name="郑十一", department="市场部", phone="13800138009"),
                    Participant(name="王十二", department="市场部", phone="13800138010"),

                    # 人事部门
                    Participant(name="刘小红", department="人事部", phone="13800138011"),
                    Participant(name="陈小明", department="人事部", phone="13800138012"),
                    Participant(name="杨小丽", department="人事部", phone="13800138013"),

                    # 财务部门
                    Participant(name="黄小华", department="财务部", phone="13800138014"),
                    Participant(name="林小强", department="财务部", phone="13800138015"),
                    Participant(name="徐小美", department="财务部", phone="13800138016"),

                    # 运营部门
                    Participant(name="马小龙", department="运营部", phone="13800138017"),
                    Participant(name="朱小凤", department="运营部", phone="13800138018"),
                    Participant(name="胡小虎", department="运营部", phone="13800138019"),
                    Participant(name="郭小燕", department="运营部", phone="13800138020"),

                    # 设计部门
                    Participant(name="何小艺", department="设计部", phone="13800138021"),
                    Participant(name="罗小创", department="设计部", phone="13800138022"),
                    Participant(name="韩小美", department="设计部", phone="13800138023"),

                    # 客服部门
                    Participant(name="冯小服", department="客服部", phone="13800138024"),
                    Participant(name="邓小帮", department="客服部", phone="13800138025"),
                ]

                # 创建测试奖品
                test_prizes = [
                    # 特等奖
                    Prize(name="iPhone 15 Pro Max", category=PrizeCategory.GRAND,
                          total_quantity=1, remaining_quantity=1, value=9999.0, priority=1),

                    # 一等奖
                    Prize(name="MacBook Air M3", category=PrizeCategory.FIRST,
                          total_quantity=2, remaining_quantity=2, value=8999.0, priority=2),
                    Prize(name="iPad Pro 12.9英寸", category=PrizeCategory.FIRST,
                          total_quantity=2, remaining_quantity=2, value=7999.0, priority=2),

                    # 二等奖
                    Prize(name="AirPods Pro 2", category=PrizeCategory.SECOND,
                          total_quantity=5, remaining_quantity=5, value=1899.0, priority=3),
                    Prize(name="小米13 Ultra", category=PrizeCategory.SECOND,
                          total_quantity=3, remaining_quantity=3, value=5999.0, priority=3),

                    # 三等奖
                    Prize(name="小米手环8", category=PrizeCategory.THIRD,
                          total_quantity=10, remaining_quantity=10, value=299.0, priority=4),
                    Prize(name="京东购物卡500元", category=PrizeCategory.THIRD,
                          total_quantity=15, remaining_quantity=15, value=500.0, priority=4),

                    # 安慰奖
                    Prize(name="星巴克咖啡券", category=PrizeCategory.CONSOLATION,
                          total_quantity=50, remaining_quantity=50, value=35.0, priority=5),
                    Prize(name="精美保温杯", category=PrizeCategory.CONSOLATION,
                          total_quantity=30, remaining_quantity=30, value=88.0, priority=5),
                ]

                # 添加到当前会话
                for participant in test_participants:
                    self.current_session.add_participant(participant)

                for prize in test_prizes:
                    self.current_session.add_prize(prize)

                # 刷新界面
                self._refresh_participants()
                self._refresh_prizes()

                # 保存会话
                if self.config_manager.config.lottery.auto_save_results:
                    self._save_session()

                self.status_bar.set_status(f"已导入 {len(test_participants)} 个参与者和 {len(test_prizes)} 个奖品")
                self.logger.info(f"测试数据导入成功: {len(test_participants)} 个参与者, {len(test_prizes)} 个奖品")

                self.show_message("导入成功",
                                f"已成功导入 {len(test_participants)} 个参与者和 {len(test_prizes)} 个奖品！",
                                "info")

        except Exception as e:
            self.logger.error(f"导入测试数据失败: {e}")
            self.show_message("错误", f"导入测试数据失败: {e}", "error")

    def _reset_participant_status(self) -> None:
        """重置所有参与者状态为活跃"""
        try:
            if not self.current_session:
                self.show_message("提示", "没有活跃的会话", "info")
                return

            if not self.current_session.participants:
                self.show_message("提示", "没有参与者", "info")
                return

            if self.ask_confirmation("重置状态", "这将重置所有参与者状态为活跃，使他们可以重新参与抽奖。是否继续？"):
                from ..models import ParticipantStatus

                reset_count = 0
                for participant in self.current_session.participants:
                    if participant.status != ParticipantStatus.ACTIVE:
                        participant.status = ParticipantStatus.ACTIVE
                        reset_count += 1

                # 刷新界面
                self._refresh_participants()

                # 保存会话
                if self.config_manager.config.lottery.auto_save_results:
                    self._save_session()

                self.status_bar.set_status(f"已重置 {reset_count} 个参与者状态")
                self.logger.info(f"参与者状态重置完成: {reset_count} 个")

                if reset_count > 0:
                    self.show_message("重置完成", f"已重置 {reset_count} 个参与者状态为活跃", "info")
                else:
                    self.show_message("提示", "所有参与者状态已经是活跃状态", "info")

        except Exception as e:
            self.logger.error(f"重置参与者状态失败: {e}")
            self.show_message("错误", f"重置参与者状态失败: {e}", "error")

    def _show_about(self) -> None:
        """显示关于对话框"""
        about_text = f"""
{self.config_manager.config.app_name}
版本: {self.config_manager.config.version}

一个功能完整、架构清晰、稳定可靠的抽奖系统

主要特性:
• 多种抽奖模式支持
• 现代化用户界面
• 数据导入导出
• 结果统计分析
• 主题切换支持

开发: AI Assistant
"""
        self.show_message("关于", about_text.strip(), "info")

    def _update_lottery_buttons(self) -> None:
        """更新抽奖按钮状态"""
        if self.lottery_running:
            self.start_button.button.configure(state=tk.DISABLED)
            self.stop_button.button.configure(state=tk.NORMAL)
            self.lottery_start_btn.button.configure(state=tk.DISABLED)
            self.lottery_stop_btn.button.configure(state=tk.NORMAL)
        else:
            self.start_button.button.configure(state=tk.NORMAL)
            self.stop_button.button.configure(state=tk.DISABLED)
            self.lottery_start_btn.button.configure(state=tk.NORMAL)
            self.lottery_stop_btn.button.configure(state=tk.DISABLED)

    def _refresh_ui(self) -> None:
        """刷新整个界面"""
        self._refresh_participants()
        self._refresh_prizes()
        self._refresh_results()

    def _refresh_participants(self) -> None:
        """刷新参与者列表"""
        try:
            self.participants_listbox.clear()

            if self.current_session:
                for participant in self.current_session.participants:
                    status_icon = "🏆" if participant.status == "winner" else "👤"
                    display_text = f"{status_icon} {participant.name}"
                    if participant.department:
                        display_text += f" ({participant.department})"

                    self.participants_listbox.insert(tk.END, display_text)

                count = len(self.current_session.participants)
                eligible_count = len(self.current_session.get_eligible_participants())
                self.participant_count_var.set(f"参与者: {count} (可抽奖: {eligible_count})")
            else:
                self.participant_count_var.set("参与者: 0")

        except Exception as e:
            self.logger.error(f"刷新参与者列表失败: {e}")

    def _refresh_prizes(self) -> None:
        """刷新奖品列表"""
        try:
            self.prizes_listbox.clear()

            if self.current_session:
                for prize in self.current_session.prizes:
                    display_text = f"🎁 {prize.name} (剩余: {prize.remaining_quantity}/{prize.total_quantity})"
                    if prize.value:
                        display_text += f" - ¥{prize.value}"

                    self.prizes_listbox.insert(tk.END, display_text)

                total_prizes = sum(p.total_quantity for p in self.current_session.prizes)
                remaining_prizes = sum(p.remaining_quantity for p in self.current_session.prizes)
                self.prize_count_var.set(f"奖品: {total_prizes} (剩余: {remaining_prizes})")
            else:
                self.prize_count_var.set("奖品: 0")

        except Exception as e:
            self.logger.error(f"刷新奖品列表失败: {e}")

    def _refresh_results(self) -> None:
        """刷新结果显示"""
        try:
            self.results_text.configure(state=tk.NORMAL)
            self.results_text.delete(1.0, tk.END)

            if self.current_session and self.current_session.results:
                for result in self.current_session.results:
                    result_text = f"[{result.draw_time.strftime('%Y-%m-%d %H:%M:%S')}] "
                    result_text += f"{result.participant.name} 获得 {result.prize.name}\n"

                    self.results_text.insert(tk.END, result_text)

            self.results_text.configure(state=tk.DISABLED)

        except Exception as e:
            self.logger.error(f"刷新结果显示失败: {e}")

    def _on_closing(self) -> None:
        """窗口关闭处理"""
        try:
            if self.config_manager.config.ui.confirm_exit:
                if not self.ask_confirmation("确认退出", "确定要退出程序吗？"):
                    return

            # 停止抽奖
            if self.lottery_running:
                self.lottery_running = False

            # 自动保存
            if self.config_manager.config.ui.auto_save and self.current_session:
                try:
                    self._save_session()
                except Exception as e:
                    self.logger.warning(f"自动保存失败: {e}")

            # 关闭窗口
            self.window.destroy()

        except Exception as e:
            self.logger.error(f"关闭窗口失败: {e}")
            self.window.destroy()
