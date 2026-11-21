"""统计分析页面。

四张汇总卡 + 两列看板：上场率、部门分布、奖项进度、中奖名单。
数字是为了让人一眼扫到"还差多少"，所以条形都从同一根左基线起。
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

    # ---------------- UI ----------------

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 24, 32, 24)
        outer.setSpacing(16)

        head = QHBoxLayout()
        title = QLabel("统计分析")
        title.setObjectName("pageTitle")
        head.addWidget(title)
        head.addStretch(1)
        btn_refresh = QPushButton("刷新数据")
        btn_refresh.clicked.connect(self._refresh)
        head.addWidget(btn_refresh)
        outer.addLayout(head)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        # 概要卡片
        self._summary_layout = QGridLayout()
        self._summary_layout.setSpacing(14)
        layout.addLayout(self._summary_layout)

        body = QHBoxLayout()
        body.setSpacing(16)

        # 左列：部门分布 + 中奖名单
        left = QVBoxLayout()
        left.setSpacing(16)

        dept_frame = self._panel("参与者部门分布")
        self._dept_rows = QVBoxLayout()
        self._dept_rows.setSpacing(12)
        dept_frame.layout().addLayout(self._dept_rows)
        dept_frame.layout().addStretch(1)
        left.addWidget(dept_frame)

        winner_frame = self._panel("中奖名单")
        self._winner_grid = QGridLayout()
        self._winner_grid.setHorizontalSpacing(20)
        self._winner_grid.setVerticalSpacing(10)
        winner_frame.layout().addLayout(self._winner_grid)
        winner_frame.layout().addStretch(1)
        left.addWidget(winner_frame)

        # 左列原来只有两张卡，底部空出半屏。补一张活动信息卡：
        # 这几项是复现结果的凭据（模式、每人中几次、创建时间），
        # 放在这里比藏进设置页有用。
        info_frame = self._panel("活动信息")
        self._info_grid = QGridLayout()
        self._info_grid.setHorizontalSpacing(16)
        self._info_grid.setVerticalSpacing(10)
        self._info_grid.setColumnStretch(1, 1)
        info_frame.layout().addLayout(self._info_grid)
        info_frame.layout().addStretch(1)
        left.addWidget(info_frame)
        left.addStretch(1)

        body.addLayout(left, 1)

        # 右列：奖项进度
        prize_frame = self._panel("奖项进度")
        self._prize_inner = QVBoxLayout()
        self._prize_inner.setSpacing(16)
        prize_frame.layout().addLayout(self._prize_inner)
        prize_frame.layout().addStretch(1)

        right = QVBoxLayout()
        right.setSpacing(16)
        right.addWidget(prize_frame)
        right.addStretch(1)
        body.addLayout(right, 1)

        layout.addLayout(body, 1)
        scroll.setWidget(container)
        outer.addWidget(scroll, 1)

    def _panel(self, title: str) -> QFrame:
        """带标题的卡片。内容区留 24/16 的边，和另外几个页面同一套尺寸。"""
        frame = QFrame()
        frame.setObjectName("panel")
        box = QVBoxLayout(frame)
        box.setContentsMargins(24, 16, 24, 18)
        box.setSpacing(12)
        head = QLabel(title)
        head.setObjectName("panelTitle")
        box.addWidget(head)
        return frame

    # ---------------- Logic ----------------

    @staticmethod
    def _clear(layout) -> None:
        """清空一个布局。子项全是包了一层的 widget，直接删 widget 就干净。"""
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()

    def _refresh(self) -> None:
        session = AppContext.session
        if session is None:
            return

        stats = LotteryEngine(session).statistics()

        self._clear(self._summary_layout)
        cards = [
            (
                "参与者总数",
                stats["total_participants"],
                f"可抽 {stats['eligible_participants']} 人",
                0,
                "",
            ),
            (
                "有效中奖",
                stats["drawn_count"] - stats.get("voided_results", 0),
                f"已作废 {stats.get('voided_results', 0)}",
                0,
                "",
            ),
            (
                "剩余奖品",
                stats["remaining_prize_quantity"],
                f"还有 {stats['active_prizes']} 个奖项有库存",
                0,
                "",
            ),
            ("完成率", stats["completion_rate"] * 100, f"已抽 {stats['drawn_count']} 份", 1, "%"),
        ]
        for i, (label, val, trend, digits, suffix) in enumerate(cards):
            frame = QFrame()
            frame.setObjectName("statCard")
            frame.setFixedHeight(92)
            frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            cl = QVBoxLayout(frame)
            cl.setContentsMargins(18, 14, 18, 14)
            cl.setSpacing(2)

            lbl = QLabel(label)
            lbl.setObjectName("statLabel")
            cl.addWidget(lbl)

            # 数字从上一次刷新的值滚过来，切页时看着"活"
            v = CountUpLabel()
            v.setObjectName("statValue")
            v.set_count(val, digits, suffix, start=self._last_numbers.get(label))
            self._last_numbers[label] = float(val)
            cl.addWidget(v)

            cl.addStretch(1)
            t = QLabel(trend)
            t.setObjectName("statTrend")
            cl.addWidget(t)

            self._summary_layout.addWidget(frame, 0, i)

        self._render_departments(session)
        self._render_winners(session)
        self._render_info(session)
        self._render_prizes(session)

    def _render_info(self, session) -> None:
        """活动的几个固定事实：复现结果时全靠这几行。"""
        self._clear(self._info_grid)
        cfg = getattr(getattr(AppContext, "settings", None), "draw", None)
        modes = {"random": "随机", "weighted": "按权重", "sequential": "按顺序"}
        rows = [
            ("活动名称", session.name),
            ("抽奖模式", modes.get(str(session.mode), str(session.mode))),
            ("每人最多中", f"{cfg.max_win_per_person} 次" if cfg else "—"),
            ("允许重复中奖", "是" if session.allow_repeat_winners else "否"),
            ("创建时间", session.created_at.strftime("%Y-%m-%d %H:%M")),
        ]
        for r, (label, value) in enumerate(rows):
            k = QLabel(label)
            k.setObjectName("pageSub")
            k.setFixedWidth(88)
            v = QLabel(value)
            v.setStyleSheet("font-size: 12.5px;")
            v.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self._info_grid.addWidget(k, r, 0)
            self._info_grid.addWidget(v, r, 1)

    def _render_departments(self, session) -> None:
        """一个部门一行：名字 / 条形 / 人数占比。同一根左基线，长短可直接比。"""
        self._clear(self._dept_rows)

        counter: Counter[str] = Counter()
        for p in session.participants:
            if p.department and p.department.strip():
                counter[p.department.strip()] += 1
        if not counter:
            hint = QLabel("名单里还没填部门")
            hint.setObjectName("pageSub")
            self._dept_rows.addWidget(hint)
            return

        total = sum(counter.values())
        for dept, count in counter.most_common():
            row_w = QWidget()
            row = QHBoxLayout(row_w)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(12)

            name = QLabel(dept)
            name.setFixedWidth(76)
            name.setStyleSheet("font-size: 12.5px;")
            name.setToolTip(dept)
            row.addWidget(name)

            bar = QProgressBar()
            bar.setTextVisible(False)
            bar.setFixedHeight(6)
            bar.setRange(0, total)
            bar.setValue(count)
            row.addWidget(bar, 1)

            val = QLabel(f"{count} 人 · {count / total * 100:.0f}%")
            val.setObjectName("pageSub")
            val.setFixedWidth(92)
            val.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            row.addWidget(val)

            self._dept_rows.addWidget(row_w)

    def _render_winners(self, session) -> None:
        self._clear(self._winner_grid)

        winners = [r for r in session.results if not r.is_voided]
        if not winners:
            hint = QLabel("还没有人中奖")
            hint.setObjectName("pageSub")
            self._winner_grid.addWidget(hint, 0, 0, 1, 2)
            return

        for i, r in enumerate(winners):
            cell = QWidget()
            row = QHBoxLayout(cell)
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(8)

            name = QLabel(r.participant.name)
            name.setStyleSheet("font-size: 12.5px; font-weight: 600;")
            row.addWidget(name)

            prize = QLabel(r.prize.name)
            prize.setObjectName("pageSub")
            row.addWidget(prize, 1)

            self._winner_grid.addWidget(cell, i // 2, i % 2)

    def _render_prizes(self, session) -> None:
        self._clear(self._prize_inner)

        if not session.prizes:
            hint = QLabel("还没有奖项")
            hint.setObjectName("pageSub")
            self._prize_inner.addWidget(hint)
            return

        for prize in session.prizes:
            block = QWidget()
            box = QVBoxLayout(block)
            box.setContentsMargins(0, 0, 0, 0)
            box.setSpacing(6)

            top = QHBoxLayout()
            top.setSpacing(8)
            name = QLabel(prize.name)
            name.setStyleSheet("font-size: 13px; font-weight: 600;")
            top.addWidget(name)
            top.addStretch(1)

            total = prize.total_quantity
            drawn = total - prize.remaining_quantity
            num = QLabel(f"{drawn}/{total}")
            num.setObjectName("pageSub")
            top.addWidget(num)
            box.addLayout(top)

            bar = QProgressBar()
            bar.setObjectName("prizeProgress")
            bar.setTextVisible(False)
            bar.setFixedHeight(6)
            bar.setRange(0, 100)
            bar.setValue(int(drawn / total * 100) if total > 0 else 0)
            box.addWidget(bar)

            detail = QLabel(f"剩 {prize.remaining_quantity} 份")
            detail.setObjectName("pageSub")
            box.addWidget(detail)

            self._prize_inner.addWidget(block)
