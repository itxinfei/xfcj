r"""大屏皮肤的验收：四套配色、手动覆盖、字号倍率、显隐、时钟位置。

这些设置以前只落在 settings.json 里，界面一点变化都没有。
这个脚本盯的是「改了到底生不生效」，不是「字段存没存下来」。

用法：.\.venv\Scripts\python.exe tools\ui_audit\audit_stage_skin.py
"""
from __future__ import annotations

import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_skin_")
os.chdir(TMP)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication(sys.argv)

from app.context import AppContext  # noqa: E402
from app.core import LotteryEngine, Participant, Prize  # noqa: E402
from app.ui.stage_skin import ALL_SKINS, resolve  # noqa: E402
from app.ui.stage_window import StageWindow  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402

ThemeManager.apply(app)
AppContext.init()
from app.core.settings import Settings  # noqa: E402

AppContext.settings = Settings()
AppContext.load_default_session()

results: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    results.append((name, bool(cond), detail))


def seed():
    s = AppContext.session
    s.results.clear()
    s.participants.clear()
    s.prizes.clear()
    for i in range(8):
        s.participants.append(Participant(name=f"员工{i}", employee_id=f"E{i}"))
    s.prizes.append(Prize(name="一等奖", total_quantity=3, remaining_quantity=3))
    AppContext.save_session()
    return s


s = seed()
stage = StageWindow()
stage.resize(1600, 900)
stage.set_event("巡检活动", "副标题")
stage.set_session(s, s.prizes[0], winners_count=1)
stage.show()
app.processEvents()

# ---------------- 1. 四套配色 ----------------
for key in ALL_SKINS:
    st = AppContext.settings.stage
    st.theme = key
    stage.apply_skin()
    app.processEvents()
    skin = stage._skin
    check(f"配色 {key} 生效", skin.key == key, f"实际 {skin.key}")
    check(
        f"配色 {key} 底色写进窗口样式",
        skin.bg.lower() in stage.styleSheet().lower(),
        f"样式表里没有 {skin.bg}",
    )
    check(
        f"配色 {key} 文字色跟着换",
        skin.fg.lower() in stage._event_title.styleSheet().lower(),
        f"活动名样式 {stage._event_title.styleSheet()}",
    )
    check(
        f"配色 {key} 动效也换了",
        stage._scroll._skin.key == key and stage._grid._skin.key == key,
        f"滚动 {stage._scroll._skin.key} / 网格 {stage._grid._skin.key}",
    )

# ---------------- 2. 手动覆盖底色 ----------------
AppContext.settings.stage.theme = "deep"
AppContext.settings.stage.bg_override = "#101820"
stage.apply_skin()
app.processEvents()
check("自定义底色覆盖主题", stage._skin.bg == "#101820", f"{stage._skin.bg}")
check("自定义深底判定为深色", stage._skin.on_dark is True, f"{stage._skin.on_dark}")

AppContext.settings.stage.bg_override = "#F0F0F0"
stage.apply_skin()
app.processEvents()
check("自定义浅底判定为浅色", stage._skin.on_dark is False, f"{stage._skin.on_dark}")
AppContext.settings.stage.bg_override = None

# ---------------- 3. 字号倍率 ----------------
AppContext.settings.stage.font_scale = 1.6
stage.apply_skin()
app.processEvents()
check("字号倍率传进动效", stage._scroll._font_scale == 1.6,
      f"{stage._scroll._font_scale}")

AppContext.settings.stage.font_scale = 1.0
stage.apply_skin()
app.processEvents()

# ---------------- 4. 显隐 ----------------
def visibility(detail_name: str):
    return (
        stage._event_text_block.isVisibleTo(stage),
        stage._prize_block.isVisibleTo(stage),
        stage._nav_wrap.isVisibleTo(stage),
        stage._status_lbl.isVisibleTo(stage),
    )

st = AppContext.settings.stage
st.show_event = False
st.show_prize = False
st.show_round = False
st.show_hint = False
stage.apply_skin()
app.processEvents()
check("关掉四处显示后都藏了", visibility("x") == (False, False, False, False),
      f"{visibility('x')}")

st.show_event = True
st.show_prize = True
st.show_round = True
st.show_hint = True
stage.apply_skin()
app.processEvents()
check("打开后都回来了", visibility("y") == (True, True, True, True),
      f"{visibility('y')}")

st.show_stats = False
stage.apply_skin()
app.processEvents()
check("关掉人数统计", stage._prize_qty_lbl.isVisibleTo(stage) is False,
      "人数还在")
st.show_stats = True
stage.apply_skin()
app.processEvents()

# ---------------- 5. 数字时钟 ----------------
st.clock_show = True
st.clock_24h = True
st.clock_seconds = True
st.clock_pos = "tr"
stage.apply_skin()
app.processEvents()
clock = stage._clock
check("时钟显示出来", clock.isVisibleTo(stage) is True, "时钟没显示")
text = clock.text()
check("时钟是 HH:MM:SS 格式",
      len(text) == 8 and text[2] == ":" and text[5] == ":",
      f"文本 {text}")

st.clock_seconds = False
stage._tick_clock()
check("关掉秒后不再显示秒", len(clock.text()) == 5, f"文本 {clock.text()}")

st.clock_seconds = True
st.clock_24h = False
stage._tick_clock()
check("12 小时制带 AM/PM", clock.text().endswith(("AM", "PM")), f"文本 {clock.text()}")

st.clock_24h = True
stage._tick_clock()
geo_tr = clock.geometry()

st.clock_pos = "bl"
stage._place_clock()
check("换到左下角", clock.geometry().x() != geo_tr.x()
      and clock.geometry().y() != geo_tr.y(),
      f"{clock.geometry()} vs {geo_tr}")

st.clock_pos = "tr"
st.clock_show = False
stage.apply_skin()
app.processEvents()
check("关掉时钟后隐藏", clock.isVisibleTo(stage) is False, "时钟还露着")

st.clock_show = True
stage.apply_skin()
app.processEvents()

# ---------------- 6. 粒子开关 ----------------
AppContext.settings.animation.particles = False
stage.apply_skin()
app.processEvents()
check("关粒子后立刻清空", stage._particles._particles == []
      and stage._particles._enabled is False,
      f"粒子 {len(stage._particles._particles)} 个")
AppContext.settings.animation.particles = True
stage.apply_skin()
app.processEvents()
check("开粒子恢复", stage._particles._enabled is True, "没恢复")

# ---------------- 7. 纯色校验：没有渐变 ----------------
src = (ROOT.replace("\\", "/"))
grad_files = []
for rel in ("app/ui/widgets/effect_scroll.py",):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        if "QLinearGradient" in f.read():
            grad_files.append(rel)
check("大屏姓名不再用渐变填充", grad_files == [], f"仍在用渐变：{grad_files}")

# ---------------- 8. 设置保存后，已开着的大屏要跟着变 ----------------
from app.ui.main_window import MainWindow  # noqa: E402

win = MainWindow()
win.show()
app.processEvents()

if not stage.isVisible():
    stage.show()
app.processEvents()

AppContext.settings.stage.theme = "paper"
stage._skin = resolve("deep")  # 先按旧值，验证刷新这一步真的被调用了
win._reapply_stage_skin()
app.processEvents()
check("设置页保存后大屏立即换色", stage._skin.key == "paper", f"实际 {stage._skin.key}")
check("换色后时钟还在", stage._clock.isVisibleTo(stage) is True, "时钟没了")

AppContext.settings.stage.theme = "ink"
stage._skin = resolve("deep")
win._reapply_stage_skin()
app.processEvents()
check("再换一套也跟得上", stage._skin.key == "ink", f"实际 {stage._skin.key}")

print("=" * 78)
for name, ok, detail in results:
    print(f"[{'ok' if ok else 'FAIL'}] {name}" + ("" if ok else f" — {detail}"))
print("=" * 78)
good = sum(1 for r in results if r[1])
print(f"{good}/{len(results)} 通过")
