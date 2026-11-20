"""大字号滚动动效。

抽奖中显示一连串名字滚动（快速 → 减速 → 定格）。
结束后发射 finished()，通过 winner_name 属性获取中奖者。
"""
from __future__ import annotations

import random
from typing import List, Optional

from PySide6.QtCore import QRect, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainterPath, QPen, QPainter
from PySide6.QtWidgets import QWidget

from app.ui.stage_skin import StageSkin, resolve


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
        self._skin: StageSkin = resolve("deep")
        self._font_scale: float = 1.0
        self._align = Qt.AlignmentFlag.AlignCenter
        # 每帧只画一个名字，必须整块铺底，否则上一帧的字会留在下面
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)

    def set_skin(
        self,
        skin: StageSkin,
        font_scale: float = 1.0,
        align: str = "center",
    ) -> None:
        """换配色与字号。大屏上的姓名字号就是靠 font_scale 调的。"""
        self._skin = skin
        self._font_scale = max(0.6, min(2.0, font_scale))
        self._align = (
            Qt.AlignmentFlag.AlignLeft
            if align == "left"
            else Qt.AlignmentFlag.AlignCenter
        )
        self.update()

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
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        p.fillRect(self.rect(), QColor(self._skin.bg))

        if not self._display_text:
            return

        skin = self._skin
        w, h = self.width(), self.height()
        font_size = max(12, int(min(w, h) * 0.22 * self._font_scale))
        font = QFont("Microsoft YaHei UI", font_size)
        font.setBold(True)
        p.setFont(font)

        # 中心（就位后再按对齐方式摆）
        cx, cy = w / 2, h / 2
        p.translate(cx, cy)
        p.scale(self._scale, self._scale)
        p.translate(-cx, -cy)

        metrics = p.fontMetrics()
        text_w = metrics.horizontalAdvance(self._display_text)
        if self._align == Qt.AlignmentFlag.AlignLeft:
            # 左边留一屏边距，长名字也不会贴边
            x = max(40, int(w * 0.08))
        else:
            x = (w - text_w) / 2
        baseline = cy + font_size * 0.35

        # 描边用面板色，纯色填充用点缀色 —— 不做渐变，投影上更干净
        path = QPainterPath()
        path.addText(x, baseline, font, self._display_text)
        pen = QPen(QColor(skin.panel))
        pen.setWidth(max(4, int(font_size * 0.06)))
        p.strokePath(path, pen)

        p.fillPath(path, QBrush(QColor(skin.accent)))