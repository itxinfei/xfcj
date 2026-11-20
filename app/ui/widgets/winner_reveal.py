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
    Qt,
    QTimer,
    Signal,
)
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget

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

    def show_winners(self, winners: List[str]) -> None:
        """展示中奖名单 (names: list of winner names)。"""
        self._winners = list(winners) if winners else ["—"]
        self._particles.clear()
        self._opacity = 0.0
        self._scale = 0.6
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
        """从画面底部发射一批烟花。颜色跟着皮肤走，不再固定金色。"""
        w = self.width()
        h = self.height()
        palette = [self._skin.accent, self._skin.fg, self._skin.muted]
        for _ in range(4):
            cx = random.uniform(w * 0.2, w * 0.8)
            cy = random.uniform(h * 0.5, h * 0.9)
            for _ in range(25):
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

        # 随机补充烟花
        if random.random() < 0.3:
            self._emit_burst()

        self.update()

        # 8 秒后自动结束
        if not hasattr(self, "_tick_count"):
            self._tick_count = 0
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

        # 蒙版跟着皮肤底色走，浅色主题上也压得住后面的名字
        mask = QColor(skin.bg)
        mask.setAlpha(205)
        p.fillRect(0, 0, w, h, QBrush(mask))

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
        px = cx - panel_w / 2
        py = cy - panel_h / 2

        # 背景光晕
        glow = QRadialGradient(cx, cy, panel_w * 0.7)
        accent = QColor(skin.accent)
        accent.setAlpha(30)
        glow.setColorAt(0, accent)
        glow.setColorAt(1, QColor(0, 0, 0, 0))
        p.fillRect(0, 0, w, h, QBrush(glow))

        # 面板底色
        p.setPen(QPen(QColor(skin.accent), 2))
        panel_bg = QColor(skin.panel)
        panel_bg.setAlpha(235)
        p.setBrush(QBrush(panel_bg))
        p.drawRoundedRect(int(px), int(py), int(panel_w), int(panel_h), 20, 20)

        # 标题
        p.setPen(QColor(skin.accent))
        title_font = QFont("Microsoft YaHei UI", 28, QFont.Weight.Bold)
        p.setFont(title_font)
        p.drawText(
            int(px), int(py + 10), int(panel_w), 60,
            Qt.AlignmentFlag.AlignCenter, "恭喜中奖",
        )

        # 名单
        p.setPen(QColor(skin.fg))
        name_font = QFont("Microsoft YaHei UI", 24)
        name_font.setBold(True)
        p.setFont(name_font)
        for i, name in enumerate(self._winners[:8]):
            y = int(py + 80 + i * 50)
            p.drawText(
                int(px), y, int(panel_w), 46,
                Qt.AlignmentFlag.AlignCenter, name,
            )
        if len(self._winners) > 8:
            p.setPen(QColor("rgba(255,255,255,0.5)"))
            small = QFont("Microsoft YaHei UI", 14)
            p.setFont(small)
            p.drawText(
                int(px), int(py + 80 + 8 * 50), int(panel_w), 30,
                Qt.AlignmentFlag.AlignCenter, f"...共 {len(self._winners)} 人",
            )
