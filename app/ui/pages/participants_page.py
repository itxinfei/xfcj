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
from app.services.importers import ImportOptions


class ParticipantsPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._page = 0
        self._rows: list = []
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 24, 32, 24)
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

        self._table = QTableWidget(0, 7)
        self._table.setHorizontalHeaderLabels(
            ["姓名", "工号", "部门", "小组", "手机号", "权重", "状态"]
        )
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        # 以前姓名是唯一的 Stretch 列，窗口一宽它吃掉几百像素，别的列挤成一团；
        # 改成全列定宽后，右侧又空出六十来像素的一条白边。
        # 现在反过来：只有姓名 Stretch（姓名是最不齐、最需要长度的内容），
        # 其余按内容定宽、允许手动拖 —— 表格铺满，又不会有哪一列虚胖。
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        widths = {0: 220, 1: 150, 2: 240, 3: 140, 4: 220, 5: 110, 6: 120}
        for i, w in widths.items():
            self._table.setColumnWidth(i, w)
        self._table.verticalHeader().setVisible(False)

        header.setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self._table.horizontalHeader().setFixedHeight(32)
        self._table.setSelectionBehavior(self._table.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(self._table.EditTrigger.NoEditTriggers)
        self._table.doubleClicked.connect(self._on_edit)
        outer.addWidget(self._table, 1)

        foot_row = QHBoxLayout()
        foot_row.setSpacing(8)
        self._foot = QLabel("—")
        self._foot.setObjectName("pageSub")
        foot_row.addWidget(self._foot)
        foot_row.addStretch(1)
        self._btn_prev_page = QPushButton("上一页")
        self._btn_prev_page.clicked.connect(lambda: self._turn_page(-1))
        self._btn_next_page = QPushButton("下一页")
        self._btn_next_page.clicked.connect(lambda: self._turn_page(1))
        self._page_lbl = QLabel("")
        self._page_lbl.setObjectName("pageSub")
        for w in (self._btn_prev_page, self._page_lbl, self._btn_next_page):
            foot_row.addWidget(w)
        outer.addLayout(foot_row)
        for w in (self._btn_prev_page, self._page_lbl, self._btn_next_page):
            w.hide()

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

    def _data_settings(self):
        settings = getattr(AppContext, "settings", None)
        return getattr(settings, "data", None) if settings else None

    def _refresh(self) -> None:
        session = AppContext.session
        if session is None:
            self._table.setRowCount(0)
            self._foot.setText("未加载会话")
            return

        cfg = self._data_settings()
        items = _sorted_items(list(session.participants), cfg)
        per_page = max(10, int(getattr(cfg, "rows_per_page", 50) or 50))
        total = len(items)
        pages = max(1, (total + per_page - 1) // per_page)
        self._page = max(0, min(self._page, pages - 1))
        self._rows = items[self._page * per_page:(self._page + 1) * per_page]

        has_g2 = any(str(p.metadata.get("g2", "") or "").strip() for p in items)
        show_code = bool(getattr(cfg, "show_code", True))
        show_g1 = bool(getattr(cfg, "show_g1", True))
        show_g2 = bool(getattr(cfg, "show_g2", True)) and has_g2
        show_avatar = bool(getattr(cfg, "show_avatar", False))
        mask_phone = bool(getattr(cfg, "mask_phone", True))

        # 列显隐。表头文字也跟着称谓走（部门 → 科室 / 班级 …）
        w = getattr(getattr(AppContext, "settings", None), "wording", None)
        heads = ["姓名", _term(w, "code", "工号"), _term(w, "g1", "部门"),
                 _term(w, "g2", "小组"), "手机号", "权重", "状态"]
        self._table.setHorizontalHeaderLabels(heads)
        self._table.setColumnHidden(1, not show_code)
        self._table.setColumnHidden(2, not show_g1)
        self._table.setColumnHidden(3, not show_g2)

        self._table.setRowCount(len(self._rows))
        for r, p in enumerate(self._rows):
            name_item = QTableWidgetItem(p.name)
            if show_avatar:
                icon = _avatar_icon(p.avatar_path)
                if icon is not None:
                    name_item.setIcon(icon)
            self._table.setItem(r, 0, name_item)
            self._table.setItem(r, 1, QTableWidgetItem(p.employee_id or ""))
            self._table.setItem(r, 2, QTableWidgetItem(p.department or ""))
            self._table.setItem(r, 3, QTableWidgetItem(str(p.metadata.get("g2", "") or "")))
            phone = p.phone if not mask_phone else _mask_phone_display(p.phone)
            self._table.setItem(r, 4, QTableWidgetItem(phone))
            self._table.setItem(r, 5, QTableWidgetItem(f"{p.weight:g}"))
            self._table.setItem(r, 6, QTableWidgetItem(_status_label(p.status)))

        active = sum(1 for p in items if p.is_eligible())
        if items:
            self._empty.hide()
            note = "手机号明文显示" if not mask_phone else "手机号默认脱敏显示（如 138****8001）"
            self._foot.setText(f"共 {len(items)} 人 · 活跃 {active} · {note}")
        else:
            self._empty.setGeometry(self._table.viewport().rect())
            self._empty.raise_()
            self._empty.show()
            self._foot.setText("共 0 人 · 名单为空")

        # 分页只在放不下时出现
        paged = pages > 1
        for widget in (self._btn_prev_page, self._page_lbl, self._btn_next_page):
            widget.setVisible(paged)
        if paged:
            self._page_lbl.setText(f"第 {self._page + 1} / {pages} 页")
            self._btn_prev_page.setEnabled(self._page > 0)
            self._btn_next_page.setEnabled(self._page < pages - 1)

    def _turn_page(self, delta: int) -> None:
        self._page += delta
        self._refresh()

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
            items = import_any(path, ImportOptions.from_settings(
                getattr(AppContext, "settings", None)))
        except Exception as e:
            QMessageBox.critical(self, "导入失败", str(e))
            return

        if not items:
            QMessageBox.information(self, "导入", "文件内未发现有效数据")
            return

        session = AppContext.session
        before = len(session.participants)
        session.participants.extend(items)
        if ImportOptions.from_settings(
            getattr(AppContext, "settings", None)
        ).skip_duplicates:
            # 文件内部去重之外，还要跟已有名单对齐
            session.participants = deduplicate(session.participants)
        added = len(session.participants) - before
        AppContext.save_session()
        QMessageBox.information(
            self, "导入成功",
            f"新增 {added} 人（文件里 {len(items)} 条）\n当前总数 {len(session.participants)}"
        )
        self._page = 0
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
        if r < 0 or r >= len(self._rows):
            return
        p = self._rows[r]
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


def _term(wording, key: str, default: str) -> str:
    """称谓。设置里换了机构类型，表头也跟着换。"""
    if wording is None:
        return default
    try:
        value = wording.term(key)
    except Exception:  # noqa: BLE001
        return default
    return value.strip() if isinstance(value, str) and value.strip() else default


def _sorted_items(items: list, cfg) -> list:
    """按设置里的「默认排序」排显示顺序。不动 session 里的真实顺序。"""
    sort = str(getattr(cfg, "default_sort", "g1") or "g1") if cfg else "g1"
    if sort == "name":
        return sorted(items, key=lambda p: p.name)
    if sort == "code":
        return sorted(items, key=lambda p: p.employee_id or "")
    if sort == "g2":
        return sorted(items, key=lambda p: str(p.metadata.get("g2", "") or ""))
    if sort == "random":
        # 固定种子的"随机"：每次看到的是同一套乱序，翻页不会跳
        import random as _r
        items = list(items)
        _r.Random(20260118).shuffle(items)
        return items
    return sorted(items, key=lambda p: p.department or "")


def _avatar_icon(path) -> "QIcon | None":
    """头像。文件读不出来就不画，不显示一个破图占位。"""
    from pathlib import Path as _P
    from PySide6.QtGui import QIcon, QPixmap

    if not path:
        return None
    p = _P(str(path))
    if not p.is_absolute():
        p = _P.cwd() / p
    if not p.exists():
        return None
    pix = QPixmap(str(p))
    if pix.isNull():
        return None
    return QIcon(pix.scaled(22, 22, Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation))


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