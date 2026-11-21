"""导入名单页面。

支持 Excel / CSV / txt / 图片文件夹导入参与者，
以及奖品数据的导入。提供列映射预览。
"""
from __future__ import annotations

from pathlib import Path
from typing import List

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.context import AppContext
from app.core import Participant, Prize, category_label
from app.ui.theme_manager import ThemeManager
from app.services import (
    ImporterError,
    deduplicate,
    import_any,
    import_prizes,
)


class ImportPage(QWidget):
    """导入名单页。"""

    def __init__(self) -> None:
        super().__init__()
        self._preview_items: List[Participant] = []
        self._build_ui()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 24, 32, 24)
        outer.setSpacing(16)

        head = QHBoxLayout()
        title = QLabel("导入名单")
        title.setObjectName("pageTitle")
        head.addWidget(title)
        head.addStretch(1)
        btn_export_tpl = QPushButton("下载示例")
        btn_export_tpl.clicked.connect(self._on_export_template)
        head.addWidget(btn_export_tpl)
        outer.addLayout(head)

        tabs = QTabWidget()
        tabs.addTab(self._build_participants_tab(), "导入参与者")
        tabs.addTab(self._build_prizes_tab(), "导入奖品")
        outer.addWidget(tabs, 1)

    def _build_participants_tab(self) -> QWidget:
        wrap = QWidget()
        layout = QVBoxLayout(wrap)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(14)

        # 导入说明
        hint = QLabel("支持格式：CSV / Excel (.xlsx) / TXT（每行一个姓名）/ 图片文件夹。"
                       "文件至少包含「姓名」列。")
        hint.setObjectName("pageSub")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        # 文件导入行
        row = QHBoxLayout()
        self._file_label = QLabel("未选择文件")
        self._file_label.setStyleSheet(
            f"color: {ThemeManager.tokens()['text_mute']};")
        row.addWidget(self._file_label, 1)

        btn_browse = QPushButton("选择文件…")
        btn_browse.clicked.connect(self._on_browse)
        row.addWidget(btn_browse)
        layout.addLayout(row)

        # 预览表格
        self._preview_table = QTableWidget(0, 5)
        self._preview_table.setHorizontalHeaderLabels(
            ["姓名", "工号", "部门", "手机号", "权重"]
        )
        # 五列均分时「权重」能占到 220 宽，一格数字孤零零挂在中间。
        # 按内容给宽，姓名和部门两列分掉剩余 —— 只给一列的话它能宽到 500。
        for col, w in ((1, 132), (3, 172), (4, 88)):
            self._preview_table.horizontalHeader().setSectionResizeMode(
                col, QHeaderView.ResizeMode.Fixed
            )
            self._preview_table.setColumnWidth(col, w)
        for col in (0, 2):
            self._preview_table.horizontalHeader().setSectionResizeMode(
                col, QHeaderView.ResizeMode.Stretch
            )
        self._preview_table.verticalHeader().setVisible(False)

        self._preview_table.horizontalHeader().setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self._preview_table.horizontalHeader().setFixedHeight(32)
        self._preview_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        # 预览是「前 50 条」的抽检，不需要占满整页 —— 拉满反而让人以为下面还有内容。
        self._preview_table.setMinimumHeight(128)
        self._preview_table.setMaximumHeight(360)
        layout.addWidget(self._preview_table)

        # 底部动作
        foot = QHBoxLayout()
        self._dedupe_chk = QCheckBox("去重后导入")
        self._dedupe_chk.setChecked(True)
        foot.addWidget(self._dedupe_chk)
        foot.addStretch(1)

        self._preview_count = QLabel("")
        self._preview_count.setObjectName("pageSub")
        foot.addWidget(self._preview_count)

        btn_import = QPushButton("导入到系统")
        btn_import.setObjectName("btnPrimary")
        btn_import.clicked.connect(self._on_import)
        foot.addWidget(btn_import)
        layout.addLayout(foot)
        # 弹性空间放在动作行之后：表格按上限收住，按钮就在表格下沿，不再被推到屏幕底。
        layout.addStretch(1)

        self._show_preview_empty()
        return wrap

    def _show_preview_empty(self) -> None:
        table = self._preview_table
        table.clearSpans()
        table.setRowCount(1)
        item = QTableWidgetItem("选择文件后在这里预览前 50 条")
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        item.setForeground(QBrush(QColor("#A1A1AA")))
        item.setFlags(Qt.ItemFlag.NoItemFlags)
        table.setItem(0, 0, item)
        table.setSpan(0, 0, 1, 5)
        table.setRowHeight(0, 96)
        self._fit_height(table, 128, 360)

    def _build_prizes_tab(self) -> QWidget:
        wrap = QWidget()
        layout = QVBoxLayout(wrap)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(14)

        hint = QLabel(
            "奖品导入支持 CSV / Excel。\n"
            "必须包含「奖品名称」列；可选「数量」「类别」「价值」。\n"
            "示例文件可作为模板参考。"
        )
        hint.setObjectName("pageSub")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        row = QHBoxLayout()
        self._prize_file_label = QLabel("未选择文件")
        self._prize_file_label.setStyleSheet(
            f"color: {ThemeManager.tokens()['text_mute']};")
        row.addWidget(self._prize_file_label, 1)

        btn_browse = QPushButton("选择文件…")
        btn_browse.clicked.connect(self._on_browse_prize)
        row.addWidget(btn_browse)
        layout.addLayout(row)

        self._prize_preview_table = QTableWidget(0, 4)
        self._prize_preview_table.setHorizontalHeaderLabels(
            ["奖品名称", "数量", "类别", "价值"]
        )
        for col, w in ((1, 96), (3, 96)):
            self._prize_preview_table.horizontalHeader().setSectionResizeMode(
                col, QHeaderView.ResizeMode.Fixed
            )
            self._prize_preview_table.setColumnWidth(col, w)
        for col in (0, 2):
            self._prize_preview_table.horizontalHeader().setSectionResizeMode(
                col, QHeaderView.ResizeMode.Stretch
            )
        self._prize_preview_table.verticalHeader().setVisible(False)

        self._prize_preview_table.horizontalHeader().setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self._prize_preview_table.horizontalHeader().setFixedHeight(32)
        self._prize_preview_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._prize_preview_table.setMinimumHeight(128)
        self._prize_preview_table.setMaximumHeight(360)
        layout.addWidget(self._prize_preview_table)

        foot = QHBoxLayout()
        foot.addStretch(1)
        self._prize_preview_count = QLabel("")
        self._prize_preview_count.setObjectName("pageSub")
        foot.addWidget(self._prize_preview_count)

        btn_import = QPushButton("导入奖品")
        btn_import.setObjectName("btnPrimary")
        btn_import.clicked.connect(self._on_import_prizes)
        foot.addWidget(btn_import)
        layout.addLayout(foot)
        layout.addStretch(1)

        return wrap

    # ---------------- Participants ----------------

    @staticmethod
    def _fit_height(table, min_h: int, max_h: int) -> None:
        """表格高度跟行数走，别在预览下面留一块空白的表格底。"""
        total = 32 + 2 + sum(table.rowHeight(r) for r in range(table.rowCount()))
        table.setFixedHeight(max(min_h, min(max_h, total)))

    def _on_browse(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "选择参与者文件",
            str(Path("data").resolve()),
            "CSV / Excel / TXT (*.csv *.xlsx *.txt);;所有 (*)",
        )
        if not path:
            return
        try:
            items = import_any(path)
        except Exception as e:
            QMessageBox.critical(self, "导入失败", str(e))
            return

        self._preview_items = items
        self._file_label.setText(Path(path).name)
        self._file_label.setStyleSheet(
            f"color: {ThemeManager.tokens()['text']};")
        self._render_preview(items)

    def _render_preview(self, items: List[Participant]) -> None:
        table = self._preview_table
        table.clearSpans()
        table.setRowCount(min(len(items), 50))
        for r, p in enumerate(items[:50]):
            table.setItem(r, 0, QTableWidgetItem(p.name))
            table.setItem(r, 1, QTableWidgetItem(p.employee_id or ""))
            table.setItem(r, 2, QTableWidgetItem(p.department or ""))
            table.setItem(r, 3, QTableWidgetItem(p.mask_phone() or ""))
            table.setItem(r, 4, QTableWidgetItem(f"{p.weight:g}"))

        if len(items) > 50:
            self._preview_count.setText(f"共 {len(items)} 条 · 仅预览前 50 条")
        else:
            self._preview_count.setText(f"共 {len(items)} 条")

        self._fit_height(table, 128, 360)

    def _on_import(self) -> None:
        if not self._preview_items:
            QMessageBox.information(self, "提示", "请先选择文件")
            return
        items = self._preview_items
        if self._dedupe_chk.isChecked():
            items = deduplicate(items)
        session = AppContext.session
        before = len(session.participants)
        session.participants.extend(items)
        AppContext.save_session()
        after = len(session.participants)
        QMessageBox.information(
            self, "导入完成",
            f"新增 {after - before} 人（去重后 {len(items)} 条）\n"
            f"当前总数 {after} 人"
        )

    def _on_import_prizes(self) -> None:
        if not hasattr(self, '_prize_preview_items') or not self._prize_preview_items:
            QMessageBox.information(self, "提示", "请先选择奖品文件")
            return
        items = self._prize_preview_items
        session = AppContext.session
        before = len(session.prizes)
        session.prizes.extend(items)
        AppContext.save_session()
        QMessageBox.information(
            self, "导入完成",
            f"新增 {len(session.prizes) - before} 个奖项\n当前总数 {len(session.prizes)} 个"
        )

    def _on_browse_prize(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "选择奖品文件",
            str(Path("data").resolve()),
            "CSV / Excel (*.csv *.xlsx);;所有 (*)",
        )
        if not path:
            return
        try:
            prizes = import_prizes(path)
        except Exception as e:
            QMessageBox.critical(self, "导入失败", str(e))
            return
        if not prizes:
            QMessageBox.warning(
                self, "导入失败",
                "表里没读到奖品。至少要有「奖品名称」一列，"
                "可选「数量」「类别」「价值」。",
            )
            return

        self._prize_preview_items = prizes
        self._prize_file_label.setText(Path(path).name)
        self._prize_file_label.setStyleSheet(
            f"color: {ThemeManager.tokens()['text']};")

        table = self._prize_preview_table
        table.setRowCount(min(len(prizes), 50))
        for r, p in enumerate(prizes[:50]):
            table.setItem(r, 0, QTableWidgetItem(p.name))
            table.setItem(r, 1, QTableWidgetItem(str(p.total_quantity)))
            table.setItem(r, 2, QTableWidgetItem(category_label(p.category)))
            table.setItem(r, 3, QTableWidgetItem(str(p.value) if p.value else ""))
        self._prize_preview_count.setText(f"共 {len(prizes)} 条")
        self._fit_height(table, 128, 360)

    def _on_export_template(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "保存示例模板",
            str(Path("data/template_participants.csv").resolve()),
            "CSV (*.csv)",
        )
        if not path:
            return
        import csv
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["姓名", "工号", "部门", "手机号", "权重"])
            writer.writerow(["张三", "P001", "技术部", "13800138000", "1.0"])
            writer.writerow(["李四", "P002", "市场部", "", "1.0"])
        QMessageBox.information(self, "提示", f"模板已保存到 {path}")
