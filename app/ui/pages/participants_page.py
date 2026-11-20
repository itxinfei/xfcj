"""参与者管理页面。

接通 AppContext，支持：
- 显示列表（含手机号脱敏）
- 导入（CSV / Excel / txt）
- 一键去重 / 打乱
- 导出 CSV
- 新增 / 删除
"""
from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QFileDialog,
)

from app.context import AppContext
from app.core import Participant
from app.services import (
    deduplicate,
    export_csv,
    import_any,
    shuffle,
)


class ParticipantsPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 28, 32, 28)
        outer.setSpacing(16)

        head = QHBoxLayout()
        title = QLabel("参与者")
        title.setObjectName("pageTitle")
        head.addWidget(title)
        head.addStretch(1)
        for name, slot in [
            ("去重", self._on_dedupe),
            ("打乱", self._on_shuffle),
            ("导入", self._on_import),
            ("导出", self._on_export),
            ("清空", self._on_clear),
        ]:
            btn = QPushButton(name)
            btn.clicked.connect(slot)
            head.addWidget(btn)
        btn_new = QPushButton("新增")
        btn_new.setObjectName("btnPrimary")
        btn_new.clicked.connect(self._on_add)
        head.addWidget(btn_new)

        outer.addLayout(head)

        self._table = QTableWidget(0, 6)
        self._table.setHorizontalHeaderLabels(
            ["姓名", "工号", "部门", "手机号", "权重", "状态"]
        )
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for i, w in ((1, 170), (2, 200), (3, 200), (4, 110), (5, 100)):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.Fixed)
            self._table.setColumnWidth(i, w)
        self._table.verticalHeader().setVisible(False)

        self._table.horizontalHeader().setFixedHeight(32)
        self._table.setSelectionBehavior(self._table.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(self._table.EditTrigger.NoEditTriggers)
        self._table.doubleClicked.connect(self._on_edit)
        outer.addWidget(self._table, 1)

        self._foot = QLabel("—")
        self._foot.setObjectName("pageSub")
        outer.addWidget(self._foot)

        # 空态：贴在表格可视区中间
        from app.ui.theme_manager import ThemeManager
        t = ThemeManager.tokens()
        self._empty = QLabel(self._table.viewport())
        self._empty.setText(
            f'<div style="color:{t["text"]};font-size:14px;">还没有名单</div>'
            f'<div style="color:{t["text_mute"]};font-size:12px;margin-top:6px;">'
            "点右上角「导入」读 Excel，或「新增」手加一个人</div>"
        )
        self._empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty.setStyleSheet("background: transparent;")
        self._empty.hide()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if getattr(self, "_empty", None) is not None and self._empty.isVisible():
            self._empty.setGeometry(self._table.viewport().rect())

    def _refresh(self) -> None:
        session = AppContext.session
        if session is None:
            self._table.setRowCount(0)
            self._foot.setText("未加载会话")
            return

        items = session.participants
        self._table.setRowCount(len(items))
        for r, p in enumerate(items):
            self._table.setItem(r, 0, QTableWidgetItem(p.name))
            self._table.setItem(r, 1, QTableWidgetItem(p.employee_id or ""))
            self._table.setItem(r, 2, QTableWidgetItem(p.department or ""))
            phone_display = _mask_phone_display(p.phone)
            self._table.setItem(r, 3, QTableWidgetItem(phone_display))
            self._table.setItem(r, 4, QTableWidgetItem(f"{p.weight:g}"))
            self._table.setItem(r, 5, QTableWidgetItem(_status_label(p.status)))

        eligible = sum(1 for p in items if p.is_eligible())
        if items:
            self._empty.hide()
            self._foot.setText(
                f"共 {len(items)} 人 · 活跃 {eligible} · "
                f"手机号默认脱敏显示（如 138****8001）"
            )
        else:
            self._empty.setGeometry(self._table.viewport().rect())
            self._empty.raise_()
            self._empty.show()
            self._foot.setText("共 0 人 · 名单为空")

    # ---------------- 交互 ----------------

    def _on_import(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "导入参与者",
            str(Path("data").resolve()),
            "CSV / Excel / 文本 (*.csv *.xlsx *.txt);;所有 (*)",
        )
        if not path:
            return
        try:
            items = import_any(path)
        except Exception as e:
            QMessageBox.critical(self, "导入失败", str(e))
            return

        if not items:
            QMessageBox.information(self, "导入", "文件内未发现有效数据")
            return

        session = AppContext.session
        before = len(session.participants)
        session.participants.extend(items)
        AppContext.save_session()
        QMessageBox.information(
            self, "导入成功",
            f"新增 {len(items)} 人\n当前总数 {len(session.participants)}"
        )
        self._refresh()

    def _on_export(self) -> None:
        session = AppContext.session
        if not session.participants:
            QMessageBox.information(self, "提示", "无参与者可导出")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "导出参与者",
            str(Path("data/participants_export.csv").resolve()),
            "CSV (*.csv)",
        )
        if not path:
            return
        try:
            # 直接构造导出
            import csv
            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(["姓名", "工号", "部门", "手机号", "权重", "状态"])
                for p in session.participants:
                    w.writerow([p.name, p.employee_id or "", p.department or "",
                                p.phone or "", p.weight, p.status])
            QMessageBox.information(self, "导出", f"已保存到 {path}")
        except Exception as e:
            QMessageBox.critical(self, "导出失败", str(e))

    def _on_dedupe(self) -> None:
        session = AppContext.session
        before = len(session.participants)
        session.participants = deduplicate(session.participants)
        after = len(session.participants)
        AppContext.save_session()
        QMessageBox.information(self, "去重", f"移除 {before - after} 条重复")
        self._refresh()

    def _on_shuffle(self) -> None:
        session = AppContext.session
        session.participants = shuffle(session.participants)
        AppContext.save_session()
        self._refresh()
        QMessageBox.information(self, "打乱", "名单已重新打乱")

    def _on_clear(self) -> None:
        session = AppContext.session
        if not session.participants:
            return
        ans = QMessageBox.question(
            self, "清空",
            f"确认清空全部 {len(session.participants)} 名参与者？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if ans == QMessageBox.StandardButton.Yes:
            session.participants.clear()
            AppContext.save_session()
            self._refresh()

    def _on_add(self) -> None:
        name, ok = _input_dialog(self, "新增参与者", "请输入姓名（多行分隔）", "")
        if not ok or not name.strip():
            return
        session = AppContext.session
        added = 0
        for line in name.splitlines():
            line = line.strip()
            if not line:
                continue
            session.participants.append(Participant(name=line))
            added += 1
        AppContext.save_session()
        self._refresh()
        QMessageBox.information(self, "新增", f"已新增 {added} 人")

    def _on_edit(self, index) -> None:
        r = index.row() if index is not None and index.isValid() else self._table.currentRow()
        if r < 0:
            return
        session = AppContext.session
        if r >= len(session.participants):
            return
        p = session.participants[r]
        # 简单编辑：直接弹输入框改姓名
        new_name, ok = _input_dialog(self, "编辑参与者", "姓名", p.name)
        if ok and new_name.strip():
            p.name = new_name.strip()
            AppContext.save_session()
            self._refresh()


# ============================================================
# helpers
# ============================================================

def _status_label(status: str) -> str:
    """抽奖状态中文标签。"""
    return {
        "active": "活跃",
        "winner": "已中奖",
        "excluded": "已排除",
    }.get(status, status)


def _mask_phone_display(s: str) -> str:
    if not s:
        return ""
    if len(s) == 11 and s.startswith("1"):
        return f"{s[:3]}****{s[7:]}"
    return s


def _input_dialog(parent, title: str, label: str, default: str):
    """简单的输入对话框。"""
    from PySide6.QtWidgets import QInputDialog
    return QInputDialog.getText(parent, title, label, text=default)