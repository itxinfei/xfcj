"""九宫格翻牌动效。

3x3 网格，每格依次翻开（带 scale + opacity 动画），
最终定格在中奖者上。
"""
from __future__ import annotations

import random
from typing import List, Optional, Tuple

from PySide6.QtCore import (
    QEasingCurve,
    QPropertyAnimation,
    QRect,
    Qt,
    QTimer,
    Signal,
)
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import QWidget

from app.ui.stage_paint import paint_backdrop, window_rect_for
from app.ui.stage_skin import StageSkin, resolve


class GridEffect(QWidget):
    """3x3 九宫格翻牌。"""

    finished = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._candidates: List[str] = []
        self._winners: List[str] = []  # 可能多个
        self._tick = 0
        self._total_ticks = 9 * 2  # 每个 cell 翻两次（占位 + 中奖/未中奖）
        self._skin: StageSkin = resolve("deep")
        self._font_scale: float = 1.0
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)

        # 翻牌状态：每个 cell (name, state)
        # state: 'hidden' | 'flipped' | 'winner'
        self._cells: List[Tuple[str, str]] = []

    def set_skin(
        self,
        skin: StageSkin,
        font_scale: float = 1.0,
        align: str = "center",
    ) -> None:
        self._skin = skin
        self._font_scale = max(0.6, min(2.0, font_scale))
        self.update()

    def start(self, candidates: List[str], winners: List[str]) -> None:
        """candidates: 9+ 个候选；winners: 1~9 个中奖者（一般 ≤ 9）。"""
        # 取前 9 个候选
        ps = list(candidates)[:9]
        if len(ps) < 9:
            ps = ps + ["·"] * (9 - len(ps))
        self._candidates = ps
        self._winners = winners
        # 初始化：所有 cell 是 hidden，name 暂时是候选人
        self._cells = [(name, "hidden") for name in ps]
        self._tick = 0
        base = getattr(self, '_base_interval', 150)
        self._timer.setInterval(base)
        self._timer.start()
        self.show()
        self.raise_()

    def set_interval(self, ms: int) -> None:
        """设置每个格子翻牌间隔（越小越快）。"""
        self._base_interval = ms

    def stop(self) -> None:
        self._timer.stop()
        self.hide()

    def _on_tick(self) -> None:
        if self._tick >= 9:
            # 全部翻完了，再翻一次 winner
            self._tick += 1
            # 最终态：标记 winners
            new_cells = []
            for name, state in self._cells:
                if name in self._winners:
                    new_cells.append((name, "winner"))
                else:
                    new_cells.append((name, "flipped"))
            self._cells = new_cells
            self._timer.stop()
            self.update()
            self.finished.emit()
            return

        # 翻第 tick 个
        new_cells = list(self._cells)
        name = new_cells[self._tick][0]
        # 是否中奖
        if name in self._winners:
            new_cells[self._tick] = (name, "winner")
        else:
            new_cells[self._tick] = (name, "flipped")
        self._cells = new_cells
        self._tick += 1
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        skin = self._skin
        paint_backdrop(p, self.rect(), skin, window_rect_for(self))

        w, h = self.width(), self.height()
        gap = 16
        cell_w = (w - gap * 4) / 3
        cell_h = (h - gap * 4) / 3

        for i, (name, state) in enumerate(self._cells):
            row, col = divmod(i, 3)
            x = gap + col * (cell_w + gap)
            y = gap + row * (cell_h + gap)

            if state == "hidden":
                # 未翻：面板底 + 描边 + 问号
                p.setBrush(QColor(skin.panel))
                p.setPen(QColor(skin.line))
                p.drawRoundedRect(int(x), int(y), int(cell_w), int(cell_h), 16, 16)
                font = QFont(
                    "Microsoft YaHei UI",
                    max(10, int(min(cell_w, cell_h) * 0.4 * self._font_scale)),
                )
                font.setBold(True)
                p.setFont(font)
                p.setPen(QColor(skin.muted))
                p.drawText(int(x), int(y), int(cell_w), int(cell_h),
                           Qt.AlignmentFlag.AlignCenter, "?")
            else:
                # 翻开：中奖格用点缀色铺满，其余用面板色
                if state == "winner":
                    fill = QColor(skin.accent)
                    border = QColor(skin.accent)
                    text = QColor(skin.bg)
                else:
                    fill = QColor(skin.panel)
                    border = QColor(skin.line)
                    text = QColor(skin.fg)

                p.setBrush(fill)
                p.setPen(border)
                p.drawRoundedRect(int(x), int(y), int(cell_w), int(cell_h), 16, 16)

                font = QFont(
                    "Microsoft YaHei UI",
                    max(10, int(min(cell_w, cell_h) * 0.35 * self._font_scale)),
                )
                font.setBold(True)
                p.setFont(font)
                p.setPen(text)
                # 格子放不下全名，取首字
                display = name[0] if len(name) > 0 else "·"
                p.drawText(int(x), int(y), int(cell_w), int(cell_h),
                           Qt.AlignmentFlag.AlignCenter, display)