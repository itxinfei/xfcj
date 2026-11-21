r"""生成 README 引用的界面图。

产物直接写进 docs/screenshots/，README 按编号引用，改完界面重跑一次即可：

    .\.venv\Scripts\python.exe tools\capture_readme_shots.py

跑之前在临时目录里切一下，种的是假数据，不碰真实 data/。
"""
from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ["QT_QPA_PLATFORM"] = "offscreen"
TMP = tempfile.mkdtemp(prefix="cj_shots_")
os.chdir(TMP)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtGui import QFont, QFontDatabase  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication(sys.argv)
app.setFont(QFont("Microsoft YaHei UI", 10))

# offscreen 平台不读系统字体表，中文会整片方块，得自己挂进来
for font_file in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc"):
    if Path(font_file).exists():
        QFontDatabase.addApplicationFont(font_file)

from app.context import AppContext  # noqa: E402
from app.core import Participant, Prize  # noqa: E402
from app.core.settings import Settings  # noqa: E402
from app.ui.main_window import MainWindow  # noqa: E402
from app.ui.stage_window import StageWindow  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402

OUT = ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)

ThemeManager.apply(app, "light")
AppContext.init()
AppContext.settings = Settings()
AppContext.load_default_session()


def seed() -> None:
    """36 人 / 3 个奖项，够填满一屏表格和三张奖品卡。"""
    s = AppContext.session
    s.name = "心飞为你飞 2026 年度盛典"
    s.description = "幸运抽奖 · 好运连连"
    s.results.clear()
    s.participants.clear()
    s.prizes.clear()
    depts = ("技术部", "市场部", "人事部")
    for i in range(36):
        p = Participant(
            name=f"员工{i:02d}",
            employee_id=f"XF{i:03d}",
            department=depts[i % 3],
            phone=f"1381234{8000 + i:04d}"[:11],
        )
        s.participants.append(p)
    for name, qty, cat in (
        ("特等奖 · 华为 MateBook", 1, "grand"),
        ("一等奖 · 小米手机", 3, "first"),
        ("二等奖 · 空气炸锅", 6, "second"),
    ):
        s.prizes.append(Prize(name=name, total_quantity=qty,
                              remaining_quantity=qty, category=cat))
    AppContext.save_session()


def settle(ms: int = 520) -> None:
    end = time.monotonic() + ms / 1000
    while time.monotonic() < end:
        app.processEvents()
        time.sleep(0.01)


def shot(widget, name: str) -> None:
    path = OUT / name
    widget.grab().save(str(path))
    print(f"  {name}")


seed()

win = MainWindow()
win.resize(1440, 900)
win.show()

win._select_page("lottery")
settle(600)
shot(win, "01_lottery.png")

win._select_page("participants")
settle(420)
shot(win, "02_participants.png")

win._select_page("prizes")
settle(420)
shot(win, "03_prizes.png")

# 五套主题各来一张：明亮已在 01 里，这里换另外四套。
# 走顶栏那个下拉真实切换，顺带验证下拉当前项和实际配色是同步的。
for idx, theme_id in enumerate(("xinfei", "cinnabar", "celadon", "ink"), start=1):
    win._theme_select.setCurrentIndex(idx)
    win._select_page("lottery")
    settle(480)
    shot(win, f"0{idx + 3}_theme_{theme_id}.png")

win._theme_select.setCurrentIndex(0)
win._select_page("lottery")
settle(300)

# 大屏：待抽一帧，滚动中一帧。皮肤是大屏自己的，不跟主控主题走。
session = AppContext.session
stage = StageWindow()
stage.resize(1600, 900)
stage.set_event(session.name, "三楼宴会厅 · 19:00 开始")
stage.set_session(session, session.prizes[1], winners_count=3)
stage.show()
settle(360)
shot(stage, "08_stage_idle.png")

stage._scroll._display_text = stage._candidate_names[5]
stage._scroll._placeholder = False      # 这一帧是"抽奖中"，不是待抽占位
stage._scroll.show()
stage._effects_stack.setCurrentWidget(stage._scroll)
stage._effects_stack.show()
settle(240)
shot(stage, "09_stage_rolling.png")

stage.close()
win.close()
print(f"\n输出目录：{OUT}")
