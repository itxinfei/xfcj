"""`python -m app` 入口。

转发到 ``app.main.main``，让三种启动方式等价：
    python -m app
    python -m app.main
    python main.py
"""
from __future__ import annotations

import sys

from app.main import main

if __name__ == "__main__":
    sys.exit(main())
