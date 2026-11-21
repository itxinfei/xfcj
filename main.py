#!/usr/bin/env python3
"""摇光 · 现场抽奖 · 统一启动入口。

三种方式等价，都启动 PySide6 桌面版：
    python main.py
    python -m app
    python -m app.main

旧的 tkinter 单文件版本保留在 legacy/tkinter_main.py，仅作历史参考。
"""
from __future__ import annotations

import sys

from app.main import main

if __name__ == "__main__":
    sys.exit(main())
