# -*- mode: python ; coding: utf-8 -*-
# 心飞抽奖（Xinfei Lottery）打包配置
# 打包命令：pyinstaller XinfeiLottery.spec
# 产物在 dist/XinfeiLottery/ 目录下（exe + 依赖 DLL），目标机器无需安装 Python。
#
# 为什么用目录模式而不是单文件：
# 单文件在每次启动时都要把几十 MB 解包到临时目录，冷启能多出十几秒，
# 而且杀软对「自己解压自己运行」的单文件最敏感。目录模式一次解压到位，
# 之后启动就是直接加载；拷 U 盘时把整个目录一起拷。

import os

block_cipher = None

# 以 spec 所在目录为基准，换机器、换路径都能打包
base = os.path.abspath(SPECPATH)

a = Analysis(
    [os.path.join(base, 'app', 'main.py')],
    pathex=[base],
    binaries=[],
    datas=[
        # QSS 模板与 SVG 图标必须一起进包：下拉箭头、上下键、复选框的勾
        # 都是 QSS 里按 {{theme_dir}} 绝对路径取图，缺一个就露白底。
        (os.path.join(base, 'app', 'ui', 'themes', '*.qss'), 'app/ui/themes'),
        (os.path.join(base, 'app', 'ui', 'themes', '*.svg'), 'app/ui/themes'),
        # 内置品牌图标。用户没在设置里换图时，顶栏、大屏、封面预览都用这张；
        # app.ico 同时被 PyInstaller 用于 exe 图标。
        (os.path.join(base, 'app', 'resources', 'logo.png'), 'app/resources'),
        (os.path.join(base, 'app', 'resources', 'app.ico'), 'app/resources'),
        # Apache-2.0 要求分发时随附许可副本与 NOTICE，装在用户手里也算分发
        (os.path.join(base, 'LICENSE'), '.'),
        (os.path.join(base, 'NOTICE'), '.'),
    ],
    hiddenimports=[
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
        'PySide6.QtSvg',   # 大屏背景与图标走 QSvgRenderer
        'pydantic',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'PyQt5', 'PyQt6', 'tkinter'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='XinfeiLottery',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(base, 'app', 'resources', 'app.ico'),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name='XinfeiLottery',
)
