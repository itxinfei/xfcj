# -*- mode: python ; coding: utf-8 -*-
# 打包命令：pyinstaller LuckyDraw.spec
# 产物在 dist/ 下，目标机器无需安装 Python。

import os

block_cipher = None

# 以 spec 所在目录为基准，换机器、换路径都能打包
base = os.path.abspath(SPECPATH)

a = Analysis(
    [os.path.join(base, 'app', 'main.py')],
    pathex=[base],
    binaries=[],
    datas=[
        (os.path.join(base, 'app', 'ui', 'themes', '*.qss'), 'app/ui/themes'),
    ],
    hiddenimports=['PySide6.QtCore', 'PySide6.QtGui', 'PySide6.QtWidgets', 'pydantic'],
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
    name='LuckyDraw',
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
