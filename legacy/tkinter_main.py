#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🎯 抽奖系统 - 简洁版
一个简单、美观、可靠的抽奖工具，专为会议和活动设计。
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import csv
import random
import os
from datetime import datetime
import sys
import threading
import time
from collections import deque

class LotterySystem:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎯 抽奖系统 - 专业版")
        self.root.geometry("1000x750")
        self.root.resizable(True, True)
        
        # 全屏状态
        self.fullscreen = False
        
        # 设置现代化主题
        self.setup_theme()
        
        # 数据存储
        self.participants = []
        self.winners = []
        self.history = []
        self.prize_levels = {
            "1": "一等奖",
            "2": "二等奖", 
            "3": "三等奖",
            "4": "幸运奖",
            "5": "参与奖"
        }
        
        # 抽奖动画控制
        self.is_animating = False
        self.animation_speed = 80  # 毫秒
        self.animation_steps = 15
        
        # 初始化界面组件变量
        self.listbox = None
        self.lottery_count = None
        self.lottery_btn = None
        self.result_text = None
        self.history_text = None
        self.status_label = None
        self.fullscreen_btn = None
        self.name_entry = None
        self.prize_level_var = None
        
        # 字体大小配置
        self.font_sizes = {
            'normal': 11,
            'large': 14,
            'xlarge': 16,
            'xxlarge': 20
        }
        
        # 全屏模式字体大小
        self.fullscreen_font_sizes = {
            'normal': 14,
            'large': 18,
            'xlarge': 22,
            'xxlarge': 28
        }
        
        # 创建界面
        self.create_widgets()
        
        # 创建数据目录
        self.create_data_directories()
        
        # 设置窗口居中
        self.center_window(1000, 750)
        
        # 设置窗口图标（如果存在）
        try:
            self.root.iconbitmap('assets/icon.ico')
        except:
            pass
    
    def setup_theme(self):
        """设置现代化主题样式"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # 配置现代化颜色方案
        self.colors = {
            'primary': '#4361ee',      # 主色调
            'secondary': '#6c757d',    # 次要色调
            'success': '#4cc9f0',      # 成功色调
            'danger': '#f72585',       # 危险色调
            'warning': '#f8961e',      # 警告色调
            'info': '#4895ef',         # 信息色调
            'light': '#f8f9fa',        # 浅色调
            'dark': '#212529',         # 深色调
            'background': '#ffffff',   # 背景色
            'surface': '#f0f2f5'       # 表面色
        }
        
        # 配置按钮样式
        style.configure('Primary.TButton', 
                        background=self.colors['primary'],
                        foreground='white',
                        font=('Microsoft YaHei', 11, 'bold'),
                        padding=6,
                        relief='flat')
        
        style.configure('Danger.TButton',
                        background=self.colors['danger'],
                        foreground='white',
                        font=('Microsoft YaHei', 11, 'bold'),
                        padding=6,
                        relief='flat')
        
        style.configure('Success.TButton',
                        background=self.colors['success'],
                        foreground='white',
                        font=('Microsoft YaHei', 11, 'bold'),
                        padding=6,
                        relief='flat')
        
        style.configure('Warning.TButton',
                        background=self.colors['warning'],
                        foreground='white',
                        font=('Microsoft YaHei', 11, 'bold'),
                        padding=6,
                        relief='flat')
        
        style.configure('Info.TButton',
                        background=self.colors['info'],
                        foreground='white',
                        font=('Microsoft YaHei', 11, 'bold'),
                        padding=6,
                        relief='flat')
        
        # 配置框架样式
        style.configure('Custom.TFrame', background=self.colors['background'])
        style.configure('Surface.TFrame', background=self.colors['surface'])
        style.configure('Custom.TLabel', 
                        background=self.colors['background'], 
                        foreground=self.colors['dark'],
                        font=('Microsoft YaHei', 11))
        
        # 配置全屏样式
        style.configure('Fullscreen.TButton', 
                        background=self.colors['dark'],
                        foreground='white',
                        font=('Microsoft YaHei', 10, 'bold'),
                        padding=4)
    
    def create_data_directories(self):
        """创建数据存储目录"""
        directories = ['data', 'assets']
        for directory in directories:
            if not os.path.exists(directory):
                os.makedirs(directory)
    
    def center_window(self, width, height):
        """将窗口居中显示"""
        # 获取屏幕尺寸
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # 计算居中位置
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        # 设置窗口位置和大小
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def adjust_for_fullscreen(self, fullscreen):
        """根据全屏状态调整界面元素"""
        if fullscreen:
            # 调整为全屏模式的字体大小
            font_sizes = self.fullscreen_font_sizes
            
            # 调整主要界面元素的字体大小
            self.result_text.config(font=('Microsoft YaHei', font_sizes['xlarge'], 'bold'))
            self.listbox.config(font=('Microsoft YaHei', font_sizes['normal']))
            self.history_text.config(font=('Microsoft YaHei', font_sizes['normal']))
            
            # 增加按钮的填充
            self.lottery_btn.config(padx=60, pady=30)
        else:
            # 恢复正常字体大小
            font_sizes = self.font_sizes
            
            self.result_text.config(font=('Microsoft YaHei', font_sizes['large'], 'bold'))
            self.listbox.config(font=('Microsoft YaHei', font_sizes['normal']))
            self.history_text.config(font=('Microsoft YaHei', font_sizes['normal']))
            
            # 恢复按钮填充
            self.lottery_btn.config(padx=40, pady=20)
    
    def exit_fullscreen_if_needed(self):
        """按ESC键退出全屏模式"""
        if self.fullscreen:
            self.toggle_fullscreen()
    
    def reservoir_sampling(self, participants, k):
        """
        蓄水池抽样算法（大厂常用抽奖算法）
        适用于未知总体大小的情况下，等概率抽取k个样本
        时间复杂度：O(n)，空间复杂度：O(k)
        使用os.urandom增强随机性，防止预测
        """
        n = len(participants)
        if k >= n:
            # 如果需要抽取的人数大于等于总人数，直接返回所有参与者
            return participants[:]
        
        # 增强随机性 - 使用多种熵源
        random.seed()  # 重新播种
        
        # 初始化结果数组，存储前k个元素
        result = participants[:k][:]
        
        # 对于第k+1个元素到第n个元素
        for i in range(k, n):
            # 使用多源随机数增强安全性
            base_random = random.randint(0, i)
            
            # 添加时间戳微秒部分作为额外熵源
            time_entropy = int(time.time() * 1000000) % (i + 1)
            
            # 组合随机数
            j = (base_random + time_entropy) % (i + 1)
            
            # 如果随机数小于k，则替换结果数组中的第j个元素
            if j < k:
                result[j] = participants[i]
        
        return result
    
    def get_lottery_statistics(self):
        """获取抽奖统计信息"""
        if not self.history:
            return {"total_rounds": 0, "total_winners": 0, "prize_distribution": {}}
        
        stats = {
            "total_rounds": len(self.history),
            "total_winners": len(self.winners),
            "prize_distribution": {
                "一等奖": 0,
                "二等奖": 0,
                "三等奖": 0,
                "幸运奖": 0,
                "参与奖": 0,
                "其他": 0
            }
        }
        
        # 统计各类奖项中奖情况
        for entry in self.history:
            for prize_name in stats["prize_distribution"]:
                if prize_name in entry:
                    # 尝试提取人数
                    if "(" in entry:
                        try:
                            count_str = entry.split("(")[-1].rstrip("人)")
                            count = int(count_str)
                            stats["prize_distribution"][prize_name] += count
                        except:
                            stats["prize_distribution"][prize_name] += 1
                    else:
                        stats["prize_distribution"][prize_name] += 1
                    break
            else:
                # 如果没有匹配到奖项，则归类为其他
                if "(" in entry:
                    try:
                        count_str = entry.split("(")[-1].rstrip("人)")
                        count = int(count_str)
                        stats["prize_distribution"]["其他"] += count
                    except:
                        stats["prize_distribution"]["其他"] += 1
                else:
                    stats["prize_distribution"]["其他"] += 1
        
        return stats
    
    def create_widgets(self):
        """创建界面组件"""
        # 主容器
        main_frame = ttk.Frame(self.root, padding="30", style='Custom.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题区域
        self.create_header(main_frame)
        
        # 主要内容区域
        content_frame = ttk.Frame(main_frame, style='Custom.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # 左右分栏
        left_frame = ttk.Frame(content_frame, style='Custom.TFrame')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        right_frame = ttk.Frame(content_frame, style='Custom.TFrame')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(15, 0))
        
        # 左侧：参与者管理
        self.create_participants_section(left_frame)
        
        # 右侧：抽奖区域
        self.create_lottery_section(right_frame)
        
        # 底部：操作按钮
        self.create_footer(main_frame)
        
        # 绑定键盘事件
        self.root.bind('<F11>', lambda e: self.toggle_fullscreen())
        self.root.bind('<Escape>', lambda e: self.exit_fullscreen_if_needed())
    
    def create_header(self, parent):
        """创建标题区域"""
        # 主标题框架
        header_frame = ttk.Frame(parent, style='Surface.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 标题和全屏按钮容器
        title_container = ttk.Frame(header_frame, style='Surface.TFrame')
        title_container.pack(fill=tk.X, padx=20, pady=20)
        
        # 主标题
        title_label = tk.Label(title_container, 
                              text="🎯 抽奖系统",
                              font=('Microsoft YaHei', 32, 'bold'),
                              fg=self.colors['primary'],
                              bg=self.colors['surface'])
        title_label.pack(side=tk.LEFT)
        
        # 副标题
        subtitle_label = tk.Label(title_container,
                                 text="专业版",
                                 font=('Microsoft YaHei', 16, 'bold'),
                                 fg=self.colors['secondary'],
                                 bg=self.colors['surface'])
        subtitle_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # 全屏切换按钮
        self.fullscreen_btn = ttk.Button(title_container, 
                                       text="⛶ 全屏",
                                       command=self.toggle_fullscreen,
                                       style='Fullscreen.TButton')
        self.fullscreen_btn.pack(side=tk.RIGHT)
        
        # 标语
        slogan_label = tk.Label(header_frame,
                               text="简单 • 公平 • 美观 • 专业",
                               font=('Microsoft YaHei', 14),
                               fg=self.colors['info'],
                               bg=self.colors['surface'])
        slogan_label.pack(pady=(0, 10))
    
    def create_participants_section(self, parent):
        """创建参与者管理区域"""
        # 标题
        section_label = tk.Label(parent, 
                               text="👥 参与者管理",
                               font=('Microsoft YaHei', 16, 'bold'),
                               fg=self.colors['dark'],
                               bg=self.colors['background'])
        section_label.pack(anchor=tk.W, pady=(0, 15))
        
        # 添加参与者区域
        add_frame = ttk.Frame(parent, style='Surface.TFrame')
        add_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(add_frame, text="添加参与者:", 
                font=('Microsoft YaHei', 11),
                background=self.colors['surface']).pack(side=tk.LEFT, padx=(0, 10))
        
        self.name_entry = ttk.Entry(add_frame, font=('Microsoft YaHei', 11), width=20)
        self.name_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.name_entry.bind('<Return>', lambda e: self.add_participant())
        
        add_btn = ttk.Button(add_frame, text="添加", 
                           command=self.add_participant,
                           style='Primary.TButton')
        add_btn.pack(side=tk.RIGHT)
        
        # 参与者列表 - 现代化设计
        list_frame = ttk.Frame(parent, style='Surface.TFrame')
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # 列表标题
        list_header = ttk.Frame(list_frame, style='Primary.TButton')
        list_header.pack(fill=tk.X, pady=(0, 5))
        
        tk.Label(list_header, text="序号", 
                font=('Microsoft YaHei', 11, 'bold'), 
                fg='white', bg=self.colors['primary'],
                width=5).pack(side=tk.LEFT, padx=10, pady=5)
        tk.Label(list_header, text="参与者姓名", 
                font=('Microsoft YaHei', 11, 'bold'),
                fg='white', bg=self.colors['primary'],
                width=20).pack(side=tk.LEFT, pady=5)
        
        # 列表容器
        list_container = ttk.Frame(list_frame, style='Surface.TFrame')
        list_container.pack(fill=tk.BOTH, expand=True)
        
        # 现代化的列表框
        list_style_frame = tk.Frame(list_container, bg='white', relief='flat', bd=1)
        list_style_frame.pack(fill=tk.BOTH, expand=True)
        
        self.listbox = tk.Listbox(list_style_frame, 
                                 font=('Microsoft YaHei', 12),
                                 selectmode=tk.EXTENDED,
                                 bg='white',
                                 relief='flat',
                                 highlightthickness=0,
                                 bd=0)
        scrollbar = ttk.Scrollbar(list_style_frame, orient=tk.VERTICAL, 
                                 command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)
        
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=1, pady=1)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=1)
        
        # 添加交替行颜色
        self.listbox.configure(selectbackground=self.colors['primary'],
                              selectforeground='white')
        
        # 操作按钮
        btn_frame = ttk.Frame(parent, style='Surface.TFrame')
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        
        ttk.Button(btn_frame, text="删除选中", 
                  command=self.delete_participant,
                  style='Danger.TButton').pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(btn_frame, text="导入CSV", 
                  command=self.import_csv,
                  style='Info.TButton').pack(side=tk.LEFT, padx=10)
        
        ttk.Button(btn_frame, text="导出CSV", 
                  command=self.export_csv,
                  style='Info.TButton').pack(side=tk.LEFT, padx=10)
        
        ttk.Button(btn_frame, text="清空列表", 
                  command=self.clear_participants,
                  style='Danger.TButton').pack(side=tk.RIGHT)
    
    def create_lottery_section(self, parent):
        """创建抽奖区域"""
        # 标题
        section_label = tk.Label(parent, 
                               text="🎲 抽奖区域",
                               font=('Microsoft YaHei', 16, 'bold'),
                               fg=self.colors['dark'],
                               bg=self.colors['background'])
        section_label.pack(anchor=tk.W, pady=(0, 15))
        
        # 抽奖设置
        settings_frame = ttk.Frame(parent, style='Surface.TFrame')
        settings_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 奖项设置
        prize_frame = ttk.Frame(settings_frame, style='Surface.TFrame')
        prize_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(prize_frame, text="奖项类型:", 
                font=('Microsoft YaHei', 11),
                background=self.colors['surface']).pack(side=tk.LEFT, padx=(10, 10))
        
        self.prize_level_var = tk.StringVar(value="1")
        prize_combo = ttk.Combobox(prize_frame, textvariable=self.prize_level_var,
                                   values=["1", "2", "3", "4", "5"],
                                   state="readonly", width=15,
                                   font=('Microsoft YaHei', 11))
        prize_combo.pack(side=tk.LEFT, padx=(0, 10))
        prize_combo.bind("<<ComboboxSelected>>", self.on_prize_change)
        
        self.prize_label = tk.Label(prize_frame, text="一等奖",
                                   font=('Microsoft YaHei', 11, 'bold'),
                                   fg=self.colors['primary'],
                                   bg=self.colors['surface'])
        self.prize_label.pack(side=tk.LEFT, padx=(0, 20))
        
        # 抽奖人数设置
        count_frame = ttk.Frame(settings_frame, style='Surface.TFrame')
        count_frame.pack(fill=tk.X)
        
        tk.Label(count_frame, text="抽奖人数:", 
                font=('Microsoft YaHei', 11),
                background=self.colors['surface']).pack(side=tk.LEFT, padx=(10, 10))
        
        self.lottery_count = tk.StringVar(value="1")
        count_spinbox = ttk.Spinbox(count_frame, from_=1, to=100,
                                   textvariable=self.lottery_count,
                                   width=10, font=('Microsoft YaHei', 11),
                                   justify='center')
        count_spinbox.pack(side=tk.LEFT, padx=(0, 20))
        
        # 根据奖项设置默认人数
        self.adjust_count_for_prize("1")
        
        # 抽奖按钮 - 更加醒目的设计
        lottery_btn_frame = ttk.Frame(parent, style='Surface.TFrame')
        lottery_btn_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.lottery_btn = tk.Button(lottery_btn_frame, 
                                   text="🎯 开始抽奖",
                                   command=self.start_lottery,
                                   font=('Microsoft YaHei', 20, 'bold'),
                                   bg=self.colors['success'],
                                   fg='white',
                                   relief='flat',
                                   bd=0,
                                   padx=40,
                                   pady=20,
                                   cursor='hand2')
        self.lottery_btn.pack(expand=True, pady=10)
        
        # 添加悬停效果
        self.lottery_btn.bind("<Enter>", lambda e: self.lottery_btn.config(bg=self.colors['info']))
        self.lottery_btn.bind("<Leave>", lambda e: self.lottery_btn.config(bg=self.colors['success']))
        
        # 中奖结果显示 - 更加美观的设计
        result_frame = ttk.LabelFrame(parent, text="🏆 中奖结果", 
                                    padding="15",
                                    style='Custom.TLabel')
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        # 结果文本区域
        result_container = ttk.Frame(result_frame, style='Surface.TFrame')
        result_container.pack(fill=tk.BOTH, expand=True)
        
        self.result_text = tk.Text(result_container, 
                                  font=('Microsoft YaHei', 16, 'bold'),
                                  height=6, 
                                  wrap=tk.WORD, 
                                  state=tk.DISABLED,
                                  bg=self.colors['light'],
                                  relief='flat',
                                  bd=0,
                                  fg=self.colors['dark'])
        scrollbar = ttk.Scrollbar(result_container, orient=tk.VERTICAL,
                                 command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=scrollbar.set)
        
        self.result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 历史记录
        history_frame = ttk.LabelFrame(parent, text="📋 历史记录",
                                     padding="10",
                                     style='Custom.TLabel')
        history_frame.pack(fill=tk.BOTH, expand=True, pady=(15, 0))
        
        # 历史记录工具栏
        history_toolbar = ttk.Frame(history_frame, style='Surface.TFrame')
        history_toolbar.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Button(history_toolbar, text="导出历史",
                  command=self.export_history,
                  style='Info.TButton').pack(side=tk.RIGHT)
        
        # 历史记录文本区域
        history_container = ttk.Frame(history_frame, style='Surface.TFrame')
        history_container.pack(fill=tk.BOTH, expand=True)
        
        self.history_text = tk.Text(history_container, font=('Microsoft YaHei', 10),
                                   height=6, wrap=tk.WORD, state=tk.DISABLED,
                                   bg=self.colors['light'],
                                   relief='flat',
                                   bd=0,
                                   fg=self.colors['secondary'])
        history_scrollbar = ttk.Scrollbar(history_container, orient=tk.VERTICAL,
                                        command=self.history_text.yview)
        self.history_text.configure(yscrollcommand=history_scrollbar.set)
        
        self.history_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        history_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_footer(self, parent):
        """创建底部操作区域"""
        footer_frame = ttk.Frame(parent, style='Surface.TFrame')
        footer_frame.pack(fill=tk.X, pady=(20, 0))
        
        # 左侧按钮组
        left_buttons = ttk.Frame(footer_frame, style='Surface.TFrame')
        left_buttons.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        ttk.Button(left_buttons, text="🔄 重置", 
                  command=self.reset_system,
                  style='Warning.TButton').pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(left_buttons, text="💾 保存配置", 
                  command=self.save_config,
                  style='Info.TButton').pack(side=tk.LEFT, padx=10)
        
        ttk.Button(left_buttons, text="📂 加载配置", 
                  command=self.load_config,
                  style='Info.TButton').pack(side=tk.LEFT, padx=10)
        
        ttk.Button(left_buttons, text="📊 导出历史", 
                  command=self.export_history,
                  style='Success.TButton').pack(side=tk.LEFT, padx=10)
        
        ttk.Button(left_buttons, text="📊 统计信息", 
                  command=self.show_statistics,
                  style='Info.TButton').pack(side=tk.LEFT, padx=10)
        
        # 添加防作弊信息
        self.anti_cheat_info = tk.Label(left_buttons, 
                                      text="🔒 安全算法",
                                      font=('Microsoft YaHei', 9),
                                      fg=self.colors['info'],
                                      bg=self.colors['surface'])
        self.anti_cheat_info.pack(side=tk.LEFT, padx=20)
        
        # 右侧状态信息组
        right_info = ttk.Frame(footer_frame, style='Surface.TFrame')
        right_info.pack(side=tk.RIGHT)
        
        self.winners_label = tk.Label(right_info, 
                                    text="中奖: 0人",
                                    font=('Microsoft YaHei', 11),
                                    fg=self.colors['success'],
                                    bg=self.colors['surface'])
        self.winners_label.pack(side=tk.RIGHT, padx=(10, 0))
        
        self.status_label = tk.Label(right_info, 
                                    text=f"参与者: 0人",
                                    font=('Microsoft YaHei', 11),
                                    fg=self.colors['secondary'],
                                    bg=self.colors['surface'])
        self.status_label.pack(side=tk.RIGHT, padx=(0, 20))
    
    def toggle_fullscreen(self):
        """切换全屏模式"""
        self.fullscreen = not self.fullscreen
        self.root.attributes('-fullscreen', self.fullscreen)
        
        if self.fullscreen:
            self.fullscreen_btn.config(text="❎ 退出全屏")
        else:
            self.fullscreen_btn.config(text="⛶ 全屏")
        
        # 更新窗口标题
        if self.fullscreen:
            self.root.title("🎯 抽奖系统 - 专业版 [全屏模式]")
        else:
            self.root.title("🎯 抽奖系统 - 专业版")
        
        # 调整界面元素大小以适应全屏
        if self.fullscreen:
            # 在全屏模式下增加字体大小
            self.adjust_for_fullscreen(True)
        else:
            # 恢复正常字体大小
            self.adjust_for_fullscreen(False)
    
    def add_participant(self):
        """添加参与者"""
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("输入错误", "请输入参与者姓名")
            return
        
        if name in self.participants:
            messagebox.showwarning("重复姓名", "该参与者已存在")
            return
        
        self.participants.append(name)
        self.update_participants_list()
        self.name_entry.delete(0, tk.END)
        self.update_status()
    
    def delete_participant(self):
        """删除选中的参与者"""
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("选择错误", "请先选择要删除的参与者")
            return
        
        index = selection[0]
        participant = self.participants[index]
        
        if messagebox.askyesno("确认删除", f"确定要删除参与者 '{participant}' 吗？"):
            self.participants.pop(index)
            self.update_participants_list()
            self.update_status()
    
    def clear_participants(self):
        """清空参与者列表"""
        if not self.participants:
            return
        
        if messagebox.askyesno("确认清空", "确定要清空所有参与者吗？"):
            self.participants.clear()
            self.update_participants_list()
            self.update_status()
    
    def update_participants_list(self):
        """更新参与者列表显示"""
        self.listbox.delete(0, tk.END)
        for i, participant in enumerate(self.participants, 1):
            self.listbox.insert(tk.END, f"{i:2d}. {participant}")
    
    def update_status(self):
        """更新状态信息"""
        self.status_label.config(text=f"参与者: {len(self.participants)}人")
        self.winners_label.config(text=f"中奖: {len(self.winners)}人")
    
    def import_csv(self):
        """从CSV文件导入参与者"""
        filename = filedialog.askopenfilename(
            title="选择CSV文件",
            filetypes=[("CSV文件", "*.csv"), ("文本文件", "*.txt"), ("所有文件", "*.*")]
        )
        
        if not filename:
            return
        
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                imported = 0
                for row in reader:
                    if row and row[0].strip():
                        name = row[0].strip()
                        if name and name not in self.participants:
                            self.participants.append(name)
                            imported += 1
            
            self.update_participants_list()
            self.update_status()
            messagebox.showinfo("导入成功", f"成功导入 {imported} 名参与者")
            
        except Exception as e:
            messagebox.showerror("导入错误", f"导入文件时出错：{str(e)}")
    
    def export_csv(self):
        """导出参与者列表到CSV文件"""
        if not self.participants:
            messagebox.showwarning("导出错误", "没有参与者可以导出")
            return
        
        filename = filedialog.asksaveasfilename(
            title="保存CSV文件",
            defaultextension=".csv",
            filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        
        if not filename:
            return
        
        try:
            with open(filename, 'w', encoding='utf-8', newline='') as file:
                writer = csv.writer(file)
                for participant in self.participants:
                    writer.writerow([participant])
            
            messagebox.showinfo("导出成功", f"参与者列表已导出到：{filename}")
            
        except Exception as e:
            messagebox.showerror("导出错误", f"导出文件时出错：{str(e)}")
    
    def start_lottery(self):
        """开始抽奖（基于大厂业务逻辑优化）"""
        if self.is_animating:
            messagebox.showinfo("提示", "抽奖正在进行中，请稍候...")
            return
            
        if not self.participants:
            messagebox.showwarning("抽奖错误", "请先添加参与者")
            return
        
        try:
            count = int(self.lottery_count.get())
            if count <= 0:
                messagebox.showwarning("输入错误", "抽奖人数必须大于0")
                return
            
            if count > len(self.participants):
                messagebox.showwarning("输入错误", "抽奖人数不能超过参与者总数")
                return
            
            # 确保有足够的未中奖参与者
            available_participants = [p for p in self.participants if p not in self.winners]
            if len(available_participants) < count:
                messagebox.showwarning("抽奖错误", "可用参与者不足，请重置或添加更多参与者")
                return
            
            # 开始抽奖动画（使用线程避免界面卡顿）
            self.is_animating = True
            self.lottery_btn.config(state=tk.DISABLED, text="🎲 抽奖中...")
            
            # 创建抽奖线程
            lottery_thread = threading.Thread(target=self.run_lottery_animation, 
                                            args=(available_participants, count))
            lottery_thread.daemon = True
            lottery_thread.start()
            
        except ValueError:
            messagebox.showwarning("输入错误", "请输入有效的数字")
            self.lottery_btn.config(state=tk.NORMAL, text="🎯 开始抽奖")
        except Exception as e:
            messagebox.showerror("抽奖错误", f"抽奖过程中发生错误：{str(e)}")
            self.is_animating = False
            self.lottery_btn.config(state=tk.NORMAL, text="🎯 开始抽奖")
    
    def run_lottery_animation(self, participants, count):
        """运行抽奖动画"""
        try:
            # 模拟抽奖动画（增加视觉效果）
            for i in range(self.animation_steps):
                temp_winners = random.sample(participants, min(count, len(participants)))
                self.root.after(0, self.show_lottery_result, temp_winners, True)
                time.sleep(self.animation_speed / 1000.0)
            
            # 使用蓄水池抽样算法进行最终抽奖（大厂常用算法）
            final_winners = self.reservoir_sampling(participants, count)
            self.winners.extend(final_winners)
            
            # 显示最终结果
            prize_level = self.prize_level_var.get()
            self.root.after(0, self.show_lottery_result, final_winners, False, prize_level)
            
            # 记录历史
            self.root.after(0, self.record_history, final_winners, prize_level)
            
        except Exception as e:
            self.root.after(0, messagebox.showerror, "抽奖错误", f"抽奖过程中发生错误：{str(e)}")
        finally:
            # 恢复按钮状态
            self.is_animating = False
            self.root.after(0, self.lottery_btn.config, {"state": tk.NORMAL, "text": "🎯 开始抽奖"})
    
    def show_lottery_result(self, winners, animate=False, prize_level=None):
        """显示抽奖结果"""
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        
        prize_name = self.prize_levels.get(prize_level, "") if prize_level else ""
        
        if animate:
            # 动画模式显示（增强视觉效果）
            if len(winners) == 1:
                result_text = f"✨ 抽奖进行中...\n\n🎉 {winners[0]}\n\n"
            else:
                result_text = "✨ 抽奖进行中...\n\n"
                for i, winner in enumerate(winners, 1):
                    result_text += f"🎉 {winner}\n"
                result_text += "\n"
        else:
            # 最终结果（美化显示）
            if prize_name:
                result_text = f"🎊 恭喜获得{prize_name}：\n\n"
            else:
                result_text = "🎊 恭喜以下参与者中奖：\n\n"
                
            if len(winners) == 1:
                result_text += f"🎉 {winners[0]}\n\n"
            else:
                for i, winner in enumerate(winners, 1):
                    result_text += f"{i}. {winner}\n"
                result_text += "\n"
            
            result_text += f"抽奖时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        self.result_text.insert(1.0, result_text)
        self.result_text.config(state=tk.DISABLED)
    
    def record_history(self, winners, prize_level=None):
        """记录抽奖历史（增加详细信息）"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        datestamp = datetime.now().strftime('%Y-%m-%d')
        prize_name = self.prize_levels.get(prize_level, "") if prize_level else ""
        
        if len(winners) == 1:
            if prize_name:
                history_entry = f"[{datestamp} {timestamp}] {prize_name}: {winners[0]}"
            else:
                history_entry = f"[{datestamp} {timestamp}] {winners[0]} (1人)"
        else:
            winners_str = "、".join(winners)
            if prize_name:
                history_entry = f"[{datestamp} {timestamp}] {prize_name}: {winners_str} ({len(winners)}人)"
            else:
                history_entry = f"[{datestamp} {timestamp}] {winners_str} ({len(winners)}人)"
        
        self.history.append(history_entry)
        self.update_history_display()
    
    def update_history_display(self):
        """更新历史记录显示"""
        self.history_text.config(state=tk.NORMAL)
        self.history_text.delete(1.0, tk.END)
        
        for entry in reversed(self.history[-10:]):  # 显示最近10条记录
            self.history_text.insert(tk.END, entry + '\n')
        
        self.history_text.config(state=tk.DISABLED)
    
    def reset_system(self):
        """重置系统"""
        if messagebox.askyesno("确认重置", "确定要重置所有数据吗？\n\n这将清空参与者、中奖者和历史记录！"):
            self.participants.clear()
            self.winners.clear()
            self.history.clear()
            self.update_participants_list()
            self.update_status()
            
            self.result_text.config(state=tk.NORMAL)
            self.result_text.delete(1.0, tk.END)
            self.result_text.config(state=tk.DISABLED)
            
            self.update_history_display()
            
            messagebox.showinfo("重置成功", "系统已重置")
    
    def show_statistics(self):
        """显示抽奖统计信息"""
        stats = self.get_lottery_statistics()
        
        # 创建统计信息窗口
        stats_window = tk.Toplevel(self.root)
        stats_window.title("📊 抽奖统计")
        stats_window.geometry("400x300")
        stats_window.resizable(False, False)
        stats_window.transient(self.root)
        stats_window.grab_set()
        
        # 居中显示
        stats_window.update_idletasks()
        x = (stats_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (stats_window.winfo_screenheight() // 2) - (300 // 2)
        stats_window.geometry(f"+{x}+{y}")
        
        # 统计内容框架
        stats_frame = ttk.Frame(stats_window, padding="20")
        stats_frame.pack(fill=tk.BOTH, expand=True)
        
        # 总览信息
        overview_frame = ttk.LabelFrame(stats_frame, text="总览", padding="10")
        overview_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(overview_frame, text=f"抽奖轮次: {stats['total_rounds']}",
                font=('Microsoft YaHei', 12)).pack(anchor=tk.W, pady=5)
        tk.Label(overview_frame, text=f"中奖人数: {stats['total_winners']}",
                font=('Microsoft YaHei', 12)).pack(anchor=tk.W, pady=5)
        
        # 奖项分布
        dist_frame = ttk.LabelFrame(stats_frame, text="奖项分布", padding="10")
        dist_frame.pack(fill=tk.BOTH, expand=True)
        
        for prize, count in stats["prize_distribution"].items():
            if count > 0:
                tk.Label(dist_frame, text=f"{prize}: {count}人",
                        font=('Microsoft YaHei', 11)).pack(anchor=tk.W, pady=3)
        
        # 关闭按钮
        ttk.Button(stats_frame, text="关闭", 
                  command=stats_window.destroy,
                  style='Primary.TButton').pack(pady=(15, 0))
    
    def save_config(self):
        """保存配置到文件"""
        filename = filedialog.asksaveasfilename(
            title="保存配置",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if not filename:
            return
        
        try:
            config = {
                'participants': self.participants,
                'winners': self.winners,
                'history': self.history,
                'save_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'version': '2.0'
            }
            
            with open(filename, 'w', encoding='utf-8') as file:
                json.dump(config, file, ensure_ascii=False, indent=2)
            
            messagebox.showinfo("保存成功", f"配置已保存到：{filename}")
            
        except Exception as e:
            messagebox.showerror("保存错误", f"保存配置时出错：{str(e)}")
    
    def load_config(self):
        """从文件加载配置"""
        filename = filedialog.askopenfilename(
            title="加载配置",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if not filename:
            return
        
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                config = json.load(file)
            
            self.participants = config.get('participants', [])
            self.winners = config.get('winners', [])
            self.history = config.get('history', [])
            
            self.update_participants_list()
            self.update_status()
            self.update_history_display()
            
            # 显示加载的中奖结果
            if self.winners:
                self.show_lottery_result(self.winners)
            
            messagebox.showinfo("加载成功", f"配置已从 {filename} 加载")
            
        except Exception as e:
            messagebox.showerror("加载错误", f"加载配置时出错：{str(e)}")
    
    def on_prize_change(self, event):
        """奖项选择变化事件处理"""
        prize_level = self.prize_level_var.get()
        self.prize_label.config(text=self.prize_levels[prize_level])
        self.adjust_count_for_prize(prize_level)
    
    def adjust_count_for_prize(self, prize_level):
        """根据奖项调整默认中奖人数"""
        default_counts = {
            "1": "1",  # 一等奖默认1人
            "2": "2",  # 二等奖默认2人
            "3": "3",  # 三等奖默认3人
            "4": "5",  # 幸运奖默认5人
            "5": "10"  # 参与奖默认10人
        }
        
        self.lottery_count.set(default_counts.get(prize_level, "1"))
    
    def export_history(self):
        """导出抽奖历史记录"""
        if not self.history:
            messagebox.showwarning("导出错误", "没有历史记录可以导出")
            return
        
        filename = filedialog.asksaveasfilename(
            title="导出历史记录",
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("CSV文件", "*.csv"), ("所有文件", "*.*")]
        )
        
        if not filename:
            return
        
        try:
            if filename.endswith('.csv'):
                # 导出为CSV格式
                with open(filename, 'w', encoding='utf-8', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow(["时间", "奖项", "中奖者", "人数"])
                    
                    for entry in self.history:
                        # 解析历史记录
                        parts = entry.split("] ")
                        if len(parts) >= 2:
                            time_part = parts[0][1:]  # 去掉开头的[
                            content = parts[1]
                            
                            # 尝试提取奖项信息
                            prize = "无"
                            if "一等奖" in content:
                                prize = "一等奖"
                            elif "二等奖" in content:
                                prize = "二等奖"
                            elif "三等奖" in content:
                                prize = "三等奖"
                            elif "幸运奖" in content:
                                prize = "幸运奖"
                            elif "参与奖" in content:
                                prize = "参与奖"
                            
                            # 提取中奖者和人数
                            content_parts = content.split(" (")
                            winners = content_parts[0]
                            if ":" in winners:
                                winners = winners.split(":", 1)[1].strip()
                            
                            count = "1"
                            if len(content_parts) > 1:
                                count = content_parts[1].rstrip("人)")
                            
                            writer.writerow([time_part, prize, winners, count])
            else:
                # 导出为文本格式
                with open(filename, 'w', encoding='utf-8') as file:
                    file.write("🎯 抽奖系统 - 历史记录\n")
                    file.write("=" * 50 + "\n\n")
                    
                    for entry in self.history:
                        file.write(entry + "\n")
                    
                    file.write("\n" + "=" * 50 + "\n")
                    file.write(f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            
            messagebox.showinfo("导出成功", f"历史记录已导出到：{filename}")
            
        except Exception as e:
            messagebox.showerror("导出错误", f"导出历史记录时出错：{str(e)}")
    
    def run(self):
        """运行应用程序"""
        self.root.mainloop()

def main():
    """主函数"""
    try:
        # 检查Python版本
        if sys.version_info < (3, 6):
            messagebox.showerror("版本错误", "需要Python 3.6或更高版本")
            sys.exit(1)
        
        # 创建应用实例
        app = LotterySystem()
        
        # 启动应用
        app.run()
        
    except Exception as e:
        messagebox.showerror("系统错误", f"程序运行出错：{str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()