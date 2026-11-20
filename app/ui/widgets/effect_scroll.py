"""大字号滚动动效。

抽奖中显示一连串名字滚动（快速 → 减速 → 定格）。
结束后发射 finished()，通过 winner_name 属性获取中奖者。
"""
from __future__ import annotations

import random
from typing import List, Optional

from PySide6.QtCore import QRect, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QFont, QPainterPath, QPen, QPainter
from PySide6.QtWidgets import QWidget

from app.ui.stage_paint import paint_backdrop, paint_shine_sweep, paint_text_glow, window_rect_for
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
        # 落定后的收束，单独一个计时器：滚动计时器已经停了
        self._finish_timer = QTimer(self)
        self._finish_timer.timeout.connect(self._on_finish_tick)
        self._shine: float = 0.0
        self._done_emitted: bool = False
        self._letter_spacing: float = 0.0

    def set_skin(
        self,
        skin: StageSkin,
        font_scale: float = 1.0,
        align: str = "center",
        letter_spacing: float = 0.0,
    ) -> None:
        """换配色与字号。大屏上的姓名字号就是靠 font_scale 调的。

        letter_spacing 是字距，单位 em；设置页里那个「字距」就是它。
        三个字的名字拉开一点会显得更从容，五个字的公司名就得收回来。
        """
        self._skin = skin
        self._font_scale = max(0.6, min(2.0, font_scale))
        self._letter_spacing = max(0.0, min(0.5, letter_spacing))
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
        self._shine = 0.0
        self._done_emitted = False
        self._total_ticks = total_ticks
        base = getattr(self, '_base_interval', 30)
        self._timer.setInterval(base)
        self._timer.start()
        self.show()
        self.raise_()

    def stop(self) -> None:
        self._timer.stop()
        self._finish_timer.stop()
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
            self._shine = 0.0
            # 落定后扫一道光，再定格
            self._finish_timer.start(16)
            self.update()
            return

        # 中后段概率性提前显示 winner
        if progress > 0.65 and random.random() < 0.18:
            self._display_text = self._winner or ""
        else:
            self._display_text = random.choice(self._candidates)

        # 越到后面越稳，末段带一点回弹
        self._scale = 1.0 + 0.05 * (1 - progress)
        self.update()

    def _on_finish_tick(self) -> None:
        """落定后的掠光与收束。"""
        self._shine += 0.05
        if self._shine >= 1.0:
            self._shine = 1.0
            self._finish_timer.stop()
            # 只发一次：计时器被意外重启或重复调用时，不能把下一轮抽奖带起来
            if not self._done_emitted:
                self._done_emitted = True
                self.finished.emit()
        else:
            self.update()

    def _name_font(self, font_size: int) -> QFont:
        """姓名字体。字距单拎出来，方便测试直接验它的效果。"""
        font = QFont("Microsoft YaHei UI", font_size)
        font.setBold(True)
        if self._letter_spacing > 0:
            font.setLetterSpacing(
                QFont.SpacingType.AbsoluteSpacing,
                font_size * self._letter_spacing,
            )
        return font

    def _font_size(self, w: int, h: int) -> int:
        """实际绘制用的字号。

        缩放是折进字号里的：先算出缩放后的字号再光栅化，
        而不是把已经画好的字用坐标系放大 —— 后者每一帧都在做插值，字边发灰。
        """
        base = max(12, int(min(w, h) * 0.22 * self._font_scale))
        return max(12, int(round(base * self._scale)))

    @staticmethod
    def _outline_width(font_size: int) -> int:
        """深色描边宽度。超过字号的 3% 就会把笔画吃窄，大字会变成空心描边字。"""
        return max(2, int(font_size * 0.025))

    @staticmethod
    def _glow_width(font_size: int) -> int:
        return max(3, int(font_size * 0.045))

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        paint_backdrop(p, self.rect(), self._skin, window_rect_for(self))

        if not self._display_text:
            return

        skin = self._skin
        w, h = self.width(), self.height()
        font_size = self._font_size(w, h)
        font = self._name_font(font_size)
        p.setFont(font)

        # 中心（就位后再按对齐方式摆）
        cy = h / 2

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

        # 外发光只给深底：白底上红色柔光会糊成一圈粉边，看着像没擦干净。
        # 落定后最亮，滚动时收着，避免一路都在闪。
        if skin.on_dark:
            glow_strength = 0.35 + 0.65 * self._shine
            paint_text_glow(p, path, skin.accent, self._glow_width(font_size), glow_strength)

        # 深底上描一圈底色边，把字从背景里剥出来；
        # 浅底描白边等于把字描糊，直接不描。
        if skin.on_dark:
            pen = QPen(QColor(skin.panel))
            pen.setWidth(self._outline_width(font_size))
            p.strokePath(path, pen)

        p.fillPath(path, QBrush(QColor(skin.accent)))

        # 落定那一刻扫一道斜光
        if self._shine > 0:
            text_rect = QRectF(x - text_w * 0.05, baseline - font_size * 0.95,
                               text_w * 1.1, font_size * 1.25)
            paint_shine_sweep(p, text_rect, skin, self._shine)