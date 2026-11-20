r"""针对可疑按钮做精确核对：编辑、删除、作废、补抽、历史删除、导入奖品。"""
from __future__ import annotations

import csv
import os
import sys
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_probe_")
os.chdir(TMP)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtWidgets import (  # noqa: E402
    QApplication, QFileDialog, QInputDialog, QMessageBox, QPushButton, QTabWidget,
)

app = QApplication(sys.argv)

from app.context import AppContext  # noqa: E402
from app.core import Participant, Prize, LotteryEngine  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402

ThemeManager.apply(app)
AppContext.init()

PRIZE_CSV = os.path.join(TMP, "prize_fixture.csv")
with open(PRIZE_CSV, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["奖品名称", "数量", "类别"])
    w.writerow(["巡检奖品A", "2", "二等奖"])

QInputDialog.getText = staticmethod(lambda *a, **k: ("巡检改名", True))
QInputDialog.getInt = staticmethod(lambda *a, **k: (7, True))
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)
QMessageBox.information = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.warning = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (PRIZE_CSV, ""))
QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (os.path.join(TMP, "x.csv"), ""))

from app.ui.main_window import MainWindow  # noqa: E402

win = MainWindow()
win.show()
app.processEvents()


def seed():
    s = AppContext.session
    s.results.clear(); s.participants.clear(); s.prizes.clear()
    for i in range(6):
        s.participants.append(Participant(name=f"员工{i}", employee_id=f"E{i}"))
    s.prizes.append(Prize(name="一等奖", total_quantity=3, remaining_quantity=3))
    s.prizes.append(Prize(name="二等奖", total_quantity=4, remaining_quantity=4))
    LotteryEngine(s).draw_batch(2, s.prizes[0].id)
    AppContext.save_session()


def pump(t=0.4):
    t0 = time.time()
    while time.time() - t0 < t:
        app.processEvents()
        time.sleep(0.02)


def btn(page, text):
    for b in page.findChildren(QPushButton):
        if b.text().strip() == text:
            return b
    raise AssertionError("no btn " + text)


print("== 奖品编辑 ==")
seed(); win._select_page("prizes"); pump()
p = win._pages["prizes"]
before = [(x.name, x.total_quantity, x.remaining_quantity) for x in AppContext.session.prizes]
btn(p, "编辑").click(); pump()
after = [(x.name, x.total_quantity, x.remaining_quantity) for x in AppContext.session.prizes]
print("before", before)
print("after ", after)

print("== 奖品删除 ==")
seed(); win._select_page("prizes"); pump()
p = win._pages["prizes"]
n0 = len(AppContext.session.prizes)
btn(p, "删除").click(); pump()
print("奖项数", n0, "→", len(AppContext.session.prizes))

print("== 作废 ==")
seed(); win._select_page("void"); pump()
p = win._pages["void"]
print("void 页按钮：", [b.text() for b in p.findChildren(QPushButton)])
qty0 = AppContext.session.prizes[0].remaining_quantity
n_void0 = sum(1 for r in AppContext.session.results if r.is_voided)
btn(p, "作废").click(); pump()
qty1 = AppContext.session.prizes[0].remaining_quantity
n_void1 = sum(1 for r in AppContext.session.results if r.is_voided)
print("库存", qty0, "→", qty1, "| 作废数", n_void0, "→", n_void1)

print("== 补抽 ==")
p = win._pages["void"]
n0 = len(AppContext.session.results)
has = [b.text() for b in p.findChildren(QPushButton)]
print("补抽按钮存在：", "补抽" in has)
if "补抽" in has:
    btn(p, "补抽").click(); pump()
print("结果数", n0, "→", len(AppContext.session.results))

print("== 历史删除 ==")
try:
    AppContext.sqlite_repo.upsert_session(AppContext.session)
    for r in AppContext.session.results:
        AppContext.sqlite_repo.insert_result(r)
except Exception as e:
    print("db 写入失败", e)
win._select_page("history"); pump(0.5)
p = win._pages["history"]
n0 = len(AppContext.sqlite_repo.list_sessions())
print("会话数", n0, "按钮", [b.text() for b in p.findChildren(QPushButton)][:6])
if "删除" in [b.text() for b in p.findChildren(QPushButton)]:
    btn(p, "删除").click(); pump(0.5)
print("删除后会话数", len(AppContext.sqlite_repo.list_sessions()))

print("== 导入奖品（切到第二个 Tab）==")
win._select_page("import"); pump()
p = win._pages["import"]
tabs = p.findChildren(QTabWidget)[0]
tabs.setCurrentIndex(1)
pump(0.2)
for b in tabs.widget(1).findChildren(QPushButton):
    if b.text().strip() == "选择文件…":
        b.click(); pump()
n_prize0 = len(AppContext.session.prizes)
for b in tabs.widget(1).findChildren(QPushButton):
    if b.text().strip() == "导入奖品":
        b.click(); pump()
print("奖项", n_prize0, "→", len(AppContext.session.prizes))

if ERRORS := []:
    pass
