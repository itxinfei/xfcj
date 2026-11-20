r"""大屏抽奖流程的重复触发 / 层叠残留回归。

这里专门盯两个会"看着像重影 / 重复跳动"的结构性缺陷：
1. 动效 finished 信号被同一轮里重复 connect，一次结束驱动两次抽奖；
2. 揭晓时中央动效区没收起，大字号名字透过面板露出来。

用法：.\.venv\Scripts\python.exe tools\ui_audit\audit_stage_flow.py
"""
from __future__ import annotations

import os
import sys
import tempfile

os.chdir(tempfile.mkdtemp())
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtWidgets import QApplication

from app.context import AppContext
from app.core import Participant, Prize
from app.core.models import ParticipantStatus
from app.core.settings import Settings
from app.ui.stage_window import StageWindow
from app.ui.theme_manager import ThemeManager

PASS = 0
ALL = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global PASS, ALL
    ALL += 1
    if ok:
        PASS += 1
        print(f"[ok] {name}")
    else:
        print(f"[FAIL] {name}  {detail}")


def build_win(count: int = 12) -> StageWindow:
    app = QApplication.instance() or QApplication(sys.argv)
    ThemeManager.apply(app)
    if AppContext.session is None:
        AppContext.init()
        AppContext.settings = Settings()
        AppContext.load_default_session()
    session = AppContext.session
    session.results.clear()
    session.participants.clear()
    session.prizes.clear()
    for i in range(count):
        session.participants.append(Participant(name=f"员工{i}", employee_id=f"E{i}"))
    session.prizes.append(Prize(name="一等奖", total_quantity=3, remaining_quantity=3))
    AppContext.save_session()
    win = StageWindow()
    win.resize(1600, 900)
    win.set_session(session, session.prizes[0], 2, False, None)
    return win


def main() -> int:
    app = QApplication.instance() or QApplication(sys.argv)
    win = build_win()

    # --- 1. 动效结束信号只驱动一次 ---
    plan: list[int] = []
    win._run_effect = lambda idx: plan.append(idx)
    win._scroll.finished.emit()
    check("scroll.finished 只触发一次下一轮", plan == [0], f"实际调用 {len(plan)} 次: {plan}")

    plan.clear()
    win._grid.finished.emit()
    check("grid.finished 只触发一次下一轮", plan == [0], f"实际调用 {len(plan)} 次: {plan}")

    plan.clear()
    win._slot.finished.emit()
    check("slot.finished 只触发一次下一轮", plan == [0], f"实际调用 {len(plan)} 次: {plan}")

    # --- 2. 连抽两人：每 emit 一次只新增一个中奖者 ---
    win2 = build_win()
    win2._pending_results.clear()
    win2._run_effect(0)
    first = len(win2._pending_results)
    win2._scroll.finished.emit()
    second = len(win2._pending_results)
    check("第一次结束后中奖者 +1", second - first == 1, f"{first} -> {second}")
    win2._scroll.finished.emit()
    third = len(win2._pending_results)
    check("第二次结束后中奖者到齐且不超抽", third == 2, f"{second} -> {third}")

    # --- 3. 揭晓时收起动效区 ---
    win3 = build_win()
    win3._pending_results.clear()
    win3._run_effect(0)
    win3._effects_stack.show()
    win3._finish_round()
    check("揭晓时中央动效区已收起", win3._effects_stack.isHidden())
    check("揭晓面板已显示", not win3._winner_reveal.isHidden())

    # --- 4. 下一轮开始把动效区放回来 ---
    win3._winner_reveal.hide()
    win3.start_draw()
    check("下一轮抽奖恢复动效区", not win3._effects_stack.isHidden())

    # --- 5. 各动效层都是不透明重绘 ---
    from PySide6.QtCore import Qt

    for label, w in (("scroll", win3._scroll), ("grid", win3._grid),
                     ("slot", win3._slot), ("countdown", win3._countdown),
                     ("particles", win3._particles)):
        opaque = w.testAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        no_bg = w.testAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)
        check(f"{label} 层整块铺底（不自留残影）", opaque and not no_bg,
              f"opaque={opaque} noSysBg={no_bg}")

    # --- 6. 真跑一轮（让定时器自然走完），看滚动被启动几次 ---
    import time

    win4 = build_win()
    win4.show()
    app.processEvents()
    starts: list[int] = []
    real_start = win4._scroll.start

    def spy(*args, **kwargs):
        starts.append(1)
        return real_start(*args, **kwargs)

    win4._scroll.start = spy
    win4._run_effect(0)
    deadline = time.time() + 12
    while time.time() < deadline and win4._winner_reveal.isHidden():
        app.processEvents()
        time.sleep(0.01)
    check("真跑一轮：2 名只滚动 2 次", len(starts) == 2, f"滚动启动 {len(starts)} 次")
    check("真跑一轮：最终弹出揭晓面板", not win4._winner_reveal.isHidden())
    check("真跑一轮：中奖者正好 2 人", len(win4._pending_results) == 2,
          f"实际 {len(win4._pending_results)} 人")
    win4.close()

    print("=" * 40)
    print(f"{PASS}/{ALL} 通过")
    return 0 if PASS == ALL else 1


if __name__ == "__main__":
    raise SystemExit(main())
