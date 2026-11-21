"""大屏大字清晰度的实测断言。

大屏上大字糊掉的几条来路，每条都在这里留个守卫：
一是缩放靠拉坐标系或改字号（画好的字再放大会插值，改字号会重排）；
二是 addText → 路径 → 描边填充，描边按字号比例算就会吃掉窄笔画；
三是拿半透明的光带/柔光/整块淡入压在字上。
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


def test_font_size_follows_font_scale(scroll):
    """字号只跟设置里的倍率走。"""
    scroll._font_scale = 1.0
    normal = scroll._font_size(1600, 700)
    scroll._font_scale = 1.5
    larger = scroll._font_size(1600, 700)
    assert larger > normal


def test_font_size_is_constant_over_a_roll(scroll):
    """一整轮滚动里字号不许变 —— 每帧重排就是"字在抖"。"""
    scroll.start(["甲", "乙"], "甲", total_ticks=10)
    sizes = []
    for _ in range(10):
        scroll._on_tick()
        sizes.append(scroll._font_size(1600, 700))
    assert len(set(sizes)) == 1, f"滚动中字号变了：{sizes}"


def test_font_size_has_floor(scroll):
    scroll._scale = 0.2
    assert scroll._font_size(200, 200) >= 12


def test_scroll_paint_draws_text_directly():
    """滚动大字的画笔是 drawText，不是 addText 转路径再描边。"""
    import inspect

    src = inspect.getsource(ScrollEffect.paintEvent)
    assert "addText(" not in src, "不许把字转成路径再描边：描边会吃窄笔画"
    assert "strokePath(" not in src
    assert "fillPath(" not in src
    assert "drawText(" in src
    assert "paint_text_glow(" not in src
    assert "setOpacity(" not in src


def test_countdown_paint_draws_text_directly(qapp):
    import inspect

    src = inspect.getsource(CountdownWidget.paintEvent)
    assert "addText(" not in src
    assert "strokePath(" not in src
    assert "drawText(" in src
    assert "paint_text_glow(" not in src
    assert "p.scale(" not in src


def test_countdown_font_size_is_stable(qapp):
    """倒计时字号是定值。"""
    w = CountdownWidget()
    assert w._font_size(1200, 800) == 320
    # 没有缩放/淡入状态：上一版的糊字就是这么来的
    assert not hasattr(w, "_scale")
    assert not hasattr(w, "_opacity")
    w.close()


def test_winner_reveal_paints_solid_text():
    """揭晓面板：字实心、不整块半透明、字号不跟着入场缩放走。"""
    import inspect

    from app.ui.widgets.winner_reveal import WinnerReveal

    src = inspect.getsource(WinnerReveal.paintEvent)
    assert "setOpacity(" not in src
    assert "* self._scale)" not in src, "字号不许乘入场缩放"
    assert "drawText(" in src
    # 面板的边是硬边：只留实色描边，不留呼吸外晕
    assert "paint_panel_ring(" not in src
    w = WinnerReveal()
    assert not hasattr(w, "_opacity")
    assert not hasattr(w, "_fade_anim")
    w.close()
