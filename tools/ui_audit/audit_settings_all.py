r"""设置页全字段巡检：每个控件改值 → 保存 → 重载 → 逐字段比对。

这是「设置里到底有多少项真能改」的直接证据：不是看界面有没有控件，
而是改完值、落盘、再读回来一致。

用法：.\.venv\Scripts\python.exe tools\ui_audit\audit_settings_all.py
"""
from __future__ import annotations

import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_setall_")
os.chdir(TMP)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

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

app = QApplication(sys.argv)
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)
QMessageBox.warning = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.critical = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.information = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)

from app.core.repository import JsonRepository  # noqa: E402
from app.core.settings import Settings  # noqa: E402
from app.ui.settings_dialog import SettingsDialog  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402

ThemeManager.apply(app)
repo = JsonRepository(TMP)
st = Settings()
dlg = SettingsDialog(st, repo, None)
dlg.show()
app.processEvents()

COLOR_KEYS = ("color", "bg", "fg", "background", "foreground")

expect: dict[str, object] = {}
skipped: list[tuple[str, str]] = []

for key, w in dlg._widgets.items():
    try:
        if isinstance(w, QCheckBox):
            w.setChecked(not w.isChecked())
            expect[key] = w.isChecked()
        elif isinstance(w, QSpinBox):
            cand = w.value() + 1
            w.setValue(cand if cand <= w.maximum() else w.minimum())
            expect[key] = w.value()
        elif isinstance(w, QDoubleSpinBox):
            cand = round(w.value() + 0.5, 2)
            if cand > w.maximum():
                cand = w.minimum()
            w.setValue(cand)
            expect[key] = round(w.value(), 4)
        elif isinstance(w, QComboBox):
            if w.count() > 1:
                w.setCurrentIndex((w.currentIndex() + 1) % w.count())
            data = w.currentData()
            expect[key] = getattr(data, "value", data)
        elif isinstance(w, QLineEdit):
            if any(k in key for k in COLOR_KEYS):
                w.setText("#123456")
            else:
                w.setText((w.text() + "X")[:60])
            expect[key] = w.text()
        else:
            skipped.append((key, type(w).__name__))
    except Exception as e:  # noqa: BLE001
        skipped.append((key, f"赋值失败：{e}"))

app.processEvents()

for b in dlg.findChildren(QPushButton):
    if b.text().strip() == "保存":
        b.click()
        break
app.processEvents()

rows: list[tuple[str, str, str, str]] = []
back = Settings.load(repo)

if dlg.isVisible():
    rows.append(("<<保存>>", "-", "-", "对话框没关，可能校验没过"))

for key, want in expect.items():
    section, field = key.split(".", 1)
    model = getattr(back, section, None)
    if model is None:
        rows.append((key, "待确定", "<缺分组>", "MISMATCH"))
        continue
    got = getattr(model, field, "<缺字段>")
    got_cmp = getattr(got, "value", got)
    want_cmp = getattr(want, "value", want)
    if isinstance(want_cmp, float):
        ok = got_cmp is not None and abs(float(got_cmp) - float(want_cmp)) < 1e-6
    else:
        ok = got_cmp == want_cmp
    rows.append((key, str(want_cmp), str(got_cmp), "ok" if ok else "MISMATCH"))

print("=" * 88)
wkey = max(len(r[0]) for r in rows) if rows else 10
for key, want, got, status in rows:
    line = f"{key:<{wkey}} | 设 {want:<18.18} | 得 {got:<18.18} | {status}"
    print(line)
print("=" * 88)
ok = sum(1 for r in rows if r[3] == "ok")
bad = [r for r in rows if r[3] != "ok"]
print(f"设置项 {len(rows)} 个：ok {ok} / 不一致 {len(bad)} / 跳过 {len(skipped)}")
for key, why in skipped:
    print(f"  跳过 {key}（{why}）")
if bad:
    print("不一致字段：")
    for r in bad:
        print(f"  {r[0]} 设 {r[1]} 得 {r[2]}")
print(f"{ok}/{len(rows)} 通过")
