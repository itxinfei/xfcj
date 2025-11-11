#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🎯 抽奖系统 - 调试版本
添加调试信息的版本
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import traceback

print("开始导入main模块...")
try:
    import main
    print("main模块导入成功")
except Exception as e:
    print(f"导入main模块时出错: {e}")
    traceback.print_exc()
    sys.exit(1)

print("开始创建抽奖系统实例...")
try:
    app = main.LotterySystem()
    print("抽奖系统实例创建成功")
    
    print("开始运行主循环...")
    app.run()
except Exception as e:
    print(f"运行抽奖系统时出错: {e}")
    traceback.print_exc()
    sys.exit(1)