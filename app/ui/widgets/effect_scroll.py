"""大字号滚动动效。

抽奖中显示一连串名字滚动（快速 → 减速 → 定格）。
结束后发射 finished()，通过 winner_name 属性获取中奖者。
"""
from __future__ import annotations

import random
from typing import List, Optional

from PySide6.QtCore import QRectF, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from app.ui.stage_paint import paint_backdrop, window_rect_for
from app.ui.stage_skin import StageSkin, resolve


class ScrollEffect(QWidget):
    """大字号滚动 + 减速定格。

    两种节奏：
    - 自动：滚满 total_ticks 自己减速落定（老手感）。
    - 两段式：start(manual=True) 之后一直匀速滚，等 release() 才开始收束。
      现场就是这样用的——主持人喊「停」，操作的人再按一下。
    """

    finished = Signal()

    # 两段式一直没人按，总不能滚到散场。60 秒后自己收。
    MANUAL_GUARD_MS = 60000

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
        # 是否在落定前减速。关掉就是一格一格匀速跳到终点。
        self._decay: bool = True
        self._base_interval: int = 30
        # 每帧只画一个名字，必须整块铺底，否则上一帧的字会留在下面
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)
        # 落定后的收束，单独一个计时器：滚动计时器已经停了
        self._finish_timer = QTimer(self)
        self._finish_timer.timeout.connect(self._on_finish_tick)
        self._done_emitted: bool = False
        self._letter_spacing: float = 0.0
        # true 表示中央这行是"请上台"之类的待抽占位，不是滚动出来的名字
        self._placeholder: bool = False

        # 两段式相关
        self._manual: bool = False
        self._settle_from: Optional[int] = None
        self._span_ticks: int = 50
        self._guard_timer = QTimer(self)
        self._guard_timer.setSingleShot(True)
        self._guard_timer.timeout.connect(self.release)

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

    def set_decay(self, enabled: bool) -> None:
        """落定前是否减速。关掉之后节奏恒速，适合"快出结果"的场子。"""
        self._decay = bool(enabled)

    def show_placeholder(self, text: str) -> None:
        """待抽状态：中央安静地摆一句占位，不做发光和描边。"""
        self._placeholder = True
        self._display_text = text
        self._scale = 1.0
        self.show()
        self.update()

    def start(
        self,
        candidates: List[str],
        winner: str,
        total_ticks: int = 50,
        manual: bool = False,
    ) -> None:
        """开始滚动。

        manual=True 时不设终点，一直滚到有人调 release()。
        终点由喊停的那一刻算起，所以「滚多久」交给现场决定。
        """
        self._placeholder = False
        self._candidates = list(candidates) if candidates else ["·"]
        self._winner = winner
        self._display_text = random.choice(self._candidates)
        self._tick = 0
        self._scale = 1.0
        self._done_emitted = False
        self._total_ticks = max(4, total_ticks)
        self._span_ticks = self._total_ticks
        self._manual = bool(manual)
        self._settle_from = None
        base = getattr(self, '_base_interval', 30)
        self._timer.setInterval(base)
        self._timer.start()
        self._guard_timer.stop()
        if self._manual:
            self._guard_timer.start(self.MANUAL_GUARD_MS)
        self.show()
        self.raise_()

    def release(self) -> bool:
        """喊停。之后进入减速收束，跑完照常发 finished()。

        重复调用、自动模式、还没开始滚，都返回 False，不会重放收束。
        """
        if not self._manual or self._settle_from is not None:
            return False
        if not self._timer.isActive():
            return False
        self._settle_from = self._tick
        tail = max(10, int(self._span_ticks * 0.55))
        self._total_ticks = self._tick + tail
        self._guard_timer.stop()
        return True

    @property
    def is_manual_rolling(self) -> bool:
        """正在两段式滚、还没喊停。大屏靠它决定空格是「停」还是「开始」。"""
        return (
            self._manual
            and self._settle_from is None
            and self._timer.isActive()
        )

    def stop(self) -> None:
        self._guard_timer.stop()
        self._timer.stop()
        self._finish_timer.stop()
        self._manual = False
        self._settle_from = None
        self.hide()

    @property
    def winner_name(self) -> str:
        return self._winner or ""

    def _on_tick(self) -> None:
        self._tick += 1

        # 两段式还没喊停：一直匀速滚，间隔不变，也不推进终点
        if self._manual and self._settle_from is None:
            self._display_text = random.choice(self._candidates)
            self.update()
            return

        # 进度按「喊停那一刻到终点」算，所以收束是从响应的速度重新起步，
        # 不会因为前面滚了两百帧而一秒急刹
        if self._settle_from is None:
            progress = self._tick / self._total_ticks
        else:
            span = max(1, self._total_ticks - self._settle_from)
            progress = (self._tick - self._settle_from) / span

        # 减速（根据基础间隔动态调整上限）
        base = getattr(self, '_base_interval', 30)
        max_interval = base + 520
        ramp = (progress ** 2.5) if self._decay else 0.0
        interval = int(base + (max_interval - base) * ramp)
        self._timer.setInterval(interval)

        if self._tick >= self._total_ticks:
            self._display_text = self._winner or ""
            self._scale = 1.0
            self._timer.stop()
            self._guard_timer.stop()
            # 落定就收束，不再扫光/回弹：掠过字形的那道光是半透明的，
            # 投影上看起来就像字被糊了一道
            self._finish_timer.start(16)
            self.update()
            return

        # 中后段概率性提前显示 winner
        if progress > 0.65 and random.random() < 0.18:
            self._display_text = self._winner or ""
        else:
            self._display_text = random.choice(self._candidates)

        # 字号恒定。上一版让字号一路从 1.03 收到 1.0，
        # 每帧都要按新字号重新排版，投到墙上就是"字在抖"。
        self.update()

    def _on_finish_tick(self) -> None:
        """落定。只发一次结束信号，把下一轮/揭晓交给上层。"""
        self._finish_timer.stop()
        # 计时器被意外重启或重复调用时，不能把下一轮抽奖带起来
        if not self._done_emitted:
            self._done_emitted = True
            self.finished.emit()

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
        """实际绘制用的字号。只由控件尺寸和设置里的字号倍率决定。

        这里不再乘一个随帧变化的缩放系数：字号一变就要重新排版，
        滚动看起来就不是"字在走"而是"字在抖"。
        """
        base = max(12, int(min(w, h) * 0.22 * self._font_scale))
        return max(12, int(round(base * self._scale)))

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

        # 直接交给字体引擎：字形 → 位图，一步成型。
        # 上一版是先 addText 转成路径再描边填充，描边宽度按字号比例算，
        # 字号一大就把窄笔画吃窄，字看着"胖瘦不均、边缘发毛"。
        # 待抽占位用正文色，不用 muted 灰：灰字在深底上远看像没渲染完
        p.setPen(QPen(QColor(skin.fg if self._placeholder else skin.accent)))
        p.drawText(QRectF(0, 0, w, h), Qt.AlignmentFlag.AlignCenter, self._display_text)
