r"""主界面的观感与动效断言：配色分层真的生效、数字真的在滚、切页真的会淡入。

样式表写对了不等于画出来对：这里直接 grab 控件看像素，
再用真实计时器跑一遍动画，看终值和中间值对不对。

用法：.\.venv\Scripts\python.exe tools\ui_audit\audit_ui_polish.py
"""
from __future__ import annotations

import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.chdir(tempfile.mkdtemp(prefix="cj_polish_"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QFrame, QPushButton  # noqa: E402

app = QApplication(sys.argv)

from app.context import AppContext  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402
from app.ui.widgets.count_up_label import CountUpLabel  # noqa: E402

AppContext.init()
ThemeManager.apply(app)

results: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    results.append((name, bool(cond), detail))


def pump(ms: int) -> None:
    end = time.monotonic() + ms / 1000
    while time.monotonic() < end:
        app.processEvents()
        time.sleep(0.005)


def _is_red(color, min_r=140, max_g=100) -> bool:
    return color.red() >= min_r and color.green() <= max_g and color.blue() <= max_g


# ---- 1. 侧栏选中项是一圈 1px 红框，且不加底色 ----
btn = QPushButton("抽奖中心")
btn.setObjectName("menuItem")
btn.setCheckable(True)
btn.setChecked(True)
btn.resize(220, 34)
btn.show()
pump(60)
img = btn.grab().toImage()
left = img.pixelColor(1, img.height() // 2)
mid = img.pixelColor(img.width() - 8, img.height() // 2)   # 避开左对齐的文字
check("选中菜单左沿是 1px 红框", _is_red(left), f"left={left.name()}")
check("选中菜单不加底色", mid.lightness() < 70, f"mid={mid.name()}")

btn.setChecked(False)
btn.clearFocus()          # 焦点框也是红的，先摘掉焦点再验"选中"这回事
btn.style().unpolish(btn)
btn.style().polish(btn)
pump(60)
img2 = btn.grab().toImage()
off = img2.pixelColor(1, img2.height() // 2)
check("未选中时红框消失", not _is_red(off), f"left={off.name()}")

# ---- 2. 统计卡是纯色 + 一圈边，不玩渐变 ----
card = QFrame()
card.setObjectName("statCard")
card.resize(240, 100)
card.show()
pump(60)
cimg = card.grab().toImage()
# 取同一竖线上的上下两点：横向取样会踩到圆角抗锯齿
topleft = cimg.pixelColor(cimg.width() // 2, 10)
bottomright = cimg.pixelColor(cimg.width() // 2, cimg.height() - 12)
check("统计卡是纯色（没有明暗渐变）", topleft.name() == bottomright.name(),
      f"{topleft.name()} vs {bottomright.name()}")
edge = cimg.pixelColor(cimg.width() // 2, 1)
check("统计卡靠 1px 边分层", edge.name() != topleft.name(),
      f"edge={edge.name()} fill={topleft.name()}")

# ---- 3. 主按钮是纯色红，不做上亮下暗 ----
prim = QPushButton("打开抽奖大屏")
prim.setObjectName("btnLaunch")
prim.resize(160, 40)
prim.show()
pump(60)
pimg = prim.grab().toImage()
ptop = pimg.pixelColor(pimg.width() // 2, 4)
pbot = pimg.pixelColor(pimg.width() // 2, pimg.height() - 5)
check("主按钮是红", _is_red(ptop), f"top={ptop.name()}")
check("主按钮纯色到底", pbot.name() == ptop.name(), f"{ptop.name()} vs {pbot.name()}")

# ---- 4. 数字滚动：先 0，再滚到终值 ----
num = CountUpLabel()
num.show()
num.set_count(36, 0, "", start=None)
check("滚动起点是 0", num.text() == "0", num.text())
pump(520)
check("滚到终值 36", num.text() == "36", num.text())

num.set_count(0.0, 1, "%", start=36.0)
check("百分比起点带一位小数", num.text() == "36.0%", num.text())
pump(520)
check("滚到 0.0%", num.text() == "0.0%", num.text())

num.set_count(10, 0, "", start=10.0)
check("目标没变就不重播", num.text() == "10", num.text())

# ---- 5. 切页淡入会自己收尾，不会把页面永久留在透明 ----
from app.ui.main_window import MainWindow  # noqa: E402

mw = MainWindow()
mw.resize(1200, 760)
mw.show()
pump(200)
mw._select_page("stats")
page = mw._pages["stats"]
check("切页时挂上了淡入效果", page.graphicsEffect() is not None)
pump(600)
check("淡入结束后效果已摘除", page.graphicsEffect() is None)
check("页面可见", page.isVisible())

# ---- 6. 连续快速切页不会串台 ----
for pid in ("stats", "prizes", "history", "stats"):
    mw._select_page(pid)
    pump(15)
pump(700)
check("快速切页后统计页无残留效果", mw._pages["stats"].graphicsEffect() is None)
check("快速切页后停在统计页", mw._stack.currentWidget() is mw._pages["stats"])

print("=" * 46)
for name, ok, detail in results:
    if ok:
        print(f"[ok] {name}")
    else:
        print(f"[FAIL] {name}  {detail}")
passed = sum(1 for _n, ok, _d in results if ok)
print("=" * 46)
print(f"{passed}/{len(results)} 通过")
raise SystemExit(0 if passed == len(results) else 1)
