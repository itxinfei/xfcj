"""
UI组件模块

提供常用的UI组件
"""

import tkinter as tk
from tkinter import ttk
from typing import List, Dict, Any, Optional, Callable
import logging

try:
    import ttkbootstrap as ttk_bootstrap
    from ttkbootstrap.constants import *
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    ttk_bootstrap = None
    BOOTSTRAP_AVAILABLE = False

from .base import BaseWidget, BaseFrame
from ..config import ConfigManager, Theme


class ModernButton(BaseWidget):
    """现代化按钮组件"""
    
    def __init__(self, parent, config_manager: ConfigManager, text: str = "", 
                 command: Optional[Callable] = None, style: str = "primary", **kwargs):
        """
        初始化现代化按钮
        
        Args:
            parent: 父组件
            config_manager: 配置管理器
            text: 按钮文本
            command: 点击回调
            style: 按钮样式 (primary, secondary, success, warning, danger, info)
            **kwargs: 其他参数
        """
        super().__init__(parent, config_manager)
        
        self.text = text
        self.command = command
        self.style_name = style
        
        # 创建按钮
        if BOOTSTRAP_AVAILABLE and self.current_theme not in [Theme.LIGHT, Theme.DARK]:
            self.button = ttk_bootstrap.Button(
                parent, 
                text=text, 
                command=command,
                bootstyle=style,
                **kwargs
            )
        else:
            self.button = ttk.Button(
                parent,
                text=text,
                command=command,
                **kwargs
            )
        
        self._apply_theme()
    
    def _apply_theme(self) -> None:
        """应用主题"""
        if not BOOTSTRAP_AVAILABLE or self.current_theme in [Theme.LIGHT, Theme.DARK]:
            # 根据样式设置颜色
            style_colors = {
                'primary': self.colors['primary'],
                'secondary': self.colors['secondary'],
                'success': self.colors['success'],
                'warning': self.colors['warning'],
                'danger': self.colors['danger'],
                'info': self.colors['info']
            }

            bg_color = style_colors.get(self.style_name, self.colors['primary'])

            # 配置现代化按钮样式
            style = ttk.Style()
            style_name = f"Modern{self.style_name.title()}.TButton"

            style.configure(style_name,
                          background=bg_color,
                          foreground='white' if self.style_name != 'secondary' else self.colors['fg'],
                          borderwidth=0,
                          focuscolor='none',
                          padding=(16, 8),
                          font=('Microsoft YaHei UI', 10, 'bold'))

            # 悬停效果
            hover_color = self._darken_color(bg_color, 0.1)
            style.map(style_name,
                     background=[('active', hover_color),
                               ('pressed', self._darken_color(bg_color, 0.2))])

            self.button.configure(style=style_name)

    def _darken_color(self, color: str, factor: float) -> str:
        """使颜色变暗"""
        try:
            # 简单的颜色变暗算法
            if color.startswith('#'):
                color = color[1:]

            r = int(color[0:2], 16)
            g = int(color[2:4], 16)
            b = int(color[4:6], 16)

            r = max(0, int(r * (1 - factor)))
            g = max(0, int(g * (1 - factor)))
            b = max(0, int(b * (1 - factor)))

            return f"#{r:02x}{g:02x}{b:02x}"
        except:
            return color
    
    def configure(self, **kwargs) -> None:
        """配置按钮"""
        self.button.configure(**kwargs)
    
    def pack(self, **kwargs) -> None:
        """打包布局"""
        self.button.pack(**kwargs)
    
    def grid(self, **kwargs) -> None:
        """网格布局"""
        self.button.grid(**kwargs)


class ModernCard(BaseWidget):
    """现代化卡片组件"""

    def __init__(self, parent, config_manager: ConfigManager, title: str = "", **kwargs):
        """
        初始化现代化卡片

        Args:
            parent: 父组件
            config_manager: 配置管理器
            title: 卡片标题
            **kwargs: 其他参数
        """
        super().__init__(parent, config_manager)

        self.title = title

        # 创建主框架
        self.frame = ttk.Frame(parent, **kwargs)

        # 创建标题标签（如果有标题）
        if title:
            self.title_label = ttk.Label(self.frame, text=title)
            self.title_label.pack(pady=(10, 5), padx=10, anchor='w')

        # 创建内容框架
        self.content_frame = ttk.Frame(self.frame)
        self.content_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))

        self._apply_theme()

    def _apply_theme(self) -> None:
        """应用主题"""
        # 配置卡片样式
        style = ttk.Style()

        # 卡片框架样式
        style.configure('Card.TFrame',
                       background=self.colors['card_bg'],
                       relief='solid',
                       borderwidth=1)

        self.frame.configure(style='Card.TFrame')

        # 标题样式
        if hasattr(self, 'title_label'):
            self.title_label.configure(style='Title.TLabel')

        # 内容框架样式
        self.content_frame.configure(style='Card.TFrame')

    def pack(self, **kwargs) -> None:
        """打包布局"""
        self.frame.pack(**kwargs)

    def grid(self, **kwargs) -> None:
        """网格布局"""
        self.frame.grid(**kwargs)

    def get_content_frame(self):
        """获取内容框架"""
        return self.content_frame


class ModernEntry(BaseWidget):
    """现代化输入框组件"""
    
    def __init__(self, parent, config_manager: ConfigManager, placeholder: str = "", **kwargs):
        """
        初始化现代化输入框
        
        Args:
            parent: 父组件
            config_manager: 配置管理器
            placeholder: 占位符文本
            **kwargs: 其他参数
        """
        super().__init__(parent, config_manager)
        
        self.placeholder = placeholder
        self.placeholder_active = False
        
        # 创建输入框
        if BOOTSTRAP_AVAILABLE and self.current_theme not in [Theme.LIGHT, Theme.DARK]:
            self.entry = ttk_bootstrap.Entry(parent, **kwargs)
        else:
            self.entry = ttk.Entry(parent, **kwargs)
        
        # 设置占位符
        if placeholder:
            self._setup_placeholder()
        
        self._apply_theme()
    
    def _setup_placeholder(self) -> None:
        """设置占位符功能"""
        self.entry.insert(0, self.placeholder)
        self.entry.configure(foreground='gray')
        self.placeholder_active = True
        
        self.entry.bind('<FocusIn>', self._on_focus_in)
        self.entry.bind('<FocusOut>', self._on_focus_out)
    
    def _on_focus_in(self, event) -> None:
        """获得焦点时的处理"""
        if self.placeholder_active:
            self.entry.delete(0, tk.END)
            self.entry.configure(foreground=self.colors['entry_fg'])
            self.placeholder_active = False
    
    def _on_focus_out(self, event) -> None:
        """失去焦点时的处理"""
        if not self.entry.get():
            self.entry.insert(0, self.placeholder)
            self.entry.configure(foreground='gray')
            self.placeholder_active = True
    
    def get(self) -> str:
        """获取输入值"""
        if self.placeholder_active:
            return ""
        return self.entry.get()
    
    def set(self, value: str) -> None:
        """设置输入值"""
        if self.placeholder_active:
            self.entry.delete(0, tk.END)
            self.entry.configure(foreground=self.colors['entry_fg'])
            self.placeholder_active = False
        
        self.entry.delete(0, tk.END)
        self.entry.insert(0, value)
    
    def _apply_theme(self) -> None:
        """应用主题"""
        if not BOOTSTRAP_AVAILABLE or self.current_theme in [Theme.LIGHT, Theme.DARK]:
            style = ttk.Style()
            style.configure('Modern.TEntry', 
                          fieldbackground=self.colors['entry_bg'],
                          foreground=self.colors['entry_fg'])
            self.entry.configure(style='Modern.TEntry')
    
    def pack(self, **kwargs) -> None:
        """打包布局"""
        self.entry.pack(**kwargs)
    
    def grid(self, **kwargs) -> None:
        """网格布局"""
        self.entry.grid(**kwargs)


class ModernListbox(BaseWidget):
    """现代化列表框组件"""
    
    def __init__(self, parent, config_manager: ConfigManager, **kwargs):
        """
        初始化现代化列表框
        
        Args:
            parent: 父组件
            config_manager: 配置管理器
            **kwargs: 其他参数
        """
        super().__init__(parent, config_manager)
        
        # 创建框架
        self.frame = ttk.Frame(parent)
        
        # 创建列表框和滚动条
        self.listbox = tk.Listbox(self.frame, **kwargs)
        self.scrollbar = ttk.Scrollbar(self.frame, orient=tk.VERTICAL, command=self.listbox.yview)
        
        # 配置滚动
        self.listbox.configure(yscrollcommand=self.scrollbar.set)
        
        # 布局
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self._apply_theme()
    
    def _apply_theme(self) -> None:
        """应用主题"""
        self.listbox.configure(
            bg=self.colors['bg'],
            fg=self.colors['fg'],
            selectbackground=self.colors['select_bg'],
            selectforeground=self.colors['select_fg']
        )
    
    def insert(self, index, item) -> None:
        """插入项目"""
        self.listbox.insert(index, item)
    
    def delete(self, first, last=None) -> None:
        """删除项目"""
        self.listbox.delete(first, last)
    
    def get(self, first, last=None):
        """获取项目"""
        return self.listbox.get(first, last)
    
    def curselection(self):
        """获取选中项目索引"""
        return self.listbox.curselection()
    
    def selection_get(self):
        """获取选中项目"""
        selection = self.curselection()
        if selection:
            return self.listbox.get(selection[0])
        return None
    
    def clear(self) -> None:
        """清空列表"""
        self.listbox.delete(0, tk.END)
    
    def pack(self, **kwargs) -> None:
        """打包布局"""
        self.frame.pack(**kwargs)
    
    def grid(self, **kwargs) -> None:
        """网格布局"""
        self.frame.grid(**kwargs)


class StatusBar(BaseWidget):
    """状态栏组件"""
    
    def __init__(self, parent, config_manager: ConfigManager):
        """
        初始化状态栏
        
        Args:
            parent: 父组件
            config_manager: 配置管理器
        """
        super().__init__(parent, config_manager)
        
        # 创建状态栏框架
        self.frame = ttk.Frame(parent, relief=tk.SUNKEN, borderwidth=1)
        
        # 状态标签
        self.status_var = tk.StringVar(value="就绪")
        self.status_label = ttk.Label(self.frame, textvariable=self.status_var)
        self.status_label.pack(side=tk.LEFT, padx=5, pady=2)
        
        # 分隔符
        separator = ttk.Separator(self.frame, orient=tk.VERTICAL)
        separator.pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 时间标签
        self.time_var = tk.StringVar()
        self.time_label = ttk.Label(self.frame, textvariable=self.time_var)
        self.time_label.pack(side=tk.RIGHT, padx=5, pady=2)
        
        # 更新时间
        self._update_time()
        
        self._apply_theme()
    
    def _update_time(self) -> None:
        """更新时间显示"""
        from datetime import datetime
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_var.set(current_time)
        
        # 每秒更新一次
        self.frame.after(1000, self._update_time)
    
    def set_status(self, message: str) -> None:
        """设置状态消息"""
        self.status_var.set(message)
    
    def _apply_theme(self) -> None:
        """应用主题"""
        self.frame.configure(style='TFrame')
        self.status_label.configure(style='TLabel')
        self.time_label.configure(style='TLabel')
    
    def pack(self, **kwargs) -> None:
        """打包布局"""
        self.frame.pack(**kwargs)
