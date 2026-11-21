"""内容区底图。

就一件事：把内容区刷成当前主题的底色。
不铺网格、不打顶光、不画渐变 —— 页面里已经有卡片和一支品牌红了，
背景再加花样就变成三层东西抢注意力。
只画在 QStackedWidget 自己身上，页面控件叠在上面，
不占布局、不吃鼠标、不影响任何命中测试。
"""
from __future__ import annotations

from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QStackedWidget


class TechStack(QStackedWidget):
    def paintEvent(self, event):  # noqa: N802 - Qt 命名
        from ..theme_manager import ThemeManager

        p = QPainter(self)
        p.fillRect(self.rect(), QColor(ThemeManager.current().tokens["bg_base"]))
        p.end()
