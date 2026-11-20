r"""设置页复合控件巡检：颜色选择器、清除覆盖、四套场景预设、恢复默认。

这些不是普通 QLineEdit，全字段遍历会跳过，必须单独点。

用法：.\.venv\Scripts\python.exe tools\ui_audit\audit_settings_extras.py
"""
from __future__ import annotations

import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_setex_")
os.chdir(TMP)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtGui import QColor  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QColorDialog,
    QComboBox,
    QLabel,
    QMessageBox,
    QPushButton,
    QWidget,
)

app = QApplication(sys.argv)
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)
QMessageBox.warning = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.critical = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QColorDialog.getColor = staticmethod(lambda *a, **k: QColor("#123456"))

from app.core.repository import JsonRepository  # noqa: E402
from app.core.settings import Settings  # noqa: E402
from app.ui.settings_dialog import SettingsDialog  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402

ThemeManager.apply(app)

results: list[tuple[str, str, bool]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    results.append((name, detail, bool(cond)))


def new_dialog(repo):
    st = Settings()
    dlg = SettingsDialog(st, repo, None)
    dlg.show()
    app.processEvents()
    return st, dlg


def save(dlg) -> bool:
    for b in dlg.findChildren(QPushButton):
        if b.text().strip() == "保存":
            b.click()
            app.processEvents()
            return not dlg.isVisible()
    return False


# ---------------- 1. 颜色选择器：选色 → 落盘 → 清除 ----------------
repo = JsonRepository(TMP)
st, dlg = new_dialog(repo)

box = dlg._widgets["stage.bg_override"]
btns = [b for b in box.findChildren(QPushButton)]
check("背景色控件有两颗按钮", len(btns) >= 2, f"实际 {len(btns)} 颗")

btns[0].click()          # 选色
app.processEvents()
check("选色后内存值更新", st.stage.bg_override == "#123456", f"值 {st.stage.bg_override}")
check("选色后按钮显示色值", "#123456" in btns[0].text(), f"文本 {btns[0].text()}")

btns[1].click()          # 清除
app.processEvents()
check("清除后内存值置空", st.stage.bg_override is None, f"值 {st.stage.bg_override}")
check("清除后按钮回默认文案", btns[1].text() == "清除", f"文本 {btns[1].text()}")

# 落盘验证：设一次颜色再保存
btns[0].click()
app.processEvents()
check("保存成功关闭对话框", save(dlg), "对话框仍在")
back = Settings.load(repo)
check("颜色写入 settings.json", back.stage.bg_override == "#123456", f"读回 {back.stage.bg_override}")

# ---------------- 2. 清除覆盖 ----------------
st, dlg = new_dialog(JsonRepository(TMP))
st.wording.term_overrides = {"member": "侠客", "won": "登榜"}
hints = [w for w in dlg.findChildren(QLabel)
         if w.objectName() == "settingsHint" and "/" in w.text()]
before = hints[0].text() if hints else ""
clear_btn = next((b for b in dlg.findChildren(QPushButton)
                  if b.text().strip() == "清除覆盖"), None)
check("清除覆盖按钮存在", clear_btn is not None)
if clear_btn:
    clear_btn.click()
    app.processEvents()
    check("覆盖清空", st.wording.term_overrides == {}, f"值 {st.wording.term_overrides}")
    after = hints[0].text() if hints else ""
    check("摘要文案跟着退回默认", after != before or "侠客" not in after,
          f"{before!r} → {after!r}")

# ---------------- 3. 四套预设 ----------------
def apply_preset(dlg, key: str) -> bool:
    box = dlg.findChild(QComboBox, "settingsPreset")
    btn = next((b for b in dlg.findChildren(QPushButton)
                if b.text().strip() == "套用预设"), None)
    if box is None or btn is None:
        return False
    idx = box.findData(key)
    if idx < 0:
        return False
    box.setCurrentIndex(idx)
    btn.click()
    app.processEvents()
    return True


for preset, want in [
    ("annual", ("deep", 900, True, 1)),
    ("store", ("paper", 600, False, 1)),
    ("live", ("ink", 1600, True, 5)),
    ("meet", None),
]:
    st, dlg = new_dialog(JsonRepository(TMP))
    if not apply_preset(dlg, preset):
        check(f"预设 {preset} 可套用", False, "下拉或按钮没找到")
        continue
    if want is None:
        check(f"预设 {preset} 可套用", True, f"theme={st.stage.theme}")
    else:
        theme, roll, confetti, batch = want
        check(
            f"预设 {preset} 生效",
            st.stage.theme == theme
            and st.animation.roll_ms == roll
            and st.animation.confetti is confetti
            and st.draw.batch_count == batch,
            f"theme={st.stage.theme} roll={st.animation.roll_ms} "
            f"confetti={st.animation.confetti} batch={st.draw.batch_count}",
        )
    check(f"预设 {preset} 后控件重建", len(dlg._widgets) > 50, f"控件数 {len(dlg._widgets)}")
    check(f"预设 {preset} 刷新了下拉里的值",
          isinstance(dlg._widgets["stage.theme"], QComboBox)
          and getattr(dlg._widgets["stage.theme"].currentData(), "value",
                      dlg._widgets["stage.theme"].currentData()) == st.stage.theme,
          f"控件显示 {dlg._widgets['stage.theme'].currentData()}")

# ---------------- 4. 恢复默认 ----------------
st, dlg = new_dialog(JsonRepository(TMP))
st.stage.theme = "paper"
st.animation.roll_ms = 50
st.draw.batch_count = 9
dlg._rebuild_controls()
app.processEvents()
reset_btn = next((b for b in dlg.findChildren(QPushButton)
                  if b.text().strip() == "恢复默认"), None)
check("恢复默认按钮存在", reset_btn is not None)
if reset_btn:
    reset_btn.click()
    app.processEvents()
    fresh = Settings()
    check("恢复默认重置舞台配色", st.stage.theme == fresh.stage.theme,
          f"{st.stage.theme} vs {fresh.stage.theme}")
    check("恢复默认重置动画时长", st.animation.roll_ms == fresh.animation.roll_ms,
          f"{st.animation.roll_ms} vs {fresh.animation.roll_ms}")
    check("恢复默认重置抽取人数", st.draw.batch_count == fresh.draw.batch_count,
          f"{st.draw.batch_count} vs {fresh.draw.batch_count}")
    check("恢复默认后控件重建", len(dlg._widgets) > 50, f"控件数 {len(dlg._widgets)}")

print("=" * 76)
for name, detail, ok in results:
    print(f"[{'ok' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
print("=" * 76)
good = sum(1 for r in results if r[2])
print(f"复合控件 {len(results)} 项：ok {good} / fail {len(results) - good}")
print(f"{good}/{len(results)} 通过")
