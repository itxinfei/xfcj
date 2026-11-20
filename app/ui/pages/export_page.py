"""导出结果页面。

导出当前活动的参与者列表、中奖名单为 CSV / Excel。
也支持导出奖品清单。
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app.context import AppContext
from app.core import category_label
from app.services import export_auto, export_csv, export_excel


class ExportPage(QWidget):
    """导出结果页。"""

    def __init__(self) -> None:
        super().__init__()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 28, 32, 28)
        outer.setSpacing(16)

        head = QHBoxLayout()
        title = QLabel("导出结果")
        title.setObjectName("pageTitle")
        head.addWidget(title)
        head.addStretch(1)
        btn_refresh = QPushButton("刷新")
        btn_refresh.clicked.connect(self._refresh)
        head.addWidget(btn_refresh)
        outer.addLayout(head)

        tabs = QTabWidget()
        tabs.addTab(self._build_winners_tab(), "导出中奖名单")
        tabs.addTab(self._build_participants_tab(), "导出全部参与者")
        tabs.addTab(self._build_prizes_tab(), "导出奖品清单")
        outer.addWidget(tabs, 1)

    def _build_winners_tab(self) -> QWidget:
        wrap = QWidget()
        layout = QVBoxLayout(wrap)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        hint = QLabel("导出当前活动的所有中奖记录。支持 CSV / Excel 格式。")
        hint.setObjectName("pageSub")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        row = QHBoxLayout()
        row.addWidget(QLabel("格式："))

        self._winner_fmt = QComboBox()
        self._winner_fmt.addItem("CSV (.csv)", ".csv")
        self._winner_fmt.addItem("Excel (.xlsx)", ".xlsx")
        row.addWidget(self._winner_fmt)
        row.addStretch(1)

        self._winner_count = QLabel("")
        self._winner_count.setObjectName("pageSub")
        row.addWidget(self._winner_count)
        layout.addLayout(row)

        btn = QPushButton("导出中奖名单")
        btn.setObjectName("btnPrimary")
        btn.clicked.connect(self._on_export_winners)
        btn.setFixedWidth(168)
        btn_row = QHBoxLayout()
        btn_row.addWidget(btn)
        btn_row.addStretch(1)
        layout.addLayout(btn_row)

        layout.addStretch(1)
        return wrap

    def _build_participants_tab(self) -> QWidget:
        wrap = QWidget()
        layout = QVBoxLayout(wrap)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        hint = QLabel("导出所有参与者名单（含状态：活跃 / 已中奖 / 已排除）。")
        hint.setObjectName("pageSub")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        row = QHBoxLayout()
        row.addWidget(QLabel("格式："))

        self._part_fmt = QComboBox()
        self._part_fmt.addItem("CSV (.csv)", ".csv")
        self._part_fmt.addItem("Excel (.xlsx)", ".xlsx")
        row.addWidget(self._part_fmt)
        row.addStretch(1)

        self._part_count = QLabel("")
        self._part_count.setObjectName("pageSub")
        row.addWidget(self._part_count)
        layout.addLayout(row)

        btn = QPushButton("导出全部参与者")
        btn.setObjectName("btnPrimary")
        btn.clicked.connect(self._on_export_participants)
        btn.setFixedWidth(168)
        btn_row = QHBoxLayout()
        btn_row.addWidget(btn)
        btn_row.addStretch(1)
        layout.addLayout(btn_row)

        layout.addStretch(1)
        return wrap

    def _build_prizes_tab(self) -> QWidget:
        wrap = QWidget()
        layout = QVBoxLayout(wrap)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        hint = QLabel("导出当前活动配置的奖品清单。")
        hint.setObjectName("pageSub")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        row = QHBoxLayout()
        row.addWidget(QLabel("格式："))

        self._prize_fmt = QComboBox()
        self._prize_fmt.addItem("CSV (.csv)", ".csv")
        self._prize_fmt.addItem("Excel (.xlsx)", ".xlsx")
        row.addWidget(self._prize_fmt)
        row.addStretch(1)

        self._prize_count = QLabel("")
        self._prize_count.setObjectName("pageSub")
        row.addWidget(self._prize_count)
        layout.addLayout(row)

        btn = QPushButton("导出奖品清单")
        btn.setObjectName("btnPrimary")
        btn.clicked.connect(self._on_export_prizes)
        btn.setFixedWidth(168)
        btn_row = QHBoxLayout()
        btn_row.addWidget(btn)
        btn_row.addStretch(1)
        layout.addLayout(btn_row)

        layout.addStretch(1)
        return wrap

    # ---------------- Logic ----------------

    def _refresh(self) -> None:
        session = AppContext.session
        if session is None:
            return
        winners = [r for r in session.results if not r.is_voided]
        self._winner_count.setText(f"{len(winners)} 条中奖记录")
        self._part_count.setText(f"{len(session.participants)} 人")
        self._prize_count.setText(f"{len(session.prizes)} 个奖项")

    def _on_export_winners(self) -> None:
        session = AppContext.session
        if session is None or not session.results:
            QMessageBox.information(self, "提示", "暂无中奖记录")
            return
        results = [r for r in session.results if not r.is_voided]
        if not results:
            QMessageBox.information(self, "提示", "暂无有效中奖记录")
            return

        ext = self._winner_fmt.currentData()
        path, _ = QFileDialog.getSaveFileName(
            self, "导出中奖名单",
            str(Path(f"data/winners_export{ext}").resolve()),
            f"{'CSV' if ext == '.csv' else 'Excel'} (*{ext})",
        )
        if not path:
            return
        try:
            export_auto(results, path)
            QMessageBox.information(self, "导出", f"已保存 {len(results)} 条中奖记录到：\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "导出失败", str(e))

    def _on_export_participants(self) -> None:
        session = AppContext.session
        if session is None:
            return
        ext = self._part_fmt.currentData()
        path, _ = QFileDialog.getSaveFileName(
            self, "导出参与者",
            str(Path(f"data/participants_export{ext}").resolve()),
            f"{'CSV' if ext == '.csv' else 'Excel'} (*{ext})",
        )
        if not path:
            return
        try:
            if ext == ".xlsx":
                from openpyxl import Workbook
                from openpyxl.styles import Font, PatternFill, Alignment
                wb = Workbook()
                ws = wb.active
                ws.title = "参与者"
                header_font = Font(bold=True, color="FFFFFF")
                header_fill = PatternFill(start_color="D42424", end_color="D42424", fill_type="solid")
                headers = ["姓名", "工号", "部门", "手机号", "权重", "状态"]
                for col, h in enumerate(headers, 1):
                    cell = ws.cell(row=1, column=col, value=h)
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = Alignment(horizontal="center")
                status_map = {"active": "活跃", "winner": "已中奖", "excluded": "已排除"}
                for i, p in enumerate(session.participants, 2):
                    ws.cell(row=i, column=1, value=p.name)
                    ws.cell(row=i, column=2, value=p.employee_id or "")
                    ws.cell(row=i, column=3, value=p.department or "")
                    ws.cell(row=i, column=4, value=p.phone or "")
                    ws.cell(row=i, column=5, value=p.weight)
                    ws.cell(row=i, column=6, value=status_map.get(p.status, p.status))
                wb.save(path)
            else:
                import csv
                with open(path, "w", encoding="utf-8-sig", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(["姓名", "工号", "部门", "手机号", "权重", "状态"])
                    for p in session.participants:
                        w.writerow([p.name, p.employee_id or "", p.department or(),
                                    p.phone or "", p.weight, p.status])
            QMessageBox.information(self, "导出", f"已保存 {len(session.participants)} 人到：\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "导出失败", str(e))

    def _on_export_prizes(self) -> None:
        session = AppContext.session
        if session is None or not session.prizes:
            QMessageBox.information(self, "提示", "暂无奖品数据")
            return
        ext = self._prize_fmt.currentData()
        path, _ = QFileDialog.getSaveFileName(
            self, "导出奖品清单",
            str(Path(f"data/prizes_export{ext}").resolve()),
            f"{'CSV' if ext == '.csv' else 'Excel'} (*{ext})",
        )
        if not path:
            return
        try:
            import csv
            with open(path, "w", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(["奖项名称", "类别", "总数量", "剩余", "价值"])
                for p in session.prizes:
                    w.writerow([p.name, category_label(p.category), p.total_quantity,
                                p.remaining_quantity, p.value or ""])
            QMessageBox.information(self, "导出", f"已保存 {len(session.prizes)} 个奖项到：\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "导出失败", str(e))
