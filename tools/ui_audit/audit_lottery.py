"""临时：抽奖页/封面页/舞台控制页 —— 按钮级端到端。"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_pages_")
os.chdir(TMP)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from PySide6.QtCore import QTimer  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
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
AppContext.init()

REAL_INFO = QMessageBox.information
QMessageBox.question = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes)

from app.ui.main_window import MainWindow  # noqa: E402

win = MainWindow()
win.resize(1440, 900)
win.show()
app.processEvents()

s = AppContext.session
s.results.clear()
s.participants.clear()
s.prizes.clear()
for i in range(10):
    s.participants.append(Participant(name=f"选手{i}", employee_id=f"S{i}",
                                     department="技术部" if i < 6 else "市场部"))
s.prizes.append(Prize(name="一等奖", total_quantity=5, remaining_quantity=5))
AppContext.save_session()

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
        if b.text().strip() == text:
            return b
    raise AssertionError(f"找不到按钮「{text}」")


def grab_msgbox(buf: list, timeout_ms: int = 400) -> None:
    """延时抓走弹出的提示框，记录标题与正文后关掉。

    程序里的提示框已经换成自绘的 MessageDialog，这里两种都认。
    """
    from app.ui.dialogs import MessageDialog
    from PySide6.QtWidgets import QLabel

    def _grab():
        for w in app.topLevelWidgets():
            if isinstance(w, QMessageBox) and w.isVisible():
                buf.append((w.windowTitle(), w.text()))
                w.accept()
                return
            if isinstance(w, MessageDialog) and w.isVisible():
                body = w.findChild(QLabel, "dialogBody")
                buf.append((w.windowTitle(), body.text() if body else ""))
                w.accept()
                return
        QTimer.singleShot(120, _grab)
    QTimer.singleShot(timeout_ms, _grab)


def settings_disk(key: str):
    p = os.path.join(TMP, "data", "settings.json")
    with open(p, encoding="utf-8") as f:
        raw = json.load(f)
    cur = raw
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


@check("W1 抽奖页改「本轮中奖人数」为 3 → 保存 → 设置真正落盘")
def w1():
    win._select_page("lottery")
    pump(0.4)
    page = win._pages["lottery"]
    page._winners_spin.setValue(3)
    app.processEvents()
    msgs: list = []
    QMessageBox.information = staticmethod(
        lambda *a, **k: msgs.append((a[1] if len(a) > 1 else "", a[2] if len(a) > 2 else ""))
        or QMessageBox.StandardButton.Ok)
    find_btn(page, "保存配置").click()
    pump(0.3)
    QMessageBox.information = REAL_INFO
    assert AppContext.settings.draw.batch_count == 3, \
        f"内存里没写回：{AppContext.settings.draw.batch_count}"
    assert settings_disk("draw.batch_count") == 3, \
        f"json 里没落盘：{settings_disk('draw.batch_count')}"
    return f"batch_count → 3，json 同步，提示「{msgs[0][1] if msgs else ''}」"


@check("W2 抽奖模式切到「按权重」→ 保存 → 会话与设置一致")
def w2():
    page = win._pages["lottery"]
    idx = None
    for i in range(page._mode_combo.count()):
        if "权重" in page._mode_combo.itemText(i):
            idx = i
            break
    assert idx is not None, f"模式下拉里没有权重项：{[page._mode_combo.itemText(i) for i in range(page._mode_combo.count())]}"
    page._mode_combo.setCurrentIndex(idx)
    pump(0.2)
    QMessageBox.information = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
    find_btn(page, "保存配置").click()
    pump(0.3)
    QMessageBox.information = REAL_INFO
    data = page._mode_combo.currentData()
    expect = getattr(data, "value", data)
    assert AppContext.session.mode == expect, f"会话模式错：{AppContext.session.mode} != {expect}"
    assert settings_disk("draw.mode") == expect, f"设置里模式没落盘：{settings_disk('draw.mode')}"
    return f"模式 = {expect}，会话与 json 一致"


@check("W3 点「预览名单」→ 弹框列出 10 人")
def w3():
    page = win._pages["lottery"]
    buf: list = []
    grab_msgbox(buf)
    QMessageBox.information = REAL_INFO
    find_btn(page, "预览名单").click()
    pump(1.2, until=lambda: bool(buf))
    assert buf, "没有弹框"
    title, text = buf[0]
    assert "预览名单" in title, f"标题错：{title}"
    assert "10" in text and "选手0" in text, f"正文没有人数或姓名：{text[:80]!r}"
    return f"「{title}」：{text.splitlines()[0]}"


@check("W4 封面页改倒计时 → 点「保存配置」→ 不报错")
def w4():
    win._select_page("cover")
    pump(0.3)
    page = win._pages["cover"]
    spin = [w for w in page.findChildren(__import__("PySide6.QtWidgets", fromlist=["QSpinBox"]).QSpinBox)]
    assert spin, "封面页没有倒计时输入框"
    spin[0].setValue(5)
    app.processEvents()
    QMessageBox.information = staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok)
    find_btn(page, "保存配置").click()
    pump(0.3)
    QMessageBox.information = REAL_INFO
    assert not ERRORS, f"保存时抛异常：{ERRORS[-1][-300:]}"
    return f"倒计时设为 {spin[0].value()}，保存无异常"


@check("W5 舞台控制页点「打开抽奖大屏」→ 大屏真的起来")
def w5():
    win._select_page("stage")
    pump(0.4)
    page = win._pages["stage"]
    from app.ui.stage_window import StageWindow

    def closer():
        for w in app.topLevelWidgets():
            if isinstance(w, StageWindow):
                w.close()

    QTimer.singleShot(1500, closer)
    find_btn(page, "打开抽奖大屏").click()
    pump(2.2)
    stages = [w for w in app.topLevelWidgets() if isinstance(w, StageWindow)]
    assert stages, "点了按钮大屏没出现"
    n_results = len(AppContext.session.results)
    return f"大屏已弹出，本次抽出 {n_results} 条记录"


print("=" * 70)
for name, status, msg in RES:
    print(f"[{status}] {name}")
    print(f"        {msg}")
print("=" * 70)
passed = sum(1 for _, st, _ in RES if st == "PASS")
print(f"{passed}/{len(RES)} 通过")
if ERRORS:
    print(ERRORS[0].strip()[-800:])
