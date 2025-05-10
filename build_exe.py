#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
打包脚本
用于将抽奖应用打包成可执行文件

需要先安装pyinstaller:
pip install pyinstaller
"""
import os
import sys
import shutil
import subprocess

def build_exe():
    """
    构建可执行文件
    """
    print("开始构建抽奖系统可执行文件...")
    
    # 确保assets和data目录存在
    os.makedirs("assets/music", exist_ok=True)
    os.makedirs("assets/images", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    
    # 创建版本信息文件
    with open("version.txt", "w", encoding="utf-8") as f:
        f.write("幸运抽奖系统 v1.0.0\n")
        f.write("构建日期: 2024年7月\n")
    
    # 定义要包含的数据文件
    data_files = [
        ("assets/music", "assets/music"),
        ("assets/images", "assets/images"),
        ("data", "data"),
        ("version.txt", "."),
        ("README.md", "."),
        ("快速启动说明.txt", "."),
        ("LICENSE", ".")
    ]
    
    # 构建命令
    cmd = [
        "pyinstaller",
        "--name=幸运抽奖系统",
        "--windowed",  # GUI模式，不显示控制台
        "--noconfirm",  # 覆盖之前的构建
        "--clean",  # 清理临时文件
        "--icon=assets/images/icon.ico",  # 应用图标
        "--add-data=assets/music;assets/music",
        "--add-data=assets/images;assets/images",
        "--add-data=data;data",
        "--add-data=version.txt;.",
        "--add-data=README.md;.",
        "--add-data=快速启动说明.txt;.",
        "main.py"  # 入口脚本
    ]
    
    # 执行构建命令
    try:
        subprocess.run(cmd, check=True)
        print("构建成功！可执行文件位于 dist/幸运抽奖系统/ 目录下")
    except subprocess.CalledProcessError as e:
        print(f"构建失败: {e}")
        return False
    
    return True

def create_installer():
    """
    创建安装程序（可选功能）
    需要安装NSIS：https://nsis.sourceforge.io/
    """
    print("暂未实现安装程序创建功能")
    # TODO: 实现使用NSIS创建安装程序的功能

if __name__ == "__main__":
    # 检查是否已安装pyinstaller
    try:
        import PyInstaller
        print(f"已安装PyInstaller版本: {PyInstaller.__version__}")
    except ImportError:
        print("错误: 未安装PyInstaller。请先执行: pip install pyinstaller")
        sys.exit(1)
    
    # 构建可执行文件
    if build_exe():
        print("可执行文件构建完成!")
    else:
        print("构建失败，请检查错误信息") 