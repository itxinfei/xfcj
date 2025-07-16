#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
抽奖系统打包脚本
使用PyInstaller将Python程序打包成exe可执行文件
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def check_pyinstaller():
    """检查PyInstaller是否已安装"""
    try:
        import PyInstaller
        print("✅ PyInstaller已安装")
        return True
    except ImportError:
        print("❌ PyInstaller未安装")
        return False

def install_pyinstaller():
    """安装PyInstaller"""
    print("正在安装PyInstaller...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✅ PyInstaller安装成功")
        return True
    except subprocess.CalledProcessError:
        print("❌ PyInstaller安装失败")
        return False

def create_spec_file():
    """创建PyInstaller配置文件"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('data', 'data'),
        ('app', 'app'),
        ('src', 'src'),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='抽奖系统',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico'  # 如果有图标文件
)
'''
    
    with open('lottery.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    print("✅ 配置文件创建成功")

def build_exe():
    """构建exe文件"""
    print("开始构建exe文件...")
    
    # 构建命令
    cmd = [
        'pyinstaller',
        '--onefile',  # 打包成单个文件
        '--windowed',  # 不显示控制台窗口
        '--name=抽奖系统',  # 指定exe文件名
        '--distpath=dist',  # 输出目录
        '--workpath=build',  # 临时文件目录
        '--clean',  # 清理临时文件
        'main.py'
    ]
    
    # 如果有图标文件，添加图标参数
    if os.path.exists('icon.ico'):
        cmd.extend(['--icon=icon.ico'])
    
    # 添加数据文件
    if os.path.exists('data'):
        cmd.extend(['--add-data', 'data;data'])
    
    try:
        subprocess.check_call(cmd)
        print("✅ exe文件构建成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 构建失败: {e}")
        return False

def create_installer():
    """创建安装包脚本"""
    nsis_script = '''
; 抽奖系统安装脚本
!define APP_NAME "抽奖系统"
!define APP_VERSION "1.0.0"
!define APP_PUBLISHER "您的公司"
!define APP_EXE "抽奖系统.exe"

; 安装程序设置
Name "${APP_NAME}"
OutFile "抽奖系统安装包.exe"
InstallDir "$PROGRAMFILES\\${APP_NAME}"
RequestExecutionLevel admin

; 页面设置
Page directory
Page instfiles

; 安装部分
Section "MainSection" SEC01
    SetOutPath "$INSTDIR"
    File "dist\\${APP_EXE}"
    
    ; 创建开始菜单快捷方式
    CreateDirectory "$SMPROGRAMS\\${APP_NAME}"
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\${APP_NAME}.lnk" "$INSTDIR\\${APP_EXE}"
    CreateShortCut "$SMPROGRAMS\\${APP_NAME}\\卸载.lnk" "$INSTDIR\\uninstall.exe"
    
    ; 创建桌面快捷方式
    CreateShortCut "$DESKTOP\\${APP_NAME}.lnk" "$INSTDIR\\${APP_EXE}"
    
    ; 写入卸载信息
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "DisplayName" "${APP_NAME}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "UninstallString" "$INSTDIR\\uninstall.exe"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "Publisher" "${APP_PUBLISHER}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}" "DisplayVersion" "${APP_VERSION}"
    
    ; 创建卸载程序
    WriteUninstaller "$INSTDIR\\uninstall.exe"
SectionEnd

; 卸载部分
Section "Uninstall"
    Delete "$INSTDIR\\${APP_EXE}"
    Delete "$INSTDIR\\uninstall.exe"
    RMDir "$INSTDIR"
    
    Delete "$SMPROGRAMS\\${APP_NAME}\\${APP_NAME}.lnk"
    Delete "$SMPROGRAMS\\${APP_NAME}\\卸载.lnk"
    RMDir "$SMPROGRAMS\\${APP_NAME}"
    
    Delete "$DESKTOP\\${APP_NAME}.lnk"
    
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APP_NAME}"
SectionEnd
'''
    
    with open('installer.nsi', 'w', encoding='utf-8') as f:
        f.write(nsis_script)
    print("✅ 安装包脚本创建成功")

def clean_build():
    """清理构建文件"""
    dirs_to_clean = ['build', '__pycache__', 'dist']
    files_to_clean = ['*.spec']
    
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"✅ 清理目录: {dir_name}")
    
    import glob
    for pattern in files_to_clean:
        for file_path in glob.glob(pattern):
            os.remove(file_path)
            print(f"✅ 清理文件: {file_path}")

def main():
    """主函数"""
    print("=" * 50)
    print("🎯 抽奖系统打包工具")
    print("=" * 50)
    
    # 检查当前目录
    if not os.path.exists('main.py'):
        print("❌ 错误：未找到main.py文件")
        print("请在项目根目录运行此脚本")
        return
    
    # 检查并安装PyInstaller
    if not check_pyinstaller():
        if not install_pyinstaller():
            print("❌ 无法安装PyInstaller，请手动安装")
            return
    
    # 选择操作
    print("\n请选择操作：")
    print("1. 构建exe文件")
    print("2. 清理构建文件")
    print("3. 创建安装包脚本")
    print("4. 全部执行")
    
    choice = input("\n请输入选择 (1-4): ").strip()
    
    if choice == '1':
        build_exe()
    elif choice == '2':
        clean_build()
    elif choice == '3':
        create_installer()
    elif choice == '4':
        print("\n开始全部构建流程...")
        clean_build()
        if build_exe():
            create_installer()
            print("\n🎉 构建完成！")
            print(f"📁 exe文件位置: {os.path.abspath('dist/抽奖系统.exe')}")
            print("📄 安装包脚本: installer.nsi")
            print("\n💡 提示：")
            print("1. 可以直接运行exe文件")
            print("2. 使用NSIS编译installer.nsi创建安装包")
    else:
        print("❌ 无效选择")

if __name__ == "__main__":
    main()
