"""大字号滚动动效。

抽奖中显示一连串名字滚动（快速 → 减速 → 定格）。
结束后发射 finished()，通过 winner_name 属性获取中奖者。
"""
from __future__ import annotations

import random
from typing import List, Optional

from PySide6.QtCore import QRect, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QLinearGradient, QPainter
from PySide6.QtWidgets import QWidget


class ScrollEffect(QWidget):
    """大字号滚动 + 减速定格。"""

    finished = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._candidates: List[str] = []
        self._winner: Optional[str] = None
        self._display_text: str = ""
        self._scale: float = 1.0
        self._tick: int = 0
        self._total_ticks: int = 50

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)

    def set_interval(self, ms: int) -> None:
        """设置基础滚动间隔（越小越快）。"""
        self._base_interval = ms

    def start(
        self,
        candidates: List[str],
        winner: str,
        total_ticks: int = 50,
    ) -> None:
        self._candidates = list(candidates) if candidates else ["·"]
        self._winner = winner
        self._display_text = random.choice(self._candidates)
        self._tick = 0
        self._scale = 1.0
        self._total_ticks = total_ticks
        base = getattr(self, '_base_interval', 30)
        self._timer.setInterval(base)
        self._timer.start()
        self.show()
        self.raise_()

    def stop(self) -> None:
        self._timer.stop()
        self.hide()

    @property
    def winner_name(self) -> str:
        return self._winner or ""

    def _on_tick(self) -> None:
        self._tick += 1
        progress = self._tick / self._total_ticks

        # 减速（根据基础间隔动态调整上限）
        base = getattr(self, '_base_interval', 30)
        max_interval = base + 520
        interval = int(base + (max_interval - base) * (progress ** 2.5))
        self._timer.setInterval(interval)

        if self._tick >= self._total_ticks:
            self._display_text = self._winner or ""
            self._scale = 1.0
            self._timer.stop()
            self.update()
            self.finished.emit()
            return

        # 中后段概率性提前显示 winner
        if progress > 0.65 and random.random() < 0.18:
            self._display_text = self._winner or ""
        else:
            self._display_text = random.choice(self._candidates)

        self._scale = 1.0 + 0.05 * (1 - progress)
        self.update()

    def paintEvent(self, event) -> None:
        if not self._display_text:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        w, h = self.width(), self.height()
        font_size = int(min(w, h) * 0.22)
        font = QFont("Microsoft YaHei UI", font_size)
        font.setBold(True)
        p.setFont(font)

        # 金色渐变填充
        grad = QLinearGradient(0, 0, w, h)
        grad.setColorAt(0.0, QColor("#fff5d6"))
        grad.setColorAt(0.5, QColor("#ffd700"))
        grad.setColorAt(1.0, QColor("#ff8c00"))
        p.setPen(QColor("#fff5d6"))

        # 中心
        cx, cy = w / 2, h / 2
        p.translate(cx, cy)
        p.scale(self._scale, self._scale)
        p.translate(-cx, -cy)

        # 文字描边（用 QPainterPath 加粗轮廓）
        from PySide6.QtGui import QPainterPath, QPen
        path = QPainterPath()
        path.addText(cx - font_size * 0.45, cy + font_size * 0.35, font, self._display_text)
        pen = QPen(QColor("#d42424"))
        pen.setWidth(8)
        p.strokePath(path, pen)

        p.fillPath(path, QBrush(grad))
        p.setPen(QColor("#fff"))
        p.drawText(QRect(0, 0, w, h), Qt.AlignmentFlag.AlignCenter, self._display_text)