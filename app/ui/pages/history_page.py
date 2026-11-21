"""历史记录页面。

展示历届活动（SQLite 会话列表）、当前活动的抽奖日志，
支持按会话查看、恢复数据、删除会话。
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from app.context import AppContext
from app.core import LotterySession


class HistoryPage(QWidget):
    """历史记录页。"""

    def __init__(self) -> None:
        super().__init__()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 28, 32, 28)
        outer.setSpacing(16)

        head = QHBoxLayout()
        title = QLabel("历史记录")
        title.setObjectName("pageTitle")
        head.addWidget(title)
        head.addStretch(1)
        btn_refresh = QPushButton("刷新数据")
        btn_refresh.clicked.connect(self._refresh)
        head.addWidget(btn_refresh)
        outer.addLayout(head)

        # 两个标签页：活动列表 / 当前日志
        self._tabs = QTabWidget()
        self._tabs.addTab(self._build_sessions_tab(), "历届活动")
        self._tabs.addTab(self._build_current_log_tab(), "当前日志")
        outer.addWidget(self._tabs, 1)

    def _build_sessions_tab(self) -> QWidget:
        wrap = QWidget()
        layout = QVBoxLayout(wrap)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        self._sessions_table = QTableWidget(0, 5)
        self._sessions_table.setHorizontalHeaderLabels(
            ["活动名称", "模式", "创建时间", "结果数", "操作"]
        )
        self._sessions_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self._sessions_table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        # 操作列按内容撑开，否则「查看 / 删除」两个按钮会被默认 100px 压成一条
        self._sessions_table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        self._sessions_table.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )
        self._sessions_table.horizontalHeader().setSectionResizeMode(
            4, QHeaderView.ResizeMode.ResizeToContents
        )
        self._sessions_table.verticalHeader().setVisible(False)
        self._sessions_table.verticalHeader().setDefaultSectionSize(46)

        self._sessions_table.horizontalHeader().setFixedHeight(32)
        self._sessions_table.setSelectionBehavior(self._sessions_table.SelectionBehavior.SelectRows)
        self._sessions_table.setEditTriggers(self._sessions_table.EditTrigger.NoEditTriggers)
        # 一场活动只有一行记录时，表格拉满整页只剩白底；限个高度让它像清单，不像画布。
        self._sessions_table.setMinimumHeight(200)
        self._sessions_table.setMaximumHeight(420)
        layout.addWidget(self._sessions_table)
        layout.addStretch(1)

        return wrap

    def _build_current_log_tab(self) -> QWidget:
        wrap = QWidget()
        layout = QVBoxLayout(wrap)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        self._current_log_table = QTableWidget(0, 6)
        self._current_log_table.setHorizontalHeaderLabels(
            ["#", "抽奖时间", "中奖者", "部门", "奖品", "状态"]
        )
        self._current_log_table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )
        self._current_log_table.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
        )
        self._current_log_table.horizontalHeader().setSectionResizeMode(
            4, QHeaderView.ResizeMode.Stretch
        )
        self._current_log_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        self._current_log_table.verticalHeader().setVisible(False)

        self._current_log_table.horizontalHeader().setFixedHeight(32)
        self._current_log_table.setSelectionBehavior(self._current_log_table.SelectionBehavior.SelectRows)
        self._current_log_table.setEditTriggers(self._current_log_table.EditTrigger.NoEditTriggers)
        self._current_log_table.setMinimumHeight(240)
        self._current_log_table.setMaximumHeight(560)
        layout.addWidget(self._current_log_table)
        layout.addStretch(1)

        return wrap

    # ---------------- Logic ----------------

    def _refresh(self) -> None:
        self._refresh_sessions()
        self._refresh_current_log()

    def _refresh_sessions(self) -> None:
        sessions = AppContext.sqlite_repo.list_sessions()
        table = self._sessions_table
        table.clearSpans()
        if not sessions:
            table.setRowCount(1)
            item = QTableWidgetItem("还没有历史活动 · 每开一场抽奖会自动记在这里")
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item.setForeground(QBrush(QColor("#8A8A93")))
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            table.setItem(0, 0, item)
            table.setSpan(0, 0, 1, 5)
            table.setRowHeight(0, 96)
            return

        table.setRowCount(len(sessions))

        labels = {"random": "随机", "weighted": "权重", "sequential": "顺序"}

        for i, s in enumerate(sessions):
            table.setItem(i, 0, QTableWidgetItem(s["name"]))
            mode_label = labels.get(s["mode"], s["mode"])
            table.setItem(i, 1, QTableWidgetItem(mode_label))
            table.setItem(i, 2, QTableWidgetItem(s["updated_at"].replace("T", " ")[:16]))
            table.setItem(i, 3, QTableWidgetItem(str(s["result_count"])))

            # 操作按钮
            btn_wrap = QWidget()
            btn_layout = QHBoxLayout(btn_wrap)
            btn_layout.setContentsMargins(4, 0, 4, 0)
            btn_layout.setSpacing(4)

            btn_view = QPushButton("查看")
            btn_view.clicked.connect(lambda _c=False, sid=s["id"]: self._on_view_session(sid))
            btn_layout.addWidget(btn_view)

            btn_del = QPushButton("删除")
            btn_del.setObjectName("btnDangerGhost")
            btn_del.clicked.connect(lambda _c=False, sid=s["id"]: self._on_delete_session(sid))
            btn_layout.addWidget(btn_del)

            btn_layout.addStretch(1)
            table.setCellWidget(i, 4, btn_wrap)

    def _refresh_current_log(self) -> None:
        session = AppContext.session
        table = self._current_log_table
        if session is None:
            table.setRowCount(0)
            return

        results = [r for r in session.results if not r.is_voided]
        voided = [r for r in session.results if r.is_voided]
        all_results = list(session.results)
        table.setRowCount(len(all_results))

        for i, r in enumerate(all_results):
            table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            dt_str = r.draw_time.strftime("%Y-%m-%d %H:%M")
            table.setItem(i, 1, QTableWidgetItem(dt_str))
            table.setItem(i, 2, QTableWidgetItem(r.participant.name))
            table.setItem(i, 3, QTableWidgetItem(r.participant.department or ""))
            table.setItem(i, 4, QTableWidgetItem(r.prize.name))

            if r.is_voided:
                status_label = f"已作废 ({r.void_reason or '无原因'})"
            else:
                status_label = "有效"
            table.setItem(i, 5, QTableWidgetItem(status_label))

    def _on_view_session(self, session_id: str) -> None:
        s = AppContext.sqlite_repo.load_session(session_id)
        if s is None:
            QMessageBox.warning(self, "提示", "无法加载该会话")
            return
        results = AppContext.sqlite_repo.list_results(session_id)
        msg = (
            f"活动: {s.name}\n"
            f"描述: {s.description or '—'}\n"
            f"参与人数: {len(s.participants)}\n"
            f"奖项数: {len(s.prizes)}\n"
            f"抽奖记录: {len(results)} 条\n"
        )
        QMessageBox.information(self, "活动详情", msg)

    def _on_delete_session(self, session_id: str) -> None:
        ans = QMessageBox.question(
            self, "删除活动",
            "确认删除该活动及其全部抽奖记录？此操作不可撤销。",
        )
        if ans != QMessageBox.StandardButton.Yes:
            return
        AppContext.sqlite_repo.delete_session(session_id)
        self._refresh()
