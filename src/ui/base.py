"""
UI基础组件

提供所有UI组件的基础类和通用功能
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, Any, Optional, Callable
import logging

# 尝试导入ttkbootstrap
try:
    import ttkbootstrap as ttk_bootstrap
    from ttkbootstrap.constants import *
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    ttk_bootstrap = None
    BOOTSTRAP_AVAILABLE = False

from ..config import ConfigManager, Theme
from ..exceptions import UIError


class BaseWidget:
    """UI组件基类"""
    
    def __init__(self, parent, config_manager: ConfigManager):
        """
        初始化基础组件
        
        Args:
            parent: 父组件
            config_manager: 配置管理器
        """
        self.parent = parent
        self.config_manager = config_manager
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # 主题相关
        self.current_theme = self.config_manager.config.ui.theme
        self.colors = self._get_theme_colors()
        
        # 注册配置变更监听
        self.config_manager.add_observer(self._on_config_changed)
    
    def _get_theme_colors(self) -> Dict[str, str]:
        """获取主题颜色配置"""
        theme_colors = {
            Theme.LIGHT: {
                'bg': '#ffffff',
                'fg': '#2c3e50',
                'select_bg': '#3498db',
                'select_fg': '#ffffff',
                'button_bg': '#ecf0f1',
                'button_fg': '#2c3e50',
                'button_hover': '#d5dbdb',
                'entry_bg': '#ffffff',
                'entry_fg': '#2c3e50',
                'entry_border': '#bdc3c7',
                'success': '#27ae60',
                'warning': '#f39c12',
                'danger': '#e74c3c',
                'info': '#3498db',
                'primary': '#3498db',
                'secondary': '#95a5a6',
                'accent': '#9b59b6',
                'card_bg': '#f8f9fa',
                'border': '#dee2e6',
                'shadow': 'rgba(0,0,0,0.1)'
            },
            Theme.DARK: {
                'bg': '#1a1a2e',
                'fg': '#e0e0e0',
                'select_bg': '#533483',
                'select_fg': '#ffffff',
                'button_bg': '#16213e',
                'button_fg': '#e0e0e0',
                'button_hover': '#0f3460',
                'entry_bg': '#16213e',
                'entry_fg': '#e0e0e0',
                'entry_border': '#533483',
                'success': '#27ae60',
                'warning': '#f39c12',
                'danger': '#e74c3c',
                'info': '#3498db',
                'primary': '#533483',
                'secondary': '#95a5a6',
                'accent': '#9b59b6',
                'card_bg': '#16213e',
                'border': '#533483',
                'shadow': 'rgba(0,0,0,0.3)'
            },
            # 新增现代化主题
            Theme.COSMO: {
                'bg': '#f8f9fa',
                'fg': '#212529',
                'select_bg': '#007bff',
                'select_fg': '#ffffff',
                'button_bg': '#007bff',
                'button_fg': '#ffffff',
                'button_hover': '#0056b3',
                'entry_bg': '#ffffff',
                'entry_fg': '#495057',
                'entry_border': '#ced4da',
                'success': '#28a745',
                'warning': '#ffc107',
                'danger': '#dc3545',
                'info': '#17a2b8',
                'primary': '#007bff',
                'secondary': '#6c757d',
                'accent': '#6f42c1',
                'card_bg': '#ffffff',
                'border': '#dee2e6',
                'shadow': 'rgba(0,0,0,0.125)'
            },
            Theme.FLATLY: {
                'bg': '#ffffff',
                'fg': '#2c3e50',
                'select_bg': '#18bc9c',
                'select_fg': '#ffffff',
                'button_bg': '#18bc9c',
                'button_fg': '#ffffff',
                'button_hover': '#128f76',
                'entry_bg': '#ffffff',
                'entry_fg': '#2c3e50',
                'entry_border': '#bdc3c7',
                'success': '#18bc9c',
                'warning': '#f39c12',
                'danger': '#e74c3c',
                'info': '#3498db',
                'primary': '#18bc9c',
                'secondary': '#95a5a6',
                'accent': '#9b59b6',
                'card_bg': '#ecf0f1',
                'border': '#bdc3c7',
                'shadow': 'rgba(0,0,0,0.1)'
            }
        }

        return theme_colors.get(self.current_theme, theme_colors[Theme.LIGHT])
    
    def _on_config_changed(self, old_config: Dict[str, Any], new_config: Dict[str, Any]) -> None:
        """配置变更回调"""
        old_theme = old_config.get('ui', {}).get('theme')
        new_theme = new_config.get('ui', {}).get('theme')
        
        if old_theme != new_theme:
            self.current_theme = Theme(new_theme)
            self.colors = self._get_theme_colors()
            self._apply_theme()
    
    def _apply_theme(self) -> None:
        """应用主题（子类重写）"""
        pass
    
    def show_message(self, title: str, message: str, msg_type: str = "info") -> None:
        """显示消息对话框"""
        from tkinter import messagebox
        
        if msg_type == "info":
            messagebox.showinfo(title, message)
        elif msg_type == "warning":
            messagebox.showwarning(title, message)
        elif msg_type == "error":
            messagebox.showerror(title, message)
        else:
            messagebox.showinfo(title, message)
    
    def ask_confirmation(self, title: str, message: str) -> bool:
        """询问确认对话框"""
        from tkinter import messagebox
        return messagebox.askyesno(title, message)


class BaseWindow(BaseWidget):
    """窗口基类"""
    
    def __init__(self, parent, config_manager: ConfigManager, title: str = ""):
        """
        初始化基础窗口
        
        Args:
            parent: 父窗口
            config_manager: 配置管理器
            title: 窗口标题
        """
        super().__init__(parent, config_manager)
        
        self.title = title or self.config_manager.config.app_name
        self.window = None
        self._setup_window()
    
    def _setup_window(self) -> None:
        """设置窗口"""
        # 检查是否是对话框类
        is_dialog = hasattr(self, 'result') and hasattr(self, 'cancelled')

        if isinstance(self.parent, tk.Tk) and not is_dialog:
            # 主窗口使用根窗口
            self.window = self.parent
        else:
            # 对话框或子窗口总是创建新的Toplevel
            self.window = tk.Toplevel(self.parent)

        self.window.title(self.title)
        self._configure_window()
        self._apply_theme()
    
    def _configure_window(self) -> None:
        """配置窗口属性"""
        config = self.config_manager.config.window
        
        # 设置窗口大小
        self.window.geometry(f"{config.width}x{config.height}")
        
        # 设置是否可调整大小
        self.window.resizable(config.resizable, config.resizable)
        
        # 居中显示
        if config.center_on_startup:
            self._center_window()
    
    def _center_window(self) -> None:
        """居中显示窗口"""
        self.window.update_idletasks()
        
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.window.geometry(f"{width}x{height}+{x}+{y}")
    
    def _apply_theme(self) -> None:
        """应用主题"""
        if BOOTSTRAP_AVAILABLE and self.current_theme != Theme.LIGHT and self.current_theme != Theme.DARK:
            # 使用ttkbootstrap主题
            try:
                style = ttk_bootstrap.Style(theme=self.current_theme.value)
                self.window.configure(bg=style.colors.bg)
            except Exception as e:
                self.logger.warning(f"应用bootstrap主题失败: {e}")
                self._apply_basic_theme()
        else:
            self._apply_basic_theme()
    
    def _apply_basic_theme(self) -> None:
        """应用基础主题"""
        self.window.configure(bg=self.colors['bg'])

        # 配置ttk样式
        style = ttk.Style()

        # 基础组件样式
        style.configure('TLabel',
                       background=self.colors['bg'],
                       foreground=self.colors['fg'],
                       font=('Microsoft YaHei UI', 10))

        style.configure('TButton',
                       background=self.colors['button_bg'],
                       foreground=self.colors['button_fg'],
                       borderwidth=1,
                       focuscolor='none',
                       font=('Microsoft YaHei UI', 10))

        style.map('TButton',
                 background=[('active', self.colors['button_hover']),
                           ('pressed', self.colors['select_bg'])])

        style.configure('TEntry',
                       fieldbackground=self.colors['entry_bg'],
                       foreground=self.colors['entry_fg'],
                       borderwidth=1,
                       insertcolor=self.colors['fg'],
                       font=('Microsoft YaHei UI', 10))

        style.configure('TFrame', background=self.colors['bg'])

        # 现代化按钮样式
        style.configure('Modern.TButton',
                       background=self.colors['primary'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       padding=(20, 10),
                       font=('Microsoft YaHei UI', 11, 'bold'))

        style.map('Modern.TButton',
                 background=[('active', self.colors['button_hover']),
                           ('pressed', self.colors['select_bg'])])

        # 卡片样式框架
        style.configure('Card.TFrame',
                       background=self.colors['card_bg'],
                       relief='flat',
                       borderwidth=1)

        # 标题样式
        style.configure('Title.TLabel',
                       background=self.colors['bg'],
                       foreground=self.colors['fg'],
                       font=('Microsoft YaHei UI', 16, 'bold'))

        # 副标题样式
        style.configure('Subtitle.TLabel',
                       background=self.colors['bg'],
                       foreground=self.colors['secondary'],
                       font=('Microsoft YaHei UI', 12))

        # 成功状态样式
        style.configure('Success.TLabel',
                       background=self.colors['bg'],
                       foreground=self.colors['success'],
                       font=('Microsoft YaHei UI', 12, 'bold'))

        # 警告状态样式
        style.configure('Warning.TLabel',
                       background=self.colors['bg'],
                       foreground=self.colors['warning'],
                       font=('Microsoft YaHei UI', 12, 'bold'))

        # 错误状态样式
        style.configure('Error.TLabel',
                       background=self.colors['bg'],
                       foreground=self.colors['danger'],
                       font=('Microsoft YaHei UI', 12, 'bold'))
    
    def show(self) -> None:
        """显示窗口"""
        if self.window:
            self.window.deiconify()
            self.window.lift()
            self.window.focus_force()
    
    def hide(self) -> None:
        """隐藏窗口"""
        if self.window:
            self.window.withdraw()
    
    def close(self) -> None:
        """关闭窗口"""
        if self.window:
            self.window.destroy()


class BaseFrame(BaseWidget):
    """框架基类"""
    
    def __init__(self, parent, config_manager: ConfigManager, **kwargs):
        """
        初始化基础框架
        
        Args:
            parent: 父组件
            config_manager: 配置管理器
            **kwargs: 框架参数
        """
        super().__init__(parent, config_manager)
        
        # 创建框架
        if BOOTSTRAP_AVAILABLE and self.current_theme not in [Theme.LIGHT, Theme.DARK]:
            self.frame = ttk_bootstrap.Frame(parent, **kwargs)
        else:
            self.frame = ttk.Frame(parent, **kwargs)
        
        self._apply_theme()
    
    def _apply_theme(self) -> None:
        """应用主题"""
        if not BOOTSTRAP_AVAILABLE or self.current_theme in [Theme.LIGHT, Theme.DARK]:
            self.frame.configure(style='TFrame')
    
    def pack(self, **kwargs) -> None:
        """打包布局"""
        self.frame.pack(**kwargs)
    
    def grid(self, **kwargs) -> None:
        """网格布局"""
        self.frame.grid(**kwargs)
    
    def place(self, **kwargs) -> None:
        """绝对布局"""
        self.frame.place(**kwargs)
