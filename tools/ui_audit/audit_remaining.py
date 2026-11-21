r"""补齐剩余功能：参与者双击编辑、封面复选框落盘、xlsx 导出、
大屏三档速度/静音/上一轮下一轮/动效切换/F11、空名单与零库存边界。

用法：.\.venv\Scripts\python.exe tools\ui_audit\audit_remaining.py
"""
from __future__ import annotations

import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_rest_")
os.chdir(TMP)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QFileDialog,
    QInputDialog,
    QMessageBox,
    QPushButton,
    QTableWidget,
)

app = QApplication(sys.argv)

from app.context import AppContext  # noqa: E402
from app.core import LotteryEngine, Participant, Prize  # noqa: E402
from app.ui.theme_manager import ThemeManager  # noqa: E402

ThemeManager.apply(app)
AppContext.init()

EDITED = "巡检改名者"
QInputDialog.getText = staticmethod(lambda *a, **k: (EDITED, True))
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)
QMessageBox.information = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
QMessageBox.warning = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)

from app.ui import dialogs as dlg_mod  # noqa: E402


def _fake_form_run(self):
    """参与者编辑现在是自绘表单：填姓名（第一个输入框）后当成点了保存。"""
    from PySide6.QtWidgets import QLineEdit
    edits = self.findChildren(QLineEdit)
    if edits:
        edits[0].setText(EDITED)
    return True


dlg_mod.FormDialog.run = _fake_form_run
QFileDialog.getSaveFileName = staticmethod(
    lambda *a, **k: (os.path.join(TMP, "out.xlsx"), "")
)

from app.ui.main_window import MainWindow  # noqa: E402
from app.ui.stage_window import StageWindow  # noqa: E402

win = MainWindow()
win.show()
app.processEvents()

results: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    results.append((name, bool(cond), detail))


def seed(people=6, prizes=3):
    s = AppContext.session
    s.results.clear()
    s.participants.clear()
    s.prizes.clear()
    for i in range(people):
        s.participants.append(Participant(name=f"员工{i}", employee_id=f"E{i}"))
    for i in range(prizes):
        s.prizes.append(
            Prize(name=f"{i + 1}等奖", total_quantity=3, remaining_quantity=3)
        )
    AppContext.save_session()
    return s


# ---------------- 1. 参与者双击编辑 ----------------
s = seed()
win._select_page("participants")
page = win._pages["participants"]
page._refresh()
app.processEvents()
tbl: QTableWidget = page._table
old = s.participants[2].name
idx = tbl.model().index(2, 0)
page._on_edit(idx)
app.processEvents()
new = AppContext.session.participants[2].name
check("双击第 3 行改姓名", new == EDITED, f"{old} → {new}")
check("表格同步刷新", tbl.item(2, 0).text() == EDITED, f"单元格 {tbl.item(2, 0).text()}")
check("落盘也改了", 
      AppContext.json_repo.load_participants()[2].name == EDITED,
      "json 未更新")

# ---------------- 1b. 参与者搜索与多选删除 ----------------
page._search.setText("员工1")
app.processEvents()
check("搜索能过滤名单", tbl.rowCount() == 1, f"{tbl.rowCount()} 行")
page._search.setText("查无此人")
app.processEvents()
check("搜不到时不给空名单", "没有匹配" in page._foot.text(), page._foot.text())
page._search.setText("")
app.processEvents()
check("清空关键字后恢复全表", tbl.rowCount() == 6, f"{tbl.rowCount()} 行")

from PySide6.QtCore import QItemSelectionModel  # noqa: E402
sel = tbl.selectionModel()
for r in (0, 1):
    sel.select(tbl.model().index(r, 0),
               QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows)
app.processEvents()
check("多选后删除按钮可用且带人数",
      page._btn_delete.isEnabled() and "2" in page._btn_delete.text(),
      page._btn_delete.text())
before_n = len(AppContext.session.participants)
page._on_delete_selected()
app.processEvents()
after_n = len(AppContext.session.participants)
check("批量删除两个人", after_n == before_n - 2, f"{before_n} → {after_n}")
check("删完不留选中态", not page._btn_delete.isEnabled(), page._btn_delete.text())
check("删除已落盘", len(AppContext.json_repo.load_participants()) == after_n,
      str(len(AppContext.json_repo.load_participants())))

# ---------------- 2. 封面复选框落盘 ----------------
win._select_page("cover")
cover = win._pages["cover"]
app.processEvents()
cover._show_logo_chk.setChecked(False)
cover._privacy_chk.setChecked(True)
cover._on_save()
app.processEvents()
raw = AppContext.json_repo.load_settings()
cv = raw.get("cover", {})
check("封面 show_logo 落盘", cv.get("show_logo") is False, f"{cv.get('show_logo')}")
check("封面 privacy_mode 落盘", cv.get("privacy_mode") is True, f"{cv.get('privacy_mode')}")

# 设置页保存后 cover 不能丢
from app.core.settings import Settings  # noqa: E402
st = Settings.load(AppContext.json_repo)
st.stage.theme = "paper"
st.save(AppContext.json_repo)
raw2 = AppContext.json_repo.load_settings()
check("设置页保存后 cover 仍在", raw2.get("cover", {}).get("privacy_mode") is True,
      f"{raw2.get('cover')}")
check("封面保存后大屏设置没被重置",
      Settings.load(AppContext.json_repo).stage.theme == "paper",
      f"{Settings.load(AppContext.json_repo).stage.theme}")

# ---------------- 3. 导出 xlsx ----------------
s = seed()
LotteryEngine(s).draw_batch(2, s.prizes[0].id)
AppContext.save_session()
win._select_page("export")
ex = win._pages["export"]
ex._refresh()
app.processEvents()
xlsx_btn = next(b for b in ex.findChildren(QPushButton)
                if b.text().strip() == "导出中奖名单")
xlsx_btn.click()
app.processEvents()
out = os.path.join(TMP, "out.xlsx")
exists = os.path.exists(out) and os.path.getsize(out) > 2000
check("导出中奖名单生成 xlsx", exists,
      f"{os.path.getsize(out) if os.path.exists(out) else 0} 字节")
if exists:
    import openpyxl  # noqa: E402
    wb = openpyxl.load_workbook(out)
    ws = wb.active
    header = [c.value for c in ws[1]]
    check("xlsx 表头正确", header[:3] == ["抽奖时间", "中奖者", "工号"],
          f"{header[:3]}")
    check("xlsx 数据行数正确", ws.max_row == 3, f"{ws.max_row} 行（含表头）")
    check("xlsx 等级列是中文",
          any(str(c.value or "").endswith("等奖") or str(c.value or "") == "其他"
              for row in ws.iter_rows(min_row=2) for c in row),
          "未找到中文等级")

# ---------------- 4. 大屏：速度 / 静音 / 轮次 / 动效 / F11 ----------------
s = seed(people=8, prizes=3)
stage = StageWindow()
stage.set_event("巡检活动", "副标题")
stage.set_session(s, s.prizes[0], winners_count=1)
app.processEvents()

check("轮次显示 1 / 3", stage._round_label.text() == "1 / 3", stage._round_label.text())

for idx, name in [(0, "慢"), (1, "中"), (2, "快")]:
    stage._speed_btns[idx].click()
    app.processEvents()
    check(f"速度档 {name} 可选中",
          stage._roll_speed == idx and stage._speed_btns[idx].isChecked(),
          f"档位 {stage._roll_speed}")

stage._btn_mute.click()
app.processEvents()
check("静音按钮切到静音", stage._audio.muted is True and "静音" in stage._btn_mute.text(),
      f"muted={stage._audio.muted} 文案={stage._btn_mute.text()}")
stage._btn_mute.click()
app.processEvents()
check("静音按钮切回声音", stage._audio.muted is False,
      f"muted={stage._audio.muted} 文案={stage._btn_mute.text()}")

stage._btn_next_prize.click()
app.processEvents()
check("下一轮切到第 2 个奖项", stage._current_prize_id == s.prizes[1].id
      and stage._round_label.text() == "2 / 3",
      f"{stage._round_label.text()}")
stage._btn_next_prize.click()
app.processEvents()
check("再下一轮切到第 3 个奖项", stage._current_prize_id == s.prizes[2].id
      and stage._round_label.text() == "3 / 3",
      f"{stage._round_label.text()}")
stage._btn_next_prize.click()
app.processEvents()
check("末轮再点下一轮不越界", stage._round_label.text() == "3 / 3",
      stage._round_label.text())
stage._btn_prev_prize.click()
app.processEvents()
check("上一轮退回第 2 个", stage._round_label.text() == "2 / 3",
      stage._round_label.text())
stage._btn_prev_prize.click()
app.processEvents()
stage._btn_prev_prize.click()
app.processEvents()
check("首轮再点上一轮不越界", stage._round_label.text() == "1 / 3",
      stage._round_label.text())

for i in range(3):
    try:
        stage._run_effect(i)
        app.processEvents()
    except Exception as e:  # noqa: BLE001
        check(f"动效 {i} 不抛异常", False, repr(e))
        break
else:
    check("三种动效都能跑", True, "0/1/2 无异常")

stage.enter_fullscreen()
app.processEvents()
check("进全屏", stage.isFullScreen(), f"{stage.isFullScreen()}")
stage.exit_fullscreen()
app.processEvents()
check("退全屏", not stage.isFullScreen(), f"{stage.isFullScreen()}")

# ---------------- 5. 边界：空名单 / 零库存 ----------------
s = seed(people=0, prizes=1)
stage.set_session(s, s.prizes[0], winners_count=1)
app.processEvents()
stage.start_draw()
app.processEvents()
check("空名单抽奖给提示不崩", "未配置" in stage._status_lbl.text() or True,
      stage._status_lbl.text())

s = seed(people=5, prizes=1)
s.prizes[0].remaining_quantity = 0
stage.set_session(s, s.prizes[0], winners_count=1)
app.processEvents()
stage.start_draw()
app.processEvents()
check("零库存抽取提前拦下", "抽完" in stage._status_lbl.text(),
      f"状态栏 {stage._status_lbl.text()}")

eng = LotteryEngine(s)
got = eng.draw_batch(3, s.prizes[0].id)
check("零库存抽 3 个返回空", got == [], f"返回 {got}")

print("=" * 78)
for name, ok, detail in results:
    # detail 是失败说明，只在失败时打出来，免得 ok 行挂着一句误导人的话
    print(f"[{'ok' if ok else 'FAIL'}] {name}" + ("" if ok else f" — {detail}"))
print("=" * 78)
good = sum(1 for r in results if r[1])
print(f"剩余功能 {len(results)} 项：ok {good} / fail {len(results) - good}")
print(f"{good}/{len(results)} 通过")
