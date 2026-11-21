"""中奖庆祝动画叠加层。

当一轮抽奖结束时，在画布中央展示中奖者名单 + 粒子烟花特效。
通过 opacity 淡入 + scale 弹出动画营造仪式感。
"""
from __future__ import annotations

import math
import random
from typing import List

from PySide6.QtCore import (
    QRectF,
    Qt,
    QTimer,
    Signal,
)
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from app.ui.stage_paint import paint_backdrop
from app.ui.stage_skin import StageSkin, resolve


# 烟花粒子
class _Particle:
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "color", "size")

    def __init__(self, x: float, y: float, palette: list[str] | None = None) -> None:
        self.x = x
        self.y = y
        angle = random.uniform(0, 6.2832)
        speed = random.uniform(2, 9)
        self.vx = speed * random.uniform(-1, 1)
        self.vy = speed * random.uniform(-1, 1) - 3
        self.max_life = random.randint(30, 80)
        self.life = self.max_life
        self.color = random.choice(palette or ["#FFFFFF"])
        self.size = random.uniform(2, 5)


class WinnerReveal(QWidget):
    """中奖名单展示 + 烟花粒子。"""

    finished = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._winners: List[str] = []
        self._particles: List[_Particle] = []
        self._scale: float = 1.0
        self._age: int = 0
        # 入场与纸屑的默认值，跟 AnimationSettings 的默认一致；
        # apply_animation 会在大屏套皮肤时用设置覆盖掉。
        self._reveal_mode: str = "fade"
        self._reveal_frames: int = 12
        self._confetti: bool = True
        self._confetti_count: int = 60
        self._shake: bool = False
        self._shake_dx: float = 0.0
        self._shake_dy: float = 0.0
        self._skin: StageSkin = resolve("deep")

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)

    def set_skin(self, skin: StageSkin) -> None:
        self._skin = skin
        self.update()

    def apply_animation(self, anim) -> None:
        """把设置页里的入场方式、时长、纸屑数量接过来。

        这四项以前只在设置里躺着，界面根本不读 —— 改完看不出任何变化。
        """
        if anim is None:
            return
        self._reveal_mode = str(getattr(anim, "reveal", "fade") or "fade")
        ms = int(getattr(anim, "reveal_ms", 320) or 0)
        # 一次 tick 25ms，把毫秒折成帧数
        self._reveal_frames = max(1, min(60, round(ms / 25)))
        self._confetti = bool(getattr(anim, "confetti", True))
        self._confetti_count = int(getattr(anim, "confetti_count", 60) or 0)
        self._shake = bool(getattr(anim, "shake_on_reveal", False))

    def show_winners(self, winners: List[str]) -> None:
        """展示中奖名单 (names: list of winner names)。"""
        self._winners = list(winners) if winners else ["—"]
        self._particles.clear()
        self._scale = 0.94 if self._reveal_mode != "none" else 1.0
        self._age = 0
        self._tick_count = 0
        self.setGeometry(self.parent().rect())  # type: ignore
        self.show()
        self.raise_()
        # 启动粒子发射器
        self._emit_burst()
        self._timer.start(25)

    def _emit_burst(self) -> None:
        """从画面中段发射一批烟花。颜色跟着皮肤走，不再固定金色。

        每群 20 颗，群数按设置里的纸屑数量折算；关掉就一颗也不发。
        """
        if not self._confetti or self._confetti_count <= 0:
            return
        if len(self._particles) > 1200:
            return
        w = self.width()
        h = self.height()
        palette = [self._skin.accent, self._skin.fg, self._skin.muted]
        groups = max(1, min(10, round(self._confetti_count / 20)))
        for _ in range(groups):
            cx = random.uniform(w * 0.2, w * 0.8)
            cy = random.uniform(h * 0.5, h * 0.9)
            for _ in range(20):
                self._particles.append(_Particle(cx, cy, palette))

    def _on_tick(self) -> None:
        # 衰减旧粒子
        for p in self._particles:
            p.x += p.vx
            p.y += p.vy
            p.vy += 0.15  # 重力
            p.vx *= 0.98
            p.life -= 1
        self._particles = [p for p in self._particles if p.life > 0]

        # 面板入场：只动外框，不动字。
        # 上一版连字号一起缩，每帧字号都是非整数，字重一路在变，
        # 投到墙上就是"名字在抖、边缘发毛"。
        self._age += 1
        if self._reveal_mode != "none" and self._age <= self._reveal_frames:
            t = self._age / self._reveal_frames
            self._scale = 0.94 + 0.06 * (1 - (1 - t) ** 3)
        else:
            self._scale = 1.0

        # 抖动只发生在入场那几帧，幅度一路衰减到 0，
        # 抖完就稳稳停住——一直抖会让人以为界面坏了。
        if self._shake and self._age <= self._reveal_frames:
            amp = 9.0 * (1 - self._age / max(1, self._reveal_frames))
            self._shake_dx = math.sin(self._age * 2.1) * amp
            self._shake_dy = math.cos(self._age * 1.7) * amp * 0.55
        else:
            self._shake_dx = self._shake_dy = 0.0

        # 补烟花：每 1.2 秒一批，别每帧都爆
        if self._age % 48 == 0:
            self._emit_burst()

        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        skin = self._skin

        w, h = self.width(), self.height()

        # 蒙版跟着皮肤底色走，且必须是不透明的：
        # 留一点透明度就会把底下的大字号名字透出来，看上去像重影。
        paint_backdrop(p, self.rect(), skin)

        # — 烟花粒子 —
        for part in self._particles:
            alpha = max(0, min(255, int(255 * part.life / part.max_life)))
            color = QColor(part.color)
            color.setAlpha(alpha)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            p.drawEllipse(
                int(part.x - part.size / 2),
                int(part.y - part.size / 2),
                int(part.size),
                int(part.size),
            )

        # — 中奖名单面板 —
        cx, cy = w / 2, h / 2
        shown = self._winners[:8]
        row_h = 78
        # 标题 58 + 每行 78 + 底部那行"怎么继续" 40
        hint_h = 40
        content_h = 58 + len(shown) * row_h + (36 if len(self._winners) > 8 else 0) + hint_h
        panel_w = min(w * 0.72, 960)
        # 上下各留 28px 呼吸位，内容多了就往下长，不压字号
        panel_h = min(content_h + 56, h * 0.86)
        px = cx - panel_w / 2
        py = cy - panel_h / 2
        panel = QRectF(px, py, panel_w, panel_h)
        # 内容在面板里垂直居中：只按"标题 + 名字"的实际高度算，
        # 不能拿 py+76 硬顶 —— 人少的时候下面会空出一大块
        top = py + (panel_h - content_h) / 2

        # 面板这一段可以整体位移：抖动只动牌子，不动整屏
        p.save()
        if self._shake_dx or self._shake_dy:
            p.translate(self._shake_dx, self._shake_dy)

        # 面板底色：实色，不留透明度。半透明的牌子会把后面的景透出来，
        # 字看着就脏了。要比皮肤底色再暗一档 —— 跟墙一个色就"没有牌子"，
        # 名字看着像浮在空中的一片字。
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor(skin.bg).darker(135)))
        p.drawRoundedRect(panel, 20, 20)

        # 一圈实色边。半径恒定、不呼吸，边界是硬的
        p.setPen(QPen(QColor(skin.accent), 2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(panel, 20, 20)

        # 入场：一圈实线从内向外绽开，只动框不动字
        if self._scale < 1.0:
            grow = (1.0 - self._scale) * 40
            p.setPen(QPen(QColor(skin.accent), 3))
            p.drawRoundedRect(
                panel.adjusted(-grow, -grow, grow, grow), 20 + grow, 20 + grow
            )

        # 标题
        p.setPen(QColor(skin.accent))
        title_font = QFont("Microsoft YaHei UI")
        title_font.setPointSize(22)
        title_font.setBold(True)
        p.setFont(title_font)
        p.drawText(
            QRectF(px, top, panel_w, 44),
            Qt.AlignmentFlag.AlignCenter, "恭喜中奖",
        )

        # 名单。字号固定，行高固定 —— 名字一多就往下排，不缩字号。
        p.setPen(QColor(skin.fg))
        name_font = QFont("Microsoft YaHei UI")
        name_font.setPointSize(40)
        name_font.setBold(True)
        p.setFont(name_font)
        for i, name in enumerate(shown):
            p.drawText(
                QRectF(px, top + 58 + i * row_h, panel_w, 70),
                Qt.AlignmentFlag.AlignCenter, name,
            )
        if len(self._winners) > 8:
            p.setPen(QColor(skin.muted))
            small = QFont("Microsoft YaHei UI")
            small.setPointSize(15)
            p.setFont(small)
            p.drawText(
                QRectF(px, top + 58 + len(shown) * row_h, panel_w, 34),
                Qt.AlignmentFlag.AlignCenter, f"...共 {len(self._winners)} 人",
            )
        # 底部那行怎么继续：居中，一分灰，不抢名字
        p.setPen(QColor(skin.muted))
        hint_font = QFont("Microsoft YaHei UI")
        hint_font.setPointSize(15)
        p.setFont(hint_font)
        hint_y = top + 58 + len(shown) * row_h + (36 if len(self._winners) > 8 else 0)
        p.drawText(
            QRectF(px, hint_y + 6, panel_w, 30),
            Qt.AlignmentFlag.AlignCenter, "按空格或点一下，继续",
        )
        p.restore()

    # ---------------- 手动继续 ----------------

    def advance(self) -> None:
        """收起面板、通知外面进入下一步。只认手动：空格、回车、点一下。"""
        if not self.isVisible():
            return
        self._timer.stop()
        self._particles.clear()
        self.hide()
        self.finished.emit()

    def mousePressEvent(self, event) -> None:  # noqa: N802 - Qt 命名
        self.advance()
