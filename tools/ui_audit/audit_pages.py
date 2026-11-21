"""临时：界面按钮端到端流程测试。

真点按钮 + 真断言结果：新增参与者、去重、新增奖项、选文件、导入到系统。
弹窗用打桩替代（模态框在自动化里没法手填），其余走真实槽函数。
"""
from __future__ import annotations

import csv
import os
import sys
import tempfile
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_ui_")
os.chdir(TMP)

from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QFileDialog,
    QInputDialog,
    QMessageBox,
    QPushButton,
    QTabWidget,
)

ERRORS: list[str] = []


def _hook(t, v, tb):
    ERRORS.append("".join(traceback.format_exception(t, v, tb)))


sys.excepthook = _hook

app = QApplication(sys.argv)

from app.context import AppContext  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402

ThemeManager.apply(app)
AppContext.init()
s0 = AppContext.load_default_session()
s0.participants.clear()
s0.prizes.clear()
s0.results.clear()

from app.ui.main_window import MainWindow  # noqa: E402
import app.ui.pages.participants_page as pp  # noqa: E402
from app.ui import dialogs as dlg_mod  # noqa: E402

QInputDialog.getText = staticmethod(lambda *a, **k: ("三等奖", True))
QInputDialog.getInt = staticmethod(lambda *a, **k: (5, True))
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)
QMessageBox.information = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.warning = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)


def _fake_form_run(self):
    """表单弹窗没有鼠标可点：按字段类型填值，然后直接当作点了保存。"""
    from PySide6.QtWidgets import QComboBox, QLineEdit, QPlainTextEdit, QSpinBox
    for label, w in self._fields:
        if isinstance(w, QPlainTextEdit):
            w.setPlainText("张三\n李四")
        elif isinstance(w, QLineEdit) and not w.text():
            w.setText("三等奖" if label == "奖项名称" else "张三")
        elif isinstance(w, QSpinBox):
            w.setValue(5)
        elif isinstance(w, QComboBox):
            w.setCurrentIndex(0)
    return True


dlg_mod.FormDialog.run = _fake_form_run

CSV_PATH = os.path.join(TMP, "名单.csv")
with open(CSV_PATH, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["姓名", "工号", "部门", "手机号"])
    for i in range(12):
        w.writerow([f"员工{i}", f"P{i:03d}", "技术部", f"1380013{i:04d}"])

QFileDialog.getOpenFileName = staticmethod(lambda *a, **k: (CSV_PATH, ""))

win = MainWindow()
win.resize(1440, 900)
win.show()
app.processEvents()

RES: list[tuple[str, str, str]] = []


def btn(page, text):
    for b in page.findChildren(QPushButton):
        if b.text().strip() == text:
            return b
    raise AssertionError(f"页面里找不到按钮「{text}」")


def btn_in(root, text):
    for b in root.findChildren(QPushButton):
        if b.text().strip() == text:
            return b
    raise AssertionError(f"容器里找不到按钮「{text}」")


def check(name):
    def deco(fn):
        try:
            RES.append((name, "PASS", fn()))
        except Exception as e:
            RES.append((name, "FAIL", str(e)))
            ERRORS.append(traceback.format_exc())
        return fn
    return deco


@check("F1 参与者页点「新增」→ 两人入表")
def f1():
    win._select_page("participants")
    app.processEvents()
    page = win._pages["participants"]
    before = len(AppContext.session.participants)
    btn(page, "新增").click()
    app.processEvents()
    after = len(AppContext.session.participants)
    assert after - before == 2, f"应新增 2 人，实增 {after - before}"
    rows = page._table.rowCount()
    assert rows == 2, f"表格应 2 行，实得 {rows}"
    names = [AppContext.session.participants[i].name for i in range(after)]
    assert names[-1] == "李四", f"最后一人应为李四，实得 {names[-1]}"
    return f"{before} → {after} 人，表格 {rows} 行，末位 {names[-1]}"


@check("F2 再点「新增」同名 → 点「去重」人数回落")
def f2():
    page = win._pages["participants"]
    btn(page, "新增").click()
    app.processEvents()
    mid = len(AppContext.session.participants)
    assert mid == 4, f"重复新增后应 4 人，实得 {mid}"
    btn(page, "去重").click()
    app.processEvents()
    after = len(AppContext.session.participants)
    assert after == 2, f"去重后应 2 人，实得 {after}"
    assert page._table.rowCount() == after, "表格没跟着刷新"
    return f"4 → {after} 人，表格同步"


@check("F3 奖品页点「新增奖项」→ 库存 5")
def f3():
    win._select_page("prizes")
    app.processEvents()
    page = win._pages["prizes"]
    btn(page, "新增奖项").click()
    app.processEvents()
    assert len(AppContext.session.prizes) == 1, "奖项没加进去"
    pz = AppContext.session.prizes[0]
    assert pz.name == "三等奖", f"名称错：{pz.name}"
    assert pz.total_quantity == 5 and pz.remaining_quantity == 5, "库存没按 5 建"
    return f"{pz.name} x{pz.total_quantity}"


@check("F4 导入页「选择文件…」→ 预览 12 行")
def f4():
    win._select_page("import")
    app.processEvents()
    page = win._pages["import"]
    tabs = page.findChildren(QTabWidget)[0]
    tabs.setCurrentIndex(0)
    app.processEvents()
    btn_in(tabs.widget(0), "选择文件…").click()
    app.processEvents()
    rows = page._preview_table.rowCount()
    assert rows == 12, f"预览应 12 行，实得 {rows}"
    assert page._preview_count.text() == "共 12 条", f"计数文案错：{page._preview_count.text()}"
    return f"预览 {rows} 行，计数「{page._preview_count.text()}」"


@check("F5 导入页点「导入到系统」→ 名单合并进会话")
def f5():
    page = win._pages["import"]
    tabs = page.findChildren(QTabWidget)[0]
    before = len(AppContext.session.participants)
    btn_in(tabs.widget(0), "导入到系统").click()
    app.processEvents()
    after = len(AppContext.session.participants)
    assert after - before == 12, f"应并入 12 人，实并入 {after - before}"
    win._select_page("participants")
    app.processEvents()
    ppage = win._pages["participants"]
    assert ppage._table.rowCount() == after, (
        f"切到参与者页后表格应 {after} 行，实得 {ppage._table.rowCount()} 行"
    )
    return f"{before} → {after} 人，切页后表格同步 {after} 行"


@check("F6 参与者页点「导出」→ 文件落盘")
def f6():
    out = os.path.join(TMP, "名单导出.csv")
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (out, ""))
    page = win._pages["participants"]
    btn(page, "导出").click()
    app.processEvents()
    assert os.path.exists(out), "导出文件没生成"
    with open(out, encoding="utf-8-sig") as f:
        n = len(list(csv.reader(f)))
    assert n == len(AppContext.session.participants) + 1, f"行数不对：{n}"
    return f"{out} 共 {n} 行"


print("=" * 68)
for name, status, msg in RES:
    print(f"[{status}] {name}")
    print(f"        {msg}")
print("=" * 68)
passed = sum(1 for _, s, _ in RES if s == "PASS")
print(f"{passed}/{len(RES)} 通过")
if ERRORS:
    print(ERRORS[0].strip()[-700:])
