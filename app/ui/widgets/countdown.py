"""3-2-1 倒计时 widget。

覆盖在大屏中央区，每秒换一个数字，最后一下是 GO。
完成后发射 finished()，大屏随即开始滚动抽奖。
"""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from app.ui.stage_paint import paint_backdrop, window_rect_for
from app.ui.stage_skin import StageSkin, resolve


class CountdownWidget(QWidget):
    """大屏倒计时，显示 3-2-1-GO。

    这里刻意不做缩放、不做淡入、不画外发光。上一版是每帧把字放大再缩回、
    再叠一层柔光，投到 LED 屏上边缘全是灰晕，远看就是"忽大忽小的一团光"。
    现场要的是每一帧都看得清的数字。
    """

    finished = Signal()

    def __init__(self, parent: QWidget | None = None, seconds: int = 3) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        # 必须自己填底色：这一层覆盖大屏中央区，不擦背景就会把上一个数字
        # 叠在新数字上，看上去就是一串重影在跳（中奖倒计时那种尤其明显）。
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self._seconds = seconds
        self._current = seconds
        self._skin: StageSkin = resolve("deep")

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

    def set_skin(self, skin: StageSkin) -> None:
        self._skin = skin
        self.update()

    def set_seconds(self, seconds: int) -> None:
        self._seconds = max(0, int(seconds))

    def start(self) -> None:
        self._current = self._seconds
        self._timer.start(1000)
        self.show()
        self.raise_()
        self.update()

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
        self.update()

    def _font_size(self, w: int, h: int) -> int:
        """字号。固定值，不随帧变化 —— 一变字号就要重新排版，看着像在闪。"""
        return max(12, int(min(w, h) * 0.4))

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        # 先铺底，保证这一帧是干净的
        paint_backdrop(p, self.rect(), self._skin, window_rect_for(self))

        if self._current < 0:
            return

        text = "GO!" if self._current == 0 else str(self._current)
        w, h = self.width(), self.height()
        font_size = self._font_size(w, h)
        font = QFont("Microsoft YaHei UI", font_size)
        font.setBold(True)
        p.setFont(font)

        # 直接交给字体引擎画：这条路径是"字形 → 位图"，最干净。
        # 之前走 QPainterPath 描边填充，320 号的描边宽度是按字号比例算的，
        # 窄笔画（比如「1」的竖、GO 的 O 内圈）会被吃成灰边。
        p.setPen(QPen(QColor(self._skin.accent)))
        p.drawText(QRectF(0, 0, w, h), Qt.AlignmentFlag.AlignCenter, text)
