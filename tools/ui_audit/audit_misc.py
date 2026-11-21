"""临时：作废/补抽、导出、历史、统计、主题 —— 按钮级端到端。"""
from __future__ import annotations

import csv
import os
import sys
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_misc_")
os.chdir(TMP)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QFileDialog,
    QMessageBox,
    QPushButton,
)

ERRORS: list[str] = []
sys.excepthook = lambda t, v, tb: ERRORS.append("".join(
    traceback.format_exception(t, v, tb)))

app = QApplication(sys.argv)

from app.context import AppContext  # noqa: E402
from app.core import Participant, Prize  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402

ThemeManager.apply(app)
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)
QMessageBox.information = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.warning = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)

AppContext.init()

from app.ui.main_window import MainWindow  # noqa: E402
from app.core.engine import LotteryEngine  # noqa: E402

win = MainWindow()
win.resize(1440, 900)
win.show()
app.processEvents()

# MainWindow 构造时会 load_default_session 覆盖内存，所以数据在建窗之后再种
s = AppContext.session
s.results.clear()
s.participants.clear()
s.prizes.clear()
for i in range(6):
    s.participants.append(Participant(name=f"选手{i}", employee_id=f"S{i}", department="技术部"))
s.prizes.append(Prize(name="一等奖", total_quantity=3, remaining_quantity=3))
s.prizes.append(Prize(name="二等奖", total_quantity=3, remaining_quantity=3))
AppContext.save_session()
assert s.prizes, "种子数据没进 session"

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


def pump(sec: float, until=None) -> None:
    t0 = time.time()
    while time.time() - t0 < sec:
        app.processEvents()
        if until and until():
            return
        time.sleep(0.01)


def find_btn(root, text):
    for b in root.findChildren(QPushButton):
        if b.text().strip() == text and b.isVisible():
            return b
    for b in root.findChildren(QPushButton):
        if b.text().strip() == text:
            return b
    raise AssertionError(f"找不到按钮「{text}」")


@check("V1 抽 2 人 → 作废页出现 2 行 → 点「作废」→ 库存回补")
def v1():
    eng = LotteryEngine(s)
    eng.draw_batch(2, s.prizes[0].id)
    AppContext.save_session()
    win._select_page("void")
    pump(0.3)
    page = win._pages["void"]
    rows = page._table.rowCount()
    assert rows == 2, f"作废页应有 2 行，实得 {rows}"
    qty_before = s.prizes[0].remaining_quantity
    find_btn(page, "作废").click()
    pump(0.3)
    voided = [r for r in s.results if r.is_voided]
    assert len(voided) == 1, f"应有 1 条作废，实得 {len(voided)}"
    assert s.prizes[0].remaining_quantity == qty_before + 1, \
        f"库存应回补到 {qty_before + 1}，实得 {s.prizes[0].remaining_quantity}"
    return f"2 行 → 作废 1 条，库存 {qty_before}→{s.prizes[0].remaining_quantity}"


@check("V2 点「补抽」→ 生成新中奖记录")
def v2():
    page = win._pages["void"]
    n0 = len(s.results)
    btn = None
    for b in page.findChildren(QPushButton):
        if b.text().strip() == "补抽":
            btn = b
            break
    assert btn is not None, "补抽按钮没出现"
    btn.click()
    pump(0.4)
    assert len(s.results) > n0, "补抽没生成新记录"
    new = s.results[-1]
    assert not new.is_voided, "补抽记录不该是作废状态"
    assert new.prize.name == "一等奖", f"补抽奖项错：{new.prize.name}"
    return f"新增 {new.participant.name}（{new.prize.name}），共 {len(s.results)} 条"


@check("V3 导出页「导出中奖名单」→ CSV 行数对得上")
def v3():
    out = os.path.join(TMP, "中奖名单.csv")
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (out, ""))
    win._select_page("export")
    pump(0.3)
    page = win._pages["export"]
    find_btn(page, "导出中奖名单").click()
    pump(0.4)
    assert os.path.exists(out), "CSV 没生成"
    with open(out, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    winners = [r for r in s.results if not r.is_voided]
    assert len(rows) == len(winners) + 1, f"应 {len(winners) + 1} 行，实得 {len(rows)}"
    return f"{out} 共 {len(rows)} 行（中奖 {len(winners)} 条）"


@check("V4 导出页「导出全部参与者」→ 行数 = 人数")
def v4():
    out = os.path.join(TMP, "参与者.csv")
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (out, ""))
    page = win._pages["export"]
    find_btn(page, "导出全部参与者").click()
    pump(0.4)
    assert os.path.exists(out), "参与者 CSV 没生成"
    with open(out, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    assert len(rows) == len(s.participants) + 1, f"应 {len(s.participants) + 1} 行，实得 {len(rows)}"
    return f"共 {len(rows)} 行"


@check("V5 导出页「导出奖品清单」→ 行数 = 奖项数")
def v5():
    out = os.path.join(TMP, "奖品清单.csv")
    QFileDialog.getSaveFileName = staticmethod(lambda *a, **k: (out, ""))
    page = win._pages["export"]
    find_btn(page, "导出奖品清单").click()
    pump(0.4)
    assert os.path.exists(out), "奖品 CSV 没生成"
    with open(out, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    assert len(rows) == len(s.prizes) + 1, f"应 {len(s.prizes) + 1} 行，实得 {len(rows)}"
    return f"共 {len(rows)} 行"


@check("V6 历史页「刷新数据」→ 文末能看到本场中奖流水")
def v6():
    win._select_page("history")
    pump(0.5)
    page = win._pages["history"]
    find_btn(page, "刷新数据").click()
    pump(0.5)
    blob = []
    for t in page.findChildren(type(page)):
        blob.append(t.text() if hasattr(t, "text") else "")
    from PySide6.QtWidgets import QTableWidget
    tables = page.findChildren(QTableWidget)
    total_rows = sum(t.rowCount() for t in tables)
    assert total_rows > 0, f"历史页所有表格都是空的（{len(tables)} 张表）"
    return f"{len(tables)} 张表共 {total_rows} 行"


@check("V7 统计页「刷新数据」→ 数字非零")
def v7():
    win._select_page("stats")
    pump(0.4)
    page = win._pages["stats"]
    find_btn(page, "刷新数据").click()
    pump(0.4)
    labels = [x.text() for x in page.findChildren(__import__("PySide6.QtWidgets", fromlist=["QLabel"]).QLabel)]
    joined = " ".join(labels)
    assert "一等奖" in joined, f"奖项进度里没有一等奖：{joined[:120]!r}"
    assert "暂无奖项数据" not in joined, f"有奖项却残留空态占位：{joined[:160]!r}"
    assert "100.0%" in joined or "%" in joined, "统计数字缺失"
    return f"文案片段：{joined[:80]}"


@check("V8 顶栏主题切换器可用：列出全部主题，切换后真的换肤")
def v8():
    from app.ui.theme_manager import ThemeManager, all_themes
    from PySide6.QtWidgets import QApplication, QComboBox

    combos = [c for c in win.findChildren(QComboBox) if c.objectName() == "themeSelect"]
    assert combos, "找不到主题切换器"
    combo = combos[0]
    assert combo.isVisible(), "主题切换器不可见"
    themes = all_themes()
    assert combo.count() == len(themes), f"切换器列出 {combo.count()} 套，实际 {len(themes)} 套"
    assert len(themes) >= 2, "主题不足两套，切换器本该隐藏"

    app = QApplication.instance()
    before = ThemeManager.current_id()
    target = next(t.id for t in themes if t.id != before)

    def _index_of(tid: str) -> int:
        for i in range(combo.count()):
            if combo.itemData(i) == tid:
                return i
        raise AssertionError(f"切换器里没有 {tid}")

    combo.setCurrentIndex(_index_of(target))
    pump(0.3)
    assert ThemeManager.current_id() == target, f"切换没生效，还是 {ThemeManager.current_id()}"
    assert ThemeManager.tokens()["bg_base"] in app.styleSheet(), "样式表没换成新主题的底色"

    combo.setCurrentIndex(_index_of(before))   # 切回去，别影响后面的用例
    pump(0.3)
    return f"{len(themes)} 套主题，{before} → {target} 换肤成功"


@check("V9 点顶栏「设置」→ 真的弹出设置对话框")
def v9():
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QDialog
    hits = []

    def probe():
        for w in app.topLevelWidgets():
            if isinstance(w, QDialog) and w.isVisible():
                hits.append(w.windowTitle())
                w.reject()

    QTimer.singleShot(300, probe)
    find_btn(win, "设置").click()
    pump(1.2, until=lambda: bool(hits))
    assert hits, "点了设置按钮没有对话框弹出"
    return f"弹出「{hits[0]}」"


print("=" * 70)
for name, status, msg in RES:
    print(f"[{status}] {name}")
    print(f"        {msg}")
print("=" * 70)
passed = sum(1 for _, st, _ in RES if st == "PASS")
print(f"{passed}/{len(RES)} 通过")
if ERRORS:
    print(ERRORS[0].strip()[-800:])
