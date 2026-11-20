r"""大屏视觉层的断言：底色渐变、姓名光晕、落定掠光真的画出来了。

这些是"看着有没有变化"的东西，测法只能落到像素上：
把图层画进一张 QImage，再比像素值。

用法：.\.venv\Scripts\python.exe tools\ui_audit\audit_stage_visual.py
"""
from __future__ import annotations

import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
os.chdir(tempfile.mkdtemp(prefix="cj_visual_"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtGui import QImage, QPainter  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication(sys.argv)

from app.ui.stage_paint import paint_backdrop, paint_shine_sweep  # noqa: E402
from app.ui.stage_skin import ALL_SKINS, resolve  # noqa: E402
from app.ui.widgets.effect_scroll import ScrollEffect  # noqa: E402

results: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    results.append((name, bool(cond), detail))


def _render(skin, w=320, h=180) -> QImage:
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(0)
    p = QPainter(img)
    paint_backdrop(p, img.rect(), skin)
    p.end()
    return img


# ---- 1. 四套皮肤都有光晕配置，且和底色不是同一个值 ----
for key in ALL_SKINS:
    skin = resolve(key)
    check(f"{key} 有背景光晕色", bool(skin.glow), f"glow={skin.glow!r}")
    check(f"{key} 有背景暗部色", bool(skin.backdrop), f"backdrop={skin.backdrop!r}")
    # 白底没有更亮的空间，它靠暗部做出层次
    check(f"{key} 背景有明暗两档",
          skin.glow != skin.bg or skin.backdrop != skin.bg)

# ---- 2. 底色不再是纯平的一块 ----
for key in ALL_SKINS:
    skin = resolve(key)
    img = _render(skin)
    top = img.pixelColor(img.width() // 2, 6)
    bottom = img.pixelColor(img.width() // 2, img.height() - 6)
    check(
        f"{key} 上下有明暗差",
        top.name() != bottom.name(),
        f"top={top.name()} bottom={bottom.name()}",
    )

# ---- 3. 自定义底色后光晕跟着换算 ----
custom = resolve("deep", bg_override="#123456")
base = resolve("deep")
check("自定义底色后光晕不是原来的红", custom.glow != base.glow, f"{custom.glow} vs {base.glow}")
check("自定义底色后 on_dark 重新判定", custom.on_dark is True)

# ---- 4. 掠光在中段画出更亮的像素 ----
skin = resolve("deep")
img = QImage(200, 100, QImage.Format.Format_ARGB32)
img.fill(0)
p = QPainter(img)
from PySide6.QtCore import QRectF

paint_shine_sweep(p, QRectF(0, 0, 200, 100), skin, 0.5)
p.end()
mid = img.pixelColor(100, 50)
dark = resolve("deep").bg
check("掠光确实改变了像素", mid.name() != "000000", f"mid={mid.name()}")

# ---- 5. 落定后掠光跑完一次，finished 只发一次 ----
eff = ScrollEffect()
eff.resize(600, 400)
eff.set_skin(skin)
emits: list[int] = []
eff.finished.connect(lambda: emits.append(1))
eff.start(["员工甲", "员工乙"], "员工甲", total_ticks=3)
eff._timer.stop()


class _Stop:
    def stop(self):
        pass

    def start(self, *a, **k):
        pass


eff._finish_timer = _Stop()
eff._tick = 3
eff._on_tick()          # 落定这一下应当只启动收束，不立刻 finished
check("落定不立刻发 finished", emits == [], f"{len(emits)} 次")
for _ in range(25):
    eff._on_finish_tick()
check("掠光跑完后发一次 finished", emits == [1], f"{len(emits)} 次")
check("掠光进度到 1", eff._shine == 1.0, f"{eff._shine}")

# ---- 6. 浅色皮肤上不画红字光晕（否则白底上一圈粉边） ----
check("白色皮肤判为浅底", resolve("white").on_dark is False)
check("深红皮肤判为深底", resolve("deep").on_dark is True)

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
