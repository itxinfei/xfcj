#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简单截图测试

直接测试PIL截图功能
"""

import os
import sys
import tkinter as tk
from datetime import datetime
from pathlib import Path

def test_pil_screenshot():
    """测试PIL截图功能"""
    try:
        from PIL import Image, ImageGrab
        print("✅ PIL导入成功")
        
        # 创建测试窗口
        root = tk.Tk()
        root.title("截图测试")
        root.geometry("400x300+200+200")
        root.configure(bg='lightblue')
        
        # 添加测试内容
        label = tk.Label(root, text="🎉 截图测试窗口 🎉", 
                        font=("Arial", 20), 
                        bg='lightblue', fg='darkblue')
        label.pack(expand=True)
        
        # 更新窗口确保显示
        root.update()
        root.lift()  # 置顶
        root.focus_force()  # 获取焦点
        
        print("窗口已创建，等待1秒...")
        root.after(1000)  # 等待1秒
        root.update()
        
        # 获取窗口信息
        x = root.winfo_rootx()
        y = root.winfo_rooty()
        width = root.winfo_width()
        height = root.winfo_height()
        
        print(f"窗口位置: ({x}, {y})")
        print(f"窗口大小: {width} x {height}")
        
        # 截图
        print("开始截图...")
        screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
        print(f"截图完成，大小: {screenshot.size}")
        
        # 保存截图
        screenshots_dir = Path("screenshots")
        screenshots_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"simple_test_{timestamp}.png"
        filepath = screenshots_dir / filename
        
        screenshot.save(filepath, "PNG")
        print(f"截图已保存: {filepath}")
        
        # 检查文件
        if filepath.exists():
            size = filepath.stat().st_size
            print(f"文件大小: {size} 字节")
            
            # 尝试打开文件
            try:
                os.startfile(str(filepath))
                print("已打开截图文件")
            except:
                print("请手动查看截图文件")
            
            return True
        else:
            print("❌ 文件保存失败")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        try:
            root.destroy()
        except:
            pass

def test_fullscreen_screenshot():
    """测试全屏截图"""
    try:
        from PIL import ImageGrab
        print("\n测试全屏截图...")
        
        screenshot = ImageGrab.grab()
        print(f"全屏截图完成，大小: {screenshot.size}")
        
        # 保存
        screenshots_dir = Path("screenshots")
        screenshots_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"fullscreen_test_{timestamp}.png"
        filepath = screenshots_dir / filename
        
        screenshot.save(filepath, "PNG")
        print(f"全屏截图已保存: {filepath}")
        
        if filepath.exists():
            size = filepath.stat().st_size
            print(f"文件大小: {size} 字节")
            return True
        else:
            print("❌ 全屏截图保存失败")
            return False
            
    except Exception as e:
        print(f"❌ 全屏截图失败: {e}")
        return False

def main():
    print("🔍 简单截图功能测试")
    print("=" * 40)
    
    # 检查PIL
    try:
        from PIL import Image, ImageGrab
        print("✅ PIL可用")
    except ImportError:
        print("❌ PIL不可用，请安装: pip install Pillow")
        return
    
    # 测试窗口截图
    print("\n1. 测试窗口截图...")
    if test_pil_screenshot():
        print("✅ 窗口截图测试成功")
    else:
        print("❌ 窗口截图测试失败")
    
    # 测试全屏截图
    print("\n2. 测试全屏截图...")
    if test_fullscreen_screenshot():
        print("✅ 全屏截图测试成功")
    else:
        print("❌ 全屏截图测试失败")
    
    print("\n🎉 测试完成！")
    print("请查看 screenshots 目录中的截图文件")

if __name__ == "__main__":
    main()
