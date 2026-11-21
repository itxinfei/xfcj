"""作废 / 补抽管理页面。

展示当前活动的所有中奖记录，支持：
- 作废某条记录（恢复库存 + 参与者状态）
- 补抽：作废 + 自动再抽一名
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.ui import dialogs
from app.context import AppContext
from app.core import LotteryEngine
from app.core.engine import EngineError


class VoidRedrawPage(QWidget):
    """作废 / 补抽管理。"""

    def __init__(self) -> None:
        super().__init__()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 28, 32, 28)
        outer.setSpacing(16)

        head = QHBoxLayout()
        title = QLabel("作废与补抽")
        title.setObjectName("pageTitle")
        head.addWidget(title)
        head.addStretch(1)
        btn_refresh = QPushButton("刷新数据")
        btn_refresh.clicked.connect(self._refresh)
        head.addWidget(btn_refresh)
        outer.addLayout(head)

        hint = QLabel(self._void_note())
        hint.setObjectName("pageSub")
        hint.setWordWrap(True)
        outer.addWidget(hint)
        self._hint = hint

        # 操作行
        action_row = QHBoxLayout()
        action_row.setSpacing(12)
        reason_lbl = QLabel("作废原因")
        reason_lbl.setObjectName("pageSub")
        action_row.addWidget(reason_lbl, 0, Qt.AlignmentFlag.AlignVCenter)
        self._reason_edit = QLineEdit()
        self._reason_edit.setPlaceholderText("可留空；例：填写错误 / 重复中奖 / 主动弃权")
        # 一行 1400 宽的输入框，光标在最左、眼睛要扫到最右才看见边框；
        # 但只给最大宽度不顶用 —— 布局按 sizeHint 只分它 135 宽，提示文字直接被截。
        self._reason_edit.setMinimumWidth(320)
        self._reason_edit.setMaximumWidth(560)
        action_row.addWidget(self._reason_edit, 0)
        action_row.addStretch(1)
        outer.addLayout(action_row)

        # 表格
        self._table = QTableWidget(0, 7)
        self._table.setHorizontalHeaderLabels(
            ["#", "时间", "中奖者", "奖品", "状态", "作废", "补抽"]
        )
        # 时间、中奖者按内容给固定宽；奖品名长短差得最多，让它吃掉剩余宽度。
        for col, w in ((1, 180), (2, 160)):
            self._table.horizontalHeader().setSectionResizeMode(
                col, QHeaderView.ResizeMode.Fixed
            )
            self._table.setColumnWidth(col, w)
        self._table.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
        )
        self._table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        self._table.horizontalHeader().setSectionResizeMode(
            4, QHeaderView.ResizeMode.ResizeToContents
        )
        # 两列按钮宽度跟按钮走：写死 88 时表格右端会剩一条空档，
        # 让最后一列去吸收余量，按钮又被拉成一条。按内容定宽两头都对上。
        for col in (5, 6):
            self._table.horizontalHeader().setSectionResizeMode(
                col, QHeaderView.ResizeMode.ResizeToContents
            )
        self._table.verticalHeader().setVisible(False)

        self._table.horizontalHeader().setDefaultAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self._table.horizontalHeader().setFixedHeight(32)
        self._table.setSelectionBehavior(self._table.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(self._table.EditTrigger.NoEditTriggers)
        outer.addWidget(self._table, 1)

        # 空态：一张没有记录的表会是一片空白，看的人不知道该去哪抽。
        from app.ui.theme_manager import ThemeManager
        t = ThemeManager.tokens()
        self._empty = QLabel(self._table.viewport())
        self._empty.setText(
            f'<div style="color:{t["text"]};font-size:14px;">还没有中奖记录</div>'
            f'<div style="color:{t["text_mute"]};font-size:12px;margin-top:6px;">'
            "先去「抽奖中心」抽一轮，抽过的记录可以在这里作废或补抽</div>"
        )
        self._empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._empty.setStyleSheet("background: transparent;")
        self._empty.hide()

        self._foot = QLabel("—")
        self._foot.setObjectName("pageSub")
        outer.addWidget(self._foot)

    # ---------------- Logic ----------------

    @staticmethod
    def _cell_holder(btn: QPushButton) -> QWidget:
        """表格格子里的按钮：宽度写死，自己在格子里居中。"""
        box = QWidget()
        h = QHBoxLayout(box)
        h.setContentsMargins(0, 0, 0, 0)
        h.addWidget(btn, 0, Qt.AlignmentFlag.AlignCenter)
        return box

    @staticmethod
    def _void_note() -> str:
        """作废说明。设置里改过就用改过的，留空回默认。"""
        w = getattr(AppContext.settings, "wording", None) if AppContext.settings else None
        text = getattr(w, "text_void_note", "") if w is not None else ""
        if isinstance(text, str) and text.strip():
            return text.strip()
        return ("「作废」把奖品名额退回当前奖项，中奖者也回到可抽名单；"
                "「补抽」先作废该记录，再用同一奖项补一名。")

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if getattr(self, "_empty", None) is not None and self._empty.isVisible():
            self._empty.setGeometry(self._table.viewport().rect())

    def _refresh(self) -> None:
        session = AppContext.session
        if session is None:
            self._table.setRowCount(0)
            self._empty.hide()
            self._foot.setText("未加载会话")
            return

        results = list(session.results)
        table = self._table
        table.setRowCount(len(results))

        # 没记录就把表藏起来，只留一句说明。空表和真表长得一样，是最容易
        # 被当成"加载失败"的状态。
        self._empty.setVisible(not results)
        if self._empty.isVisible():
            self._empty.setGeometry(self._table.viewport().rect())

        for i, r in enumerate(results):
            table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            # 秒对追溯没意义，去掉能让时间列窄三分之一，奖品名才有地方展开。
            dt_str = r.draw_time.strftime("%Y-%m-%d %H:%M")
            table.setItem(i, 1, QTableWidgetItem(dt_str))
            table.setItem(i, 2, QTableWidgetItem(r.participant.name))
            table.setItem(i, 3, QTableWidgetItem(r.prize.name))

            status = f"已作废 ({r.void_reason})" if r.is_voided else "有效"
            table.setItem(i, 4, QTableWidgetItem(status))

            # 作废按钮：这一行的红色只给它，补抽是补救不是销毁，别抢走注意力。
            btn_void = QPushButton("作废")
            btn_void.setObjectName("btnDangerGhost")
            btn_void.setFixedWidth(72)
            btn_void.setEnabled(not r.is_voided)
            btn_void.clicked.connect(lambda _c=False, rid=r.id: self._on_void(rid))
            table.setCellWidget(i, 5, self._cell_holder(btn_void))

            # 补抽按钮
            btn_redraw = QPushButton("补抽")
            btn_redraw.setFixedWidth(72)
            btn_redraw.setEnabled(not r.is_voided)
            btn_redraw.clicked.connect(lambda _c=False, rid=r.id: self._on_redraw(rid))
            table.setCellWidget(i, 6, self._cell_holder(btn_redraw))

        valid = sum(1 for r in results if not r.is_voided)
        voided = sum(1 for r in results if r.is_voided)
        self._foot.setText(f"共 {len(results)} 条记录 · 有效 {valid} · 已作废 {voided}")

    def _on_void(self, result_id: str) -> None:
        reason = self._reason_edit.text().strip()
        if not reason:
            reason = "手动作废"
        try:
            engine = LotteryEngine(AppContext.session)
            engine.void_result(result_id, reason)
            AppContext.save_session()
            self._refresh()
            dialogs.info(self, "作废完成", "已作废该记录，库存和参与者状态已恢复")
        except EngineError as e:
            dialogs.error(self, "作废失败", str(e))

    def _on_redraw(self, result_id: str) -> None:
        reason = self._reason_edit.text().strip()
        if not reason:
            reason = "补抽"
        session = AppContext.session
        original = next((r for r in session.results if r.id == result_id), None)
        if original is None:
            return

        prize_name = original.prize.name

        if not dialogs.confirm(
            self, "确认补抽",
            f"将作废「{original.participant.name} 获得 {prize_name}」的记录，"
            f"然后用「{prize_name}」再抽一名。\n确认继续？",
            ok="补抽",
        ):
            return

        try:
            engine = LotteryEngine(session)
            new_result = engine.redraw(result_id, reason)
            AppContext.save_session()
            self._refresh()
            dialogs.info(
                self, "补抽完成",
                f"作废原记录，新中奖者：{new_result.participant.name}"
            )
        except EngineError as e:
            dialogs.error(self, "补抽失败", str(e))
