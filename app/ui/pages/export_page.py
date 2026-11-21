"""导出结果页面。

导出当前活动的参与者列表、中奖名单为 CSV / Excel。
也支持导出奖品清单。
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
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
        self._apply_export_settings()
        self._refresh()

    def _export_settings(self):
        settings = getattr(AppContext, "settings", None)
        return getattr(settings, "exporter", None) if settings else None

    def _apply_export_settings(self) -> None:
        """默认格式取设置里的 format。以前三个下拉永远停在 CSV 第一项。"""
        cfg = self._export_settings()
        fmt = str(getattr(cfg, "format", "xlsx") or "xlsx")
        for combo in (self._winner_fmt, self._part_fmt, self._prize_fmt):
            idx = combo.findData("." + fmt)
            if idx >= 0:
                combo.setCurrentIndex(idx)

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 28, 32, 28)
        outer.setSpacing(16)

        head = QHBoxLayout()
        title = QLabel("导出结果")
        title.setObjectName("pageTitle")
        head.addWidget(title)
        head.addStretch(1)
        btn_refresh = QPushButton("刷新数据")
        btn_refresh.clicked.connect(self._refresh)
        head.addWidget(btn_refresh)
        outer.addLayout(head)

        # 导出完成后的落点提示，贴在标题下面，不再弹模态框。
        # 模态框会挡住下一次操作，而刚导完的人通常紧接着要再导一份。
        self._saved_path = ""
        self._saved_bar = QFrame()
        self._saved_bar.setObjectName("panel")
        bar = QHBoxLayout(self._saved_bar)
        bar.setContentsMargins(16, 10, 12, 10)
        bar.setSpacing(12)
        self._saved_lbl = QLabel("")
        self._saved_lbl.setObjectName("pageSub")
        self._saved_lbl.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse)
        bar.addWidget(self._saved_lbl, 1)
        btn_folder = QPushButton("打开所在文件夹")
        btn_folder.clicked.connect(self._open_saved_folder)
        bar.addWidget(btn_folder)
        btn_hide = QPushButton("收起")
        btn_hide.clicked.connect(lambda: self._saved_bar.hide())
        bar.addWidget(btn_hide)
        self._saved_bar.hide()
        outer.addWidget(self._saved_bar)

        tabs = QTabWidget()
        tabs.addTab(self._build_winners_tab(), "导出中奖名单")
        tabs.addTab(self._build_participants_tab(), "导出全部参与者")
        tabs.addTab(self._build_prizes_tab(), "导出奖品清单")
        outer.addWidget(tabs, 1)

    def _export_panel(self):
        """三个 tab 用同一张卡。

        每页只有三四个控件，摊在整页上就是左边一列、右边全空。
        收进一张卡里并居中摆，视线落在页面中间，按钮也落了地。
        """
        card = QFrame()
        card.setObjectName("panel")
        # 给个下限让它稳定在 560，一行说明刚好放得下；上限 680 免得拉成一条。
        card.setMinimumWidth(600)
        card.setMaximumWidth(760)
        card.setMinimumHeight(180)
        body = QVBoxLayout(card)
        body.setContentsMargins(24, 22, 24, 22)
        body.setSpacing(16)
        return card, body

    def _build_winners_tab(self) -> QWidget:
        wrap = QWidget()
        layout = QVBoxLayout(wrap)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        card, body = self._export_panel()
        hint = QLabel("导出当前活动的所有中奖记录。支持 CSV / Excel 格式。")
        hint.setObjectName("pageSub")
        hint.setWordWrap(True)
        body.addWidget(hint)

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
        body.addLayout(row)

        btn = QPushButton("导出中奖名单")
        btn.setObjectName("btnPrimary")
        btn.clicked.connect(self._on_export_winners)
        btn.setFixedWidth(168)
        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        btn_row.addWidget(btn)
        body.addStretch(1)
        body.addLayout(btn_row)

        layout.addStretch(1)
        layout.addWidget(card, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addStretch(1)
        return wrap

    def _build_participants_tab(self) -> QWidget:
        wrap = QWidget()
        layout = QVBoxLayout(wrap)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        card, body = self._export_panel()
        hint = QLabel("导出所有参与者名单（含状态：活跃 / 已中奖 / 已排除）。")
        hint.setObjectName("pageSub")
        hint.setWordWrap(True)
        body.addWidget(hint)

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
        body.addLayout(row)

        btn = QPushButton("导出全部参与者")
        btn.setObjectName("btnPrimary")
        btn.clicked.connect(self._on_export_participants)
        btn.setFixedWidth(168)
        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        btn_row.addWidget(btn)
        body.addStretch(1)
        body.addLayout(btn_row)

        layout.addStretch(1)
        layout.addWidget(card, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addStretch(1)
        return wrap

    def _build_prizes_tab(self) -> QWidget:
        wrap = QWidget()
        layout = QVBoxLayout(wrap)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        card, body = self._export_panel()
        hint = QLabel("导出当前活动配置的奖品清单。")
        hint.setObjectName("pageSub")
        hint.setWordWrap(True)
        body.addWidget(hint)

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
        body.addLayout(row)

        btn = QPushButton("导出奖品清单")
        btn.setObjectName("btnPrimary")
        btn.clicked.connect(self._on_export_prizes)
        btn.setFixedWidth(168)
        btn_row = QHBoxLayout()
        btn_row.addStretch(1)
        btn_row.addWidget(btn)
        body.addStretch(1)
        body.addLayout(btn_row)

        layout.addStretch(1)
        layout.addWidget(card, 0, Qt.AlignmentFlag.AlignHCenter)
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

    def _show_saved(self, summary: str, path: str) -> None:
        """在页面上留一行落点提示，顺带给出打开文件夹的按钮。"""
        self._saved_path = path
        self._saved_lbl.setText(f"{summary}　{path}")
        self._saved_bar.setVisible(True)
        cfg = self._export_settings()
        if bool(getattr(cfg, "open_after_export", True)):
            # 勾了「导出后打开文件夹」，导完直接把窗口带过去
            self._open_saved_folder()

    def _open_saved_folder(self) -> None:
        if not self._saved_path:
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(self._saved_path).parent)))

    def _on_export_winners(self) -> None:
        session = AppContext.session
        if session is None or not session.results:
            QMessageBox.information(self, "提示", "暂无中奖记录")
            return
        cfg = self._export_settings()
        # 作废的记录默认不导：它们不代表"谁拿到了奖"
        if bool(getattr(cfg, "include_voided", False)):
            results = list(session.results)
        else:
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
        ext = _effective_ext(path, ext)
        # 跟「含手机号等敏感字段」走同一口径：名单经常被转发，
        # 开关没开就只能是脱敏号，不然设置里那个勾就是个摆设。
        keep_sensitive = bool(getattr(cfg, "include_sensitive", False))
        try:
            export_auto(results, path, mask_sensitive=not keep_sensitive)
            note = "" if keep_sensitive else "（手机号已脱敏）"
            self._show_saved(f"已导出 {len(results)} 条中奖记录{note}", path)
        except Exception as e:
            QMessageBox.critical(self, "导出失败", str(e))

    def _on_export_participants(self) -> None:
        session = AppContext.session
        if session is None:
            return
        cfg = self._export_settings()
        # 敏感字段默认不落盘：导出文件经常被转发，手机号原样发出去很难收回
        keep_sensitive = bool(getattr(cfg, "include_sensitive", False))
        ext = self._part_fmt.currentData()
        path, _ = QFileDialog.getSaveFileName(
            self, "导出参与者",
            str(Path(f"data/participants_export{ext}").resolve()),
            f"{'CSV' if ext == '.csv' else 'Excel'} (*{ext})",
        )
        if not path:
            return
        # 用户手写的后缀优先：选 Excel 却存成 .csv，之前会把 xlsx 写进 CSV
        ext = _effective_ext(path, ext)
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
                    ws.cell(row=i, column=4,
                            value=(p.phone or "") if keep_sensitive else _masked(p.phone))
                    ws.cell(row=i, column=5, value=p.weight)
                    ws.cell(row=i, column=6, value=status_map.get(p.status, p.status))
                wb.save(path)
            else:
                import csv
                status_map = {"active": "活跃", "winner": "已中奖", "excluded": "已排除"}
                with open(path, "w", encoding="utf-8-sig", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(["姓名", "工号", "部门", "手机号", "权重", "状态"])
                    for p in session.participants:
                        # 状态得给中文，直接写枚举会导出 participantstatus.active
                        w.writerow([p.name, p.employee_id or "", p.department or(),
                                    (p.phone or "") if keep_sensitive else _masked(p.phone),
                                    p.weight, status_map.get(p.status, p.status)])
            note = "" if keep_sensitive else "（手机号已脱敏）"
            self._show_saved(f"已导出 {len(session.participants)} 位参与者{note}", path)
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
        ext = _effective_ext(path, self._prize_fmt.currentData())
        try:
            if ext == ".xlsx":
                from openpyxl import Workbook
                from openpyxl.styles import Alignment, Font, PatternFill

                wb = Workbook()
                ws = wb.active
                ws.title = "奖品"
                header_font = Font(bold=True)
                header_fill = PatternFill(start_color="DDDDDD", end_color="DDDDDD",
                                          fill_type="solid")
                for col, h in enumerate(["奖项名称", "类别", "总数量", "剩余", "价值"], 1):
                    cell = ws.cell(row=1, column=col, value=h)
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.alignment = Alignment(horizontal="center")
                for i, p in enumerate(session.prizes, 2):
                    ws.cell(row=i, column=1, value=p.name)
                    ws.cell(row=i, column=2, value=category_label(p.category))
                    ws.cell(row=i, column=3, value=p.total_quantity)
                    ws.cell(row=i, column=4, value=p.remaining_quantity)
                    ws.cell(row=i, column=5, value=p.value or "")
                wb.save(path)
            else:
                import csv
                with open(path, "w", encoding="utf-8-sig", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(["奖项名称", "类别", "总数量", "剩余", "价值"])
                    for p in session.prizes:
                        w.writerow([p.name, category_label(p.category), p.total_quantity,
                                    p.remaining_quantity, p.value or ""])
            self._show_saved(f"已导出 {len(session.prizes)} 个奖项", path)
        except Exception as e:
            QMessageBox.critical(self, "导出失败", str(e))


def _masked(phone: str) -> str:
    """手机号脱敏：138****8001。非 11 位手机号原样返回。"""
    s = (phone or "").strip()
    if len(s) == 11 and s.startswith("1"):
        return f"{s[:3]}****{s[7:]}"
    return s


def _effective_ext(path: str, chosen: str) -> str:
    """以用户实际填的后缀为准。

    下拉选了 Excel、手写文件名却是 .csv，之前会把 xlsx 二进制写进 .csv，
    打开就是乱码。后缀写了什么就按什么写。
    """
    suffix = Path(path).suffix.lower()
    if suffix in (".csv", ".xlsx"):
        return suffix
    return chosen
