"""大屏大字清晰度的实测断言。

两个坑留在这里守着：
一是缩放不能靠拉坐标系（画好的字再放大就是插值，边缘发灰），
二是描边走不了太宽（宽度过大会把笔画吃窄，一百多号的大字变成空心描边字）。
"""
from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from app.ui.widgets.countdown import CountdownWidget  # noqa: E402
from app.ui.widgets.effect_scroll import ScrollEffect  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture()
def scroll(qapp):
    w = ScrollEffect()
    w.resize(1600, 700)
    yield w
    w.close()


def test_font_size_grows_with_scale(scroll):
    scroll._scale = 1.0
    small = scroll._font_size(1600, 700)
    scroll._scale = 1.05
    big = scroll._font_size(1600, 700)
    assert big > small
    assert big - small >= 4


def test_font_size_follows_font_scale(scroll):
    scroll._scale = 1.0
    scroll._font_scale = 1.0
    normal = scroll._font_size(1600, 700)
    scroll._font_scale = 1.5
    larger = scroll._font_size(1600, 700)
    assert larger > normal


def test_font_size_has_floor(scroll):
    scroll._scale = 0.2
    assert scroll._font_size(200, 200) >= 12


def test_outline_stays_thin(scroll):
    # 描边超过字号 3% 就会把笔画吃窄，滚动的大字会看着像空心描边
    for size in (60, 96, 154, 200):
        width = scroll._outline_width(size)
        assert width <= max(2, int(size * 0.03))


def test_glow_stays_narrow(scroll):
    for size in (60, 96, 154, 200):
        assert scroll._glow_width(size) <= int(size * 0.05)


def test_glow_wider_than_outline(scroll):
    # 发光要比描边宽，不然外圈那层亮环会被描边压住看不见
    size = 154
    assert scroll._glow_width(size) > scroll._outline_width(size)


def test_countdown_outline_stays_thin(qapp):
    # 描边是往字里吃的一半，宽度大了就会把几百像素的数字啃窄
    for size in (200, 296, 400):
        width = CountdownWidget._outline_width(size)
        assert width <= max(2, int(size * 0.03))
        assert width >= 2


def test_countdown_glow_scales_with_font(qapp):
    assert CountdownWidget._glow_width(300) >= int(300 * 0.04)
    assert CountdownWidget._glow_width(300) > CountdownWidget._outline_width(300)
