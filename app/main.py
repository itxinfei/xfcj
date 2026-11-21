"""心飞抽奖 · 应用入口。

启动流程：
1. QApplication
2. 加载默认主题（亮色）
3. 创建主窗口
4. 进入主循环
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# offscreen 平台用于无图形环境（如远程/CI）；正常运行时由 Qt 自动选择。
if "QT_QPA_PLATFORM" not in os.environ:
    # 如果没有 DISPLAY（Linux），Windows 这里无所谓
    pass

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from app import __version__
from app.context import AppContext
from app.ui.main_window import MainWindow
from app.ui.theme_manager import ThemeManager


def main() -> int:
    app = QApplication(sys.argv)

    # 初始化上下文（仓库 + 默认会话）。品牌名从设置里读，
    # 所以要先起上下文，再设应用名——顺序反了任务栏就永远是默认名。
    AppContext.init()
    AppContext.load_default_session()

    from app.ui import brand

    app.setApplicationName(brand.app_name())
    app.setApplicationVersion(__version__)
    app.setOrganizationName(brand.company())
    app.setWindowIcon(brand.app_icon())

    # 默认字体
    font = QFont("Microsoft YaHei UI", 10)
    app.setFont(font)

    # 加载上次用的主题（读不到就回亮色）
    ThemeManager().apply(app, ThemeManager().load_preference())

    # 主窗口
    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())