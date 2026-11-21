"""老虎机动效。

3 列滚轮垂直滚动，最后对齐定格在中奖者。
通过 QTimer 模拟卷轴（位移 + 减速）。
"""
from __future__ import annotations

import random
from typing import List, Optional

from PySide6.QtCore import QRect, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QPainter
from PySide6.QtWidgets import QWidget

from app.ui.stage_paint import paint_backdrop, window_rect_for
from app.ui.stage_skin import StageSkin, resolve


class SlotEffect(QWidget):
    """老虎机：3 列同时滚动，逐列减速定格。"""

    finished = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._candidates: List[str] = []
        self._winners: List[str] = []
        self._col_offsets = [0.0, 0.0, 0.0]  # 每列当前的 y 偏移
        self._col_final: List[float] = [0.0, 0.0, 0.0]  # 最终定格位置
        self._col_running = [True, True, True]
        self._col_speed = [10.0, 10.0, 10.0]  # px per tick
        self._skin: StageSkin = resolve("deep")
        self._font_scale: float = 1.0
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)
        self._total_frames = 200
        self._frame = 0
        self._col_stops = [60, 110, 160]  # 各列停止的帧号（错峰）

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
        ps = list(candidates)
        # 确保每个数据多足够长
        if len(ps) < 30:
            ps = ps * 10
        self._candidates = ps
        self._winners = winners if winners else ["?"]
        self._frame = 0
        self._col_offsets = [0.0, 0.0, 0.0]
        self._col_running = [True, True, True]
        self._col_speed = [10.0, 10.0, 10.0]
        self._col_stops = [self._total_frames - 60, self._total_frames - 30, self._total_frames]
        base = getattr(self, '_base_interval', 20)
        self._timer.setInterval(base)
        self._timer.start()
        self.show()
        self.raise_()

    def set_interval(self, ms: int) -> None:
        """设置老虎机帧间隔（越小越快）。"""
        self._base_interval = ms

    def stop(self) -> None:
        self._timer.stop()
        self.hide()

    def _on_tick(self) -> None:
        self._frame += 1

        for i in range(3):
            if not self._col_running[i]:
                continue
            self._col_offsets[i] += self._col_speed[i]
            # 越接近停止，减速
            remain = self._col_stops[i] - self._frame
            if remain < 30:
                self._col_speed[i] = max(1.0, self._col_speed[i] * 0.92)

            # 到达停止点：定格
            if self._frame >= self._col_stops[i]:
                self._col_running[i] = False
                # 把第 i 列中奖者放到底部窗口
                # 这里简单处理：最终偏移 = winner_idx * cell_h
                if i < len(self._winners):
                    winner = self._winners[i]
                    # 找到 winner 在 candidates 中的索引
                    try:
                        idx = self._candidates.index(winner)
                        cell_h = 100
                        # 让 winner 正好停在窗口中心
                        # 中心 = offset + cell_h*idx；我们想要它落在 h/2
                        target_center = self.height() / 2
                        # offset = target_center - idx*cell_h - cell_h/2
                        self._col_final[i] = target_center - idx * cell_h - cell_h / 2
                    except ValueError:
                        self._col_final[i] = self._col_offsets[i]

        self.update()

        if not any(self._col_running):
            self._timer.stop()
            self.finished.emit()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        skin = self._skin
        paint_backdrop(p, self.rect(), skin, window_rect_for(self))

        w, h = self.width(), self.height()
        cell_h = 100
        cell_w = min(w / 3 - 20, 240)

        # 总居中布局
        total_w = cell_w * 3 + 40
        start_x = (w - total_w) / 2

        for i in range(3):
            cx = start_x + i * (cell_w + 20)
            cy = (h - cell_h) / 2

            # 卷轴外壳
            p.setBrush(QColor(skin.panel))
            p.setPen(QColor(skin.line))
            p.drawRoundedRect(int(cx), int(cy - 20), int(cell_w), int(cell_h + 40), 16, 16)

            # 中线窗口
            p.setBrush(QColor(skin.bg))
            p.setPen(QColor(skin.accent))
            win_y = cy - 8
            p.drawRoundedRect(int(cx + 4), int(win_y), int(cell_w - 8), int(cell_h + 16), 8, 8)

            # 名字列表
            offset = self._col_offsets[i] if self._col_running[i] else self._col_final[i]
            n_items = len(self._candidates)
            visible_start = int(offset // cell_h)
            font = QFont("Microsoft YaHei UI", max(10, int(32 * self._font_scale)))
            font.setBold(True)
            p.setFont(font)

            for j in range(visible_start - 1, visible_start + 4):
                if j < 0 or j >= n_items:
                    continue
                y = cy - (offset - j * cell_h)
                if y < cy - cell_h or y > cy + cell_h:
                    continue
                # 滚轮上下不靠透明度做渐隐 —— 半透明的字在 LED 屏上就是灰的。
                # 只有中线那一格用点缀色，其余用暗一档的实色。
                dist = abs(y - cy - cell_h / 2)
                on_line = dist <= cell_h / 2
                p.setPen(QColor(skin.accent if on_line else skin.muted))
                name = self._candidates[j]
                p.drawText(int(cx), int(y), int(cell_w), int(cell_h),
                           Qt.AlignmentFlag.AlignCenter, name)