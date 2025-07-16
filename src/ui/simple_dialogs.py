"""
简化对话框模块

提供简洁、美观、无BUG的对话框
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
import logging

from ..config import ConfigManager
from ..models import Participant, Prize, PrizeCategory
from ..exceptions import ValidationError


class SimpleDialog:
    """简化对话框基类"""
    
    def __init__(self, parent, title: str = "对话框"):
        self.parent = parent
        self.title = title
        self.result = None
        self.cancelled = True
        self.logger = logging.getLogger(self.__class__.__name__)
        
        # 创建对话框窗口
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("450x400")
        self.window.resizable(False, False)
        
        # 设置模态
        self.window.transient(parent)
        self.window.grab_set()
        
        # 居中显示
        self._center_window()
        
        # 绑定关闭事件
        self.window.protocol("WM_DELETE_WINDOW", self._on_cancel)
    
    def _center_window(self):
        """居中显示窗口"""
        self.window.update_idletasks()
        
        # 获取屏幕尺寸
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        
        # 获取窗口尺寸
        window_width = self.window.winfo_reqwidth()
        window_height = self.window.winfo_reqheight()
        
        # 计算居中位置
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        self.window.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    def show(self):
        """显示对话框并返回结果"""
        self.window.focus_set()
        self.window.wait_window()
        return None if self.cancelled else self.result
    
    def _on_ok(self):
        """确定按钮处理"""
        try:
            if self._validate_and_save():
                self.cancelled = False
                self.window.destroy()
        except ValidationError as e:
            messagebox.showerror("输入错误", str(e))
        except Exception as e:
            messagebox.showerror("错误", f"操作失败: {e}")
    
    def _on_cancel(self):
        """取消按钮处理"""
        self.cancelled = True
        self.window.destroy()
    
    def _validate_and_save(self) -> bool:
        """验证输入并保存结果（子类重写）"""
        return True


class SimpleParticipantDialog(SimpleDialog):
    """简化参与者对话框"""
    
    def __init__(self, parent, participant: Optional[Participant] = None):
        self.participant = participant
        self.is_edit_mode = participant is not None
        
        title = "编辑参与者" if self.is_edit_mode else "添加参与者"
        super().__init__(parent, title)
        
        self._create_widgets()
        
        if self.is_edit_mode:
            self._populate_fields()
    
    def _create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.window, padding="30")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(main_frame, text=self.title, 
                               font=("Microsoft YaHei UI", 16, "bold"))
        title_label.pack(pady=(0, 30))
        
        # 输入区域
        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill=tk.BOTH, expand=True)
        
        # 姓名
        ttk.Label(input_frame, text="姓名 *", font=("Microsoft YaHei UI", 11)).pack(anchor=tk.W, pady=(0, 5))
        self.name_entry = ttk.Entry(input_frame, font=("Microsoft YaHei UI", 11))
        self.name_entry.pack(fill=tk.X, pady=(0, 20))
        
        # 部门
        ttk.Label(input_frame, text="部门", font=("Microsoft YaHei UI", 11)).pack(anchor=tk.W, pady=(0, 5))
        self.department_entry = ttk.Entry(input_frame, font=("Microsoft YaHei UI", 11))
        self.department_entry.pack(fill=tk.X, pady=(0, 20))
        
        # 电话
        ttk.Label(input_frame, text="电话", font=("Microsoft YaHei UI", 11)).pack(anchor=tk.W, pady=(0, 5))
        self.phone_entry = ttk.Entry(input_frame, font=("Microsoft YaHei UI", 11))
        self.phone_entry.pack(fill=tk.X, pady=(0, 20))
        
        # 权重
        ttk.Label(input_frame, text="权重", font=("Microsoft YaHei UI", 11)).pack(anchor=tk.W, pady=(0, 5))
        self.weight_entry = ttk.Entry(input_frame, font=("Microsoft YaHei UI", 11))
        self.weight_entry.pack(fill=tk.X, pady=(0, 30))
        self.weight_entry.insert(0, "1.0")
        
        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        # 按钮
        cancel_btn = ttk.Button(button_frame, text="取消", command=self._on_cancel)
        cancel_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        ok_btn = ttk.Button(button_frame, text="确定", command=self._on_ok)
        ok_btn.pack(side=tk.RIGHT)
        
        # 设置焦点
        self.name_entry.focus_set()
    
    def _populate_fields(self):
        """填充字段数据"""
        if self.participant:
            self.name_entry.insert(0, self.participant.name)
            if self.participant.department:
                self.department_entry.insert(0, self.participant.department)
            if self.participant.phone:
                self.phone_entry.insert(0, self.participant.phone)
            self.weight_entry.delete(0, tk.END)
            self.weight_entry.insert(0, str(self.participant.weight))
    
    def _validate_and_save(self) -> bool:
        """验证输入并保存结果"""
        name = self.name_entry.get().strip()
        if not name:
            raise ValidationError("姓名不能为空")
        
        department = self.department_entry.get().strip() or None
        phone = self.phone_entry.get().strip() or None
        
        # 验证权重
        try:
            weight = float(self.weight_entry.get() or "1.0")
            if weight < 0:
                raise ValidationError("权重不能为负数")
        except ValueError:
            raise ValidationError("权重必须是有效的数字")
        
        # 创建或更新参与者
        if self.is_edit_mode:
            self.participant.name = name
            self.participant.department = department
            self.participant.phone = phone
            self.participant.weight = weight
            self.result = self.participant
        else:
            self.result = Participant(
                name=name,
                department=department,
                phone=phone,
                weight=weight
            )
        
        return True


class SimplePrizeDialog(SimpleDialog):
    """简化奖品对话框"""
    
    def __init__(self, parent, prize: Optional[Prize] = None):
        self.prize = prize
        self.is_edit_mode = prize is not None
        
        title = "编辑奖品" if self.is_edit_mode else "添加奖品"
        super().__init__(parent, title)
        
        self._create_widgets()
        
        if self.is_edit_mode:
            self._populate_fields()
    
    def _create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.window, padding="30")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(main_frame, text=self.title, 
                               font=("Microsoft YaHei UI", 16, "bold"))
        title_label.pack(pady=(0, 30))
        
        # 输入区域
        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill=tk.BOTH, expand=True)
        
        # 奖品名称
        ttk.Label(input_frame, text="奖品名称 *", font=("Microsoft YaHei UI", 11)).pack(anchor=tk.W, pady=(0, 5))
        self.name_entry = ttk.Entry(input_frame, font=("Microsoft YaHei UI", 11))
        self.name_entry.pack(fill=tk.X, pady=(0, 20))
        
        # 奖品类别
        ttk.Label(input_frame, text="奖品类别", font=("Microsoft YaHei UI", 11)).pack(anchor=tk.W, pady=(0, 5))
        self.category_var = tk.StringVar(value="自定义")
        category_combo = ttk.Combobox(input_frame, textvariable=self.category_var,
                                     values=["特等奖", "一等奖", "二等奖", "三等奖", "安慰奖", "自定义"],
                                     state="readonly", font=("Microsoft YaHei UI", 11))
        category_combo.pack(fill=tk.X, pady=(0, 20))
        
        # 数量
        ttk.Label(input_frame, text="数量 *", font=("Microsoft YaHei UI", 11)).pack(anchor=tk.W, pady=(0, 5))
        self.quantity_entry = ttk.Entry(input_frame, font=("Microsoft YaHei UI", 11))
        self.quantity_entry.pack(fill=tk.X, pady=(0, 20))
        self.quantity_entry.insert(0, "1")
        
        # 价值
        ttk.Label(input_frame, text="价值", font=("Microsoft YaHei UI", 11)).pack(anchor=tk.W, pady=(0, 5))
        self.value_entry = ttk.Entry(input_frame, font=("Microsoft YaHei UI", 11))
        self.value_entry.pack(fill=tk.X, pady=(0, 30))
        
        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        # 按钮
        cancel_btn = ttk.Button(button_frame, text="取消", command=self._on_cancel)
        cancel_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        ok_btn = ttk.Button(button_frame, text="确定", command=self._on_ok)
        ok_btn.pack(side=tk.RIGHT)
        
        # 设置焦点
        self.name_entry.focus_set()
    
    def _populate_fields(self):
        """填充字段数据"""
        if self.prize:
            self.name_entry.insert(0, self.prize.name)
            
            # 类别映射
            category_map = {
                PrizeCategory.GRAND: "特等奖",
                PrizeCategory.FIRST: "一等奖",
                PrizeCategory.SECOND: "二等奖", 
                PrizeCategory.THIRD: "三等奖",
                PrizeCategory.CONSOLATION: "安慰奖",
                PrizeCategory.CUSTOM: "自定义"
            }
            self.category_var.set(category_map.get(self.prize.category, "自定义"))
            
            self.quantity_entry.delete(0, tk.END)
            self.quantity_entry.insert(0, str(self.prize.total_quantity))
            
            if self.prize.value:
                self.value_entry.insert(0, str(self.prize.value))
    
    def _validate_and_save(self) -> bool:
        """验证输入并保存结果"""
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
        
        # 类别映射
        category_map = {
            "特等奖": PrizeCategory.GRAND,
            "一等奖": PrizeCategory.FIRST,
            "二等奖": PrizeCategory.SECOND,
            "三等奖": PrizeCategory.THIRD,
            "安慰奖": PrizeCategory.CONSOLATION,
            "自定义": PrizeCategory.CUSTOM
        }
        category = category_map.get(self.category_var.get(), PrizeCategory.CUSTOM)
        
        # 创建或更新奖品
        if self.is_edit_mode:
            self.prize.name = name
            self.prize.category = category
            self.prize.total_quantity = quantity
            self.prize.value = value
            self.result = self.prize
        else:
            self.result = Prize(
                name=name,
                category=category,
                total_quantity=quantity,
                remaining_quantity=quantity,
                value=value
            )
        
        return True
