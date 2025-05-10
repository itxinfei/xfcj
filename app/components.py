"""
UI组件模块
包含自定义对话框和表格等UI组件
"""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Dict, Any, Optional, Callable

# 尝试导入ttkbootstrap
try:
    import ttkbootstrap as ttk
    from ttkbootstrap.constants import *
    BOOTSTRAP_AVAILABLE = True
except ImportError:
    import tkinter.ttk as ttk
    BOOTSTRAP_AVAILABLE = False


class ScrollableFrame(ttk.Frame):
    """可滚动的框架"""
    
    def __init__(self, parent, **kwargs):
        """
        初始化可滚动框架
        
        Args:
            parent: 父窗口
            **kwargs: 传递给Frame的参数
        """
        super().__init__(parent, **kwargs)
        
        # 创建Canvas
        self.canvas = tk.Canvas(self, borderwidth=0, highlightthickness=0)
        
        # 创建滚动条
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        
        # 创建内部框架
        self.inner_frame = ttk.Frame(self.canvas)
        self.inner_frame_id = self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        
        # 配置Canvas
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # 布局
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        
        # 绑定事件
        self.inner_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
    def _on_frame_configure(self, event=None):
        """当内部框架大小改变时调整滚动区域"""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        
    def _on_canvas_configure(self, event=None):
        """当Canvas大小改变时调整内部框架宽度"""
        canvas_width = event.width
        self.canvas.itemconfig(self.inner_frame_id, width=canvas_width)
        
    def _on_mousewheel(self, event=None):
        """鼠标滚轮事件处理"""
        if self.winfo_containing(event.x_root, event.y_root) == self.canvas:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


class DataTable(ttk.Frame):
    """数据表格组件"""
    
    def __init__(self, parent, columns: List[Dict[str, Any]], **kwargs):
        """
        初始化数据表格
        
        Args:
            parent: 父窗口
            columns: 列配置列表，每个元素是一个字典，包含id、text、width等属性
            **kwargs: 传递给Frame的参数
        """
        super().__init__(parent, **kwargs)
        
        # 创建带边框的容器
        if BOOTSTRAP_AVAILABLE:
            self.container = ttk.Frame(self, bootstyle="secondary")
        else:
            self.container = ttk.Frame(self, relief="solid", borderwidth=1)
        self.container.pack(fill="both", expand=True)
        
        # 设置紧凑样式 - 使用全局样式变量而不是局部变量
        style = ttk.Style()
        font_size = 9  # 减小字体
        
        # 创建自定义的表格样式，确保文字清晰可见
        if BOOTSTRAP_AVAILABLE:
            # 为ttkbootstrap创建表格样式
            style.configure(
                "Visible.Treeview",
                rowheight=24,
                font=("Microsoft YaHei UI", font_size),
                background="#2e2e2e",  # 深色背景
                foreground="#ffffff",  # 白色文字
                fieldbackground="#2e2e2e",  # 字段背景为深色
                borderwidth=1
            )
            style.configure(
                "Visible.Treeview.Heading",
                font=("Microsoft YaHei UI", font_size, "bold"),
                background="#3c3c3c",  # 表头背景色
                foreground="#ffffff",  # 白色文字
                borderwidth=1
            )
            # 配置表格选中样式
            style.map(
                "Visible.Treeview",
                background=[('selected', '#4a86e8')],  # 蓝色背景
                foreground=[('selected', '#ffffff')]   # 白色文字
            )
        else:
            # 为标准ttk创建表格样式
            style.configure(
                "Visible.Treeview",
                rowheight=24,
                font=("Microsoft YaHei UI", font_size),
                background="#2e2e2e",  # 深色背景
                foreground="#ffffff",  # 白色文字
                fieldbackground="#2e2e2e",  # 字段背景为深色
                borderwidth=1
            )
            style.configure(
                "Visible.Treeview.Heading",
                font=("Microsoft YaHei UI", font_size, "bold"),
                background="#3c3c3c",  # 表头背景色
                foreground="#ffffff",  # 白色文字
                borderwidth=1
            )
            # 配置表格选中样式
            style.map('Visible.Treeview',
                background=[('selected', '#4a86e8')],  # 蓝色背景
                foreground=[('selected', '#ffffff')]   # 白色文字
            )
        
        # 创建Treeview - 使用我们自定义的可见样式
        self.tree = ttk.Treeview(
            self.container, 
            columns=[col["id"] for col in columns],
            show="headings",
            selectmode="extended",
            style="Visible.Treeview",  # 使用自定义样式
            padding=0
        )
        
        # 配置列
        for col in columns:
            self.tree.heading(col["id"], text=col["text"])
            self.tree.column(
                col["id"], 
                width=col.get("width", 100), 
                minwidth=col.get("minwidth", 50),
                anchor=col.get("anchor", "center")
            )
            
        # 创建滚动条
        self.y_scrollbar = ttk.Scrollbar(self.container, orient="vertical", command=self.tree.yview)
        self.x_scrollbar = ttk.Scrollbar(self.container, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=self.y_scrollbar.set, xscrollcommand=self.x_scrollbar.set)
        
        # 布局
        self.y_scrollbar.pack(side="right", fill="y")
        self.x_scrollbar.pack(side="bottom", fill="x")
        self.tree.pack(side="left", fill="both", expand=True)
        
        # 添加条纹线样式和鼠标悬停效果，使用更清晰可见的颜色
        # 条纹样式
        self.tree.tag_configure('odd_row', background='#3a3a3a', foreground='#ffffff')  # 深灰背景，白色文字
        self.tree.tag_configure('even_row', background='#2e2e2e', foreground='#ffffff')  # 更深灰背景，白色文字
        
        # 鼠标悬停效果
        self.tree.tag_configure('hover', background='#4c4c4c', foreground='#ffffff')  # 亮灰背景，白色文字
        self.tree.bind("<Motion>", self._on_hover)
        
        # 选中样式
        self.tree.tag_configure('selected', background='#4a86e8', foreground='#ffffff')  # 蓝色背景，白色文字
        self.tree.tag_configure('winner', background='#0277bd', foreground='#ffffff')  # 获奖者使用特殊颜色
        
        # 绑定事件
        self.tree.bind("<Double-1>", self._on_double_click)
        
        # 回调函数
        self.on_double_click = None
    
    def _on_hover(self, event):
        """鼠标悬停效果"""
        # 清除之前的悬停样式
        for iid in self.tree.tag_has('hover'):
            tags = list(self.tree.item(iid, "tags"))
            if 'hover' in tags:
                tags.remove('hover')
            self.tree.item(iid, tags=tags)
        
        # 添加新的悬停样式
        item = self.tree.identify_row(event.y)
        if item:
            tags = list(self.tree.item(item, "tags"))
            if 'hover' not in tags:
                tags.append('hover')
            self.tree.item(item, tags=tags)
        
    def _on_double_click(self, event=None):
        """双击事件处理"""
        if self.on_double_click:
            item = self.tree.selection()[0] if self.tree.selection() else None
            if item:
                self.on_double_click(item)
                
    def insert(self, values: List[Any], tags: tuple = None) -> str:
        """
        插入一行数据
        
        Args:
            values: 值列表
            tags: 标签元组
            
        Returns:
            插入项的ID
        """
        # 确保tags参数不为None，如果为None则设置为空元组
        if tags is None:
            tags = ()
            
        # 为插入的行添加条纹样式 (无论是否使用Bootstrap)
        row_count = len(self.tree.get_children())
        if row_count % 2 == 0:
            if isinstance(tags, list):
                tags.append('even_row')
            else:
                tags = ('even_row',) + tags if tags else ('even_row',)
        else:
            if isinstance(tags, list):
                tags.append('odd_row')
            else:
                tags = ('odd_row',) + tags if tags else ('odd_row',)
                    
        return self.tree.insert("", "end", values=values, tags=tags)
        
    def delete(self, item_id: str) -> None:
        """
        删除一行数据
        
        Args:
            item_id: 项ID
        """
        self.tree.delete(item_id)
        
        # 更新条纹样式
        self._update_row_colors()
        
    def clear(self) -> None:
        """清空表格"""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
    def get_selected(self) -> List[str]:
        """
        获取选中项ID列表
        
        Returns:
            选中项ID列表
        """
        return self.tree.selection()
        
    def get_item_values(self, item_id: str) -> List[Any]:
        """
        获取指定项的值
        
        Args:
            item_id: 项ID
            
        Returns:
            值列表
        """
        return self.tree.item(item_id, "values")
        
    def update_item(self, item_id: str, values: List[Any]) -> None:
        """
        更新指定项的值
        
        Args:
            item_id: 项ID
            values: 新值列表
        """
        self.tree.item(item_id, values=values)
        
    def get_all_items(self) -> List[Dict[str, Any]]:
        """
        获取所有项的值
        
        Returns:
            所有项的值列表
        """
        items = []
        for item_id in self.tree.get_children():
            values = self.tree.item(item_id, "values")
            items.append({
                "id": item_id,
                "values": values
            })
        return items
        
    def _update_row_colors(self):
        """更新表格行颜色样式"""
        for i, item_id in enumerate(self.tree.get_children()):
            tags = list(self.tree.item(item_id, "tags"))
            
            # 移除现有的行样式标签
            if 'odd_row' in tags:
                tags.remove('odd_row')
            if 'even_row' in tags:
                tags.remove('even_row')
            
            # 添加新的行样式标签
            if i % 2 == 0:
                tags.append('even_row')
            else:
                tags.append('odd_row')
                
            self.tree.item(item_id, tags=tags)

    def adjust_column_widths(self, max_width=None):
        """
        自动调整列宽以适应内容
        
        Args:
            max_width: 列的最大宽度，默认为None（不限制）
        """
        # 如果表格中没有数据，不做处理
        if not self.tree.get_children():
            return
            
        # 获取所有列标识符
        columns = self.tree.cget("columns")
        
        # 获取每一列的最大内容宽度
        max_widths = {}
        
        # 先考虑列标题的宽度
        for col in columns:
            heading_text = self.tree.heading(col, "text")
            max_widths[col] = len(heading_text) * 10 + 20  # 列标题宽度 + 额外空间
        
        # 遍历所有行和列，找出最大宽度
        for item_id in self.tree.get_children():
            values = self.tree.item(item_id, "values")
            for i, value in enumerate(values):
                if i < len(columns):  # 防止超出列数
                    col = columns[i]
                    # 将值转换为字符串并计算宽度
                    text_width = len(str(value)) * 10 + 20  # 每个字符约10像素 + 额外空间
                    max_widths[col] = max(max_widths[col], text_width)
        
        # 应用最大宽度到每一列
        for col in columns:
            width = max_widths[col]
            # 如果指定了最大宽度，则限制不超过最大宽度
            if max_width and width > max_width:
                width = max_width
                
            # 获取列原本的最小宽度
            min_width = int(self.tree.column(col, "minwidth"))
            
            # 确保不小于最小宽度
            if width < min_width:
                width = min_width
                
            # 设置列宽
            self.tree.column(col, width=width)


class Dialog(tk.Toplevel):
    """对话框基类"""
    
    def __init__(self, parent, title: str, width: int = 480, height: int = 360, modal: bool = True):
        """
        初始化对话框
        
        Args:
            parent: 父窗口
            title: 标题
            width: 宽度
            height: 高度
            modal: 是否为模态对话框
        """
        super().__init__(parent)
        self.title(title)
        self.geometry(f"{width}x{height}")
        self.resizable(True, True)  # 允许调整大小
        
        # 设置模态
        if modal:
            self.transient(parent)
            self.grab_set()
            
        # 居中显示
        self.center_window()
        
        # 创建内容框架
        self.frame = ttk.Frame(self, padding=15)  # 增加内边距
        self.frame.pack(fill="both", expand=True)
        
        # 创建按钮框架
        self.button_frame = ttk.Frame(self.frame)
        self.button_frame.pack(side="bottom", fill="x", pady=(15, 0))  # 增加垂直间距
        
        # 添加确定和取消按钮
        button_padding = 8  # 按钮内边距
        if BOOTSTRAP_AVAILABLE:
            self.ok_button = ttk.Button(
                self.button_frame, 
                text="确定", 
                command=self.on_ok,
                bootstyle="primary",
                padding=button_padding
            )
            self.ok_button.pack(side="right", padx=8)  # 增加水平间距
            
            self.cancel_button = ttk.Button(
                self.button_frame, 
                text="取消", 
                command=self.on_cancel,
                bootstyle="secondary",
                padding=button_padding
            )
            self.cancel_button.pack(side="right", padx=8)  # 增加水平间距
        else:
            self.ok_button = ttk.Button(self.button_frame, text="确定", command=self.on_ok)
            self.ok_button.pack(side="right", padx=8)  # 增加水平间距
            
            self.cancel_button = ttk.Button(self.button_frame, text="取消", command=self.on_cancel)
            self.cancel_button.pack(side="right", padx=8)  # 增加水平间距
        
        # 结果变量
        self.result = None
        
        # 绑定事件
        self.protocol("WM_DELETE_WINDOW", self.on_cancel)
        self.bind("<Escape>", lambda e: self.on_cancel())
        
    def center_window(self) -> None:
        """居中显示窗口"""
        self.update_idletasks()
        
        # 获取父窗口位置和大小
        parent_x = self.master.winfo_rootx()
        parent_y = self.master.winfo_rooty()
        parent_width = self.master.winfo_width()
        parent_height = self.master.winfo_height()
        
        # 计算居中位置
        width = self.winfo_width()
        height = self.winfo_height()
        x = parent_x + (parent_width - width) // 2
        y = parent_y + (parent_height - height) // 2
        
        # 设置位置
        self.geometry(f"+{x}+{y}")
        
    def on_ok(self) -> None:
        """确定按钮事件处理"""
        self.destroy()
        
    def on_cancel(self) -> None:
        """取消按钮事件处理"""
        self.result = None
        self.destroy()
        
    def show(self) -> Any:
        """
        显示对话框并等待结果
        
        Returns:
            对话框结果
        """
        self.wait_window()
        return self.result


class FormDialog(Dialog):
    """表单对话框"""
    
    def __init__(self, parent, title: str, fields: List[Dict[str, Any]], width: int = 550, height: int = 350):
        """
        初始化表单对话框
        
        Args:
            parent: 父窗口
            title: 标题
            fields: 字段配置列表，每个元素是一个字典，包含name、label、type等属性
            width: 宽度
            height: 高度
        """
        super().__init__(parent, title, width, height)
        
        self.fields = fields
        self.field_vars = {}
        self.field_widgets = {}
        
        # 创建表单
        self.create_form()
        
    def create_form(self) -> None:
        """创建表单"""
        # 创建表单框架
        self.form_frame = ttk.Frame(self.frame)
        self.form_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        # 文本字体 - 增大字体
        label_font = ("Microsoft YaHei UI", 11)
        
        # 创建字段
        for i, field in enumerate(self.fields):
            # 创建标签
            label = ttk.Label(self.form_frame, text=field["label"], font=label_font)
            label.grid(row=i, column=0, sticky="w", padx=(15, 20), pady=12)  # 增加间距
            
            # 创建输入控件
            field_type = field.get("type", "entry")
            field_name = field["name"]
            
            if field_type == "entry":
                # 文本输入框
                var = tk.StringVar()
                widget = ttk.Entry(self.form_frame, font=label_font, width=30)  # 增加宽度
                widget.config(textvariable=var)
                
                # 设置默认值
                if "default" in field:
                    var.set(field["default"])
                    
            elif field_type == "combobox":
                # 下拉框
                var = tk.StringVar()
                widget = ttk.Combobox(self.form_frame, textvariable=var, font=label_font, width=28)  # 增加宽度
                widget["values"] = field.get("values", [])
                
                # 设置默认值
                if "default" in field:
                    var.set(field["default"])
                    
            elif field_type == "checkbutton":
                # 复选框
                var = tk.BooleanVar()
                widget = ttk.Checkbutton(self.form_frame, variable=var)
                
                # 设置默认值
                if "default" in field:
                    var.set(field["default"])
                    
            elif field_type == "spinbox":
                # 数字输入框
                var = tk.IntVar()
                widget = ttk.Spinbox(
                    self.form_frame,
                    from_=field.get("from", 0),
                    to=field.get("to", 100),
                    textvariable=var,
                    font=label_font,
                    width=28  # 增加宽度
                )
                
                # 设置默认值
                if "default" in field:
                    var.set(field["default"])
                    
            else:
                # 默认使用文本输入框
                var = tk.StringVar()
                widget = ttk.Entry(self.form_frame, font=label_font, width=30)  # 增加宽度
                widget.config(textvariable=var)
                
            # 布局控件
            widget.grid(row=i, column=1, sticky="ew", padx=15, pady=12)  # 增加间距
            
            # 保存变量和控件
            self.field_vars[field_name] = var
            self.field_widgets[field_name] = widget
            
        # 设置列权重
        self.form_frame.columnconfigure(1, weight=1)
        
    def get_values(self) -> Dict[str, Any]:
        """
        获取表单值
        
        Returns:
            表单值字典
        """
        values = {}
        for field in self.fields:
            name = field["name"]
            if name in self.field_vars:
                values[name] = self.field_vars[name].get()
        return values
        
    def on_ok(self) -> None:
        """确定按钮事件处理"""
        # 验证表单
        if self.validate():
            self.result = self.get_values()
            self.destroy()
            
    def validate(self) -> bool:
        """
        验证表单
        
        Returns:
            是否验证通过
        """
        # 检查必填字段
        for field in self.fields:
            name = field["name"]
            if field.get("required", False):
                value = self.field_vars[name].get()
                if not value:
                    messagebox.showerror("错误", f"{field['label']}不能为空")
                    return False
                    
        return True


class MessageDialog(Dialog):
    """消息对话框"""
    
    def __init__(self, parent, title: str, message: str, width: int = 480, height: int = 260):
        """
        初始化消息对话框
        
        Args:
            parent: 父窗口
            title: 标题
            message: 消息内容
            width: 宽度
            height: 高度
        """
        super().__init__(parent, title, width, height)
        
        # 创建消息标签
        self.message_label = ttk.Label(
            self.frame,
            text=message,
            wraplength=width - 60,  # 留出更多边距
            justify="left",
            font=("Microsoft YaHei UI", 11)  # 增大字体
        )
        self.message_label.pack(fill="both", expand=True, padx=15, pady=15)  # 增加内边距
        
        # 隐藏取消按钮
        self.cancel_button.pack_forget()
        
    def on_ok(self) -> None:
        """确定按钮事件处理"""
        self.result = True
        self.destroy()


class ConfirmDialog(Dialog):
    """确认对话框"""
    
    def __init__(self, parent, title: str, message: str, width: int = 480, height: int = 260):
        """
        初始化确认对话框
        
        Args:
            parent: 父窗口
            title: 标题
            message: 消息内容
            width: 宽度
            height: 高度
        """
        super().__init__(parent, title, width, height)
        
        # 创建消息标签
        self.message_label = ttk.Label(
            self.frame,
            text=message,
            wraplength=width - 60,  # 留出更多边距
            justify="left",
            font=("Microsoft YaHei UI", 11)  # 增大字体
        )
        self.message_label.pack(fill="both", expand=True, padx=15, pady=15)  # 增加内边距
        
    def on_ok(self) -> None:
        """确定按钮事件处理"""
        self.result = True
        self.destroy()
        
    def on_cancel(self) -> None:
        """取消按钮事件处理"""
        self.result = False
        self.destroy() 