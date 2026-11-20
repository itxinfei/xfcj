"""图像加载：SVG 按目标尺寸重新栅格化，位图按设备像素比平滑缩放。

大屏是投在投影仪上的，1080p 的位图拉到 4K 或者反过来缩到 720p，
边缘就散了；矢量图每次按实际尺寸重画，换多大的屏幕都一样清楚。

两个入口：
- render_icon：图标、奖品图这类要完整显示不许裁的
- render_background：背景图这类要铺满、允许裁边的
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

SVG_EXTS = {".svg", ".svgz"}
RASTER_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}

# 背景图铺满时最多放大到几倍，防止一张 200px 的小图被拉成马赛克墙
MAX_BG_UPSCALE = 3.0


def is_vector(source: str | Path) -> bool:
    return Path(source).suffix.lower() in SVG_EXTS


def supported(source: str | Path) -> bool:
    return Path(source).suffix.lower() in (SVG_EXTS | RASTER_EXTS)


def _target_box(width: int, height: int, dpr: float) -> tuple[int, int, float]:
    dpr = max(0.5, min(4.0, float(dpr or 1.0)))
    return max(1, int(width * dpr)), max(1, int(height * dpr)), dpr


def render_icon(source: str | Path, box: int, dpr: float = 1.0) -> QPixmap:
    """把图缩进一个正方形框里，等比、不裁、居中。"""
    path = Path(source)
    if not path.exists():
        return QPixmap()
    px_w, px_h, dpr = _target_box(box, box, dpr)

    if is_vector(path):
        renderer = QSvgRenderer(str(path))
        if not renderer.isValid():
            return QPixmap()
        img = QImage(px_w, px_h, QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(Qt.GlobalColor.transparent)
        painter = QPainter(img)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        size = renderer.defaultSize()
        if size.width() > 0 and size.height() > 0:
            ratio = min(px_w / size.width(), px_h / size.height())
            draw_w = size.width() * ratio
            draw_h = size.height() * ratio
            target = QRectF((px_w - draw_w) / 2, (px_h - draw_h) / 2, draw_w, draw_h)
        else:
            target = QRectF(0, 0, px_w, px_h)
        renderer.render(painter, target)
        painter.end()
        pix = QPixmap.fromImage(img)
        pix.setDevicePixelRatio(dpr)
        return pix

    source_img = QImage(str(path))
    if source_img.isNull():
        return QPixmap()
    scaled = source_img.scaled(
        px_w, px_h,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
    pix = QPixmap.fromImage(scaled)
    pix.setDevicePixelRatio(dpr)
    return pix


def render_background(source: str | Path, width: int, height: int,
                      dpr: float = 1.0) -> QPixmap:
    """铺满整屏的背景图。等比放大到盖住窗口，多出来的部分居中裁掉。

    小图不允许无限放大：超过 3 倍就停在那儿，宁可留边也不给一屏色块。
    """
    path = Path(source)
    if not path.exists() or width <= 0 or height <= 0:
        return QPixmap()
    px_w, px_h, dpr = _target_box(width, height, dpr)

    if is_vector(path):
        renderer = QSvgRenderer(str(path))
        if not renderer.isValid():
            return QPixmap()
        img = QImage(px_w, px_h, QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(Qt.GlobalColor.transparent)
        painter = QPainter(img)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        size = renderer.defaultSize()
        if size.width() > 0 and size.height() > 0:
            ratio = max(px_w / size.width(), px_h / size.height())
            draw_w = size.width() * ratio
            draw_h = size.height() * ratio
            painter.setClipRect(0, 0, px_w, px_h)
            target = QRectF((px_w - draw_w) / 2, (px_h - draw_h) / 2, draw_w, draw_h)
        else:
            target = QRectF(0, 0, px_w, px_h)
        renderer.render(painter, target)
        painter.end()
        pix = QPixmap.fromImage(img)
        pix.setDevicePixelRatio(dpr)
        return pix

    source_img = QImage(str(path))
    if source_img.isNull():
        return QPixmap()

    src_w = max(1, source_img.width())
    src_h = max(1, source_img.height())
    cover_ratio = max(px_w / src_w, px_h / src_h)
    cover_ratio = min(cover_ratio, MAX_BG_UPSCALE)
    draw_w = max(1, int(src_w * cover_ratio))
    draw_h = max(1, int(src_h * cover_ratio))
    scaled = source_img.scaled(
        draw_w, draw_h,
        Qt.AspectRatioMode.IgnoreAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
    canvas = QImage(px_w, px_h, QImage.Format.Format_ARGB32_Premultiplied)
    canvas.fill(Qt.GlobalColor.transparent)
    painter = QPainter(canvas)
    painter.drawImage((px_w - draw_w) // 2, (px_h - draw_h) // 2, scaled)
    painter.end()

    pix = QPixmap.fromImage(canvas)
    pix.setDevicePixelRatio(dpr)
    return pix
