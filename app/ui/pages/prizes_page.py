"""奖品管理页面。

接通 AppContext，支持新增 / 编辑 / 删除 / 重置。
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from app.ui import dialogs
from app.context import AppContext
from app.core import (
    CATEGORY_LABELS,
    ParticipantStatus,
    Prize,
    PrizeCategory,
    category_label,
)


class PrizesPage(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 24, 32, 24)
        outer.setSpacing(16)

        head = QHBoxLayout()
        title = QLabel("奖品管理")
        title.setObjectName("pageTitle")
        head.addWidget(title)
        head.addStretch(1)
        for name, slot in [
            ("导入", self._on_import),
            ("导出", self._on_export),
            ("重置库存", self._on_reset),
        ]:
            btn = QPushButton(name)
            btn.clicked.connect(slot)
            head.addWidget(btn)
        btn_new = QPushButton("新增奖项")
        btn_new.setObjectName("btnPrimary")
        btn_new.clicked.connect(self._on_add)
        head.addWidget(btn_new)
        outer.addLayout(head)

        self._grid_wrap = QFrame()
        # 网格只管排版，不负责撑高。里面再套一层竖向布局并留一段弹性空间，
        # 否则三张卡会被拉到整页高，中间一大片空白 —— 看着像没加载完。
        # 竖直方向封顶到内容高度：卡按自己的尺寸落地，整页下方留白由外层承担。
        self._grid_wrap.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum
        )
        wrap = QVBoxLayout(self._grid_wrap)
        wrap.setContentsMargins(0, 0, 0, 0)
        wrap.setSpacing(0)
        self._grid = QGridLayout()
        self._grid.setSpacing(14)
        wrap.addLayout(self._grid)
        wrap.addStretch(1)
        # 网格按内容高度落地，合计那行紧跟其后。以前这里给网格 1 的拉伸权重，
        # 「合计 · 4 个奖项」被压到页面最底下，离最后一张卡两百个像素。
        outer.addWidget(self._grid_wrap, 0)

        self._total_lbl = QLabel("—")
        self._total_lbl.setObjectName("pageSub")
        outer.addWidget(self._total_lbl)
        outer.addStretch(1)

    def _refresh(self) -> None:
        # 清空（先摘父级，否则旧卡片和它的「编辑」「删除」按钮会继续留在页面上）
        while self._grid.count():
            item = self._grid.takeAt(0)
            w = item.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()

        session = AppContext.session
        if session is None:
            self._total_lbl.setText("未加载会话")
            return
        prizes = session.prizes
        if not prizes:
            hint = QLabel("还没有奖项\n点右上角「新增奖项」加一个，或用「导入」读 Excel 奖项表")
            hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
            hint.setMinimumHeight(240)
            from app.ui.theme_manager import ThemeManager
            hint.setStyleSheet(
                f"color: {ThemeManager.tokens()['text_mute']}; font-size: 13px; line-height: 200%;")
            self._grid.addWidget(hint, 0, 0, 1, 2)
        for i, p in enumerate(prizes):
            self._grid.addWidget(self._prize_card(p), i // 2, i % 2)

        total = sum(p.total_quantity for p in prizes)
        drawn = total - sum(p.remaining_quantity for p in prizes)
        self._total_lbl.setText(
            f"合计 · {len(prizes)} 个奖项 · {total} 份 · 已抽 {drawn} 份"
        )

    def _prize_card(self, prize: Prize) -> QFrame:
        from app.ui.theme_manager import ThemeManager
        t = ThemeManager.tokens()

        card = QFrame()
        card.setObjectName("statCard")
        # 高度按内容定：原来的 240 在只有一行描述时，进度条和按钮被
        # cl.addStretch 顶到卡片最底下，中间空出一大片。176 刚好收住。
        card.setFixedHeight(176)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(18, 14, 18, 14)
        cl.setSpacing(8)

        top = QHBoxLayout()
        top.setSpacing(0)
        cat_lbl = QLabel(category_label(prize.category))
        cat_lbl.setStyleSheet(
            f"font-size: 10px; letter-spacing: 2px; font-weight: 600; color: {t['text_dim']};")
        top.addWidget(cat_lbl, 0, Qt.AlignmentFlag.AlignBottom)
        top.addStretch(1)

        # 剩余数量放到右上角当大数字，跟底部的「已抽」分工：
        # 上面看还能发几份，下面看已经发了几份，不再两处都写「剩 x/y」。
        drawn = prize.total_quantity - prize.remaining_quantity
        # 一行读完：剩 [0] / 1 份。原来拆成两行时，大数字下面那行
        # 「/ 1 份」贴着右边缘往回缩，跟上面的数字对不齐。
        lead = QLabel("剩")
        lead.setStyleSheet(f"font-size: 10px; color: {t['text_mute']};")
        big = QLabel(str(prize.remaining_quantity))
        big.setStyleSheet(
            f"font-size: 26px; font-weight: 700; color: {t['text_strong']};")
        small = QLabel(f"/ {prize.total_quantity} 份")
        small.setStyleSheet(f"font-size: 11px; color: {t['text_mute']};")
        qty_row = QHBoxLayout()
        qty_row.setSpacing(3)
        qty_row.addWidget(lead, 0, Qt.AlignmentFlag.AlignBottom)
        qty_row.addWidget(big, 0, Qt.AlignmentFlag.AlignBottom)
        qty_row.addWidget(small, 0, Qt.AlignmentFlag.AlignBottom)
        top.addLayout(qty_row)
        cl.addLayout(top)

        name = QLabel(prize.name)
        name.setObjectName("statValue")
        name.setStyleSheet("font-size: 18px;")
        name.setMinimumHeight(26)
        cl.addWidget(name)

        if prize.description:
            desc = QLabel(prize.description)
            desc.setObjectName("pageSub")
            desc.setWordWrap(True)
            cl.addWidget(desc)

        # 这个奖项只抽谁，一眼要看得到 —— 现场有人问「为什么没抽到我」的时候，
        # 不用再点进编辑里翻设过什么
        scope = prize.eligibility.label()
        if scope:
            scope_lbl = QLabel(scope)
            scope_lbl.setStyleSheet(f"font-size: 11px; color: {t['accent_text']};")
            scope_lbl.setWordWrap(True)
            cl.addWidget(scope_lbl)

        cl.addStretch(1)

        progress = QProgressBar()
        progress.setObjectName("prizeProgress")
        progress.setRange(0, 100)
        pct = (drawn / prize.total_quantity * 100) if prize.total_quantity > 0 else 0
        progress.setValue(int(pct))
        progress.setTextVisible(False)
        progress.setFixedHeight(6)
        cl.addWidget(progress)

        foot = QLabel(f"已抽 {drawn} 份")
        foot.setStyleSheet(f"font-size: 11px; color: {t['text_mute']};")

        # 按钮行：进度说明和操作按钮放同一行，卡里少一排、也少一截空白。
        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)
        b_edit = QPushButton("编辑")
        b_edit.clicked.connect(lambda _c=False, p=prize: self._on_edit(p))
        b_scope = QPushButton("参与范围")
        b_scope.clicked.connect(lambda _c=False, p=prize: self._on_edit_scope(p))
        b_del = QPushButton("删除")
        b_del.setObjectName("btnDangerGhost")
        b_del.clicked.connect(lambda _c=False, p=prize: self._on_delete(p))
        btn_row.addWidget(foot, 0, Qt.AlignmentFlag.AlignVCenter)
        btn_row.addStretch(1)
        btn_row.addWidget(b_scope)
        btn_row.addWidget(b_edit)
        btn_row.addWidget(b_del)
        cl.addLayout(btn_row)

        return card

    # ---------------- 交互 ----------------

    def _on_add(self) -> None:
        dlg = dialogs.FormDialog(self, "新增奖项", "名称、数量、类别一次填完")
        name = dlg.add_field("奖项名称", QLineEdit(), "现场念出来的名字，如「一等奖 · 智能手表」")
        qty = QSpinBox()
        qty.setRange(1, 99999)
        qty.setValue(1)
        cat = QComboBox()
        for item in PrizeCategory:
            cat.addItem(CATEGORY_LABELS[item], item.value)
        cat.setCurrentIndex(cat.findData(PrizeCategory.CUSTOM.value))
        dlg.add_row(("数量", qty, ""), ("类别", cat, ""))
        if not dlg.run():
            return
        text = name.text().strip()
        if not text:
            dialogs.warn(self, "没填名称", "奖项名称不能为空。")
            return
        prize = Prize(
            name=text,
            total_quantity=qty.value(),
            remaining_quantity=qty.value(),
            category=PrizeCategory(cat.currentData()),
        )
        session = AppContext.session
        session.prizes.append(prize)
        AppContext.save_session()
        self._refresh()

    def _on_edit(self, prize: Prize) -> None:
        dlg = dialogs.FormDialog(self, "编辑奖项", f"当前已抽出 {prize.total_quantity - prize.remaining_quantity} 份")
        name = dlg.add_field("奖项名称", QLineEdit())
        name.setText(prize.name)
        qty = QSpinBox()
        qty.setRange(1, 99999)
        qty.setValue(prize.total_quantity)
        cat = QComboBox()
        for item in PrizeCategory:
            cat.addItem(CATEGORY_LABELS[item], item.value)
        idx = cat.findData(getattr(prize.category, "value", prize.category))
        if idx >= 0:
            cat.setCurrentIndex(idx)
        # 改数量不会把已经抽出去的份退回池子，剩余按差额重算
        dlg.add_row(
            ("总数量", qty, "改小到低于已抽数量时，剩余按 0 处理"),
            ("类别", cat, ""),
        )
        if not dlg.run():
            return
        text = name.text().strip()
        if not text:
            dialogs.warn(self, "没填名称", "奖项名称不能为空。")
            return
        consumed = prize.total_quantity - prize.remaining_quantity
        prize.name = text
        prize.total_quantity = qty.value()
        prize.remaining_quantity = max(0, qty.value() - consumed)
        prize.category = PrizeCategory(cat.currentData())
        AppContext.save_session()
        self._refresh()

    def _on_edit_scope(self, prize: Prize) -> None:
        """改这个奖项的参与范围。

        现场的三句话对应三个框：一等奖只给正式工（部门）、资深奖只给老工号
        （前缀）、福利轮不算之前中过的（只抽未中奖者）。
        """
        dlg = dialogs.FormDialog(self, f"参与范围 · {prize.name}", "只缩小可抽范围")
        depts = dlg.add_field(
            "限定部门 / 组别", QLineEdit(),
            "留空＝全部。多个用逗号隔开，如：技术部，市场部",
        )
        depts.setText("，".join(prize.eligibility.departments))
        prefix = dlg.add_field(
            "工号前缀", QLineEdit(),
            "留空＝不限。如填 A，则只抽工号 A 开头的人",
        )
        prefix.setText(prize.eligibility.employee_id_prefix)
        unwon = QCheckBox("只抽本次还没中过任何奖的人")
        unwon.setChecked(prize.eligibility.only_unwon)
        dlg.add_field("候选条件", unwon, "")
        dlg.add_note("只缩小可抽范围，不能指定某个人必中。后者在有奖销售场景里属于明令禁止的内定中奖。")
        if not dlg.run():
            return
        raw = (depts.text() or "").replace("，", ",")
        prize.eligibility.departments = [d.strip() for d in raw.split(",") if d.strip()]
        prize.eligibility.employee_id_prefix = prefix.text().strip()
        prize.eligibility.only_unwon = unwon.isChecked()
        AppContext.save_session()
        self._refresh()

    def _on_delete(self, prize: Prize) -> None:
        if dialogs.confirm(
            self, "删除奖项",
            f"确认删除奖项「{prize.name}」？删除后该奖项的抽奖记录也会一并失效。",
            ok="删除",
        ):
            session = AppContext.session
            session.prizes = [p for p in session.prizes if p.id != prize.id]
            AppContext.save_session()
            self._refresh()

    def _on_reset(self) -> None:
        if not dialogs.confirm(
            self, "重置库存",
            "所有奖品数量回到初始值，本场抽奖记录清空，中奖者重新回到可抽名单。确定吗？",
            ok="重置",
        ):
            return
        session = AppContext.session
        for p in session.prizes:
            p.reset()
        # 也清空本会话的所有抽奖结果
        session.results.clear()
        # 恢复参与者状态
        for p in session.participants:
            p.status = ParticipantStatus.ACTIVE
        AppContext.save_session()
        self._refresh()

    def _on_import(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "导入奖品",
            str(Path("data").resolve()),
            "CSV / Excel (*.csv *.xlsx);;所有 (*)",
        )
        if not path:
            return
        try:
            from app.services import import_any
            # 奖品 import 需要区分，但用 import_any 也能拿到名字
            items = import_any(path)
            session = AppContext.session
            added = 0
            for p in items:
                # 把导入的每个人名映射为一个普通奖项（1 份）
                session.prizes.append(Prize(
                    name=p.name,
                    total_quantity=1,
                    remaining_quantity=1,
                ))
                added += 1
            AppContext.save_session()
            self._refresh()
            dialogs.info(self, "导入", f"新增 {added} 个奖项（每人 1 份）")
        except Exception as e:
            dialogs.error(self, "导入失败", str(e))

    def _on_export(self) -> None:
        session = AppContext.session
        if not session.prizes:
            dialogs.info(self, "提示", "无奖项可导出")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "导出奖品",
            str(Path("data/prizes_export.csv").resolve()),
            "CSV (*.csv)",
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
            dialogs.info(self, "导出", f"已保存到 {path}")
        except Exception as e:
            dialogs.error(self, "导出失败", str(e))