"""活动封面页面 v2。

配置开场画面：Logo、活动名、副标题、倒计时秒数、背景图。
预览实时反映配置效果 —— 营造仪式感开场画面。
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (
    QCheckBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from app.context import AppContext
from app.ui.theme_manager import ThemeManager


IMG_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".svg"}
IMG_FILTER = "图片 (*.png *.jpg *.jpeg *.bmp *.webp *.svg);;所有 (*)"


class PreviewFrame(QFrame):
    """封面预览框。

    背景图按框的尺寸重新栅格化再铺满。交给 QSS 的 background-image 只会
    按图片自身像素画，SVG 或大图都只露中间一块还发糊，预览就跟大屏对不上。
    """

    RADIUS = 8

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._source = ""
        self._pix: QPixmap | None = None
        self.setObjectName("previewFrame")

    def set_background(self, path: str) -> None:
        path = path or ""
        if path == self._source:
            return
        self._source = path
        self._pix = None
        self.update()

    def background(self) -> str:
        return self._source

    def resizeEvent(self, event) -> None:  # noqa: N802
        # 尺寸变了图得重栅格化，不然放大就糊
        self._pix = None
        # 投屏是 16:9，预览块也必须锁在这个比例 —— 拉成方形的话，
        # 按预览调好的字号投到现场会全错。
        h = int(self.width() * 9 / 16)
        if h > 0 and self.height() != h:
            self.setFixedHeight(h)
        super().resizeEvent(event)

    def _pixmap(self) -> QPixmap | None:
        if self._pix is None and self._source:
            from app.ui.vector import render_background

            self._pix = render_background(
                self._source, self.width(), self.height(), self.devicePixelRatioF()
            )
            if self._pix.isNull():
                # 记成空图，免得每帧重读一遍坏文件
                self._pix = QPixmap()
        return self._pix

    def paintEvent(self, event) -> None:  # noqa: N802
        t = ThemeManager.tokens()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        box = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        path = QPainterPath()
        path.addRoundedRect(box, self.RADIUS, self.RADIUS)
        p.setClipPath(path)
        p.fillPath(path, QColor(t["preview_b"]))
        pix = self._pixmap()
        if pix is not None and not pix.isNull():
            p.drawPixmap(self.rect(), pix)
            veil = QColor(t["preview_b"])
            veil.setAlpha(56)
            p.fillRect(self.rect(), veil)
        p.setClipping(False)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QColor(t["line_strong"]))
        p.drawPath(path)
        p.end()


class CoverPage(QWidget):
    """活动封面配置。"""

    def __init__(self) -> None:
        super().__init__()
        self._cover_bg: str | None = None
        self._countdown_value = 3
        self._build_ui()
        self._refresh()

    # ---------------- UI ----------------

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(32, 24, 32, 24)
        outer.setSpacing(16)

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
        body.setSpacing(24)
        # 两张卡各自按内容高度落地，页面下方留白交给外层。
        # 不给 AlignTop：同一行里的两个控件会被拉到齐平，左右卡底边才能对上。
        card_settings = self._build_settings()
        card_settings.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum
        )
        card_preview = self._build_preview()
        card_preview.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum
        )
        body.addWidget(card_settings, 3)
        body.addWidget(card_preview, 2)
        outer.addLayout(body)
        outer.addStretch(1)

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
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        layout.addWidget(self._setting_label("活动信息"))
        layout.addWidget(self._divider())

        self._event_name_edit = QLineEdit()
        self._event_name_edit.setPlaceholderText("例如：XX 公司 2026 年度盛典")
        self._event_name_edit.textChanged.connect(self._on_preview_changed)
        layout.addWidget(self._group("活动名称", self._event_name_edit))

        self._subtitle_edit = QLineEdit()
        self._subtitle_edit.setPlaceholderText("例如：幸运抽奖 · 好运连连")
        self._subtitle_edit.textChanged.connect(self._on_preview_changed)
        layout.addWidget(self._group("副标题", self._subtitle_edit))

        layout.addSpacing(4)
        layout.addWidget(self._setting_label("开场与画面"))
        layout.addWidget(self._divider())

        self._countdown_spin = QSpinBox()
        self._countdown_spin.setRange(0, 10)
        self._countdown_spin.setValue(3)
        self._countdown_spin.setSuffix(" 秒")
        self._countdown_spin.setFixedWidth(104)
        self._countdown_spin.valueChanged.connect(self._on_countdown_changed)
        countdown_row = QWidget()
        ch = QHBoxLayout(countdown_row)
        ch.setContentsMargins(0, 0, 0, 0)
        ch.setSpacing(12)
        ch.addWidget(self._field_label("倒计时秒数"))
        ch.addWidget(self._countdown_spin, 0, Qt.AlignmentFlag.AlignVCenter)
        ch.addStretch(1)
        layout.addWidget(countdown_row)

        # 两个开关合成一组，中间 10px：它们都是"开不开启"的同级选项。
        switches = QWidget()
        sv = QVBoxLayout(switches)
        sv.setContentsMargins(0, 0, 0, 0)
        sv.setSpacing(10)
        self._show_logo_chk = QCheckBox("显示品牌 Logo")
        self._show_logo_chk.setChecked(True)
        self._show_logo_chk.toggled.connect(self._on_show_logo_toggled)
        sv.addWidget(self._show_logo_chk)

        self._privacy_chk = QCheckBox("抽奖大屏姓名脱敏（隐私保护）")
        self._privacy_chk.setChecked(False)
        sv.addWidget(self._privacy_chk)
        layout.addWidget(switches)

        # 背景图：路径框 + 两个按钮排一行，别让"未选择"孤零零挂在左边。
        self._bg_edit = QLineEdit()
        self._bg_edit.setReadOnly(True)
        self._bg_edit.setPlaceholderText("未选择图片")
        self._bg_edit.setText("未选择")
        bg_row = QWidget()
        bh = QHBoxLayout(bg_row)
        bh.setContentsMargins(0, 0, 0, 0)
        bh.setSpacing(8)
        bh.addWidget(self._bg_edit, 1)
        btn_browse = QPushButton("浏览…")
        btn_browse.clicked.connect(self._on_browse_bg)
        bh.addWidget(btn_browse)
        btn_clear = QPushButton("清除")
        btn_clear.clicked.connect(self._on_clear_bg)
        bh.addWidget(btn_clear)
        layout.addWidget(self._group("背景图片", bg_row))

        tip = QLabel("投屏建议用 16:9 的横图，字压在上面才不糊；不选也能用，大屏铺纯色底。")
        tip.setObjectName("pageSub")
        tip.setWordWrap(True)
        layout.addWidget(tip)

        layout.addStretch(1)
        return panel

    @staticmethod
    def _divider() -> QFrame:
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFixedHeight(1)
        line.setStyleSheet(f"background: {ThemeManager.tokens()['line_hair']};")
        return line

    def _group(self, label: str, control: QWidget) -> QWidget:
        """标签压着控件，间距 6。字段之间靠外层 18 拉开，不再四处漏空白。"""
        wrap = QWidget()
        box = QVBoxLayout(wrap)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(6)
        box.addWidget(self._field_label(label))
        box.addWidget(control)
        return wrap

    def _build_preview(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("panel")
        panel.setMinimumHeight(420)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QLabel("实时预览")
        header.setObjectName("panelTitle")
        header.setContentsMargins(28, 20, 28, 6)
        layout.addWidget(header)

        # ── 预览容器 ──
        self._preview_frame = PreviewFrame()
        self._preview_frame.setMinimumWidth(280)
        self._preview_frame.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        pl = QVBoxLayout(self._preview_frame)
        pl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pl.setSpacing(10)

        # 外层光圈（装饰）
        glow_wrap = QHBoxLayout()
        glow_wrap.addStretch(1)
        glow = QFrame()
        glow.setFixedSize(76, 76)
        glow.setObjectName("logoGlow")
        glow_layout = QVBoxLayout(glow)
        glow_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        glow_layout.setContentsMargins(10, 10, 10, 10)
        self._preview_logo = QLabel()
        self._preview_logo.setObjectName("previewLogo")
        self._preview_logo.setFixedSize(56, 56)
        self._preview_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._preview_logo_glow = glow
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

        # 预览块不能直接贴卡边：留 20px 内边距，红底和卡片描边之间才有一条呼吸缝。
        holder = QWidget()
        hold = QVBoxLayout(holder)
        hold.setContentsMargins(20, 8, 20, 16)
        hold.setSpacing(10)
        # 预览块按 16:9 定高，右卡比左卡矮是定局。以前多出来的高度全堆在卡底，
        # 看着像内容没渲染完；现在上下各分一半，预览块在卡里是居中的。
        hold.addStretch(1)
        hold.addWidget(self._preview_frame)
        ratio_hint = QLabel("按 16:9 投屏比例预览")
        ratio_hint.setObjectName("pageSub")
        ratio_hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hold.addWidget(ratio_hint)
        hold.addStretch(1)
        layout.addWidget(holder, 1)
        return panel

    # ---------------- Logic ----------------

    def _refresh(self) -> None:
        """进页重载：把当前会话和已保存的封面配置填回控件。

        少了这一步，改完设置或换会话再切回来，看到的还是上一眼的旧值。
        """
        session = AppContext.session
        cover = {}
        try:
            cover = (AppContext.json_repo.load_settings() or {}).get("cover") or {}
        except Exception:  # noqa: BLE001
            cover = {}

        name = cover.get("event_name") or (session.name if session else "") or ""
        sub = cover.get("subtitle")
        if sub is None and session is not None:
            sub = session.description or ""

        self._event_name_edit.setText(name)
        self._subtitle_edit.setText(sub or "")
        self._countdown_spin.setValue(int(cover.get("countdown_seconds", 3) or 0))
        self._show_logo_chk.setChecked(bool(cover.get("show_logo", True)))
        self._on_show_logo_toggled(self._show_logo_chk.isChecked())
        self._privacy_chk.setChecked(bool(cover.get("privacy_mode", False)))

        bg = cover.get("background_image")
        self._cover_bg = bg if bg and Path(bg).exists() else None
        self._bg_edit.setText(Path(self._cover_bg).name if self._cover_bg else "未选择")

        self._on_preview_changed()
        self._on_countdown_changed(self._countdown_spin.value())
        self._apply_bg_preview()
        self._paint_logo()

    def _paint_logo(self) -> None:
        """预览里的标志跟设置走：有图标贴图标，没有画一个字。"""
        from .. import brand

        pix = brand.logo_pixmap_for(self._preview_logo.width() or 56,
                                    self.devicePixelRatioF())
        if pix is not None:
            self._preview_logo.setText("")
            self._preview_logo.setPixmap(pix)
        else:
            self._preview_logo.clear()
            self._preview_logo.setText(brand.logo_text())

    def _apply_bg_preview(self) -> None:
        """有背景图就铺进预览框，文字压白；没图回素面。"""
        text_labels = (
            self._preview_title,
            self._preview_sub,
            self._preview_countdown,
        )
        self._preview_frame.set_background(self._cover_bg or "")
        if self._cover_bg:
            for lbl in text_labels:
                lbl.setStyleSheet("background: transparent; color: #FFFFFF;")
        else:
            for lbl in text_labels:
                lbl.setStyleSheet("")

    def _on_preview_changed(self, _text: str = "") -> None:
        title = self._event_name_edit.text().strip()
        self._preview_title.setText(title or "活动名称")

        # 副标题留空时，大屏本来就不画这一行。预览里也不该冒出「副标题」三个字
        # 让人以为屏幕上真会显示 —— 换成一句说明，顺便告诉用户留空的效果。
        sub = self._subtitle_edit.text().strip()
        if sub:
            self._preview_sub.setText(sub)
            name = "previewSub"
        else:
            self._preview_sub.setText("副标题留空 · 大屏不显示这一行")
            name = "previewSubHint"
        if self._preview_sub.objectName() != name:
            self._preview_sub.setObjectName(name)
            self._preview_sub.style().unpolish(self._preview_sub)
            self._preview_sub.style().polish(self._preview_sub)

    def _on_show_logo_toggled(self, shown: bool) -> None:
        """预览里跟着开关收放。关掉之后活动名往上走一档，居中照旧。"""
        glow = getattr(self, "_preview_logo_glow", None)
        if glow is not None:
            glow.setVisible(bool(shown))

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
            IMG_FILTER,
        )
        if path:
            self._cover_bg = path
            self._bg_edit.setText(Path(path).name)
            self._apply_bg_preview()

    def _on_clear_bg(self) -> None:
        self._cover_bg = None
        self._bg_edit.setText("未选择")
        self._apply_bg_preview()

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
        self._apply_bg_preview()
        QMessageBox.information(self, "已保存", "封面配置已保存")

