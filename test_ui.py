#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🎯 抽奖系统 - 界面测试
简单的测试程序来验证UI是否能正常显示
"""

import tkinter as tk
from tkinter import ttk

def test_basic_ui():
    """测试基本UI显示"""
    root = tk.Tk()
    root.title("抽奖系统UI测试")
    root.geometry("800x600")
    
    # 简单标签
    label = tk.Label(root, text="测试界面 - 如果能看到此文本，说明UI正常工作", 
                     font=("Arial", 16))
    label.pack(pady=50)
    
    # 简单按钮
    button = tk.Button(root, text="点击测试", 
                       command=lambda: print("按钮被点击"))
    button.pack(pady=20)
    
    root.mainloop()

if __name__ == "__main__":
    test_basic_ui()