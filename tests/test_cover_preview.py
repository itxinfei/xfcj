"""封面预览框的实测断言。

预览框必须按框自己的尺寸重栅格化，尺寸一变就重算；
读不出的文件不能崩，也不能每帧重读。
"""
from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QPixmap  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from app.ui.pages.cover_page import PreviewFrame  # noqa: E402

SVG_SOURCE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900">
  <rect width="1600" height="900" fill="#0A1119"/>
  <circle cx="800" cy="450" r="300" fill="none" stroke="#C0272D" stroke-width="4"/>
</svg>
"""


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture()
def frame(qapp):
    w = PreviewFrame()
    w.resize(480, 320)
    w.show()
    yield w
    w.close()


@pytest.fixture()
def svg_file(tmp_path):
    path = tmp_path / "cover.svg"
    path.write_text(SVG_SOURCE, encoding="utf-8")
    return str(path)


def test_default_has_no_background(frame):
    assert frame.background() == ""
    assert frame._pixmap() is None


def test_set_background_keeps_path(frame, svg_file):
    frame.set_background(svg_file)
    assert frame.background() == svg_file


def test_background_rendered_at_frame_size(frame, svg_file):
    # 1600x900 的图在 480x320 的框里必须重画到框这一档，不是原图直接缩
    frame.set_background(svg_file)
    pix = frame._pixmap()
    dpr = frame.devicePixelRatioF()
    assert pix is not None and not pix.isNull()
    assert abs(pix.width() - frame.width() * dpr) <= 2
    assert abs(pix.height() - frame.height() * dpr) <= 2


def test_resize_forces_rerasterize(frame, svg_file):
    frame.set_background(svg_file)
    first = frame._pixmap()
    assert first is not None and not first.isNull()

    frame.resize(720, 420)
    assert frame._pix is None  # 旧缓存作废
    again = frame._pixmap()
    assert again is not None and not again.isNull()
    assert again.width() != first.width()


def test_same_path_does_not_drop_cache(frame, svg_file):
    frame.set_background(svg_file)
    pix = frame._pixmap()
    frame.set_background(svg_file)  # 同一个文件重复设置
    assert frame._pix is pix


def test_broken_file_gives_null_pixmap_not_crash(frame, tmp_path):
    bad = tmp_path / "bad.svg"
    bad.write_text("<svg><这不是合法内容", encoding="utf-8")
    frame.set_background(str(bad))
    pix = frame._pixmap()
    assert isinstance(pix, QPixmap)
    assert pix.isNull()
    # 读坏文件也要记下来，不能每帧重读
    assert frame._pix is pix


def test_clear_background_drops_pixmap(frame, svg_file):
    frame.set_background(svg_file)
    assert not frame._pixmap().isNull()
    frame.set_background("")
    assert frame.background() == ""
    assert frame._pix is None
    assert frame._pixmap() is None
