"""临时：全站交互点击巡检。

把所有页面的按钮逐个 click()，记录异常；模态对话框自动关闭，
文件选择框打桩成"取消"，避免脚本卡住。数据写到临时目录，不碰项目 data/。
"""
from __future__ import annotations

import os
import sys
import tempfile
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_audit_")
os.chdir(TMP)

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QWidget,
)

ERRORS: list[str] = []
MODALS: list[str] = []
DIALOGS: list[str] = []


def _hook(t, v, tb):
    ERRORS.append("".join(traceback.format_exception(t, v, tb)))


sys.excepthook = _hook

QMessageBox.information = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.warning = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.critical = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.No)
QMessageBox.about = staticmethod(lambda *a, **k: None)


def _no_file(*a, **k):
    DIALOGS.append(str(a[:2]))
    return ("", "")


QFileDialog.getOpenFileName = staticmethod(_no_file)
QFileDialog.getSaveFileName = staticmethod(_no_file)
QFileDialog.getExistingDirectory = staticmethod(lambda *a, **k: "")

app = QApplication(sys.argv)

from app.context import AppContext  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402
from app.ui.main_window import MainWindow  # noqa: E402

ThemeManager.apply(app)
AppContext.init()
AppContext.load_default_session()

win = MainWindow()
win.resize(1440, 900)
win.show()
app.processEvents()


def close_modal() -> None:
    w = QApplication.activeModalWidget()
    if w is not None:
        MODALS.append(type(w).__name__)
        w.close()


guard = QTimer()
guard.timeout.connect(close_modal)
guard.start(150)

SKIP = {"删除", "清空", "清空列表", "恢复默认"}

rows: list[tuple[str, str, str]] = []
total_buttons = 0
clicked = 0
skipped = 0

for pid, page in list(win._pages.items()):
    win._select_page(pid)
    for _ in range(2):
        app.processEvents()
    for btn in page.findChildren(QPushButton):
        if btn.objectName() == "menuItem":
            continue
        if not btn.isVisible():
            continue
        total_buttons += 1
        text = btn.text().strip() or btn.objectName() or "(无标题)"
        if text in SKIP:
            skipped += 1
            rows.append((pid, text, "skip(破坏性)"))
            continue
        before = len(ERRORS)
        try:
            btn.click()
        except Exception:
            ERRORS.append(traceback.format_exc())
        for _ in range(2):
            app.processEvents()
        guard.timeout.disconnect()
        guard.timeout.connect(close_modal)
        clicked += 1
        status = "ERR" if len(ERRORS) > before else "ok"
        rows.append((pid, text, status))

print(f"页面数={len(win._pages)} 按钮总数={total_buttons} 已点击={clicked} 跳过={skipped}")
print("-" * 70)
for pid, text, status in rows:
    print(f"{pid:24s} | {text:24s} | {status}")

print("-" * 70)
print(f"模态框={len(MODALS)} 文件框={len(DIALOGS)} 异常={len(ERRORS)}")
for e in ERRORS[:12]:
    print("----")
    print(e.strip()[-600:])
