"""统计分析页面。

中奖率、部门分布、奖项进度等多维度可视化展示。
以表格 + 卡片的形式呈现关键指标。
"""
from __future__ import annotations

from collections import Counter

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from app.context import AppContext
from app.core.engine import LotteryEngine
from app.ui.widgets.count_up_label import CountUpLabel


class StatsPage(QWidget):
    """统计分析页。"""

    def __init__(self) -> None:
        super().__init__()
        self._last_numbers: dict[str, float] = {}
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 28, 32, 28)
        outer.setSpacing(16)

        head = QHBoxLayout()
        title = QLabel("统计分析")
        title.setObjectName("pageTitle")
        head.addWidget(title)
        head.addStretch(1)
        btn_refresh = QPushButton("刷新")
        btn_refresh.clicked.connect(self._refresh)
        head.addWidget(btn_refresh)
        outer.addLayout(head)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        # 概要卡片
        self._summary_layout = QGridLayout()
        self._summary_layout.setSpacing(14)
        layout.addLayout(self._summary_layout)

        # 部门分布
        dept_frame = QFrame()
        dept_frame.setObjectName("panel")
        dept_frame.setMinimumHeight(150)
        self._dept_layout = QVBoxLayout(dept_frame)
        self._dept_layout.setContentsMargins(24, 20, 24, 20)
        self._dept_layout.setSpacing(10)

        dept_head = QLabel("部门分布")
        dept_head.setObjectName("panelTitle")
        self._dept_layout.addWidget(dept_head)
        self._dept_content = QLabel("—")
        self._dept_content.setObjectName("pageSub")
        self._dept_content.setWordWrap(True)
        self._dept_layout.addWidget(self._dept_content)
        self._dept_layout.addStretch(1)
        layout.addWidget(dept_frame)

        # 奖项进度
        prize_frame = QFrame()
        prize_frame.setObjectName("panel")
        prize_frame.setMinimumHeight(150)
        self._prize_layout = QVBoxLayout(prize_frame)
        self._prize_layout.setContentsMargins(24, 20, 24, 20)
        self._prize_layout.setSpacing(10)

        prize_head = QLabel("奖项进度")
        prize_head.setObjectName("panelTitle")
        self._prize_layout.addWidget(prize_head)
        self._prize_content = QFrame()
        self._prize_inner = QVBoxLayout(self._prize_content)
        self._prize_inner.setContentsMargins(0, 0, 0, 0)
        self._prize_inner.setSpacing(8)
        self._prize_layout.addWidget(self._prize_content)
        self._prize_layout.addStretch(1)
        layout.addWidget(prize_frame)

        # 中奖名单
        winner_frame = QFrame()
        winner_frame.setObjectName("panel")
        winner_frame.setMinimumHeight(150)
        self._winner_layout = QVBoxLayout(winner_frame)
        self._winner_layout.setContentsMargins(24, 20, 24, 20)
        self._winner_layout.setSpacing(10)

        winner_head = QLabel("中奖名单")
        winner_head.setObjectName("panelTitle")
        self._winner_layout.addWidget(winner_head)
        self._winner_content = QLabel("暂无中奖记录")
        self._winner_content.setObjectName("pageSub")
        self._winner_content.setWordWrap(True)
        self._winner_layout.addWidget(self._winner_content)
        self._winner_layout.addStretch(1)
        layout.addWidget(winner_frame)

        layout.addStretch(1)
        scroll.setWidget(container)
        outer.addWidget(scroll, 1)

    # ---------------- Logic ----------------

    def _refresh(self) -> None:
        session = AppContext.session
        if session is None:
            return

        # 概要统计
        stats = LotteryEngine(session).statistics()

        # 清除旧 summary
        while self._summary_layout.count():
            item = self._summary_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()

        cards = [
            ("参与者总数", stats["total_participants"], f"活跃 {stats['eligible_participants']}", 0, ""),
            (
                "有效中奖",
                stats["drawn_count"] - stats.get("voided_results", 0),
                f"已作废 {stats.get('voided_results', 0)}",
                0,
                "",
            ),
            ("剩余奖品", stats["remaining_prize_quantity"], f"活跃奖项 {stats['active_prizes']}", 0, ""),
            ("完成率", stats["completion_rate"] * 100, f"已抽 {stats['drawn_count']} 份", 1, "%"),
        ]
        for i, (label, val, trend, digits, suffix) in enumerate(cards):
            frame = QFrame()
            frame.setObjectName("statCard")
            frame.setMinimumHeight(100)
            frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            cl = QVBoxLayout(frame)
            cl.setContentsMargins(18, 14, 18, 14)
            cl.setSpacing(4)

            lbl = QLabel(label)
            lbl.setObjectName("statLabel")
            cl.addWidget(lbl)

            # 数字从上一次刷新的值滚过来，切页时看着"活"
            v = CountUpLabel()
            v.setObjectName("statValue")
            v.set_count(val, digits, suffix, start=self._last_numbers.get(label))
            self._last_numbers[label] = float(val)
            cl.addWidget(v)

            t = QLabel(trend)
            t.setObjectName("statTrend")
            cl.addWidget(t)

            self._summary_layout.addWidget(frame, 0, i)

        # 部门分布
        dept_counter: Counter[str] = Counter()
        for p in session.participants:
            if p.department:
                dept_counter[p.department] += 1
        if dept_counter:
            total = sum(dept_counter.values())
            lines = []
            for dept, count in dept_counter.most_common():
                pct = count / total * 100
                lines.append(f"{dept}: {count} 人 ({pct:.1f}%)")
            self._dept_content.setText("\n".join(lines))
        else:
            self._dept_content.setText("暂无部门信息")

        # 奖项进度 — 进度条
        while self._prize_inner.count():
            item = self._prize_inner.takeAt(0)
            w = item.widget()
            if w is not None:
                # 先摘父级再 deleteLater：否则旧占位会跟着新内容一起被找到，
                # 刷新后短时间内能看到「暂无奖项数据」和真实条目并排。
                w.setParent(None)
                w.deleteLater()

        for prize in session.prizes:
            name_lbl = QLabel(prize.name)
            name_lbl.setStyleSheet("font-weight: 600; font-size: 13px;")
            self._prize_inner.addWidget(name_lbl)

            bar = QProgressBar()
            bar.setObjectName("prizeProgress")
            total = prize.total_quantity
            drawn = total - prize.remaining_quantity
            pct = (drawn / total * 100) if total > 0 else 0
            bar.setRange(0, 100)
            bar.setValue(int(pct))
            bar.setTextVisible(False)
            bar.setFixedHeight(8)
            self._prize_inner.addWidget(bar)

            detail = QLabel(f"已抽 {drawn}/{total} 份 · 剩余 {prize.remaining_quantity} 份")
            detail.setObjectName("pageSub")
            self._prize_inner.addWidget(detail)

        if not session.prizes:
            self._prize_inner.addWidget(QLabel("暂无奖项数据"))

        # 中奖名单
        winners = [r for r in session.results if not r.is_voided]
        if winners:
            lines = []
            for r in winners:
                lines.append(f"{r.participant.name} → {r.prize.name}")
            self._winner_content.setText("\n".join(lines))
        else:
            self._winner_content.setText("暂无中奖记录")
