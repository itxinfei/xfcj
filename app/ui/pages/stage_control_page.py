"""现场控制页面。

展示快捷键面板、快速开关（音效 / 隐私屏蔽）、活动状态，
并提供一键进入全屏大屏的入口。
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QCheckBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.context import AppContext
from app.core import LotterySession
from app.ui.stage_window import StageWindow
from app.ui.theme_manager import ThemeManager


# 快捷键说明
SHORTCUTS = [
    ("全屏 / 退出全屏", "F11"),
    ("开始 / 停止抽奖", "Space"),
    ("退出全屏模式", "Esc"),
    ("切换奖项", "← / →"),
]


class StageControlPage(QWidget):
    """现场控制页。"""

    def __init__(self) -> None:
        super().__init__()
        self._stage: StageWindow | None = None
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 28, 32, 28)
        outer.setSpacing(20)

        head = QHBoxLayout()
        title = QLabel("现场控制")
        title.setObjectName("pageTitle")
        head.addWidget(title)
        head.addStretch(1)
        btn_refresh = QPushButton("刷新数据")
        btn_refresh.clicked.connect(self._refresh)
        head.addWidget(btn_refresh)
        outer.addLayout(head)

        cards = QGridLayout()
        cards.setSpacing(16)
        cards.setColumnStretch(0, 1)
        cards.setColumnStretch(1, 1)

        card_status = self._build_status_card()
        card_keys = self._build_shortcuts_card()
        card_switch = self._build_switches_card()
        card_launch = self._build_quick_launch_card()
        # 卡片内容本来就只有三四行，跟着页面一起拉满会变成四个空盒子。
        # 给个高度下限让它们有体量，剩下的空间留在下方，不再撑着变形。
        for c in (card_status, card_keys, card_switch, card_launch):
            c.setMinimumHeight(196)

        cards.addWidget(card_status, 0, 0)
        cards.addWidget(card_keys, 0, 1)
        cards.addWidget(card_switch, 1, 0)
        cards.addWidget(card_launch, 1, 1)
        # 行高按内容走，不再把两行拉成等高 —— 否则内容少的那张卡会空出一大片。
        cards.setRowStretch(0, 0)
        cards.setRowStretch(1, 0)

        # 当天可以放一张近三天中奖流水/轮次记录，那里是唯一还有信息量的东西。
        outer.addLayout(cards)
        outer.addStretch(1)

    def _build_status_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("panel")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        hdr = QLabel("活动状态")
        hdr.setObjectName("panelTitle")
        layout.addWidget(hdr)

        self._status_name = QLabel("—")
        self._status_name.setStyleSheet(
            f"font-size: 18px; font-weight: 600; color: {ThemeManager.tokens()['text_strong']};")
        layout.addWidget(self._status_name)

        self._status_counts = QLabel("—")
        self._status_counts.setObjectName("pageSub")
        self._status_counts.setWordWrap(True)
        layout.addWidget(self._status_counts)

        # 现场最常问的两句：「上一轮抽的是谁」「接下来该哪个奖」。
        # 这两行原来要切回抽奖中心才看得到，站在投影旁边的人不想切页。
        self._status_last = QLabel("—")
        self._status_last.setObjectName("pageSub")
        self._status_last.setWordWrap(True)
        layout.addWidget(self._status_last)

        self._status_next = QLabel("—")
        self._status_next.setObjectName("pageSub")
        self._status_next.setWordWrap(True)
        layout.addWidget(self._status_next)

        layout.addStretch(1)
        return card

    def _build_shortcuts_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("panel")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(8)

        hdr = QLabel("快捷键")
        hdr.setObjectName("panelTitle")
        layout.addWidget(hdr)

        for desc, key in SHORTCUTS:
            row = QHBoxLayout()
            lbl = QLabel(desc)
            lbl.setObjectName("pageSub")
            row.addWidget(lbl)
            row.addStretch(1)

            key_lbl = QLabel(key)
            t = ThemeManager.tokens()
            # 键帽用跟按钮同一档的浅底细框：亮色主题下面透明会直接贴在卡片上，
            # 看不出这是个能按的键。
            key_lbl.setStyleSheet(f"""
                background: {t['btn_b']};
                color: {t['text']};
                border: 1px solid {t['line_strong']};
                border-radius: 6px;
                padding: 3px 10px;
                font-size: 11px;
                font-weight: 600;
                font-family: "Cascadia Mono", "Consolas", monospace;
            """)
            row.addWidget(key_lbl)
            layout.addLayout(row)

        layout.addStretch(1)
        return card

    def _build_switches_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("panel")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        hdr = QLabel("现场开关")
        hdr.setObjectName("panelTitle")
        layout.addWidget(hdr)

        self._sound_chk = QCheckBox("抽奖音效")
        self._sound_chk.setChecked(False)
        self._sound_chk.setEnabled(False)  # 依赖 pygame 可选
        self._sound_chk.setToolTip("需要电脑装了 pygame 并放好 WAV 音效文件")
        layout.addWidget(self._sound_chk)

        self._privacy_chk = QCheckBox("大屏投影时隐私屏蔽（姓名脱敏）")
        self._privacy_chk.setChecked(False)
        layout.addWidget(self._privacy_chk)

        settings = AppContext.json_repo.load_settings() if hasattr(AppContext, 'json_repo') else {}
        cover_cfg = settings.get("cover", {})
        self._privacy_chk.setChecked(cover_cfg.get("privacy_mode", False))
        self._privacy_chk.toggled.connect(self._on_privacy_changed)

        layout.addStretch(1)
        return card

    def _build_quick_launch_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("panel")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        hdr = QLabel("大屏投影")
        hdr.setObjectName("panelTitle")
        layout.addWidget(hdr)

        hint = QLabel("点下面的按钮，大屏窗口直接铺满投影。"
                       "大屏里空格开始滚动、再按空格停，Esc 退出。")
        hint.setObjectName("pageSub")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        btn_launch = QPushButton("打开抽奖大屏")
        btn_launch.setObjectName("btnLaunch")
        btn_launch.setMinimumHeight(56)
        btn_launch.clicked.connect(self._on_launch_stage)
        # 卡片只有这一个动作，铺满比缩在左上角稳：投影前一眼就能看到该点哪。
        layout.addWidget(btn_launch)

        layout.addStretch(1)
        return card

    # ---------------- Logic ----------------

    def _refresh(self) -> None:
        session = AppContext.session
        if session is None:
            return
        stats = session.statistics()
        self._status_name.setText(session.name)
        self._status_counts.setText(
            f"参与者 {stats['eligible_participants']}/{stats['total_participants']} 人 · "
            f"已抽出 {stats['drawn_count']} 份 · "
            f"剩余 {stats['remaining_prize_quantity']} 份奖品"
        )

        results = [r for r in session.results if not r.is_voided]
        if results:
            last = results[-1]
            self._status_last.setText(
                f"上一轮：{last.participant.name} 抽到 {last.prize.name}"
            )
        else:
            self._status_last.setText("上一轮：还没开始抽")

        nxt = next((p for p in session.prizes if p.is_available), None)
        self._status_next.setText(
            f"下一个奖项：{nxt.name}（剩 {nxt.remaining_quantity} 份）"
            if nxt else "下一个奖项：全部抽完"
        )

    def _on_privacy_changed(self, checked: bool) -> None:
        settings = AppContext.json_repo.load_settings()
        cover_cfg = settings.get("cover", {})
        cover_cfg["privacy_mode"] = checked
        settings["cover"] = cover_cfg
        AppContext.json_repo.save_settings(settings)

    def _on_launch_stage(self) -> None:
        session = AppContext.session
        if session is None:
            return
        prizes = session.available_prizes()
        if not prizes:
            return
        if not session.eligible_participants():
            return

        if self._stage is None:
            self._stage = StageWindow()

        prize = prizes[0]
        self._stage.set_event(session.name)
        self._stage.set_session(session, prize, 1)
        self._stage.enter_fullscreen()
        self._stage.start_draw()
