# -*- mode: python ; coding: utf-8 -*-
# 摇光（Alkaid）打包配置
# 打包命令：pyinstaller LuckyDraw.spec
# 产物在 dist/Yaoguang/ 下，目标机器无需安装 Python。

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
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Yaoguang',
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
    icon=None,
)
