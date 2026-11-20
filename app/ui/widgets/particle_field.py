"""粒子背景。

向上飘的金色光点 + 周期性烟花爆发。
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import List

from PySide6.QtCore import QRect, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from app.ui.stage_paint import paint_backdrop
from app.ui.stage_skin import StageSkin, resolve


@dataclass
class Particle:
    x: float
    y: float
    vy: float          # vertical velocity
    vx: float          # horizontal velocity
    life: float        # 1.0 → 0.0
    size: float
    color: QColor


@dataclass
class Burst:
    x: float
    y: float
    t: float = 0.0        # 0 → 1 (lifetime)
    duration: float = 1.5
    sparks: List[dict] = field(default_factory=list)

    def step(self, dt: float) -> bool:
        """更新烟花，返回是否还活着。"""
        self.t += dt
        for s in self.sparks:
            s["x"] += s["vx"] * dt
            s["y"] += s["vy"] * dt
            s["vy"] += 80 * dt  # 重力
        return self.t < self.duration


class ParticleField(QWidget):
    """粒子背景层。"""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        # 背景由自己整块填：粒子每帧全量重画，
        # 不擦掉上一帧就等于让光点一路留痕，投影上看着像碎屑。
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self._particles: List[Particle] = []
        self._bursts: List[Burst] = []
        self._t = 0.0
        self._skin: StageSkin = resolve("deep")
        self._enabled: bool = True

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._step)
        self._timer.start(33)  # ~30 fps

        self._spawn_timer = QTimer(self)
        self._spawn_timer.timeout.connect(self._spawn)
        self._spawn_timer.start(200)
        self._spawn_burst_timer = QTimer(self)
        self._spawn_burst_timer.timeout.connect(self._spawn_burst)
        self._spawn_burst_timer.start(2200)

    def set_skin(self, skin: StageSkin, enabled: bool = True) -> None:
        """换配色；enabled=False 时清空粒子并停掉，省电也省得白底上飘白点。"""
        self._skin = skin
        self._enabled = enabled
        if not enabled:
            self._particles.clear()
            self._bursts.clear()
        self._timer.setInterval(33 if enabled else 1000)
        self.update()

    def _dot_color(self) -> QColor:
        # 深底用主文字色（白点），浅底用点缀色并压低透明度，不然像脏点
        return QColor(self._skin.fg if self._skin.on_dark else self._skin.accent)

    def _spawn(self) -> None:
        if not self._enabled or not self.isVisible():
            return
        w, h = self.width(), self.height()
        x = random.uniform(0, w)
        y = h + 10
        self._particles.append(Particle(
            x=x, y=y,
            vy=-random.uniform(40, 80),
            vx=random.uniform(-10, 10),
            life=1.0,
            size=random.uniform(2, 5),
            color=self._dot_color(),
        ))

    def _spawn_burst(self) -> None:
        if not self._enabled or not self.isVisible():
            return
        w, h = self.width(), self.height()
        cx = random.uniform(w * 0.1, w * 0.9)
        cy = random.uniform(h * 0.1, h * 0.5)
        burst = Burst(x=cx, y=cy)
        # 24 个火花放射
        for i in range(24):
            angle = i * (2 * math.pi / 24) + random.uniform(-0.1, 0.1)
            speed = random.uniform(120, 220)
            burst.sparks.append({
                "x": cx, "y": cy,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
            })
        self._bursts.append(burst)

    def _step(self) -> None:
        self._t += 0.033
        dt = 0.033

        # 更新粒子
        alive = []
        for p in self._particles:
            p.x += p.vx
            p.y += p.vy
            p.life -= 0.01
            if p.life > 0 and p.y > -10:
                alive.append(p)
        self._particles = alive

        # 更新烟花
        self._bursts = [b for b in self._bursts if b.step(dt)]
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        paint_backdrop(p, self.rect(), self._skin)

        # 粒子
        for pt in self._particles:
            color = QColor(pt.color)
            color.setAlphaF(pt.life * 0.7)
            p.setBrush(color)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(int(pt.x - pt.size / 2), int(pt.y - pt.size / 2),
                          int(pt.size), int(pt.size))

        # 烟花
        for burst in self._bursts:
            fade = 1.0 - burst.t / burst.duration
            for s in burst.sparks:
                color = self._dot_color()
                color.setAlphaF(max(0, fade))
                p.setBrush(color)
                p.setPen(Qt.PenStyle.NoPen)
                p.drawEllipse(int(s["x"] - 3), int(s["y"] - 3), 6, 6)