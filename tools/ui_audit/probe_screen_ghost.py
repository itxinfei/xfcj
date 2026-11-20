r"""抓真实屏幕像素，确认大屏动画层不留上一帧残影。

widget.grab() 会整块重绘，看不出残影；这里用 QScreen.grabWindow 读窗口在屏幕上的实际内容。
输出在仓库根 `_screenshots/ghost_*.png`，人工看一眼就知道有没有叠字。

用法：.\.venv\Scripts\python.exe tools\ui_audit\probe_screen_ghost.py
"""
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
os.chdir(tempfile.mkdtemp(prefix="cj_ghost_"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtWidgets import QApplication

app = QApplication(sys.argv)

from app.context import AppContext
from app.core import Participant, Prize
from app.core.settings import Settings
from app.ui.stage_window import StageWindow
from app.ui.theme_manager import ThemeManager

ThemeManager.apply(app)
AppContext.init()
AppContext.settings = Settings()
AppContext.load_default_session()

s = AppContext.session
s.results.clear()
s.participants.clear()
s.prizes.clear()
for i in range(12):
    s.participants.append(Participant(name=f"员工{i + 1}", employee_id=f"E{i}"))
s.prizes.append(Prize(name="一等奖", total_quantity=2, remaining_quantity=2))
AppContext.save_session()

stage = StageWindow()
stage.resize(1440, 900)
stage.set_session(s, s.prizes[0], 2)
stage.show()
stage.raise_()
stage.activateWindow()
app.processEvents()
time.sleep(0.6)

out = os.path.join(ROOT, "_screenshots")
os.makedirs(out, exist_ok=True)
scr = stage.screen()


def shot(tag: str) -> None:
    pm = scr.grabWindow(int(stage.winId()))
    pm.save(os.path.join(out, f"ghost_{tag}.png"))


# 滚动层：连续两帧，第二帧理论上不该带着第一帧的字
scroll = stage._scroll
stage._effects_stack.setCurrentWidget(scroll)
stage._effects_stack.show()
scroll.set_skin(stage._skin)
scroll.resize(stage._effects_stack.size())
scroll.show()

scroll._display_text = "员工甲"
scroll._scale = 1.6
scroll.update()
app.processEvents()
time.sleep(0.12)
shot("scroll_a")

scroll._display_text = "员工乙"
scroll._scale = 1.0
scroll.update()
app.processEvents()
time.sleep(0.12)
shot("scroll_b")

# 倒计时层：大数字缩到小数字，屏幕上看是否还留着大那一版
cd = stage._countdown
cd.set_skin(stage._skin)
cd.setGeometry(0, 90, stage.width(), stage.height() - 160)
cd.show()
cd.raise_()
cd._current = 3

cd._scale = 2.0
cd.update()
app.processEvents()
time.sleep(0.12)
shot("count_a")

cd._scale = 0.9
cd.update()
app.processEvents()
time.sleep(0.12)
shot("count_b")

print("已输出 ghost_scroll_a/b.png、ghost_count_a/b.png")
stage.close()
