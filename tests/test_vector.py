"""矢量/位图加载的实测断言。

重点验三件事：SVG 是按目标像素重新画出来的（不是拿一张小图放大），
位图铺满时不会无限放大，读不出来的文件老老实实返回空图而不是崩。
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QImage  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from app.ui.vector import (  # noqa: E402
    MAX_BG_UPSCALE,
    is_vector,
    render_background,
    render_icon,
    supported,
)

SVG_SOURCE = """<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">
  <circle cx="50" cy="50" r="48" fill="#C0272D"/>
</svg>
"""


@pytest.fixture(scope="module")
def qt_app():
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture
def svg_file(tmp_path: Path) -> Path:
    p = tmp_path / "logo.svg"
    p.write_text(SVG_SOURCE, encoding="utf-8")
    return p


@pytest.fixture
def png_file(tmp_path: Path) -> Path:
    img = QImage(900, 500, QImage.Format.Format_ARGB32)
    img.fill(0xFF3366FF)
    p = tmp_path / "pic.png"
    assert img.save(str(p))
    return p


@pytest.fixture
def tiny_png(tmp_path: Path) -> Path:
    """一张 40×20 的小图，用来验"不许无限放大"那条。"""
    img = QImage(40, 20, QImage.Format.Format_ARGB32)
    img.fill(0xFF3366FF)
    p = tmp_path / "tiny.png"
    assert img.save(str(p))
    return p


def test_scheme_detection(svg_file, png_file):
    assert is_vector(svg_file) is True
    assert is_vector(png_file) is False
    assert supported(svg_file) and supported(png_file)
    assert not supported(Path("x.gif"))


def test_svg_is_rasterized_at_target_pixels(qt_app, svg_file):
    """100px 的 SVG 要一张 200px 的图，出来的就应该是 200 像素，
    而不是把 100 像素拉成 200 —— 这就是"矢量图不糊"的实际含义。"""
    pix = render_icon(svg_file, 200, dpr=1.0)
    assert not pix.isNull()
    assert pix.width() == 200 and pix.height() == 200

    hidpi = render_icon(svg_file, 200, dpr=2.0)
    assert hidpi.width() == 400
    assert hidpi.devicePixelRatioF() == pytest.approx(2.0)
    # 逻辑尺寸不变，布局不会被撑大
    assert hidpi.deviceIndependentSize().width() == pytest.approx(200.0)


def test_svg_keeps_aspect_ratio(qt_app, svg_file):
    """放进长方形框里，圆要还是圆的，不能拉成椭圆。"""
    pix = render_icon(svg_file, 200, dpr=1.0)
    img = pix.toImage()
    # 正中一定是圆的颜色
    center = img.pixelColor(100, 100)
    assert center.red() > 150 and center.green() < 90
    # 四个角在圆外，必须是透明的
    for x, y in ((2, 2), (197, 2), (2, 197), (197, 197)):
        assert img.pixelColor(x, y).alpha() == 0


def test_background_covers_the_window(qt_app, png_file):
    pix = render_background(png_file, 800, 450, dpr=1.0)
    assert not pix.isNull()
    assert pix.width() == 800 and pix.height() == 450
    img = pix.toImage()
    # 铺满：四角都得有像素，不能留透明边
    for x, y in ((1, 1), (798, 1), (1, 448), (798, 448)):
        assert img.pixelColor(x, y).alpha() > 0


def test_background_upscale_is_capped(qt_app, tiny_png):
    """40 像素的小图铺 1080p，最多放大到 3 倍，剩下的留空，不给一屏马赛克。"""
    pix = render_background(tiny_png, 1920, 1080, dpr=1.0)
    img = pix.toImage()
    # 40*3 只有 120 宽，远小于 1920，左右两边应该是透明的
    assert img.pixelColor(10, 540).alpha() == 0
    assert img.pixelColor(960, 540).alpha() > 0
    assert MAX_BG_UPSCALE == 3.0


def test_background_svg_scales_to_any_size(qt_app, svg_file):
    for w, h in ((1280, 720), (1920, 1080), (3840, 2160)):
        pix = render_background(svg_file, w, h, dpr=1.0)
        assert not pix.isNull()
        assert (pix.width(), pix.height()) == (w, h)


def test_missing_file_returns_empty(qt_app, tmp_path):
    assert render_icon(tmp_path / "nope.svg", 64).isNull()
    assert render_background(tmp_path / "nope.png", 800, 450).isNull()


def test_broken_svg_returns_empty(qt_app, tmp_path):
    bad = tmp_path / "bad.svg"
    bad.write_text("<svg><not closed", encoding="utf-8")
    assert render_icon(bad, 64).isNull()


def test_dpr_is_clamped(qt_app, svg_file):
    pix = render_icon(svg_file, 100, dpr=99.0)
    assert pix.devicePixelRatioF() == pytest.approx(4.0)
