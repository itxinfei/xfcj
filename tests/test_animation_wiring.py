"""动画设置真的被界面读到 —— 不是躺在设置页里给人看。

这几项以前只有字段没有消费点：改完字距、纸屑、入场时长，大屏一点变化都没有。
这里的断言都打在渲染参数上，不看"函数被调用过"这种空话。
"""
from __future__ import annotations

import os
from types import SimpleNamespace

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QFont, QFontMetrics  # noqa: E402
from PySide6.QtWidgets import QApplication, QWidget  # noqa: E402

from app.ui.stage_skin import resolve  # noqa: E402
from app.ui.widgets.effect_scroll import ScrollEffect  # noqa: E402
from app.ui.widgets.winner_reveal import WinnerReveal  # noqa: E402

# 测试期间一直活着的父控件，防止 C++ 侧对象被提前回收
_ALIVE: list[QWidget] = []


@pytest.fixture(scope="module")
def qt_app():
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture
def scroll(qt_app) -> ScrollEffect:
    w = ScrollEffect()
    w.resize(900, 420)
    w.set_skin(resolve("deep"))
    return w


@pytest.fixture
def reveal(qt_app) -> WinnerReveal:
    # 父级必须一直活着：一旦被回收，C++ 那边的 WinnerReveal 也跟着没了，
    # 后面所有 setGeometry 都会抛 "Internal C++ object already deleted"。
    holder = QWidget()
    holder.resize(1000, 600)
    _ALIVE.append(holder)
    w = WinnerReveal(holder)
    w.resize(1000, 600)
    w.set_skin(resolve("deep"))
    return w


# ---------------- 字距 ----------------

def test_letter_spacing_reaches_the_font(scroll):
    scroll.set_skin(resolve("deep"), 1.0, "center", letter_spacing=0.3)
    font = scroll._name_font(100)
    assert font.letterSpacing() == pytest.approx(30.0, rel=1e-6)


def test_letter_spacing_widens_the_name(scroll):
    name = "王小明"
    scroll.set_skin(resolve("deep"), 1.0, "center", letter_spacing=0.0)
    narrow = QFontMetrics(scroll._name_font(100)).horizontalAdvance(name)

    scroll.set_skin(resolve("deep"), 1.0, "center", letter_spacing=0.3)
    wide = QFontMetrics(scroll._name_font(100)).horizontalAdvance(name)

    # 三个字、字距 0.3em、字号 100 → 至少多出两个字距的量
    assert wide > narrow
    assert wide - narrow >= 30 * 2 - 2


def test_letter_spacing_clamped(qt_app):
    w = ScrollEffect()
    w.set_skin(resolve("deep"), 1.0, "center", letter_spacing=0.9)
    assert w._letter_spacing == 0.5
    w.set_skin(resolve("deep"), 1.0, "center", letter_spacing=-0.2)
    assert w._letter_spacing == 0.0


def test_zero_letter_spacing_keeps_a_plain_font(scroll):
    scroll.set_skin(resolve("deep"), 1.0, "center", letter_spacing=0.0)
    font = scroll._name_font(80)
    assert font.letterSpacing() == 0
    assert font.bold() is True


# ---------------- 揭晓入场与纸屑 ----------------

def _anim(**kw) -> SimpleNamespace:
    base = dict(reveal="fade", reveal_ms=320, confetti=True, confetti_count=60)
    base.update(kw)
    return SimpleNamespace(**base)


def test_reveal_ms_is_folded_into_frames(reveal):
    reveal.apply_animation(_anim(reveal_ms=500))
    assert reveal._reveal_frames == 20  # 25ms 一帧，500ms 正好 20 帧
    reveal.apply_animation(_anim(reveal_ms=0))
    assert reveal._reveal_frames == 1  # 不许是 0，否则除零


def test_reveal_none_shows_immediately(reveal):
    reveal.apply_animation(_anim(reveal="none"))
    reveal.show_winners(["张三"])
    assert reveal._scale == 1.0


def test_reveal_fade_starts_small(reveal):
    reveal.apply_animation(_anim(reveal="fade"))
    reveal.show_winners(["张三"])
    assert reveal._scale < 1.0


def test_confetti_switch_really_stops_particles(reveal):
    reveal.apply_animation(_anim(confetti=False))
    reveal.show_winners(["张三"])
    assert reveal._particles == []


def test_confetti_count_controls_particle_total(reveal):
    reveal.apply_animation(_anim(confetti_count=120))
    reveal.show_winners(["张三"])
    assert len(reveal._particles) == 120  # 每群 20 颗，120 折算 6 群


def test_confetti_count_zero_means_none(reveal):
    reveal.apply_animation(_anim(confetti_count=0))
    reveal.show_winners(["张三"])
    assert reveal._particles == []


def test_defaults_without_settings(reveal):
    """设置对象拿不到时（比如大屏先起、设置还没加载）不能崩。"""
    reveal.apply_animation(None)
    assert reveal._confetti is True
    assert reveal._reveal_frames == 12
