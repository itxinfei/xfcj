"""大屏背景与光效的公共绘制。

原来每个动效层各自 fillRect 一个纯色，底色是死的、四块之间也没有衔接。
这里统一成一层："底色 + 一层很淡的径向光 + 底部略暗"。

强度刻意压着：现场是投影或 LED 墙，亮度差一档就会在墙上放大成一圈脏斑。
"""
from __future__ import annotations

import math

from PySide6.QtCore import QPoint, QPointF, QRect, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient,
)
from PySide6.QtWidgets import QWidget

from app.ui.stage_skin import StageSkin

# 大屏背景图。大屏是六七层各自整块重绘的，每层都得把这张图带上，
# 否则中间那块（效果区）会像开了个洞。放模块级是图省事：
# 全场只有一个大屏，换成两张就会打架。
_BACKDROP: QPixmap | None = None
_BACKDROP_VEIL: str = ""


def set_backdrop_pixmap(pix: QPixmap | None, veil_color: str = "") -> None:
    """换背景图。veil 是用来压暗的那层色，一般给皮肤底色。"""
    global _BACKDROP, _BACKDROP_VEIL
    _BACKDROP = pix
    _BACKDROP_VEIL = veil_color or ""


def backdrop_pixmap() -> QPixmap | None:
    return _BACKDROP


def window_rect_for(widget: QWidget) -> QRect:
    """把整窗范围换算成 widget 自己的坐标，让各层的渐变对得上。

    中央效果区只占屏幕中段，如果按自己的 rect 算光晕，
    它和大屏其余部分的渐变会在接缝处断掉。
    """
    win = widget.window()
    pos = widget.mapTo(win, QPoint(0, 0))
    return QRect(-pos.x(), -pos.y(), win.width(), win.height())


def paint_backdrop(painter: QPainter, rect: QRect, skin: StageSkin,
                   full: QRect | None = None) -> None:
    """铺一层带光晕的底色。所有大屏图层的第一笔都调这个。

    full 是"整窗"在这层坐标里的范围，用来对齐光晕中心；
    不传就按自己的 rect 算。
    """
    painter.fillRect(rect, QColor(skin.bg))
    if skin.glow and skin.backdrop:
        base = full if full is not None else rect
        radius = max(base.width(), base.height()) * 0.95
        center = QPointF(base.left() + base.width() * 0.5, base.top() + base.height() * 0.12)
        grad = QRadialGradient(center, radius)
        grad.setColorAt(0.00, QColor(skin.glow))
        grad.setColorAt(0.42, QColor(skin.bg))
        grad.setColorAt(1.00, QColor(skin.backdrop))
        painter.fillRect(rect, grad)
    _paint_backdrop_image(painter, rect, skin, full)


def _paint_backdrop_image(painter: QPainter, rect: QRect, skin: StageSkin,
                          full: QRect | None) -> None:
    """把背景图贴上来。

    贴的范围是「整窗在这一层里的坐标」而不是这一层的 rect：
    full 的 top 通常是负的（层在窗口中间），图得按整窗的尺寸从 0,0 铺过来，
    超出这层的部分交给 painter 自己裁。按 rect 贴会让每层的图上下错位，
    接缝处就出现一条横带。
    """
    pix = _BACKDROP
    if pix is None or pix.isNull():
        return
    target = QRectF(full) if full is not None else QRectF(rect)
    painter.drawPixmap(target, pix, QRectF(0, 0, pix.width(), pix.height()))
    veil = QColor(_BACKDROP_VEIL or skin.bg)
    veil.setAlpha(96)
    painter.fillRect(rect, veil)


def paint_text_glow(
    painter: QPainter,
    path: QPainterPath,
    color: str,
    base_width: int,
    strength: float = 1.0,
) -> None:
    """文字外发光：几层由宽到窄的描边叠加。

    不用 QGraphicsDropShadowEffect —— 那玩意在大屏上每帧都要离屏渲染，掉帧很明显。
    """
    if base_width <= 0:
        return
    layers = ((3.2, 0.16), (2.2, 0.28), (1.5, 0.42), (1.0, 0.62))
    c = QColor(color)
    for mul, alpha in layers:
        pen = QPen(c)
        pen.setWidth(max(1, int(base_width * mul)))
        cc = QColor(c)
        cc.setAlphaF(min(1.0, alpha * strength))
        pen.setColor(cc)
        pen.setJoinStyle(pen.joinStyle())
        painter.strokePath(path, pen)


def paint_shine_sweep(
    painter: QPainter,
    rect: QRectF,
    skin: StageSkin,
    progress: float,
    angle: float = 22.0,
) -> None:
    """一道掠光从左扫到右，progress 0~1。 """
    if progress <= 0.0 or progress >= 1.0:
        return
    band = rect.width() * 0.22
    x0 = rect.left() - band + (rect.width() + band * 2) * progress
    grad = QLinearGradient(x0, rect.top(), x0 + band, rect.bottom())
    tint = QColor("#FFFFFF" if skin.on_dark else skin.accent)
    tint.setAlphaF(0.0)
    grad.setColorAt(0.0, tint)
    tint.setAlphaF(0.20 if skin.on_dark else 0.14)
    grad.setColorAt(0.5, tint)
    tint.setAlphaF(0.0)
    grad.setColorAt(1.0, tint)
    # 略微倾斜的光带，比正交横扫更像舞台灯
    painter.save()
    painter.translate(rect.center())
    painter.rotate(-angle * 0.15)
    painter.translate(-rect.center())
    painter.fillRect(rect, grad)
    painter.restore()


def paint_panel_ring(
    painter: QPainter,
    rect: QRectF,
    skin: StageSkin,
    phase: float,
    radius: float = 20.0,
) -> None:
    """揭晓面板的外圈光：呼吸的描边 + 一圈更淡的外晕。"""
    pulse = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(phase * math.tau))

    for widen, alpha in ((10.0, 0.06), (6.0, 0.10), (3.0, 0.16)):
        c = QColor(skin.accent)
        c.setAlphaF(alpha * pulse)
        pen = QPen(c, widen)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(rect.adjusted(-widen / 2, -widen / 2, widen / 2, widen / 2),
                                radius + widen / 2, radius + widen / 2)

    c = QColor(skin.accent)
    c.setAlphaF(0.55 + 0.35 * pulse)
    painter.setPen(QPen(c, 2))
    painter.drawRoundedRect(rect, radius, radius)
