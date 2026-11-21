"""两段式滚动：滚起来不停，喊停才落定。

这条线守的是现场手感 —— 名字滚多久由主持人决定，不由程序定时器决定。
顺带守两个边界：自动模式不能被「停」按钮提前掐断；喊停只认一次。
"""
from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QWidget  # noqa: E402

from app.ui.widgets.effect_scroll import ScrollEffect  # noqa: E402

NAMES = ["张三", "李四", "王五"]


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture()
def scroll(qapp):
    parent = QWidget()
    parent.resize(1200, 600)
    parent.show()
    w = ScrollEffect(parent)
    w.resize(1200, 600)
    yield w
    w.stop()
    parent.close()


def test_manual_roll_does_not_settle_on_its_own(scroll):
    """原来的 total_ticks 是终点；两段式下它只是收束时长，滚多久不归它管。"""
    hits = []
    scroll.finished.connect(lambda: hits.append(1))
    scroll.start(NAMES, "李四", total_ticks=50, manual=True)
    # 推 300 帧，是原定终点的 6 倍
    for _ in range(300):
        scroll._on_tick()
    assert scroll.is_manual_rolling, "滚到半路自己停了 —— 现场还没喊停"
    assert hits == [], f"没人喊停就发了 finished，共 {len(hits)} 次"
    assert scroll._display_text in NAMES


def test_release_starts_a_short_settle_then_reports(scroll):
    hits = []
    scroll.finished.connect(lambda: hits.append(1))
    scroll.start(NAMES, "王五", total_ticks=50, manual=True)
    for _ in range(100):
        scroll._on_tick()

    assert scroll.release() is True
    # 收束长度取原时长的 55%，最少 10 帧
    assert scroll._total_ticks == scroll._settle_from + 27, (
        f"收束帧数不对：{scroll._total_ticks} - {scroll._settle_from}"
    )

    # 收束没走完就还在滚
    for _ in range(20):
        scroll._on_tick()
    assert hits == [], "收束才走 20 帧就落定了，减速形同虚设"

    for _ in range(10):
        scroll._on_tick()
    scroll._on_finish_tick()
    assert hits == [1], f"落定应只通知一次，实发 {len(hits)} 次"
    assert scroll._display_text == "王五", "落定后显示的不是中奖者"


def test_release_is_idempotent(scroll):
    scroll.start(NAMES, "张三", total_ticks=50, manual=True)
    scroll._on_tick()
    assert scroll.release() is True
    assert scroll.release() is False, "重复喊停又重置了一次收束，字会抖回来"
    assert not scroll.is_manual_rolling


def test_release_ignored_in_auto_mode(scroll):
    """自动模式的滚动本来就自己会停，不能被「停」按钮掐在半路。"""
    scroll.start(NAMES, "张三", total_ticks=50, manual=False)
    assert scroll.release() is False
    assert not scroll.is_manual_rolling


def test_release_ignored_before_start(scroll):
    assert scroll.release() is False
    assert not scroll.is_manual_rolling


def test_auto_mode_still_settles_by_ticks(scroll):
    """关掉两段式之后，老手感必须原样保留。"""
    hits = []
    scroll.finished.connect(lambda: hits.append(1))
    scroll.start(NAMES, "李四", total_ticks=30, manual=False)
    for _ in range(30):
        scroll._on_tick()
    scroll._on_finish_tick()
    assert hits == [1]
    assert scroll._display_text == "李四"
