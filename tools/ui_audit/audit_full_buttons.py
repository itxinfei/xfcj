r"""全功能按钮巡检：含破坏性按钮，在临时目录里真点。

覆盖十页的每一个 QPushButton（含列表行内的编辑/删除/查看），
每点一次都记录数据变化；破坏性按钮点完立即恢复种子数据，
所以同一页里后面的按钮仍然有东西可点。

用法：.\.venv\Scripts\python.exe tools\ui_audit\audit_full_buttons.py
"""
from __future__ import annotations

import copy
import csv
import os
import sys
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_all_")
os.chdir(TMP)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QDialog,
    QFileDialog,
    QInputDialog,
    QMessageBox,
    QPushButton,
)

app = QApplication(sys.argv)

from app.context import AppContext  # noqa: E402
from app.core import Participant, Prize, LotteryEngine  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402

ThemeManager.apply(app)
AppContext.init()

# ---------------- 打桩：所有模态框与文件框 ----------------
FAKE_DIR = os.path.join(TMP, "io")
os.makedirs(FAKE_DIR, exist_ok=True)
FIXTURE_CSV = os.path.join(TMP, "fixture.csv")
with open(FIXTURE_CSV, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["姓名", "工号", "部门", "手机号"])
    for i in range(8):
        w.writerow([f"导入{i}", f"I{i:03d}", "市场部", f"1390013{i:04d}"])

PRIZE_CSV = os.path.join(TMP, "prize_fixture.csv")
with open(PRIZE_CSV, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["奖品名称", "数量", "类别"])
    w.writerow(["巡检奖品A", "2", "二等奖"])
    w.writerow(["巡检奖品B", "1", "三等奖"])

QInputDialog.getText = staticmethod(lambda *a, **k: ("巡检改名", True))
QInputDialog.getInt = staticmethod(lambda *a, **k: (7, True))
QMessageBox.question = staticmethod(
    lambda *a, **k: QMessageBox.StandardButton.Yes
)
QMessageBox.information = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.warning = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.critical = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)

# 页面里自己搭的 QDialog（比如「参与范围」）走的是 exec()，没人点就会一直停在那儿。
# 巡检里一律按「取消」返回，按钮点得下去，数据也不会被改花。
QDialog.exec = lambda self, *a, **k: QDialog.DialogCode.Rejected

_save_counter = {"n": 0}


def _fake_save(*a, **k):
    _save_counter["n"] += 1
    return (os.path.join(FAKE_DIR, f"out_{_save_counter['n']}.csv"), "")


QFileDialog.getSaveFileName = staticmethod(_fake_save)


def _fake_open(*a, **k):
    title = (a[1] if len(a) > 1 else "") or ""
    if "奖品" in title:
        return (PRIZE_CSV, "")
    return (FIXTURE_CSV, "")


QFileDialog.getOpenFileName = staticmethod(_fake_open)

ERRORS: list[str] = []
sys.excepthook = lambda t, v, tb: ERRORS.append("".join(
    traceback.format_exception(t, v, tb)))

from app.ui.main_window import MainWindow  # noqa: E402

win = MainWindow()
win.resize(1440, 900)
win.show()
app.processEvents()


def seed() -> None:
    """把数据恢复到"一场正常进行中的抽奖"。"""
    s = AppContext.session
    s.results.clear()
    s.participants.clear()
    s.prizes.clear()
    for i in range(10):
        s.participants.append(Participant(
            name=f"员工{i}", employee_id=f"E{i:03d}",
            department=["技术部", "市场部", "人事部"][i % 3]))
    s.prizes.append(Prize(name="一等奖", total_quantity=3, remaining_quantity=3))
    s.prizes.append(Prize(name="二等奖", total_quantity=4, remaining_quantity=4))
    engine = LotteryEngine(s)
    engine.draw_batch(2, s.prizes[0].id)
    AppContext.save_session()
    try:
        AppContext.sqlite_repo.upsert_session(s)
        for r in s.results:
            AppContext.sqlite_repo.insert_result(r)
    except Exception:
        pass


def snapshot() -> tuple:
    s = AppContext.session
    return (len(s.participants), len(s.prizes), len(s.results),
            sum(p.remaining_quantity for p in s.prizes))


ROWS: list[tuple[str, str, str, str]] = []


def click_once(page_id: str, page, text: str) -> tuple[str, str]:
    before = snapshot()
    n_err = len(ERRORS)
    try:
        targets = [b for b in page.findChildren(QPushButton) if b.text().strip() == text]
        if not targets:
            return "skip", "按钮不在当前视图"
        targets[0].click()
        for _ in range(4):
            app.processEvents()
            time.sleep(0.03)
    except Exception as e:  # noqa: BLE001
        return "fail", f"抛出 {type(e).__name__}: {e}"
    if len(ERRORS) > n_err:
        return "fail", "槽函数里抛异常：" + ERRORS[n_err].strip().splitlines()[-1][:120]
    after = snapshot()
    if after != before:
        return "ok", f"数据 {before} → {after}"
    return "ok", "无数据变化（打开面板/提示类）"


PAGES = [
    ("lottery", "抽奖中心"),
    ("cover", "活动封面"),
    ("stage", "现场控制"),
    ("participants", "参与者"),
    ("prizes", "奖品管理"),
    ("history", "历史记录"),
    ("import", "导入名单"),
    ("export", "导出结果"),
    ("stats", "统计分析"),
    ("void", "作废/补抽"),
]

DESTRUCTIVE = {"清空", "删除", "重置库存", "恢复默认"}

for page_id, label in PAGES:
    seed()
    win._select_page(page_id)
    app.processEvents()
    page = win._pages[page_id]
    # 收集本页所有按钮文本（按出现顺序去重）
    texts: list[str] = []
    for b in page.findChildren(QPushButton):
        t = b.text().strip()
        if t and t not in texts:
            texts.append(t)
    for t in texts:
        seed()
        win._select_page(page_id)
        app.processEvents()
        status, msg = click_once(page_id, page, t)
        ROWS.append((label, t, status, msg))

print("=" * 78)
width_name = max(len(r[0]) for r in ROWS)
width_btn = max(len(r[1]) for r in ROWS)
for page_label, btn_text, status, msg in ROWS:
    print(f"{page_label:<{width_name}} | {btn_text:<{width_btn}} | {status:<4} | {msg}")
print("=" * 78)
ok = sum(1 for r in ROWS if r[2] == "ok")
skip = sum(1 for r in ROWS if r[2] == "skip")
fail = sum(1 for r in ROWS if r[2] == "fail")
print(f"按钮 {len(ROWS)} 个：ok {ok} / skip {skip} / fail {fail}")
print(f"{ok}/{len(ROWS)} 通过")
if ERRORS:
    print("首个异常栈尾部：")
    print(ERRORS[0].strip()[-600:])
