"""
对话框模块

提供各种对话框组件
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, List, Dict, Any
import logging

try:
    import ttkbootstrap as ttk_bootstrap
    from ttkbootstrap.constants import *
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    ttk_bootstrap = None
    BOOTSTRAP_AVAILABLE = False

from .base import BaseWindow
from .components import ModernButton, ModernEntry
from ..config import ConfigManager
from ..models import Participant, Prize, LotterySession, PrizeCategory, ParticipantStatus
from ..exceptions import ValidationError


class BaseDialog(BaseWindow):
    """对话框基类"""
    
    def __init__(self, parent, config_manager: ConfigManager, title: str = "对话框"):
        """
        初始化对话框
        
        Args:
            parent: 父窗口
            config_manager: 配置管理器
            title: 对话框标题
        """
        super().__init__(parent, config_manager, title)
        
        self.result = None
        self.cancelled = True
        
        # 设置为模态对话框 - 完全移除transient设置
        try:
            self.window.grab_set()
            # 确保对话框在前台
            self.window.lift()
            self.window.focus_force()
        except tk.TclError as e:
            self.logger.warning(f"设置模态对话框失败: {e}")
        
        # 设置对话框属性
        self.window.resizable(False, False)

        # 设置最小尺寸
        self.window.minsize(400, 300)

        # 居中显示
        self._center_dialog()
    
    def _center_dialog(self) -> None:
        """居中显示对话框"""
        self.window.update_idletasks()
        
        # 获取父窗口位置和大小
        parent_x = self.parent.winfo_rootx()
        parent_y = self.parent.winfo_rooty()
        parent_width = self.parent.winfo_width()
        parent_height = self.parent.winfo_height()
        
        # 获取对话框大小
        dialog_width = self.window.winfo_reqwidth()
        dialog_height = self.window.winfo_reqheight()
        
        # 计算居中位置
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        self.window.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
    
    def show(self):
        """显示对话框并返回结果"""
        # 确保对话框可见
        self.window.deiconify()
        self.window.lift()
        self.window.focus_force()

        # 等待用户操作
        self.window.wait_window()
        return None if self.cancelled else self.result
    
    def _on_ok(self) -> None:
        """确定按钮处理"""
        try:
            if self._validate_input():
                self.cancelled = False
                self.window.destroy()
        except ValidationError as e:
            self.show_message("验证错误", str(e), "warning")
        except Exception as e:
            self.logger.error(f"确定操作失败: {e}")
            self.show_message("错误", f"操作失败: {e}", "error")
    
    def _on_cancel(self) -> None:
        """取消按钮处理"""
        self.cancelled = True
        self.window.destroy()
    
    def _validate_input(self) -> bool:
        """验证输入（子类重写）"""
        return True


class ParticipantDialog(BaseDialog):
    """参与者对话框"""
    
    def __init__(self, parent, config_manager: ConfigManager, participant: Optional[Participant] = None):
        """
        初始化参与者对话框
        
        Args:
            parent: 父窗口
            config_manager: 配置管理器
            participant: 要编辑的参与者（None表示新建）
        """
        self.participant = participant
        self.is_edit_mode = participant is not None
        
        title = "编辑参与者" if self.is_edit_mode else "添加参与者"
        super().__init__(parent, config_manager, title)
        
        # 输入控件
        self.name_entry: Optional[ModernEntry] = None
        self.employee_id_entry: Optional[ModernEntry] = None
        self.department_entry: Optional[ModernEntry] = None
        self.phone_entry: Optional[ModernEntry] = None
        self.email_entry: Optional[ModernEntry] = None
        self.weight_entry: Optional[ModernEntry] = None
        
        self._setup_dialog()
        
        # 如果是编辑模式，填充现有数据
        if self.is_edit_mode:
            self._populate_fields()
    
    def _setup_dialog(self) -> None:
        """设置对话框界面"""
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建输入字段
        row = 0
        
        # 姓名（必填）
        ttk.Label(main_frame, text="姓名 *:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.name_entry = ModernEntry(main_frame, self.config_manager, width=30)
        self.name_entry.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        row += 1
        
        # 员工编号
        ttk.Label(main_frame, text="员工编号:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.employee_id_entry = ModernEntry(main_frame, self.config_manager, width=30)
        self.employee_id_entry.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        row += 1
        
        # 部门
        ttk.Label(main_frame, text="部门:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.department_entry = ModernEntry(main_frame, self.config_manager, width=30)
        self.department_entry.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        row += 1
        
        # 电话
        ttk.Label(main_frame, text="电话:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.phone_entry = ModernEntry(main_frame, self.config_manager, placeholder="手机号码", width=30)
        self.phone_entry.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        row += 1
        
        # 邮箱
        ttk.Label(main_frame, text="邮箱:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.email_entry = ModernEntry(main_frame, self.config_manager, placeholder="email@example.com", width=30)
        self.email_entry.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        row += 1
        
        # 权重
        ttk.Label(main_frame, text="权重:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.weight_entry = ModernEntry(main_frame, self.config_manager, width=30)
        self.weight_entry.set("1.0")
        self.weight_entry.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        row += 1
        
        # 配置列权重
        main_frame.columnconfigure(1, weight=1)
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        # 按钮
        ModernButton(button_frame, self.config_manager, "确定", 
                    command=self._on_ok, style="primary").pack(side=tk.LEFT, padx=5)
        ModernButton(button_frame, self.config_manager, "取消", 
                    command=self._on_cancel, style="secondary").pack(side=tk.LEFT, padx=5)
    
    def _populate_fields(self) -> None:
        """填充字段数据"""
        if self.participant:
            self.name_entry.set(self.participant.name)
            self.employee_id_entry.set(self.participant.employee_id or "")
            self.department_entry.set(self.participant.department or "")
            self.phone_entry.set(self.participant.phone or "")
            self.email_entry.set(self.participant.email or "")
            self.weight_entry.set(str(self.participant.weight))
    
    def _validate_input(self) -> bool:
        """验证输入"""
        name = self.name_entry.get().strip()
        if not name:
            raise ValidationError("姓名不能为空")
        
        # 验证权重
        try:
            weight = float(self.weight_entry.get() or "1.0")
            if weight < 0:
                raise ValidationError("权重不能为负数")
        except ValueError:
            raise ValidationError("权重必须是有效的数字")
        
        # 验证电话号码（如果提供）
        phone = self.phone_entry.get().strip()
        if phone and not phone.isdigit():
            raise ValidationError("电话号码格式不正确")
        
        # 创建或更新参与者
        participant_data = {
            'name': name,
            'employee_id': self.employee_id_entry.get().strip() or None,
            'department': self.department_entry.get().strip() or None,
            'phone': phone or None,
            'email': self.email_entry.get().strip() or None,
            'weight': weight
        }
        
        if self.is_edit_mode:
            # 更新现有参与者
            for key, value in participant_data.items():
                setattr(self.participant, key, value)
            self.result = self.participant
        else:
            # 创建新参与者
            self.result = Participant(**participant_data)
        
        return True


class PrizeDialog(BaseDialog):
    """奖品对话框"""
    
    def __init__(self, parent, config_manager: ConfigManager, prize: Optional[Prize] = None):
        """
        初始化奖品对话框
        
        Args:
            parent: 父窗口
            config_manager: 配置管理器
            prize: 要编辑的奖品（None表示新建）
        """
        self.prize = prize
        self.is_edit_mode = prize is not None
        
        title = "编辑奖品" if self.is_edit_mode else "添加奖品"
        super().__init__(parent, config_manager, title)
        
        # 输入控件
        self.name_entry: Optional[ModernEntry] = None
        self.description_entry: Optional[tk.Text] = None
        self.category_var: Optional[tk.StringVar] = None
        self.quantity_entry: Optional[ModernEntry] = None
        self.value_entry: Optional[ModernEntry] = None
        self.priority_entry: Optional[ModernEntry] = None
        
        self._setup_dialog()
        
        # 如果是编辑模式，填充现有数据
        if self.is_edit_mode:
            self._populate_fields()
    
    def _setup_dialog(self) -> None:
        """设置对话框界面"""
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建输入字段
        row = 0
        
        # 奖品名称（必填）
        ttk.Label(main_frame, text="奖品名称 *:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.name_entry = ModernEntry(main_frame, self.config_manager, width=40)
        self.name_entry.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        row += 1
        
        # 奖品类别
        ttk.Label(main_frame, text="奖品类别:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.category_var = tk.StringVar(value="自定义")

        # 奖品类别中文映射
        self.category_mapping = {
            "特等奖": PrizeCategory.GRAND,
            "一等奖": PrizeCategory.FIRST,
            "二等奖": PrizeCategory.SECOND,
            "三等奖": PrizeCategory.THIRD,
            "安慰奖": PrizeCategory.CONSOLATION,
            "自定义": PrizeCategory.CUSTOM
        }

        category_combo = ttk.Combobox(main_frame, textvariable=self.category_var,
                                     values=list(self.category_mapping.keys()),
                                     state="readonly", width=37)
        category_combo.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        row += 1
        
        # 数量（必填）
        ttk.Label(main_frame, text="数量 *:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.quantity_entry = ModernEntry(main_frame, self.config_manager, width=40)
        self.quantity_entry.set("1")
        self.quantity_entry.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        row += 1
        
        # 价值
        ttk.Label(main_frame, text="价值:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.value_entry = ModernEntry(main_frame, self.config_manager, placeholder="奖品价值（元）", width=40)
        self.value_entry.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        row += 1
        
        # 优先级
        ttk.Label(main_frame, text="优先级:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.priority_entry = ModernEntry(main_frame, self.config_manager, width=40)
        self.priority_entry.set("0")
        self.priority_entry.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        row += 1
        
        # 描述
        ttk.Label(main_frame, text="描述:").grid(row=row, column=0, sticky=tk.NW, pady=5)
        desc_frame = ttk.Frame(main_frame)
        desc_frame.grid(row=row, column=1, sticky=tk.W+tk.E, pady=5, padx=(10, 0))
        
        self.description_entry = tk.Text(desc_frame, height=4, width=40, wrap=tk.WORD)
        desc_scrollbar = ttk.Scrollbar(desc_frame, orient=tk.VERTICAL, command=self.description_entry.yview)
        self.description_entry.configure(yscrollcommand=desc_scrollbar.set)
        
        self.description_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        desc_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        row += 1
        
        # 配置列权重
        main_frame.columnconfigure(1, weight=1)
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        # 按钮
        ModernButton(button_frame, self.config_manager, "确定", 
                    command=self._on_ok, style="primary").pack(side=tk.LEFT, padx=5)
        ModernButton(button_frame, self.config_manager, "取消", 
                    command=self._on_cancel, style="secondary").pack(side=tk.LEFT, padx=5)
    
    def _populate_fields(self) -> None:
        """填充字段数据"""
        if self.prize:
            self.name_entry.set(self.prize.name)

            # 将英文类别转换为中文显示
            reverse_mapping = {v: k for k, v in self.category_mapping.items()}
            chinese_category = reverse_mapping.get(self.prize.category, "自定义")
            self.category_var.set(chinese_category)

            self.quantity_entry.set(str(self.prize.total_quantity))
            self.value_entry.set(str(self.prize.value) if self.prize.value else "")
            self.priority_entry.set(str(self.prize.priority))

            if self.prize.description:
                self.description_entry.insert(1.0, self.prize.description)
    
    def _validate_input(self) -> bool:
        """验证输入"""
        name = self.name_entry.get().strip()
        if not name:
            raise ValidationError("奖品名称不能为空")
        
        # 验证数量
        try:
            quantity = int(self.quantity_entry.get())
            if quantity <= 0:
                raise ValidationError("数量必须大于0")
        except ValueError:
            raise ValidationError("数量必须是有效的整数")
        
        # 验证价值
        value = None
        value_text = self.value_entry.get().strip()
        if value_text:
            try:
                value = float(value_text)
                if value < 0:
                    raise ValidationError("价值不能为负数")
            except ValueError:
                raise ValidationError("价值必须是有效的数字")
        
        # 验证优先级
        try:
            priority = int(self.priority_entry.get() or "0")
        except ValueError:
            raise ValidationError("优先级必须是有效的整数")
        
        # 获取描述
        description = self.description_entry.get(1.0, tk.END).strip() or None
        
        # 创建或更新奖品
        selected_category = self.category_var.get()
        category_enum = self.category_mapping.get(selected_category, PrizeCategory.CUSTOM)

        prize_data = {
            'name': name,
            'category': category_enum,
            'description': description,
            'total_quantity': quantity,
            'remaining_quantity': quantity if not self.is_edit_mode else self.prize.remaining_quantity,
            'value': value,
            'priority': priority
        }
        
        if self.is_edit_mode:
            # 更新现有奖品
            for key, value in prize_data.items():
                if key != 'remaining_quantity' or not self.is_edit_mode:
                    setattr(self.prize, key, value)
            self.result = self.prize
        else:
            # 创建新奖品
            self.result = Prize(**prize_data)
        
        return True


class SessionSelectDialog(BaseDialog):
    """会话选择对话框"""

    def __init__(self, parent, config_manager: ConfigManager, sessions: List[LotterySession]):
        """
        初始化会话选择对话框

        Args:
            parent: 父窗口
            config_manager: 配置管理器
            sessions: 可选择的会话列表
        """
        self.sessions = sessions
        self.selected_session: Optional[LotterySession] = None

        super().__init__(parent, config_manager, "选择会话")

        # 列表控件
        self.sessions_listbox: Optional[tk.Listbox] = None

        self._setup_dialog()

    def _setup_dialog(self) -> None:
        """设置对话框界面"""
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 标题
        ttk.Label(main_frame, text="请选择要打开的会话:", font=("", 12, "bold")).pack(pady=(0, 10))

        # 会话列表
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        self.sessions_listbox = tk.Listbox(list_frame, height=10, width=60)
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.sessions_listbox.yview)
        self.sessions_listbox.configure(yscrollcommand=scrollbar.set)

        self.sessions_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 填充会话列表
        for session in self.sessions:
            display_text = f"{session.name} - {session.created_at.strftime('%Y-%m-%d %H:%M')}"
            display_text += f" (参与者: {len(session.participants)}, 奖品: {len(session.prizes)})"
            self.sessions_listbox.insert(tk.END, display_text)

        # 双击选择
        self.sessions_listbox.bind('<Double-Button-1>', lambda e: self._on_ok())

        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack()

        # 按钮
        ModernButton(button_frame, self.config_manager, "打开",
                    command=self._on_ok, style="primary").pack(side=tk.LEFT, padx=5)
        ModernButton(button_frame, self.config_manager, "取消",
                    command=self._on_cancel, style="secondary").pack(side=tk.LEFT, padx=5)

    def _validate_input(self) -> bool:
        """验证输入"""
        selection = self.sessions_listbox.curselection()
        if not selection:
            raise ValidationError("请选择一个会话")

        index = selection[0]
        self.result = self.sessions[index]
        return True


class SettingsDialog(BaseDialog):
    """设置对话框"""

    def __init__(self, parent, config_manager: ConfigManager):
        """
        初始化设置对话框

        Args:
            parent: 父窗口
            config_manager: 配置管理器
        """
        super().__init__(parent, config_manager, "设置")

        # 设置控件
        self.theme_var: Optional[tk.StringVar] = None
        self.font_size_var: Optional[tk.StringVar] = None
        self.animation_speed_entry: Optional[ModernEntry] = None
        self.auto_save_var: Optional[tk.BooleanVar] = None
        self.confirm_exit_var: Optional[tk.BooleanVar] = None

        self._setup_dialog()
        self._load_current_settings()

    def _setup_dialog(self) -> None:
        """设置对话框界面"""
        main_frame = ttk.Frame(self.window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 创建笔记本控件
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        # 外观设置
        self._create_appearance_tab(notebook)

        # 抽奖设置
        self._create_lottery_tab(notebook)

        # 其他设置
        self._create_general_tab(notebook)

        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack()

        # 按钮
        ModernButton(button_frame, self.config_manager, "确定",
                    command=self._on_ok, style="primary").pack(side=tk.LEFT, padx=5)
        ModernButton(button_frame, self.config_manager, "取消",
                    command=self._on_cancel, style="secondary").pack(side=tk.LEFT, padx=5)
        ModernButton(button_frame, self.config_manager, "重置",
                    command=self._reset_settings, style="warning").pack(side=tk.LEFT, padx=5)

    def _create_appearance_tab(self, notebook: ttk.Notebook) -> None:
        """创建外观设置标签页"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="外观")

        # 主题选择
        ttk.Label(frame, text="主题:").grid(row=0, column=0, sticky=tk.W, pady=10, padx=10)
        self.theme_var = tk.StringVar()

        # 主题中文映射
        self.theme_mapping = {
            "宇宙蓝": "cosmo",
            "扁平化": "flatly",
            "期刊": "journal",
            "文学": "litera",
            "明亮": "lumen",
            "薄荷": "minty",
            "脉冲": "pulse",
            "砂岩": "sandstone",
            "联合": "united",
            "雪人": "yeti"
        }

        theme_combo = ttk.Combobox(frame, textvariable=self.theme_var,
                                  values=list(self.theme_mapping.keys()),
                                  state="readonly", width=20)
        theme_combo.grid(row=0, column=1, sticky=tk.W, pady=10, padx=10)

        # 字体大小
        ttk.Label(frame, text="字体大小:").grid(row=1, column=0, sticky=tk.W, pady=10, padx=10)
        self.font_size_var = tk.StringVar()
        font_size_combo = ttk.Combobox(frame, textvariable=self.font_size_var,
                                      values=["10", "11", "12", "13", "14", "16", "18"],
                                      state="readonly", width=20)
        font_size_combo.grid(row=1, column=1, sticky=tk.W, pady=10, padx=10)

    def _create_lottery_tab(self, notebook: ttk.Notebook) -> None:
        """创建抽奖设置标签页"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="抽奖")

        # 动画速度
        ttk.Label(frame, text="动画速度 (ms):").grid(row=0, column=0, sticky=tk.W, pady=10, padx=10)
        self.animation_speed_entry = ModernEntry(frame, self.config_manager, width=20)
        self.animation_speed_entry.grid(row=0, column=1, sticky=tk.W, pady=10, padx=10)

    def _create_general_tab(self, notebook: ttk.Notebook) -> None:
        """创建常规设置标签页"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="常规")

        # 自动保存
        self.auto_save_var = tk.BooleanVar()
        auto_save_check = ttk.Checkbutton(frame, text="自动保存", variable=self.auto_save_var)
        auto_save_check.grid(row=0, column=0, sticky=tk.W, pady=10, padx=10)

        # 退出确认
        self.confirm_exit_var = tk.BooleanVar()
        confirm_exit_check = ttk.Checkbutton(frame, text="退出时确认", variable=self.confirm_exit_var)
        confirm_exit_check.grid(row=1, column=0, sticky=tk.W, pady=10, padx=10)

    def _load_current_settings(self) -> None:
        """加载当前设置"""
        config = self.config_manager.config

        # 外观设置 - 将英文主题转换为中文显示
        reverse_theme_mapping = {v: k for k, v in self.theme_mapping.items()}
        chinese_theme = reverse_theme_mapping.get(config.ui.theme.value, "宇宙蓝")
        self.theme_var.set(chinese_theme)
        self.font_size_var.set(str(config.ui.font_size))

        # 抽奖设置
        self.animation_speed_entry.set(str(config.lottery.animation_speed))

        # 常规设置
        self.auto_save_var.set(config.ui.auto_save)
        self.confirm_exit_var.set(config.ui.confirm_exit)

    def _reset_settings(self) -> None:
        """重置设置"""
        if self.ask_confirmation("确认重置", "确定要重置所有设置为默认值吗？"):
            self.config_manager.reset_to_defaults()
            self._load_current_settings()

    def _validate_input(self) -> bool:
        """验证输入"""
        try:
            # 验证动画速度
            animation_speed = int(self.animation_speed_entry.get())
            if animation_speed <= 0:
                raise ValidationError("动画速度必须大于0")

            # 更新配置 - 将中文主题转换为英文
            selected_theme = self.theme_var.get()
            english_theme = self.theme_mapping.get(selected_theme, "cosmo")

            self.config_manager.update_config(
                **{
                    'ui.theme': english_theme,
                    'ui.font_size': int(self.font_size_var.get()),
                    'ui.auto_save': self.auto_save_var.get(),
                    'ui.confirm_exit': self.confirm_exit_var.get(),
                    'lottery.animation_speed': animation_speed
                }
            )

            self.result = True
            return True

        except ValueError as e:
            raise ValidationError(f"输入值无效: {e}")
        except Exception as e:
            raise ValidationError(f"保存设置失败: {e}")
