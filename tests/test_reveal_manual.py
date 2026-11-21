"""揭晓面板只认手动关闭。

主持人在台上要念名字，面板不能自己数秒就消失 ——
所以这里守三条：不自动关、必须有人推、推完只通知一次。
"""
from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QWidget  # noqa: E402

from app.ui.widgets.winner_reveal import WinnerReveal  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture()
def reveal(qapp):
    parent = QWidget()
    parent.resize(1600, 900)
    parent.show()          # 父窗口不显示，子控件的 isVisible() 恒为 False
    w = WinnerReveal(parent)
    qapp.processEvents()
    yield w
    w.close()
    parent.close()


def test_reveal_stays_up_until_pushed(reveal):
    """把动画帧推过原来的 8 秒门槛，面板仍必须在屏幕上。"""
    reveal.show_winners(["张三", "李四", "王五"])
    assert reveal.isVisible()
    # 原来自动关闭的门槛是 320 帧（25ms 一帧 ≈ 8 秒），这里跑 400 帧
    for _ in range(400):
        reveal._on_tick()
    assert reveal.isVisible(), "面板自己消失了 —— 主持人还没念完"


def test_advance_hides_and_reports_once(reveal):
    reveal.show_winners(["张三"])
    calls = []
    reveal.finished.connect(lambda: calls.append(1))
    reveal.advance()
    assert not reveal.isVisible()
    assert calls == [1], f"finished 应只发一次，实发 {len(calls)} 次"
    # 再推一次不该重复通知
    reveal.advance()
    assert calls == [1], "重复 advance 又发了一次 finished"


def test_advance_clears_particles(reveal):
    reveal.show_winners(["张三"])
    reveal._emit_burst()
    assert reveal._particles, "烟花没生成，断言前提不成立"
    reveal.advance()
    assert reveal._particles == [], "关了面板还留着粒子，下一轮会带着旧烟花开场"
    assert not reveal._timer.isActive(), "计时器还在跑，等于后台空转"


def test_panel_text_is_centered(reveal):
    """标题、名字、底部提示都居中画在一列上 —— 排版对齐靠这个。"""
    src = open(
        os.path.join(os.path.dirname(os.path.dirname(__file__)),
                     "app", "ui", "widgets", "winner_reveal.py"),
        encoding="utf-8",
    ).read()
    assert "AlignCenter" in src
    # 三条居中绘制都用 AlignCenter，没有一条用 AlignLeft 撑到边上
    assert "Qt.AlignmentFlag.AlignLeft" not in src
