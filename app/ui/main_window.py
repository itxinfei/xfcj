"""主窗口：顶栏 + 侧栏 + 内容区 + 状态栏。"""
from __future__ import annotations

from typing import Dict, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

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


# ============================================================
# 菜单结构
# ============================================================

MENU_GROUPS = [
    {
        "label": "活动",
        "items": [
            ("lottery", "抽奖中心", "🎯"),
            ("cover", "活动封面", "🎨"),
            ("stage", "现场控制", "🎬"),
        ],
    },
    {
        "label": "数据",
        "items": [
            ("participants", "参与者", "👥"),
            ("prizes", "奖品管理", "🎁"),
            ("history", "历史记录", "📜"),
        ],
    },
    {
        "label": "工具",
        "items": [
            ("import", "导入名单", "📥"),
            ("export", "导出结果", "📤"),
            ("stats", "统计分析", "📊"),
            ("void", "作废 / 补抽", "🔄"),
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
        self.setWindowTitle("幸运抽奖 · Lucky Draw 2.0")
        self.resize(1480, 920)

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

        # 默认选中抽奖中心
        self._select_page("lottery")

    # ---------------- 顶栏 ----------------

    def _build_topbar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("topbar")
        bar.setFixedHeight(64)
        layout = QHBoxLayout(bar)
        layout.setContentsMargins(24, 0, 24, 0)
        layout.setSpacing(16)

        # 品牌
        brand = QFrame()
        brand.setObjectName("topbar")  # 复用样式
        brand_layout = QHBoxLayout(brand)
        brand_layout.setContentsMargins(0, 0, 0, 0)
        brand_layout.setSpacing(12)

        logo = QLabel("福")
        logo.setObjectName("brandLogo")
        logo.setFixedSize(36, 36)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo.setStyleSheet(self._logo_style())
        brand_layout.addWidget(logo)

        text_wrap = QFrame()
        text_layout = QVBoxLayout(text_wrap)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(2)

        title = QLabel("幸运抽奖")
        title.setObjectName("brandTitle")
        text_layout.addWidget(title)

        sub = QLabel("XX 公司 2026 年度盛典")
        sub.setObjectName("brandSub")
        text_layout.addWidget(sub)

        brand_layout.addWidget(text_wrap)
        layout.addWidget(brand)

        layout.addStretch(1)

        # 状态
        status = QLabel("● 已加载 · 1,248 人")
        status.setObjectName("statusChip")
        layout.addWidget(status)

        # 主题切换
        theme_frame = QFrame()
        theme_frame.setObjectName("themeSwitch")
        theme_layout = QHBoxLayout(theme_frame)
        theme_layout.setContentsMargins(4, 4, 4, 4)
        theme_layout.setSpacing(2)

        self._theme_group = QButtonGroup(self)
        self._theme_group.setExclusive(True)
        for theme in all_themes():
            btn = QPushButton(theme.name)
            btn.setObjectName("themeBtn")
            btn.setCheckable(True)
            btn.setProperty("themeId", theme.id)
            btn.clicked.connect(lambda _checked=False, tid=theme.id: self._on_theme_click(tid))
            self._theme_group.addButton(btn)
            theme_layout.addWidget(btn)

        # 默认选中
        current_id = ThemeManager().current_id()
        for btn in self._theme_group.buttons():
            if btn.property("themeId") == current_id:
                btn.setChecked(True)
                break

        layout.addWidget(theme_frame)

        # 设置按钮
        settings_btn = QPushButton("⚙")
        settings_btn.setObjectName("themeBtn")
        settings_btn.setFixedSize(36, 36)
        layout.addWidget(settings_btn)

        return bar

    def _logo_style(self) -> str:
        theme = ThemeManager().current()
        accent = theme.accent
        return f"""
            QLabel#brandLogo {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {accent}, stop:1 rgba(0,0,0,0.6));
                color: #ffd700;
                border-radius: 10px;
                font-size: 18px;
                font-weight: 800;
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
        sidebar.setFixedWidth(220)
        sidebar.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 20, 12, 12)
        layout.setSpacing(4)

        self._menu_group = QButtonGroup(self)
        self._menu_group.setExclusive(True)

        for grp in MENU_GROUPS:
            label = QLabel(grp["label"])
            label.setObjectName("groupLabel")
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
        self._stack = QStackedWidget()
        self._stack.setObjectName("content")

        # 注册所有页面
        self._pages: Dict[str, QWidget] = {}
        self._pages["lottery"] = LotteryPage()
        self._pages["cover"] = CoverPage()
        self._pages["stage"] = StageControlPage()
        self._pages["participants"] = ParticipantsPage()
        self._pages["prizes"] = PrizesPage()
        self._pages["history"] = HistoryPage()
        self._pages["import"] = ImportPage()
        self._pages["export"] = ExportPage()
        self._pages["stats"] = StatsPage()
        self._pages["void"] = VoidRedrawPage()

        for pid, page in self._pages.items():
            self._stack.addWidget(page)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self._stack)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        return scroll

    # ---------------- 状态栏 ----------------

    def _build_statusbar(self):
        from PySide6.QtWidgets import QStatusBar
        sb = QStatusBar()
        sb.showMessage(
            f"v2.0.0 · 重构中 · 当前主题: {ThemeManager().current().name}    "
            "F11 全屏 · 空格 抽奖 · F1 帮助"
        )
        return sb

    # ---------------- 交互 ----------------

    def _select_page(self, page_id: str) -> None:
        if page_id not in self._pages:
            return
        # 更新按钮状态
        for btn in self._menu_group.buttons():
            if btn.property("pageId") == page_id:
                btn.setChecked(True)
                break
        # 切换页面
        self._stack.setCurrentWidget(self._pages[page_id])
        self.setWindowTitle(f"{PAGE_LABELS.get(page_id, '')} · 幸运抽奖 2.0")

    def _on_theme_click(self, theme_id: str) -> None:
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            return
        ThemeManager().apply(app, theme_id)
        self.theme_changed.emit(theme_id)
        # 重新设置 logo 渐变
        for child in self.findChildren(QLabel):
            if child.objectName() == "brandLogo":
                child.setStyleSheet(self._logo_style())
        # 状态栏更新主题名
        self.statusBar().showMessage(
            f"v2.0.0 · 重构中 · 当前主题: {ThemeManager().current().name}    "
            "F11 全屏 · 空格 抽奖 · F1 帮助"
        )