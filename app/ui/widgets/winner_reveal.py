"""中奖庆祝动画叠加层。

当一轮抽奖结束时，在画布中央展示中奖者名单 + 粒子烟花特效。
通过 opacity 淡入 + scale 弹出动画营造仪式感。
"""
from __future__ import annotations

import random
from typing import List

from PySide6.QtCore import (
    QEasingCurve,
    QPropertyAnimation,
    QRect,
    QRectF,
    Qt,
    QTimer,
    Signal,
)
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget

from app.ui.stage_paint import paint_backdrop, paint_panel_ring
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
        self._opacity: float = 0.0
        self._scale: float = 0.6
        self._age: int = 0
        self._tick_count: int = 0
        # 入场与纸屑的默认值，跟 AnimationSettings 的默认一致；
        # apply_animation 会在大屏套皮肤时用设置覆盖掉。
        self._reveal_mode: str = "fade"
        self._reveal_frames: int = 12
        self._confetti: bool = True
        self._confetti_count: int = 60
        self._skin: StageSkin = resolve("deep")

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)

        # 淡入动画
        self._fade_anim = QPropertyAnimation(self, b"windowOpacity", self)
        self._fade_anim.setDuration(600)
        self._fade_anim.setStartValue(0.0)
        self._fade_anim.setEndValue(1.0)
        self._fade_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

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

    def show_winners(self, winners: List[str]) -> None:
        """展示中奖名单 (names: list of winner names)。"""
        self._winners = list(winners) if winners else ["—"]
        self._particles.clear()
        self._opacity = 0.0
        self._scale = 0.6 if self._reveal_mode != "none" else 1.0
        self._age = 0
        self._tick_count = 0
        self.setGeometry(self.parent().rect())  # type: ignore
        self.show()
        self.raise_()
        # 启动粒子发射器
        self._emit_burst()
        self._timer.start(25)
        # 淡入
        self.setWindowOpacity(0.0)
        self._fade_anim.start()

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

        # 面板入场：按设置里的时长从 0.88 弹到 1.0；设成 none 就直接到位
        self._age += 1
        if self._reveal_mode != "none" and self._age <= self._reveal_frames:
            t = self._age / self._reveal_frames
            # ease-out-back：稍微过冲一点，弹出感
            self._scale = 0.88 + 0.12 * (1 - (1 - t) ** 3)
            self._opacity = min(1.0, t * 1.4)

        # 补烟花：每 1.2 秒一批，别每帧都爆
        if self._age % 48 == 0:
            self._emit_burst()

        self.update()

        # 8 秒后自动结束
        self._tick_count += 1
        if self._tick_count > 320:  # 8s @ 25ms
            self._timer.stop()
            self._tick_count = 0
            self.hide()
            self.finished.emit()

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
        panel_w = min(w * 0.6, 600)
        panel_h = min(120 + len(self._winners) * 56, h * 0.7)

        # 入场缩放：以面板中心为原点
        panel_w *= self._scale
        panel_h *= self._scale
        px = cx - panel_w / 2
        py = cy - panel_h / 2
        panel = QRectF(px, py, panel_w, panel_h)

        p.setOpacity(self._opacity)

        # 背景光晕
        glow = QRadialGradient(cx, cy, panel_w * 0.75)
        accent = QColor(skin.accent)
        accent.setAlpha(34)
        glow.setColorAt(0, accent)
        glow.setColorAt(1, QColor(0, 0, 0, 0))
        p.fillRect(0, 0, w, h, QBrush(glow))

        # 面板底色（先填色，边框交给光晕那层画）
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(QColor(skin.panel)))
        p.drawRoundedRect(panel, 20, 20)

        # 呼吸的边框光
        paint_panel_ring(p, panel, skin, self._age / 40.0, radius=20.0)

        # 标题
        p.setPen(QColor(skin.accent))
        title_font = QFont("Microsoft YaHei UI", int(28 * self._scale), QFont.Weight.Bold)
        p.setFont(title_font)
        p.drawText(
            int(px), int(py + 10), int(panel_w), int(60 * self._scale),
            Qt.AlignmentFlag.AlignCenter, "恭喜中奖",
        )

        # 名单
        p.setPen(QColor(skin.fg))
        name_font = QFont("Microsoft YaHei UI", int(24 * self._scale))
        name_font.setBold(True)
        p.setFont(name_font)
        for i, name in enumerate(self._winners[:8]):
            y = int(py + 80 + i * 50)
            p.drawText(
                int(px), y, int(panel_w), int(46 * self._scale),
                Qt.AlignmentFlag.AlignCenter, name,
            )
        if len(self._winners) > 8:
            p.setPen(QColor(skin.muted))
            small = QFont("Microsoft YaHei UI", int(14 * self._scale))
            p.setFont(small)
            p.drawText(
                int(px), int(py + 80 + 8 * 50), int(panel_w), 30,
                Qt.AlignmentFlag.AlignCenter, f"...共 {len(self._winners)} 人",
            )
        p.setOpacity(1.0)
