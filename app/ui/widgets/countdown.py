"""3-2-1 倒计时 widget。

覆盖在大屏中央区显示数字 + 缩放动画，完成后发射 finished() 信号。
"""
from __future__ import annotations

from PySide6.QtCore import (
    QPoint,
    QPropertyAnimation,
    QRect,
    QEasingCurve,
    Qt,
    QTimer,
    Signal,
)
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget

from app.ui.stage_paint import paint_backdrop, paint_text_glow, window_rect_for
from app.ui.stage_skin import StageSkin, resolve


class CountdownWidget(QWidget):
    """全屏倒计时，显示 3-2-1-0。"""

    finished = Signal()

    def __init__(self, parent: QWidget | None = None, seconds: int = 3) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        # 必须自己填底色：这一层覆盖大屏中央区，每 16ms 重绘一次，
        # 不擦背景就会把上一帧放大版的数字叠在新数字上，
        # 看上去就是一串重影在跳（中奖倒计时那种"数字重复"尤其明显）。
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self._seconds = seconds
        self._current = seconds
        self._opacity = 0.0
        self._scale = 0.5
        self._skin: StageSkin = resolve("deep")

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._update_anim)
        self._anim_timer.start(16)  # 60fps

    def set_skin(self, skin: StageSkin) -> None:
        self._skin = skin
        self.update()

    def set_seconds(self, seconds: int) -> None:
        self._seconds = max(0, int(seconds))

    def start(self) -> None:
        self._current = self._seconds
        self._opacity = 1.0
        self._scale = 0.5
        self._timer.start(1000)
        self.show()
        self.raise_()

    def stop(self) -> None:
        self._timer.stop()
        self.hide()

    def _tick(self) -> None:
        self._current -= 1
        if self._current < 0:
            self._timer.stop()
            self.finished.emit()
            self.hide()
            return
        # 重置动画：弹大再缩回
        self._scale = 2.0
        self._opacity = 1.0

    def _update_anim(self) -> None:
        # 平滑动画
        self._scale = max(0.9, self._scale - 0.05)
        self._opacity = min(1.0, self._opacity + 0.05)
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        # 先铺底，保证这一帧是干净的
        paint_backdrop(p, self.rect(), self._skin, window_rect_for(self))

        if self._current < 0:
            return
        p.setOpacity(self._opacity)

        text = "GO!" if self._current == 0 else str(self._current)
        color = QColor(self._skin.accent)

        # 居中绘制
        w, h = self.width(), self.height()
        font_size = int(min(w, h) * 0.4)
        font = QFont("Microsoft YaHei UI", font_size)
        font.setBold(True)
        p.setFont(font)

        # 缩放
        p.translate(w / 2, h / 2)
        p.scale(self._scale, self._scale)
        p.translate(-w / 2, -h / 2)

        # 数字外发光：跟着 scale 一起呼吸
        path = QPainterPath()
        metrics = p.fontMetrics()
        text_w = metrics.horizontalAdvance(text)
        x = (w - text_w) / 2
        baseline = h / 2 + metrics.ascent() / 2 - metrics.descent() / 2
        path.addText(x, baseline, font, text)
        paint_text_glow(p, path, self._skin.accent, self._glow_width(font_size), strength=0.9)

        # 描一圈细边再把里面填实。原来的 1px 细线画出来的空心字，
        # 投到 LED 墙上只剩一层发灰的轮廓，远看不如图形本身清楚。
        if self._skin.on_dark:
            pen = QPen(QColor(self._skin.panel))
            pen.setWidth(self._outline_width(font_size))
            p.strokePath(path, pen)
        p.fillPath(path, QBrush(color))

    @staticmethod
    def _outline_width(font_size: int) -> int:
        return max(2, int(font_size * 0.025))

    @staticmethod
    def _glow_width(font_size: int) -> int:
        return max(4, int(font_size * 0.05))