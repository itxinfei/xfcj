"""内容区底图。

一整块底色，加三样东西：顶部偏左的主题色微光（像屏幕边缘漏光）、
细网格、顶沿一条品牌色转信号色的亮线。

颜色从当前主题 token 取，所以明亮 / 朱砂 / 青瓷 / 徽墨 都能套。
只画在 QStackedWidget 自己身上，页面控件叠在上面，
不占布局、不吃鼠标、不影响任何命中测试。
"""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QStackedWidget


def _alpha(color: str, a: int) -> QColor:
    c = QColor(color)
    c.setAlpha(a)
    return c


class TechStack(QStackedWidget):
    GRID = 36

    def paintEvent(self, event):  # noqa: N802 - Qt 命名
        from ..theme_manager import ThemeManager

        theme = ThemeManager.current()
        t = theme.tokens
        dark = theme.on_dark

        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        rect = self.rect()
        p.fillRect(rect, QColor(t["bg_base"]))

        # 微光：深底可以浓一点，浅底必须几乎看不见，否则像脏色块
        glow = QRadialGradient(
            QPointF(rect.width() * 0.28, -rect.height() * 0.16),
            max(1.0, rect.width() * 0.85),
        )
        g = _alpha(t["accent2"], 30 if dark else 9)
        glow.setColorAt(0.0, g)
        mid = QColor(g)
        mid.setAlpha(int(g.alpha() * 0.32))
        glow.setColorAt(0.45, mid)
        glow.setColorAt(1.0, _alpha(t["accent2"], 0))
        p.fillRect(rect, glow)

        grid = _alpha(t["line_hair"], 26 if dark else 13)
        p.setPen(QPen(grid, 1))
        step = self.GRID
        y = step
        while y < rect.height():
            p.drawLine(0, y, rect.width(), y)
            y += step
        x = step
        while x < rect.width():
            p.drawLine(x, 0, x, rect.height())
            x += step

        # 顶沿一线：品牌色 → 信号色 → 收
        line = QLinearGradient(0, 0, max(1, rect.width()), 0)
        line.setColorAt(0.0, _alpha(t["accent"], 0))
        line.setColorAt(0.16, _alpha(t["accent"], 150 if dark else 105))
        line.setColorAt(0.42, _alpha(t["accent2"], 90 if dark else 55))
        line.setColorAt(0.72, _alpha(t["accent2"], 0))
        line.setColorAt(1.0, _alpha(t["accent2"], 0))
        p.fillRect(QRectF(0, 0, rect.width(), 1), line)
        p.end()
