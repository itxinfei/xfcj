"""临时：全屏大屏端到端 —— 真按键、真抽奖、真出结果。

用 QTest 发真实键盘事件（空格抽奖 / ESC 退出 / 左右切奖项），
把事件循环跑起来等动效走完，断言 session 里真的多了一条中奖记录。
"""
from __future__ import annotations

import os
import sys
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_stage_")
os.chdir(TMP)

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

ERRORS: list[str] = []
sys.excepthook = lambda t, v, tb: ERRORS.append("".join(
    traceback.format_exception(t, v, tb)))

app = QApplication(sys.argv)

from app.context import AppContext  # noqa: E402
from app.core import Participant, Prize  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402

ThemeManager.apply(app)
AppContext.init()

s0 = AppContext.load_default_session()
s0.participants.clear()
s0.prizes.clear()
s0.results.clear()
for i in range(8):
    s0.participants.append(Participant(name=f"选手{i}", employee_id=f"S{i:02d}",
                                       department="技术部"))
s0.prizes.append(Prize(name="一等奖", total_quantity=2, remaining_quantity=2))
s0.prizes.append(Prize(name="二等奖", total_quantity=3, remaining_quantity=3))
AppContext.save_session()

# 只压缩动效时长，走的还是产品里那条真实路径
AppContext.settings.animation.tick_ms = 20
AppContext.settings.animation.roll_ms = 400

RES: list[tuple[str, str, str]] = []


def check(name):
    def deco(fn):
        try:
            RES.append((name, "PASS", fn()))
        except Exception as e:
            RES.append((name, "FAIL", str(e)))
            ERRORS.append(traceback.format_exc())
        return fn
    return deco


def pump(seconds: float, until=None) -> bool:
    t0 = time.time()
    while time.time() - t0 < seconds:
        app.processEvents()
        if until is not None and until():
            return True
        time.sleep(0.01)
    return until() if until is not None else True


from app.ui.stage_window import StageWindow  # noqa: E402

win = None


def make_stage(winners: int = 1, prize_idx: int = 0) -> StageWindow:
    w = StageWindow()
    w.set_event("巡检活动")
    w.set_session(AppContext.session, AppContext.session.prizes[prize_idx], winners)
    w.resize(1280, 720)
    w.show()
    pump(0.5)
    return w


@check("G1 建大屏 → 窗口出现、奖项/活动名正确")
def g1():
    global win
    win = make_stage()
    assert win.isVisible(), "大屏没显示"
    assert win.width() >= 1000, f"宽度异常 {win.width()}"
    title = win._prize_name_lbl.text() if hasattr(win, "_prize_name_lbl") else ""
    ev = win._event_title.text() if hasattr(win, "_event_title") else ""
    assert "巡检活动" in ev, f"活动名没显示：{ev!r}"
    assert "一等奖" in title, f"奖项标题异常：{title!r}"
    assert len(win._candidate_names) == 8, f"候选池应 8 人，实得 {len(win._candidate_names)}"
    return f"{win.width()}x{win.height()}，{ev} / {title}，候选 {len(win._candidate_names)} 人"


@check("G2 按空格 → 倒计时 → 滚动 → 再按空格落定 1 名")
def g2():
    before = len(AppContext.session.results)
    QTest.keyClick(win, Qt.Key.Key_Space)
    # 两段式：第一下只是滚起来，得等现场喊停才落定
    # 倒计时 3 秒 + GO 之后再滚，给足 6 秒
    pump(6.0, until=lambda: win._scroll.is_manual_rolling)
    assert win._scroll.is_manual_rolling, "空格没把名字滚起来"
    QTest.keyClick(win, Qt.Key.Key_Space)
    pump(8.0, until=lambda: len(AppContext.session.results) > before)
    after = len(AppContext.session.results)
    assert after == before + 1, f"应新增 1 条，实增 {after - before}"
    r = AppContext.session.results[-1]
    assert r.participant.name.startswith("选手"), f"中奖者异常：{r.participant.name}"
    assert AppContext.session.prizes[0].remaining_quantity == 1, \
        f"库存应 1，实得 {AppContext.session.prizes[0].remaining_quantity}"
    shown = win._winner_reveal.isVisible() if hasattr(win, "_winner_reveal") else None
    return f"抽中 {r.participant.name}，库存剩 1，庆祝层显示={shown}"


@check("G3 再抽一次 → 不重复、库存归零")
def g3():
    names = {r.participant.name for r in AppContext.session.results}
    n0 = len(AppContext.session.results)
    QTest.keyClick(win, Qt.Key.Key_Space)
    pump(6.0, until=lambda: win._scroll.is_manual_rolling)
    QTest.keyClick(win, Qt.Key.Key_Space)
    pump(8.0, until=lambda: len(AppContext.session.results) > n0)
    assert len(AppContext.session.results) == n0 + 1, "第二次没抽出来"
    new = AppContext.session.results[-1].participant.name
    assert new not in names, f"重复中奖：{new}"
    assert AppContext.session.prizes[0].remaining_quantity == 0, "库存应归零"
    return f"再抽中 {new}，一等奖抽光"


@check("G4 库存 0 再按空格 → 不硬抽、有提示或自动换奖")
def g4():
    n0 = len(AppContext.session.results)
    QTest.keyClick(win, Qt.Key.Key_Space)
    # 自动切了别的奖项的话，会滚起来但不会自己停；停下再说
    pump(2.0, until=lambda: win._scroll.is_manual_rolling or len(AppContext.session.results) > n0)
    if win._scroll.is_manual_rolling:
        QTest.keyClick(win, Qt.Key.Key_Space)
    pump(8.0, until=lambda: len(AppContext.session.results) > n0)
    status = win._status_lbl.text() if hasattr(win, "_status_lbl") else ""
    if len(AppContext.session.results) > n0:
        r = AppContext.session.results[-1]
        assert r.prize.name != "一等奖", "一等奖已抽光却还在发一等奖"
        return f"自动切到「{r.prize.name}」抽中 {r.participant.name}"
    assert status, "既没抽奖也没提示"
    return f"未抽奖，提示「{status}」"


@check("G5 按右键 → 切奖项")
def g5():
    cur = win._current_prize_id
    QTest.keyClick(win, Qt.Key.Key_Right)
    pump(0.4)
    nxt = win._current_prize_id
    assert nxt != cur, f"右键没切换（还是 {cur}）"
    title = win._prize_name_lbl.text()
    return f"{cur} → {nxt}，标题「{title}」"


@check("G6 按 ESC → 大屏关闭")
def g6():
    QTest.keyClick(win, Qt.Key.Key_Escape)
    pump(0.8)
    assert not win.isVisible(), "ESC 没关掉大屏"
    return "已关闭"


print("=" * 70)
for name, status, msg in RES:
    print(f"[{status}] {name}")
    print(f"        {msg}")
print("=" * 70)
passed = sum(1 for _, s, _ in RES if s == "PASS")
print(f"{passed}/{len(RES)} 通过")
if ERRORS:
    print(ERRORS[0].strip()[-900:])
