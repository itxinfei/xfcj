"""活动封面页面 v2。

配置开场画面：Logo、活动名、副标题、倒计时秒数、背景图。
预览实时反映配置效果 —— 营造仪式感开场画面。
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from app.context import AppContext


IMG_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}


class CoverPage(QWidget):
    """活动封面配置。"""

    def __init__(self) -> None:
        super().__init__()
        self._cover_bg: str | None = None
        self._countdown_value = 3
        self._build_ui()

    # ---------------- UI ----------------

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(40, 32, 40, 32)
        outer.setSpacing(24)

        # 顶栏
        head = QHBoxLayout()
        head.setSpacing(12)
        title = QLabel("活动封面")
        title.setObjectName("pageTitle")
        head.addWidget(title)
        head.addStretch(1)
        btn_save = QPushButton("保存配置")
        btn_save.setObjectName("btnPrimary")
        btn_save.clicked.connect(self._on_save)
        head.addWidget(btn_save)
        outer.addLayout(head)

        body = QHBoxLayout()
        body.setSpacing(28)
        body.addWidget(self._build_settings(), 3)
        body.addWidget(self._build_preview(), 2)
        outer.addLayout(body)

    def _setting_label(self, text: str) -> QLabel:
        """统一的设置标签样式。"""
        lbl = QLabel(text)
        lbl.setObjectName("panelTitle")
        return lbl

    def _field_label(self, text: str) -> QLabel:
        """字段说明文字。"""
        lbl = QLabel(text)
        lbl.setObjectName("pageSub")
        return lbl

    def _build_settings(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(20)

        # ── 主题设置 ──
        row = QHBoxLayout()
        row.addWidget(self._setting_label("主题设置"))
        row.addStretch(1)
        layout.addLayout(row)

        # 分割线
        divider1 = QFrame()
        divider1.setFrameShape(QFrame.Shape.HLine)
        divider1.setObjectName("panelTitle")
        divider1.setFixedHeight(1)
        divider1.setStyleSheet("background: #E4E4E7;")
        layout.addWidget(divider1)

        layout.addWidget(self._field_label("活动名称"))
        self._event_name_edit = QLineEdit()
        self._event_name_edit.setPlaceholderText("例如：XX 公司 2026 年度盛典")
        self._event_name_edit.textChanged.connect(self._on_preview_changed)
        layout.addWidget(self._event_name_edit)

        layout.addWidget(self._field_label("副标题"))
        self._subtitle_edit = QLineEdit()
        self._subtitle_edit.setPlaceholderText("例如：幸运抽奖 · 好运连连")
        self._subtitle_edit.textChanged.connect(self._on_preview_changed)
        layout.addWidget(self._subtitle_edit)

        # ── 开场效果 ──
        row2 = QHBoxLayout()
        row2.addWidget(self._setting_label("开场效果"))
        row2.addStretch(1)
        layout.addLayout(row2)

        divider2 = QFrame()
        divider2.setFrameShape(QFrame.Shape.HLine)
        divider2.setFixedHeight(1)
        divider2.setStyleSheet("background: #E4E4E7;")
        layout.addWidget(divider2)

        # 倒计时
        countdown_row = QHBoxLayout()
        countdown_row.addWidget(self._field_label("倒计时秒数"))
        self._countdown_spin = QSpinBox()
        self._countdown_spin.setRange(0, 10)
        self._countdown_spin.setValue(3)
        self._countdown_spin.setSuffix(" 秒")
        self._countdown_spin.setFixedWidth(104)
        self._countdown_spin.valueChanged.connect(self._on_countdown_changed)
        countdown_row.addWidget(self._countdown_spin)
        countdown_row.addStretch(1)
        layout.addLayout(countdown_row)

        # 显示 Logo
        self._show_logo_chk = QCheckBox("显示品牌 Logo")
        self._show_logo_chk.setChecked(True)
        layout.addWidget(self._show_logo_chk)

        # 隐私模式
        self._privacy_chk = QCheckBox("抽奖大屏姓名脱敏（隐私保护）")
        self._privacy_chk.setChecked(False)
        layout.addWidget(self._privacy_chk)

        # 背景图
        layout.addWidget(self._field_label("背景图片"))
        bg_row = QHBoxLayout()
        self._bg_label = QLabel("未选择")
        self._bg_label.setObjectName("pageSub")
        bg_row.addWidget(self._bg_label)
        bg_row.addStretch(1)
        btn_browse = QPushButton("浏览…")
        btn_browse.clicked.connect(self._on_browse_bg)
        bg_row.addWidget(btn_browse)
        btn_clear = QPushButton("清除")
        btn_clear.clicked.connect(self._on_clear_bg)
        bg_row.addWidget(btn_clear)
        layout.addLayout(bg_row)

        layout.addStretch(1)
        return panel

    def _build_preview(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("panel")
        panel.setMinimumHeight(420)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QLabel(" 实时预览")
        header.setObjectName("panelTitle")
        header.setContentsMargins(28, 20, 28, 6)
        layout.addWidget(header)

        # ── 预览容器 ──
        self._preview_frame = QFrame()
        self._preview_frame.setObjectName("previewFrame")
        self._preview_frame.setMinimumHeight(340)
        pl = QVBoxLayout(self._preview_frame)
        pl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pl.setSpacing(10)

        # 外层光圈（装饰）
        glow_wrap = QHBoxLayout()
        glow_wrap.addStretch(1)
        glow = QFrame()
        glow.setFixedSize(120, 120)
        glow.setObjectName("logoGlow")
        glow_layout = QVBoxLayout(glow)
        glow_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        glow_layout.setContentsMargins(10, 10, 10, 10)
        self._preview_logo = QLabel("福")
        self._preview_logo.setObjectName("previewLogo")
        self._preview_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        glow_layout.addWidget(self._preview_logo)
        glow_wrap.addWidget(glow)
        glow_wrap.addStretch(1)
        pl.addLayout(glow_wrap)

        self._preview_title = QLabel("活动名称")
        self._preview_title.setObjectName("previewTitle")
        self._preview_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_title.setWordWrap(True)
        pl.addWidget(self._preview_title)

        self._preview_sub = QLabel("副标题")
        self._preview_sub.setObjectName("previewSub")
        self._preview_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_sub.setWordWrap(True)
        pl.addWidget(self._preview_sub)

        # 装饰线
        deco_line = QFrame()
        deco_line.setFixedHeight(1)
        deco_line.setMaximumWidth(180)
        deco_line.setObjectName("previewDecorLine")
        deco_wrap = QHBoxLayout()
        deco_wrap.addStretch(1)
        deco_wrap.addWidget(deco_line)
        deco_wrap.addStretch(1)
        pl.addLayout(deco_wrap)

        self._preview_countdown = QLabel("")
        self._preview_countdown.setObjectName("previewCountdown")
        self._preview_countdown.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pl.addWidget(self._preview_countdown)

        layout.addWidget(self._preview_frame, 1)
        return panel

    # ---------------- Logic ----------------

    def _on_preview_changed(self, _text: str = "") -> None:
        title = self._event_name_edit.text().strip() or "活动名称"
        sub = self._subtitle_edit.text().strip() or "副标题"
        self._preview_title.setText(title)
        self._preview_sub.setText(sub)

    def _on_countdown_changed(self, value: int) -> None:
        self._countdown_value = value
        if value > 0:
            self._preview_countdown.setText(f"开场 {value} 秒倒计时")
        else:
            self._preview_countdown.setText("")

    def _on_browse_bg(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "选择背景图",
            str(Path("assets").resolve()) if Path("assets").exists() else "",
            "图片 (*.png *.jpg *.jpeg *.bmp *.webp);;所有 (*)",
        )
        if path:
            self._cover_bg = path
            self._bg_label.setText(Path(path).name)
            pix = QPixmap(path)
            if not pix.isNull():
                self._preview_frame.setObjectName("previewFrameImage")

    def _on_clear_bg(self) -> None:
        self._cover_bg = None
        self._bg_label.setText("未选择")
        self._preview_frame.setObjectName("previewFrame")

    def _on_save(self) -> None:
        session = AppContext.session
        if session is None:
            return
        session.name = self._event_name_edit.text().strip() or session.name
        session.description = self._subtitle_edit.text().strip()

        settings = AppContext.json_repo.load_settings()
        settings["cover"] = {
            "event_name": session.name,
            "subtitle": session.description,
            "countdown_seconds": self._countdown_spin.value(),
            "show_logo": self._show_logo_chk.isChecked(),
            "background_image": self._cover_bg,
            "privacy_mode": self._privacy_chk.isChecked(),
        }
        AppContext.json_repo.save_settings(settings)
        AppContext.save_session()
