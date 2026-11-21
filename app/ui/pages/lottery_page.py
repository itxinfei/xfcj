"""抽奖中心页面。

接通：
- AppContext（参与者 / 奖品 / session）
- StageWindow（全屏大屏）
- LotteryEngine（抽奖算法）
"""
from __future__ import annotations

from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from app.context import AppContext
from app.ui.theme_manager import ThemeManager
from app.core import (
    LotteryEngine,
    LotteryMode,
    LotterySession,
    ParticipantStatus,
    Prize,
    category_label,
)
from app.ui.stage_window import StageWindow
from app.ui.widgets.count_up_label import CountUpLabel


class LotteryPage(QWidget):
    """抽奖中心。"""

    def __init__(self) -> None:
        super().__init__()
        self._stage: Optional[StageWindow] = None
        self._build_ui()
        self._refresh()

    # ---------------- UI 构建 ----------------

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 24, 32, 24)
        outer.setSpacing(12)

        outer.addLayout(self._build_header())
        outer.addLayout(self._build_stats())
        outer.addWidget(self._build_launch_box())

        # 参数 / 动效 / 奖项
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(10)
        body_layout.addWidget(self._build_params_panel())
        body_layout.addWidget(self._build_effects_panel())
        body_layout.addWidget(self._build_prizes_panel())
        body_layout.addStretch(1)
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)

    def _build_header(self) -> QHBoxLayout:
        h = QHBoxLayout()
        title = QLabel("抽奖中心")
        title.setObjectName("pageTitle")
        sub = QLabel("选奖项、定人数，然后打开大屏")
        sub.setObjectName("pageSub")

        title_wrap = QVBoxLayout()
        title_wrap.setSpacing(3)
        title_wrap.addWidget(title)
        title_wrap.addWidget(sub)
        h.addLayout(title_wrap)
        h.addStretch(1)

        btn_refresh = QPushButton("刷新数据")
        btn_refresh.clicked.connect(self._refresh)
        h.addWidget(btn_refresh)

        # 一页只留一个主按钮：保存配置是收尾动作，主色给「打开抽奖大屏」。
        btn_save = QPushButton("保存配置")
        btn_save.clicked.connect(self._on_save)
        h.addWidget(btn_save)
        return h

    def _build_stats(self) -> QGridLayout:
        self._stat_total = self._stat_card("参与者")
        self._stat_prizes = self._stat_card("奖品")
        self._stat_drawn = self._stat_card("已抽出")

        grid = QGridLayout()
        grid.setSpacing(14)
        for i, c in enumerate([self._stat_total, self._stat_prizes, self._stat_drawn]):
            grid.addWidget(c["frame"], 0, i)
        return grid

    def _stat_card(self, label: str) -> dict:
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

        val = CountUpLabel("—")
        val.setObjectName("statValue")
        cl.addWidget(val)

        # 数字和下面这行留一点弹性，趋势文字才落在卡片底边，
        # 不然整块内容黏在卡顶上，下半截空着。
        cl.addStretch(1)
        trend = QLabel("")
        trend.setObjectName("statTrend")
        cl.addWidget(trend)

        return {"frame": frame, "value": val, "trend": trend}

    def _build_launch_box(self) -> QFrame:
        box = QFrame()
        box.setObjectName("panel")
        box.setMinimumHeight(76)
        h = QHBoxLayout(box)
        h.setContentsMargins(24, 14, 24, 14)

        left = QVBoxLayout()
        left.setSpacing(3)
        self._launch_title = QLabel("下一奖项")
        self._launch_title.setStyleSheet(
            f"font-size: 18px; font-weight: 600; color: {ThemeManager.tokens()['text_strong']};")
        left.addWidget(self._launch_title)
        self._launch_sub = QLabel("加载中...")
        self._launch_sub.setObjectName("pageSub")
        left.addWidget(self._launch_sub)
        h.addLayout(left)
        h.addStretch(1)

        btn_list = QPushButton("预览名单")
        btn_list.clicked.connect(self._preview_names)
        h.addWidget(btn_list)
        btn_launch = QPushButton("打开抽奖大屏")
        btn_launch.setObjectName("btnLaunch")
        btn_launch.clicked.connect(self._launch_stage)
        h.addWidget(btn_launch)
        return box

    def _build_params_panel(self) -> QFrame:
        panel, layout = self._panel("本轮参数")

        # 奖项下拉
        self._prize_combo = QComboBox()
        self._prize_combo.currentIndexChanged.connect(self._on_prize_changed)

        # 中奖人数
        self._winners_spin = QSpinBox()
        self._winners_spin.setRange(1, 50)
        draw_cfg = getattr(getattr(AppContext, "settings", None), "draw", None)
        self._winners_spin.setValue(max(1, draw_cfg.batch_count if draw_cfg else 1))
        self._winners_spin.valueChanged.connect(self._on_prize_changed)

        # 抽奖模式
        self._mode_combo = QComboBox()
        for label, val in [
            ("随机", LotteryMode.RANDOM),
            ("权重", LotteryMode.WEIGHTED),
            ("顺序", LotteryMode.SEQUENTIAL),
        ]:
            self._mode_combo.addItem(label, val)
        if draw_cfg is not None:
            idx = self._mode_combo.findData(LotteryMode(draw_cfg.mode))
            if idx >= 0:
                self._mode_combo.setCurrentIndex(idx)
        self._mode_combo.currentIndexChanged.connect(self._on_mode_changed)

        # 是否可重复中奖
        self._repeat_chk = QCheckBox("允许重复中奖")
        self._repeat_chk.toggled.connect(self._on_repeat_changed)

        # 部门筛选
        self._dept_combo = QComboBox()
        self._dept_combo.addItem("全部部门", None)

        grid = QGridLayout()
        grid.setHorizontalSpacing(24)
        grid.setVerticalSpacing(12)
        grid.addLayout(self._labeled("选择奖项", self._prize_combo), 0, 0)
        grid.addLayout(self._labeled("本轮中奖人数", self._winners_spin), 0, 1)
        grid.addLayout(self._labeled("抽奖模式", self._mode_combo), 0, 2)
        grid.addLayout(self._labeled("是否可重复中奖", self._repeat_chk), 1, 0)
        grid.addLayout(self._labeled("部门筛选", self._dept_combo), 1, 1)

        # 第三列第二行空着像漏了一格；这里放当前奖项的真实参与范围，
        # 开抽前能一眼核对，不用再翻回「奖品管理」。
        self._scope_lbl = QLabel("全部参与者")
        self._scope_lbl.setObjectName("pageSub")
        grid.addLayout(self._labeled("本奖项参与范围", self._scope_lbl), 1, 2)
        for c in range(3):
            grid.setColumnStretch(c, 1)
        layout.addLayout(grid)
        return panel

    def _build_effects_panel(self) -> QFrame:
        panel, layout = self._panel("大屏动效")

        effects = [
            ("大字号滚动", "名字一直滚，喊停后按空格停下", "scroll"),
            ("九宫格翻牌", "名字在九格里翻出来", "grid"),
            ("老虎机", "三列滚轮，最后一列对齐", "slot"),
        ]
        self._effect_btns = []
        h = QHBoxLayout()
        h.setSpacing(12)
        for name, hint, key in effects:
            card = QFrame()
            card.setObjectName("statCard")
            card.setFixedHeight(68)
            card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            cl = QVBoxLayout(card)
            cl.setContentsMargins(14, 10, 14, 10)
            cl.setSpacing(2)
            n = QLabel(name)
            n.setObjectName("statValue")
            n.setStyleSheet("font-size: 16px;")
            cl.addWidget(n)
            p = QLabel(hint)
            p.setObjectName("pageSub")
            cl.addWidget(p)
            cl.addStretch(1)
            # 鼠标点击切换效果
            card.mousePressEvent = lambda e, k=key, c=card: self._select_effect(k, c)
            self._effect_btns.append((key, card))
            h.addWidget(card)
        layout.addLayout(h)
        self._current_effect = "scroll"
        self._select_effect("scroll", self._effect_btns[0][1])
        return panel

    def _build_prizes_panel(self) -> QFrame:
        panel, layout = self._panel("本场奖项")

        self._prizes_grid = QGridLayout()
        self._prizes_grid.setSpacing(12)
        layout.addLayout(self._prizes_grid)
        return panel

    # ---------------- helpers ----------------

    def _panel(self, title: str):
        panel = QFrame()
        panel.setObjectName("panel")
        outer = QVBoxLayout(panel)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        head = QFrame()
        hl = QHBoxLayout(head)
        hl.setContentsMargins(24, 14, 24, 0)
        t = QLabel(title)
        t.setObjectName("panelTitle")
        hl.addWidget(t)
        hl.addStretch(1)
        outer.addWidget(head)

        body = QFrame()
        bl = QVBoxLayout(body)
        bl.setContentsMargins(24, 8, 24, 20)
        bl.setSpacing(12)
        outer.addWidget(body)

        return panel, bl

    def _labeled(self, label: str, control: QWidget) -> QVBoxLayout:
        """一个字段：11px 标签 + 36 高的控件。

        控件高度固定成 36，行与行之间才对得上 —— 以前下拉是 34、
        复选框只有 20，两行摆在一起，标签一个高一个低。
        """
        wrap = QVBoxLayout()
        wrap.setSpacing(4)
        lbl = QLabel(label)
        lbl.setStyleSheet(f"font-size: 11px; color: {ThemeManager.tokens()['text_dim']};")
        wrap.addWidget(lbl)
        control.setMinimumHeight(36)
        wrap.addWidget(control)
        return wrap

    def _select_effect(self, key: str, card: QFrame) -> None:
        self._current_effect = key
        # 选中的卡片跟侧栏用同一个色。页面上只留这一种强调色，
        # 否则红色主按钮、青色选中框、绿色标签一起亮，看不出重点。
        edge = ThemeManager.tokens()["accent"]
        for k, c in self._effect_btns:
            if k == key:
                c.setStyleSheet(
                    f"QFrame#statCard {{ border: 1px solid {edge};"
                    f" border-top: 1px solid {edge}; }}")
            else:
                c.setStyleSheet("")

    # ---------------- 数据刷新 ----------------

    def _refresh(self) -> None:
        try:
            AppContext.init()
            session = AppContext.load_default_session()
        except Exception as e:
            QMessageBox.warning(self, "加载失败", str(e))
            return

        # 统计
        stats = session.statistics()
        self._stat_total["value"].set_count(stats['total_participants'])
        self._stat_total["trend"].setText(f"可抽 {stats['eligible_participants']} 人")

        prize_count = len(session.prizes)
        remaining = sum(p.remaining_quantity for p in session.prizes)
        self._stat_prizes["value"].set_count(prize_count)
        self._stat_prizes["trend"].setText(f"剩 {remaining} 份")

        drawn = stats["drawn_count"]
        self._stat_drawn["value"].set_count(drawn)
        self._stat_drawn["trend"].setText(
            f"完成 {stats['completion_rate'] * 100:.0f}%" if prize_count > 0 else "—"
        )

        # 下一奖项 = 第一个还有库存的奖品
        next_prize = next((p for p in session.prizes if p.is_available), None)
        if next_prize:
            self._launch_title.setText(next_prize.name)
            dc = getattr(getattr(AppContext, "settings", None), "draw", None)
            count = len(LotteryEngine(session, draw_cfg=dc).eligible(next_prize))
            detail = f"剩 {next_prize.remaining_quantity} 份 · 可抽 {count} 人"
            scope = next_prize.eligibility.label()
            if scope:
                detail += f" · {scope}"
            self._launch_sub.setText(detail)
        else:
            self._launch_title.setText("全部抽完")
            self._launch_sub.setText("所有奖品都已抽出，需要加码就去奖品管理加一条")

        # 奖品下拉
        prev_id = self._prize_combo.currentData() if self._prize_combo.count() else None
        self._prize_combo.blockSignals(True)
        self._prize_combo.clear()
        for p in session.prizes:
            label = f"{p.name} · 剩 {p.remaining_quantity}"
            self._prize_combo.addItem(label, p.id)
        # 恢复选中
        if prev_id:
            for i in range(self._prize_combo.count()):
                if self._prize_combo.itemData(i) == prev_id:
                    self._prize_combo.setCurrentIndex(i)
                    break
        else:
            # 默认选第一个 available
            for i, p in enumerate(session.prizes):
                if p.is_available:
                    self._prize_combo.setCurrentIndex(i)
                    break
        self._prize_combo.blockSignals(False)
        if self._prize_combo.count() == 0:
            self._prize_combo.addItem("暂无奖项，先去奖品管理添加", None)

        # 模式
        try:
            idx = [m for m in LotteryMode].index(LotteryMode(session.mode))
            self._mode_combo.blockSignals(True)
            self._mode_combo.setCurrentIndex(idx)
            self._mode_combo.blockSignals(False)
        except ValueError:
            pass

        self._repeat_chk.blockSignals(True)
        self._repeat_chk.setChecked(session.allow_repeat_winners)
        self._repeat_chk.blockSignals(False)

        # 部门列表
        depts = sorted(set(
            p.department for p in session.participants
            if p.department and p.department.strip()
        ))
        self._dept_combo.blockSignals(True)
        self._dept_combo.clear()
        self._dept_combo.addItem("全部部门", None)
        for d in depts:
            self._dept_combo.addItem(d, d)
        self._dept_combo.blockSignals(False)

        # 奖项网格
        self._render_prizes_grid(session.prizes, drawn)

    def _cols_for_width(self, width: int) -> int:
        """奖项卡的单张最小宽按 268 算：宽屏并排四张，窄下来自己退回三张、两张。

        以前写死 3 列，四个奖项摆成两行，第二行正好被视口切掉半截。
        """
        usable = width - 64  # 页面左右 32 的边距
        return max(2, min(4, usable // 268))

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        # 控件还没建完时也会走这里，先确认网格在不在。
        if not hasattr(self, "_prizes_grid"):
            return
        cols = self._cols_for_width(self.width())
        if cols == getattr(self, "_prizes_cols", None):
            return
        session = AppContext.session
        if session is None:
            return
        self._render_prizes_grid(session.prizes, 0)

    def _render_prizes_grid(self, prizes, drawn_total: int) -> None:
        # 清空旧 grid（先摘父级，否则旧卡片会留在页面上直到事件循环回收）
        while self._prizes_grid.count():
            item = self._prizes_grid.takeAt(0)
            w = item.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
        if not prizes:
            hint = QLabel("还没有奖项 · 去「奖品管理」新增或导入")
            hint.setObjectName("pageSub")
            self._prizes_grid.addWidget(hint, 0, 0)
            return
        cols = self._cols_for_width(self.width())
        self._prizes_cols = cols
        for i, p in enumerate(prizes):
            card = QFrame()
            card.setObjectName("statCard")
            card.setMinimumHeight(76)
            cl = QVBoxLayout(card)
            cl.setContentsMargins(16, 10, 16, 10)
            cl.setSpacing(3)

            t = QLabel(category_label(p.category))
            t.setStyleSheet("font-size: 9px; letter-spacing: 2px; font-weight: 600;")
            cl.addWidget(t)

            n = QLabel(p.name)
            n.setObjectName("statValue")
            n.setStyleSheet("font-size: 15px;")
            cl.addWidget(n)

            pct = ((p.total_quantity - p.remaining_quantity) / p.total_quantity * 100) \
                if p.total_quantity > 0 else 0
            q = QLabel(f"剩 {p.remaining_quantity} / {p.total_quantity} · {pct:.0f}%")
            q.setObjectName("pageSub")
            cl.addWidget(q)

            self._prizes_grid.addWidget(card, i // cols, i % cols)

    # ---------------- 交互 ----------------

    def _on_prize_changed(self, _idx: int = None) -> None:
        # 同步到 session
        session = AppContext.session
        if session is None:
            return
        prize_id = self._prize_combo.currentData()
        if not prize_id:
            return
        prize = next((p for p in session.prizes if p.id == prize_id), None)
        if prize is None:
            return
        self._winners_spin.setMaximum(max(1, prize.remaining_quantity))

        # 这个奖项到底几个人能抽 —— 现场问得最多的就是这一句。
        # 限定部门/工号的奖项，这里的人数跟全场人数不是一个数。
        draw_cfg = getattr(getattr(AppContext, "settings", None), "draw", None)
        count = len(LotteryEngine(session, draw_cfg=draw_cfg).eligible(prize))
        scope = prize.eligibility.label()
        # 大卡上标题已经是奖项名，这里只补数量和范围，别再把名字说一遍。
        self._launch_title.setText(prize.name)
        detail = f"剩 {prize.remaining_quantity} 份 · 可抽 {count} 人"
        if scope:
            detail += f" · {scope}"
        self._launch_sub.setText(detail)
        self._scope_lbl.setText(scope or "全部参与者（未设限制）")

    def _on_mode_changed(self, _idx: int) -> None:
        session = AppContext.session
        if session is None:
            return
        # 下拉里存的是 LotteryMode，但 PySide 取回来会被拆成 str，
        # 直接 .value 会在「随机」以外的选项上报 AttributeError。
        data = self._mode_combo.currentData()
        session.mode = getattr(data, "value", data)

    def _on_repeat_changed(self, checked: bool) -> None:
        session = AppContext.session
        if session is None:
            return
        session.allow_repeat_winners = checked

    def _on_save(self) -> None:
        """保存本轮配置。

        名单和奖项写进会话库；「本轮中奖人数」「抽奖模式」「允许重复中奖」
        同时回写到设置，否则关掉程序再打开，页面上刚调好的参数就没了。
        """
        try:
            AppContext.save_session()
            settings = getattr(AppContext, "settings", None)
            if settings is not None:
                settings.draw.batch_count = int(self._winners_spin.value())
                mode_data = self._mode_combo.currentData()
                if mode_data is not None:
                    settings.draw.mode = getattr(mode_data, "value", str(mode_data))
                repo = getattr(AppContext, "json_repo", None)
                if repo is not None:
                    settings.save(repo)
            QMessageBox.information(self, "保存", "配置已保存")
        except Exception as e:
            QMessageBox.critical(self, "保存失败", str(e))

    def _preview_names(self) -> None:
        session = AppContext.session
        if not session:
            return
        draw_cfg = getattr(getattr(AppContext, "settings", None), "draw", None)
        # 预览跟着当前选中的奖项走：限部门/工号的奖项，人数本来就不一样
        prize = next(
            (p for p in session.prizes if p.id == self._prize_combo.currentData()),
            None,
        )
        engine = LotteryEngine(session, draw_cfg=draw_cfg)
        eligible = engine.eligible(prize)
        scope = prize.eligibility.label() if prize else ""
        names = "\n".join(p.name for p in eligible[:50])
        QMessageBox.information(
            self, "预览名单（前 50 名）",
            f"{'「' + prize.name + '」' if prize else ''}"
            f"共 {len(eligible)} 名可抽参与者" + (f"（{scope}）" if scope else "")
            + f"\n\n{names}" + ("..." if len(eligible) > 50 else "")
        )

    def _launch_stage(self) -> None:
        session = AppContext.session
        if session is None:
            QMessageBox.warning(self, "提示", "未加载数据，请先刷新")
            return
        prize_id = self._prize_combo.currentData()
        if not prize_id:
            QMessageBox.warning(self, "提示", "请先添加奖品")
            return
        prize = next((p for p in session.prizes if p.id == prize_id), None)
        if prize is None or not prize.is_available:
            QMessageBox.warning(self, "提示", "所选奖品已抽完，请选择其他奖项")
            return

        draw_cfg = getattr(getattr(AppContext, "settings", None), "draw", None)
        # 这个奖项自己限了部门/工号的话，可抽人数要按它算，
        # 不然名额校验会拿全公司的人数去比，等于没校验
        eligible = LotteryEngine(session, draw_cfg=draw_cfg).eligible(prize)
        # 「没人可抽就不让开」默认开着；关掉之后允许空池上大屏，
        # 现场有时候要先把屏打上去解释两句再抽。
        if not eligible and bool(getattr(draw_cfg, "block_on_empty", True)):
            QMessageBox.warning(self, "提示", "没有可参与抽奖的活跃人员")
            return

        # 名额比可抽人数还多，抽到一半池子就空了，台上会僵住。
        # 这里先拦一次，问清楚再降名额；不降就只能回去改人或者改名额。
        winners = self._winners_spin.value()
        if eligible and winners > len(eligible):
            ans = QMessageBox.question(
                self, "名额超过可抽人数",
                f"「{prize.name}」要抽 {winners} 位，但当前只有 {len(eligible)} 人可抽。\n"
                f"改为抽 {len(eligible)} 位继续？",
            )
            if ans != QMessageBox.StandardButton.Yes:
                return
            winners = len(eligible)
            self._winners_spin.setValue(winners)

        # 人数与奖项是现场的硬信息，勾了确认就先问一句
        if bool(getattr(draw_cfg, "confirm_before_draw", False)):
            ans = QMessageBox.question(
                self, "确认开抽",
                f"即将抽「{prize.name}」{winners} 位，可抽 {len(eligible)} 人。\n确认开始？",
            )
            if ans != QMessageBox.StandardButton.Yes:
                return

        if self._stage is None:
            self._stage = StageWindow()
            # 结束信号只连一次。每次启动都连一遍的话，
            # 第二次启动后一次抽完会回调两次，页面被刷两遍。
            self._stage.draw_finished.connect(self._on_stage_finished)
        # 读取隐私模式设置
        settings = AppContext.json_repo.load_settings()
        cover_cfg = settings.get("cover", {})
        privacy_mode = cover_cfg.get("privacy_mode", False)
        # 部门筛选
        dept = self._dept_combo.currentData()
        # 活动名走设置里的文案，不能写死；之前大屏永远显示默认活动名
        w = getattr(AppContext.settings, "wording", None) if AppContext.settings else None
        title = (getattr(w, "event_name", "") or "").strip() or "XX 公司 2026 年度盛典"
        subtitle = (getattr(w, "event_subtitle", "") or "").strip()
        self._stage.set_event(title, subtitle)
        self._stage.set_session(session, prize, winners, privacy_mode=privacy_mode, department=dept)

        # 全屏
        self._stage.enter_fullscreen()
        self._stage.start_draw()

    def _on_stage_finished(self, results: list) -> None:
        """大屏抽奖结束回调。"""
        # 自动保存
        try:
            AppContext.save_session()
        except Exception:
            pass
        self._refresh()