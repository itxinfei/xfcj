"""主窗口：顶栏 + 侧栏 + 内容区 + 状态栏。"""
from __future__ import annotations

import logging
from typing import Callable, Dict, Optional

from PySide6.QtCore import (
    QEasingCurve,
    QPropertyAnimation,
    Qt,
    QTimer,
    Signal,
)
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QButtonGroup,
    QComboBox,
    QFrame,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QTableView,
    QVBoxLayout,
    QWidget,
)

from . import brand
from .pages.lottery_page import LotteryPage
from .pages.placeholder_page import PlaceholderPage
from .pages.prizes_page import PrizesPage
from .pages.participants_page import ParticipantsPage
from .pages.cover_page import CoverPage
from .pages.stage_control_page import StageControlPage
from .pages.history_page import HistoryPage
from .pages.import_page import ImportPage
from .pages.export_page import ExportPage
from .pages.stats_page import StatsPage
from .pages.void_redraw_page import VoidRedrawPage
from .theme_manager import ThemeManager, all_themes
from .widgets.tech_stack import TechStack


# ============================================================
# 菜单结构
# ============================================================

MENU_GROUPS = [
    {
        "label": "活动",
        "items": [
            ("lottery", "抽奖中心", ""),
            ("cover", "活动封面", ""),
            ("stage", "现场控制", ""),
        ],
    },
    {
        "label": "数据",
        "items": [
            ("participants", "参与者", ""),
            ("prizes", "奖品管理", ""),
            ("history", "历史记录", ""),
        ],
    },
    {
        "label": "工具",
        "items": [
            ("import", "导入名单", ""),
            ("export", "导出结果", ""),
            ("stats", "统计分析", ""),
            ("void", "作废 / 补抽", ""),
        ],
    },
]

PAGE_LABELS = {
    "lottery": "抽奖中心",
    "cover": "活动封面",
    "stage": "现场控制",
    "participants": "参与者",
    "prizes": "奖品管理",
    "history": "历史记录",
    "import": "导入名单",
    "export": "导出结果",
    "stats": "统计分析",
    "void": "作废 / 补抽",
}


# ============================================================
# MainWindow
# ============================================================

class MainWindow(QMainWindow):
    """主窗口。"""

    theme_changed = Signal(str)  # 新主题 id

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("root")
        self.setWindowTitle(f"{brand.app_name()} · 现场抽奖")
        self.setWindowIcon(brand.app_icon())
        self._restore_geometry()

        # 容器
        container = QWidget()
        container.setObjectName("root")
        self.setCentralWidget(container)

        root = QVBoxLayout(container)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_topbar())
        root.addWidget(self._build_body(), 1)
        self.setStatusBar(self._build_statusbar())

        # 首屏放到事件循环第一轮：窗口先亮出来，抽奖页随后补上。
        # 原来在这里同步建首屏，要花一秒多，用户看到的是「点了没反应」。
        QTimer.singleShot(0, lambda: self._select_page("lottery"))
        self._apply_window_settings()

    # ---------------- 顶栏 ----------------

    def _build_topbar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("topbar")
        bar.setFixedHeight(52)
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(10)

        # 品牌
        brand_bar = QFrame()
        brand_bar.setObjectName("topbar")  # 复用样式
        brand_layout = QHBoxLayout(brand_bar)
        brand_layout.setContentsMargins(0, 0, 0, 0)
        brand_layout.setSpacing(12)

        logo = self._brand_logo(36)
        self._logo_label = logo
        brand_layout.addWidget(logo)

        text_wrap = QFrame()
        text_layout = QVBoxLayout(text_wrap)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(2)

        title = QLabel(brand.app_name())
        title.setObjectName("brandTitle")
        self._title_label = title
        text_layout.addWidget(title)

        self._sub_label = QLabel(self._event_name())
        self._sub_label.setObjectName("brandSub")
        text_layout.addWidget(self._sub_label)

        brand_layout.addWidget(text_wrap)
        layout.addWidget(brand_bar)

        layout.addStretch(1)

        # 状态
        self._status_chip = QLabel(self._count_text())
        self._status_chip.setObjectName("statusChip")
        self._status_chip.setFixedHeight(26)
        layout.addWidget(self._status_chip)

        # 主题切换：暗黑 / 明亮 / 朱砂 / 青瓷 / 徽墨
        self._theme_select = QComboBox()
        self._theme_select.setObjectName("themeSelect")
        self._theme_select.setFixedHeight(32)
        self._theme_select.setMinimumWidth(96)
        self._theme_select.setToolTip("换整套界面配色")
        for theme in all_themes():
            self._theme_select.addItem(theme.name, theme.id)
        current_id = ThemeManager.current_id()
        for i in range(self._theme_select.count()):
            if self._theme_select.itemData(i) == current_id:
                self._theme_select.setCurrentIndex(i)
                break
        self._theme_select.currentIndexChanged.connect(self._on_theme_selected)

        # 只有一套主题时不显示切换器
        if len(all_themes()) < 2:
            self._theme_select.setVisible(False)
        layout.addWidget(self._theme_select)

        # 设置按钮
        settings_btn = QPushButton("设置")
        settings_btn.setObjectName("themeBtn")
        settings_btn.setToolTip("文案、动画、舞台、规则、导入导出")
        settings_btn.setFixedHeight(32)
        settings_btn.setMinimumWidth(64)
        settings_btn.clicked.connect(self._open_settings)
        layout.addWidget(settings_btn)

        return bar

    def _brand_logo(self, size: int) -> QLabel:
        """左上角那块。有图标文件就显示图标，没有就显示一个字配红底。"""
        label = QLabel()
        label.setObjectName("brandLogo")
        label.setFixedSize(size, size)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._paint_brand_logo(label, size)
        return label

    def _paint_brand_logo(self, label: QLabel, size: int) -> None:
        """设置里换了图标之后重新画一遍，不用重开窗口。"""
        dpr = self.devicePixelRatioF()
        pix = brand.logo_pixmap_for(size, dpr)
        if pix is not None:
            label.setText("")
            label.setPixmap(pix)
            label.setStyleSheet("QLabel#brandLogo { background: transparent; border: none; }")
        else:
            label.clear()
            label.setText(brand.logo_text())
            label.setStyleSheet(self._logo_style())

    def _logo_style(self) -> str:
        """品牌块就是一块实色红，配一圈浅边。

        以前这里是斜向渐变，看着像按钮，不像标志。实色更稳。
        """
        t = ThemeManager.tokens()
        return f"""
            QLabel#brandLogo {{
                background: {t['accent']};
                color: {t['on_accent']};
                border: 1px solid {t['accent_ring']};
                border-radius: 8px;
                font-size: 18px;
                font-weight: 700;
            }}
        """

    # ---------------- 主体 ----------------

    def _build_body(self) -> QFrame:
        body = QFrame()
        body_layout = QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        body_layout.addWidget(self._build_sidebar())
        body_layout.addWidget(self._build_content(), 1)

        return body

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(216)
        sidebar.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 20, 12, 12)
        layout.setSpacing(4)

        self._menu_group = QButtonGroup(self)
        self._menu_group.setExclusive(True)

        for grp in MENU_GROUPS:
            label = QLabel(grp["label"])
            label.setObjectName("groupLabel")
            # 分组标题跟着菜单条目一起居中，两边才不会一左一右。
            label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
            layout.addWidget(label)

            for page_id, name, icon in grp["items"]:
                btn = self._make_menu_item(page_id, name)
                layout.addWidget(btn)

        layout.addStretch(1)

        return sidebar

    def _make_menu_item(self, page_id: str, name: str) -> QPushButton:
        btn = QPushButton(name)
        btn.setObjectName("menuItem")
        btn.setCheckable(True)
        btn.setProperty("pageId", page_id)
        btn.clicked.connect(lambda _checked=False, pid=page_id: self._select_page(pid))
        self._menu_group.addButton(btn)
        return btn

    def _build_content(self) -> QScrollArea:
        self._stack = TechStack()
        self._stack.setObjectName("content")
        self._page_anims: list = []

        # 页面按需创建。十个页面在启动时全建一遍要两秒多，
        # 而开场只用得到抽奖中心 —— 其余点进去再建，一页几十毫秒，
        # 用户感觉不到，但首帧能快一大截。
        self._page_factories: Dict[str, Callable[[], QWidget]] = {
            "lottery": LotteryPage,
            "cover": CoverPage,
            "stage": StageControlPage,
            "participants": ParticipantsPage,
            "prizes": PrizesPage,
            "history": HistoryPage,
            "import": ImportPage,
            "export": ExportPage,
            "stats": StatsPage,
            "void": VoidRedrawPage,
        }
        self._pages: Dict[str, QWidget] = {}

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self._stack)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        return scroll

    def _ensure_page(self, page_id: str) -> Optional[QWidget]:
        """取页面；第一次取时才真正构造并塞进内容区。"""
        page = self._pages.get(page_id)
        if page is not None:
            return page
        factory = self._page_factories.get(page_id)
        if factory is None:
            return None
        try:
            page = factory()
        except Exception:  # noqa: BLE001 —— 一页建不出来不该拖死整窗
            logging.exception("创建页面 %s 失败", page_id)
            return None
        self._pages[page_id] = page
        self._stack.addWidget(page)
        self._dress_tables(page)
        return page

    @staticmethod
    def _dress_tables(page: QWidget) -> None:
        """把所有表格对齐成一整套。

        Qt 默认表头居中、单元格靠左，同一列上下两截字对不上；带按钮的表格
        行高只有二十来像素，按钮里的字被裁掉一半。这两件事都在建页之后
        统一处理，省得每个页面各写一遍、以后新加的页面又漏掉。
        """
        left = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        for table in page.findChildren(QTableView):
            table.horizontalHeader().setDefaultAlignment(left)
            vh = table.verticalHeader()
            if vh.defaultSectionSize() < 38:
                vh.setDefaultSectionSize(38)

    # ---------------- 状态栏 ----------------

    def _build_statusbar(self):
        from PySide6.QtWidgets import QStatusBar
        sb = QStatusBar()
        sb.showMessage(self._status_text())
        return sb

    # ---------------- 交互 ----------------

    def _select_page(self, page_id: str) -> None:
        if page_id not in self._page_factories:
            return
        # 更新按钮状态
        for btn in self._menu_group.buttons():
            if btn.property("pageId") == page_id:
                btn.setChecked(True)
                break
        # 切换页面（第一次点进来时在这里建）
        page = self._ensure_page(page_id)
        if page is None:
            return
        self._stack.setCurrentWidget(page)
        self._page_id = page_id
        self.setWindowTitle(f"{PAGE_LABELS.get(page_id, '')} · {brand.app_name()}")

        # 进页即刷新：别的页面改了数据（导入名单、作废重抽、重置库存）后，
        # 切回来必须看到最新内容，而不是切过去前那一眼的旧表格。
        refresher = getattr(page, "_refresh", None)
        if callable(refresher):
            try:
                refresher()
            except Exception:
                logging.exception("刷新页面 %s 失败", page_id)

        # 页面里可能改了活动名（历史页重命名），切页时把顶部跟着带走
        self._refresh_top()

        self._fade_in_page(page)

    def _fade_in_page(self, page: QWidget) -> None:
        """切页时内容区 160ms 淡入。

        只动透明度，不动位置和尺寸——布局是硬约束，一动就会串行。
        QGraphicsOpacityEffect 只在这个短暂窗口里挂上，结束立刻摘掉，
        否则表格滚动会一直走离屏渲染，滑起来发滞。
        """
        effect = QGraphicsOpacityEffect(page)
        effect.setOpacity(0.0)
        page.setGraphicsEffect(effect)

        def drop() -> None:
            # 只摘自己挂的那个，别把别人（下一次切页）刚挂的效果拆了
            if page.graphicsEffect() is effect:
                page.setGraphicsEffect(None)

        anim = QPropertyAnimation(effect, b"opacity", self)
        anim.setDuration(160)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.finished.connect(drop)
        # 留住引用，否则 Python 侧一回收动画就停；页数有限，不清理也不心疼
        self._page_anims.append(anim)
        anim.start()
        # 兜底：窗口被最小化、动画被系统卡住时，效果必须摘掉，
        # 否则这一页会永久停在 opacity 0，看上去就是一片白。
        QTimer.singleShot(400, drop)

    def _on_theme_selected(self, index: int) -> None:
        tid = self._theme_select.itemData(index)
        if tid:
            self._on_theme_click(tid)

    def _on_theme_click(self, theme_id: str) -> None:
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            return
        ThemeManager().apply(app, theme_id)
        ThemeManager().save_preference(theme_id)
        self.theme_changed.emit(theme_id)
        # 重新设置 logo 配色
        for child in self.findChildren(QLabel):
            if child.objectName() == "brandLogo":
                child.setStyleSheet(self._logo_style())
        # 内容区底图是自绘的，换肤后必须让它重画一遍
        self._stack.update()
        self._refresh_top()
        # 换肤会把样式表整份重置，字号下限和高对比得重新叠回去
        self._apply_readability()

    # ---------------- 设置 ----------------

    def _settings(self):
        """当前设置对象。取不到就现造一个默认的，保证界面不崩。"""
        from app.context import AppContext
        s = getattr(AppContext, "settings", None)
        if s is None:
            from app.core.settings import Settings
            s = Settings()
            AppContext.settings = s
        return s

    def _event_name(self) -> str:
        try:
            return self._settings().wording.event_name
        except Exception:
            return "年度盛典"

    def _event_sub(self) -> str:
        try:
            return self._settings().wording.event_subtitle or ""
        except Exception:
            return ""

    def _count_text(self) -> str:
        try:
            from app.context import AppContext
            n = len(AppContext.session.participants) if AppContext.session else 0
        except Exception:
            n = 0
        return f"名单 {n} 人" if n else "还没导入名单"

    def _status_text(self) -> str:
        """状态栏：一行说清人数和三个常用键。"""
        return f"{self._count_text()}    F11 全屏 · 空格开始 · Esc 退出"

    def _refresh_top(self) -> None:
        if getattr(self, "_sub_label", None) is not None:
            self._sub_label.setText(self._event_name())
        if getattr(self, "_status_chip", None) is not None:
            self._status_chip.setText(self._count_text())
        if self.statusBar() is not None:
            self.statusBar().showMessage(self._status_text())
        # 品牌这几项跟设置走：改完名字不用重开程序
        name = brand.app_name()
        if getattr(self, "_title_label", None) is not None:
            self._title_label.setText(name)
        if getattr(self, "_logo_label", None) is not None:
            self._paint_brand_logo(self._logo_label, 36)
        self.setWindowIcon(brand.app_icon())
        self.setWindowTitle(f"{PAGE_LABELS.get(self._page_id, '')} · {name}" if getattr(self, "_page_id", "") else f"{name} · 现场抽奖")

    # ---------------- 窗口项（置顶 / 记住尺寸 / 无障碍） ----------------

    def _window_settings(self):
        try:
            return getattr(self._settings(), "window", None)
        except Exception:  # noqa: BLE001
            return None

    def _restore_geometry(self) -> None:
        """按设置恢复上次的窗口大小与位置。

        不记的话，每次打开都回到 1440×900 的固定位置，
        双屏用户每次都要手动拖一次。
        """
        from app.core.settings import LAYOUT

        self.resize(LAYOUT.DEFAULT_W, LAYOUT.DEFAULT_H)
        win = self._window_settings()
        if win is not None and not bool(getattr(win, "remember_geometry", True)):
            return
        import json
        from pathlib import Path

        p = Path("data/window_state.json")
        if not p.exists():
            return
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            w, h = int(d.get("w", 0)), int(d.get("h", 0))
            if w >= LAYOUT.MIN_W and h >= LAYOUT.MIN_H:
                self.resize(w, h)
            if "x" in d and "y" in d:
                self.move(int(d["x"]), int(d["y"]))
        except Exception:  # noqa: BLE001 —— 文件坏了就按默认尺寸起
            pass

    def _save_geometry(self) -> None:
        win = self._window_settings()
        if win is not None and not bool(getattr(win, "remember_geometry", True)):
            return
        import json
        from pathlib import Path

        try:
            p = Path("data")
            p.mkdir(parents=True, exist_ok=True)
            (p / "window_state.json").write_text(
                json.dumps({
                    "x": self.x(), "y": self.y(),
                    "w": self.width(), "h": self.height(),
                }),
                encoding="utf-8",
            )
        except Exception:  # noqa: BLE001
            pass

    def _apply_window_settings(self) -> None:
        """置顶开关 + 字号下限 + 高对比。设置保存后会再调一次。"""
        win = self._window_settings()
        on_top = bool(getattr(win, "always_on_top", False)) if win else False
        if bool(self.windowFlags() & Qt.WindowType.WindowStaysOnTopHint) != on_top:
            self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, on_top)
            if self.isVisible():
                self.show()
        self._apply_readability()

    def _apply_readability(self) -> None:
        """把「最小字号」与「高对比」叠在当前样式表上。

        这两项不动色板、不改布局，只保证 4 米外能看清：
        所有小于下限的字号抬到下限，高对比时把次要文字和描边提到主色。
        """
        import re
        from PySide6.QtWidgets import QApplication

        app = QApplication.instance()
        if app is None:
            return
        win = self._window_settings()
        qss = ThemeManager.render_qss(ThemeManager.current())

        min_px = int(getattr(win, "min_font_px", 11)) if win else 11
        if min_px > 10:
            qss = re.sub(
                r"font-size:\s*(\d+)px",
                lambda m: f"font-size: {max(int(m.group(1)), min_px)}px",
                qss,
            )

        if win is not None and bool(getattr(win, "high_contrast", False)):
            t = ThemeManager.tokens()
            qss += f"""
                QWidget {{ color: {t['text_strong']}; }}
                QFrame#panel, QTableWidget, QTabWidget::pane {{
                    border: 1px solid {t['accent']};
                }}
                QLabel#pageSub, QLabel#statLabel, QLabel#statTrend {{
                    color: {t['text']};
                }}
                QPushButton {{ border: 1px solid {t['accent']}; }}
            """
        app.setStyleSheet(qss)

    def closeEvent(self, event) -> None:
        self._save_geometry()
        super().closeEvent(event)

    def _open_settings(self) -> None:
        from app.context import AppContext
        from .settings_dialog import SettingsDialog

        dlg = SettingsDialog(self._settings(), getattr(AppContext, "json_repo", None), self)
        dlg.changed.connect(self._refresh_top)
        dlg.saved.connect(self._refresh_top)
        dlg.saved.connect(self._reapply_stage_skin)
        dlg.saved.connect(self._apply_window_settings)
        dlg.exec()
        self._refresh_top()
        self._reapply_stage_skin()
        self._apply_window_settings()

    def _reapply_stage_skin(self) -> None:
        """设置保存后，把新配色/字号/显隐刷到已经开着的那个大屏上。

        大屏是独立窗口，不接这一下就得关掉重开才看到变化。
        """
        from PySide6.QtWidgets import QApplication
        from .stage_window import StageWindow

        for w in QApplication.topLevelWidgets():
            if isinstance(w, StageWindow):
                try:
                    w.apply_skin()
                    w.configure_audio()
                    w.set_event(self._event_name(), self._event_sub())
                except Exception:
                    logging.exception("刷新大屏皮肤失败")