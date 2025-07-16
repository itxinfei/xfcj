#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
截图功能测试脚本

用于测试和调试截图功能是否正常工作
"""

import os
import sys
import tkinter as tk
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, 'src')

def test_dependencies():
    """测试依赖库是否可用"""
    print("🔍 检查截图依赖库...")
    
    # 测试PIL
    try:
        from PIL import Image, ImageGrab, ImageDraw, ImageFont
        print("✅ PIL/Pillow 可用")
        pil_available = True
    except ImportError as e:
        print(f"❌ PIL/Pillow 不可用: {e}")
        pil_available = False
    
    # 测试pyautogui
    try:
        import pyautogui
        print("✅ pyautogui 可用")
        pyautogui_available = True
    except ImportError as e:
        print(f"❌ pyautogui 不可用: {e}")
        pyautogui_available = False
    
    return pil_available, pyautogui_available

def test_screenshot_manager():
    """测试截图管理器"""
    print("\n🔍 测试截图管理器...")
    
    try:
        from utils.screenshot import screenshot_manager
        print("✅ 截图管理器导入成功")
        
        # 检查是否可用
        if screenshot_manager.is_available():
            print("✅ 截图功能可用")
        else:
            print("❌ 截图功能不可用")
            return False
        
        # 检查截图目录
        print(f"📁 截图目录: {screenshot_manager.save_directory}")
        if screenshot_manager.save_directory.exists():
            print("✅ 截图目录存在")
        else:
            print("❌ 截图目录不存在，正在创建...")
            screenshot_manager.save_directory.mkdir(parents=True, exist_ok=True)
            print("✅ 截图目录创建成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 截图管理器测试失败: {e}")
        return False

def test_manual_screenshot():
    """测试手动截图"""
    print("\n🔍 测试手动截图功能...")
    
    try:
        from utils.screenshot import screenshot_manager
        
        # 创建测试窗口
        root = tk.Tk()
        root.title("截图测试窗口")
        root.geometry("400x300+100+100")
        
        # 添加一些内容
        label = tk.Label(root, text="这是一个测试窗口\n用于测试截图功能", 
                        font=("Microsoft YaHei UI", 16), 
                        fg="blue", bg="lightgray")
        label.pack(expand=True)
        
        # 更新窗口
        root.update()
        
        # 截图
        print("📸 正在截图...")
        screenshot_path = screenshot_manager.capture_window(root, "test_screenshot")
        
        if screenshot_path:
            print(f"✅ 截图成功: {screenshot_path}")
            
            # 检查文件是否存在
            if Path(screenshot_path).exists():
                file_size = Path(screenshot_path).stat().st_size
                print(f"📄 文件大小: {file_size} 字节")
                
                # 尝试打开文件
                try:
                    os.startfile(screenshot_path)  # Windows
                    print("🖼️ 已打开截图文件")
                except:
                    print("💡 请手动查看截图文件")
            else:
                print("❌ 截图文件不存在")
        else:
            print("❌ 截图失败")
        
        root.destroy()
        return screenshot_path is not None
        
    except Exception as e:
        print(f"❌ 手动截图测试失败: {e}")
        return False

def test_fullscreen_screenshot():
    """测试全屏截图"""
    print("\n🔍 测试全屏截图功能...")
    
    try:
        from utils.screenshot import screenshot_manager
        
        print("📸 正在全屏截图...")
        screenshot_path = screenshot_manager.capture_fullscreen("test_fullscreen")
        
        if screenshot_path:
            print(f"✅ 全屏截图成功: {screenshot_path}")
            
            # 检查文件是否存在
            if Path(screenshot_path).exists():
                file_size = Path(screenshot_path).stat().st_size
                print(f"📄 文件大小: {file_size} 字节")
            else:
                print("❌ 截图文件不存在")
        else:
            print("❌ 全屏截图失败")
        
        return screenshot_path is not None
        
    except Exception as e:
        print(f"❌ 全屏截图测试失败: {e}")
        return False

def install_missing_dependencies():
    """安装缺失的依赖"""
    print("\n🔧 尝试安装缺失的依赖...")
    
    pil_available, pyautogui_available = test_dependencies()
    
    if not pil_available:
        print("📦 安装 Pillow...")
        try:
            import subprocess
            subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow"])
            print("✅ Pillow 安装成功")
        except Exception as e:
            print(f"❌ Pillow 安装失败: {e}")
    
    if not pyautogui_available:
        print("📦 安装 pyautogui...")
        try:
            import subprocess
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyautogui"])
            print("✅ pyautogui 安装成功")
        except Exception as e:
            print(f"❌ pyautogui 安装失败: {e}")

def main():
    """主测试函数"""
    print("🎯 抽奖系统截图功能测试")
    print("=" * 50)
    
    # 检查依赖
    pil_available, pyautogui_available = test_dependencies()
    
    if not pil_available and not pyautogui_available:
        print("\n❌ 没有可用的截图库，尝试安装...")
        install_missing_dependencies()
        
        # 重新检查
        pil_available, pyautogui_available = test_dependencies()
        
        if not pil_available and not pyautogui_available:
            print("\n❌ 截图功能无法使用，请手动安装 Pillow 或 pyautogui")
            return
    
    # 测试截图管理器
    if not test_screenshot_manager():
        return
    
    # 测试手动截图
    print("\n" + "=" * 50)
    input("按回车键开始测试窗口截图...")
    test_manual_screenshot()
    
    # 测试全屏截图
    print("\n" + "=" * 50)
    input("按回车键开始测试全屏截图...")
    test_fullscreen_screenshot()
    
    print("\n🎉 截图功能测试完成！")
    print("💡 如果截图成功，文件保存在 screenshots 目录中")

if __name__ == "__main__":
    main()
