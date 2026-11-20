"""会滚动的数字标签。

统计卡上的数字从上一轮的值滚到新值，而不是"啪"一下换掉。
只在数字上做，文本（"活跃 36"这类副标题）保持原样。
"""
from __future__ import annotations

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QLabel

STEP_MS = 16
DURATION_MS = 420


def _ease_out(t: float) -> float:
    """先快后慢，数字到末尾轻轻停住。"""
    return 1.0 - (1.0 - t) ** 3


class CountUpLabel(QLabel):
    def __init__(self, text: str = "", parent=None) -> None:
        super().__init__(text, parent)
        self._timer = QTimer(self)
        self._timer.setInterval(STEP_MS)
        self._timer.timeout.connect(self._step)
        self._from = 0.0
        self._to = 0.0
        self._elapsed = 0
        self._digits = 0
        self._suffix = ""

    def set_count(
        self,
        value: float,
        digits: int = 0,
        suffix: str = "",
        start: float | None = None,
    ) -> None:
        """滚到 value。

        start 不传就从"这个标签上一次的目标值"起，也就是接着上一轮往上走；
        标签刚建出来时上一次就是 0，所以第一次仍然是从 0 滚上去。
        """
        self._digits = digits
        self._suffix = suffix
        to = float(value)
        from_value = self._to if start is None else float(start)
        self._to = to
        self._from = from_value
        # 目标没变就别演一遍，省得反复刷新时数字来回跳
        if abs(self._to - self._from) < 10 ** (-digits) / 2:
            self._timer.stop()
            self.setText(self._render(self._to))
            return
        self._elapsed = 0
        self.setText(self._render(self._from))
        self._timer.start()

    def _render(self, value: float) -> str:
        return f"{value:.{self._digits}f}{self._suffix}"

    def _step(self) -> None:
        self._elapsed += STEP_MS
        t = min(1.0, self._elapsed / DURATION_MS)
        value = self._from + (self._to - self._from) * _ease_out(t)
        self.setText(self._render(value))
        if t >= 1.0:
            self._timer.stop()
            self.setText(self._render(self._to))
