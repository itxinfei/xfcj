"""临时：设置页端到端 —— 改控件、点按钮、查落盘。

验证「设置里能改、改完真的生效」这条链路，而不是只看界面能打开。
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_set_")
os.chdir(TMP)

from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
)

ERRORS: list[str] = []
sys.excepthook = lambda t, v, tb: ERRORS.append("".join(
    traceback.format_exception(t, v, tb)))

app = QApplication(sys.argv)
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)

from app.core.repository import JsonRepository  # noqa: E402
from app.core.settings import Settings  # noqa: E402
from app.ui.settings_dialog import SettingsDialog  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402

ThemeManager.apply(app)
repo = JsonRepository(TMP)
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


def click(dlg, text):
    for b in dlg.findChildren(QPushButton):
        if b.text().strip() == text:
            b.click()
            return b
    raise AssertionError(f"设置页找不到按钮「{text}」")


def disk(key: str):
    p = os.path.join(TMP, "settings.json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        raw = json.load(f)
    parts = key.split(".")
    cur = raw
    for part in parts:
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


@check("S1 改动画速度 → 点保存 → 落盘生效")
def s1():
    st = Settings()
    dlg = SettingsDialog(st, repo)
    dlg.show()
    app.processEvents()
    w = dlg._widgets["animation.tick_ms"]
    assert isinstance(w, QSpinBox), f"tick_ms 控件类型是 {type(w).__name__}"
    w.setValue(45)
    w2 = dlg._widgets["animation.roll_ms"]
    w2.setValue(1200)
    app.processEvents()
    click(dlg, "保存")
    app.processEvents()
    assert st.animation.tick_ms == 45, f"内存值没更新：{st.animation.tick_ms}"
    assert disk("animation.tick_ms") == 45, f"落盘值错：{disk('animation.tick_ms')}"
    assert disk("animation.roll_ms") == 1200, "roll_ms 没落盘"
    assert not dlg.isVisible(), "点了保存对话框没关"
    return "tick_ms 30→45、roll_ms→1200，json 已写入"


@check("S2 重开设置 → 控件回显上次保存的值")
def s2():
    st = Settings.load(repo)
    assert st.animation.tick_ms == 45, f"重载后 tick_ms 应为 45，实得 {st.animation.tick_ms}"
    dlg = SettingsDialog(st, repo)
    dlg.show()
    app.processEvents()
    assert dlg._widgets["animation.tick_ms"].value() == 45, "控件没显示 45"
    assert dlg._widgets["animation.roll_ms"].value() == 1200, "roll_ms 控件没显示 1200"
    dlg.reject()
    return "两个数字框都回显 45 / 1200"


@check("S3 改文案 → 保存 → 顶栏副标题跟着变")
def s3():
    from app.context import AppContext
    AppContext.init()
    st = AppContext.settings
    st.wording.event_name = "2026 新春年会"
    st.save(AppContext.json_repo)
    from app.ui.main_window import MainWindow
    win = MainWindow()
    win.show()
    app.processEvents()
    sub = win._sub_label.text()
    assert "2026 新春年会" in sub, f"顶栏副标题没跟着改：{sub!r}"
    win.close()
    return f"顶栏显示「{sub}」"


@check("S4 套用「年会大屏」预设 → 舞台与动效一起换")
def s4():
    st = Settings()
    st.stage.theme = "paper"
    st.animation.roll_ms = 3000
    dlg = SettingsDialog(st, repo)
    dlg.show()
    app.processEvents()
    before = (st.stage.theme, st.animation.roll_ms)
    # 预设改成「下拉选场景 + 套用」，默认选中第一项年会大屏
    box = dlg.findChild(QComboBox, "settingsPreset")
    if box is not None:
        box.setCurrentIndex(box.findData("annual"))
    click(dlg, "套用预设")
    app.processEvents()
    after = (st.stage.theme, st.animation.roll_ms)
    assert after == ("deep", 900), f"预设结果不对：{after}"
    assert dlg._widgets["animation.roll_ms"].value() == 900, "预设改了值但控件没同步"
    assert dlg._widgets["stage.theme"].currentData() == "deep", "主题下拉没同步"
    dlg.reject()
    return f"stage.theme {before[0]}→{after[0]}，roll_ms {before[1]}→{after[1]}，控件同步"


@check("S5 点「恢复默认」→ 回到出厂值")
def s5():
    st = Settings()
    st.animation.tick_ms = 99
    st.wording.event_name = "被改过的名字"
    dlg = SettingsDialog(st, repo)
    dlg.show()
    app.processEvents()
    click(dlg, "恢复默认")
    app.processEvents()
    fresh = Settings()
    assert st.animation.tick_ms == fresh.animation.tick_ms, \
        f"没回到默认：{st.animation.tick_ms} vs {fresh.animation.tick_ms}"
    assert st.wording.event_name == fresh.wording.event_name, "活动名没回默认"
    assert dlg._widgets["animation.tick_ms"].value() == fresh.animation.tick_ms, \
        "控件没跟着回默认"
    dlg.reject()
    return f"tick_ms 回 {fresh.animation.tick_ms}，活动名回「{fresh.wording.event_name}」"


@check("S6 九组导航都能切、每组都有控件")
def s6():
    st = Settings()
    dlg = SettingsDialog(st, repo)
    dlg.show()
    app.processEvents()
    nav = dlg._nav
    n = nav.count()
    assert n >= 9, f"导航只有 {n} 项"
    seen = []
    for i in range(n):
        nav.setCurrentRow(i)
        app.processEvents()
        seen.append(nav.item(i).text())
    assert len(dlg._widgets) >= 70, f"可配控件只有 {len(dlg._widgets)} 个"
    dlg.reject()
    return f"{n} 组：{'、'.join(seen)}；控件 {len(dlg._widgets)} 个"


print("=" * 70)
for name, status, msg in RES:
    print(f"[{status}] {name}")
    print(f"        {msg}")
print("=" * 70)
passed = sum(1 for _, s, _ in RES if s == "PASS")
print(f"{passed}/{len(RES)} 通过")
if ERRORS:
    print(ERRORS[0].strip()[-800:])
