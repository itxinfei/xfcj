#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
带截图测试的启动脚本

在启动抽奖系统前先测试截图功能
"""

import os
import sys
import logging
from pathlib import Path

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def check_screenshot_dependencies():
    """检查截图依赖"""
    print("🔍 检查截图依赖...")
    
    # 检查PIL
    try:
        from PIL import Image, ImageGrab
        print("✅ PIL/Pillow 可用")
        pil_ok = True
    except ImportError as e:
        print(f"❌ PIL/Pillow 不可用: {e}")
        pil_ok = False
    
    # 检查pyautogui
    try:
        import pyautogui
        print("✅ pyautogui 可用")
        pyautogui_ok = True
    except ImportError as e:
        print(f"❌ pyautogui 不可用: {e}")
        pyautogui_ok = False
    
    if not pil_ok and not pyautogui_ok:
        print("\n❌ 截图功能不可用！")
        print("请安装以下依赖之一：")
        print("  pip install Pillow")
        print("  pip install pyautogui")
        return False
    
    return True

def test_screenshot_directory():
    """测试截图目录"""
    print("\n📁 检查截图目录...")
    
    screenshots_dir = Path("screenshots")
    
    if not screenshots_dir.exists():
        print("📁 创建截图目录...")
        screenshots_dir.mkdir(exist_ok=True)
    
    print(f"✅ 截图目录: {screenshots_dir.absolute()}")
    
    # 测试写入权限
    test_file = screenshots_dir / "test_write.txt"
    try:
        test_file.write_text("test")
        test_file.unlink()
        print("✅ 目录写入权限正常")
        return True
    except Exception as e:
        print(f"❌ 目录写入权限异常: {e}")
        return False

def install_dependencies():
    """安装缺失的依赖"""
    print("\n📦 尝试安装截图依赖...")
    
    try:
        import subprocess
        
        # 安装Pillow
        print("安装 Pillow...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow"])
        print("✅ Pillow 安装成功")
        
        return True
    except Exception as e:
        print(f"❌ 依赖安装失败: {e}")
        return False

def main():
    """主函数"""
    print("🎯 抽奖系统截图功能检查")
    print("=" * 50)
    
    # 检查依赖
    if not check_screenshot_dependencies():
        print("\n🔧 尝试自动安装依赖...")
        if not install_dependencies():
            print("\n❌ 无法自动安装依赖，请手动安装")
            input("按回车键继续启动（截图功能将不可用）...")
        else:
            print("\n✅ 依赖安装成功！")
    
    # 检查目录
    if not test_screenshot_directory():
        print("\n❌ 截图目录检查失败")
        input("按回车键继续启动（截图功能可能异常）...")
    
    print("\n🚀 启动抽奖系统...")
    print("=" * 50)
    
    # 启动主程序
    try:
        # 导入并启动主程序
        if os.path.exists("main.py"):
            exec(open("main.py").read())
        else:
            # 尝试新架构
            from src.ui.main_window import MainWindow
            from src.config import ConfigManager
            import tkinter as tk
            
            root = tk.Tk()
            config_manager = ConfigManager()
            app = MainWindow(root, config_manager)
            root.mainloop()
            
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        input("按回车键退出...")

if __name__ == "__main__":
    main()
