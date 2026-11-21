"""全屏投影大屏窗口。

集成：
- 粒子背景
- 顶/底 HUD
- 3 种动效切换 + 速度控制
- 倒计时 + 音效
- 奖品图片显示
- 多轮次快速导航
- 快捷键：空格 抽奖 / Esc 退出全屏 / ← → 切换奖项
"""
from __future__ import annotations

from typing import List, Optional

from PySide6.QtCore import Qt, QTimer, Signal, QRect, QPropertyAnimation, QPoint, QEasingCurve, QSize
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QKeyEvent,
    QKeySequence,
    QPainter,
    QPixmap,
)
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
    QGraphicsDropShadowEffect,
)

from app.ui import dialogs
from app.core import LotteryEngine, LotterySession, Prize, Participant
from app.context import AppContext
from app.core.engine import EngineError
from app.ui.theme_manager import ThemeManager
from app.ui import brand as brand_mod
from app.ui.stage_skin import StageSkin, resolve
from app.services.privacy import mask_name
from app.services.audio import configure_from_settings, get_audio_manager
from app.ui.widgets import (
    CountdownWidget,
    GridEffect,
    ParticleField,
    ScrollEffect,
    SlotEffect,
    WinnerReveal,
)


class StageWindow(QWidget):
    """全屏投影大屏。"""

    draw_finished = Signal(list)  # 抽奖完成，发出 LotteryResult 列表

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("stage")
        self.setWindowTitle("抽奖大屏")
        # 允许全屏
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.FramelessWindowHint
        )

        self._privacy_mode: bool = False
        self._session: Optional[LotterySession] = None
        self._engine: Optional[LotteryEngine] = None
        self._candidate_names: List[str] = []
        self._candidate_names_masked: List[str] = []
        self._current_prize_id: Optional[str] = None
        self._pending_results: list = []  # type: ignore
        # 本轮已经开出来的人数。pending 在揭晓结束时会清空，靠它记累计
        self._round_drawn: int = 0
        self._roll_speed: int = 2  # 0=慢 1=中 2=快
        self._audio = get_audio_manager()

        self._skin = resolve("deep")
        # 背景图：位图会随窗口重算，SVG 每次按实际像素重新栅格化，
        # 所以全屏切过去不会看到一张被拉糊的图。
        self._bg_source: Optional[str] = None
        self._bg_pixmap: Optional[QPixmap] = None
        self._btn_list: list[QPushButton] = []
        self._clock: Optional[QLabel] = None
        self._clock_timer: Optional[QTimer] = None

        self._build_ui()
        self._bind_keys()
        self.apply_skin()
        self.configure_audio()

    # ---------------- UI ----------------

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # 粒子背景
        self._particles = ParticleField(self)
        outer.addWidget(self._particles)

        # HUD 顶栏
        self._hud_top = self._build_hud_top()
        self._hud_top.setParent(self)
        self._hud_top.raise_()

        # 中央效果区
        self._effects_stack = QStackedWidget(self)
        self._effects_stack.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )
        self._scroll = ScrollEffect()
        self._grid = GridEffect()
        self._slot = SlotEffect()
        for eff in (self._scroll, self._grid, self._slot):
            self._effects_stack.addWidget(eff)
            # 三个动效的结束信号只在这里连一次。
            # 之前是在 _run_effect 里每抽一次就连一个 lambda：
            # 连抽两人后 finished 一次会打到两个槽，同一段滚动被重新启动，
            # 屏幕上就表现为名字/数字重复跳。
            eff.finished.connect(self._on_effect_done)
        self._effects_stack.setCurrentWidget(self._scroll)

        # HUD 底栏
        self._hud_bottom = self._build_hud_bottom()
        self._hud_bottom.setParent(self)
        self._hud_bottom.raise_()

        # 倒计时叠加层
        self._countdown = CountdownWidget(self, seconds=3)
        self._countdown.finished.connect(self._on_countdown_done)
        self._countdown.hide()

        # 中奖庆祝叠加层
        self._winner_reveal = WinnerReveal(self)
        self._winner_reveal.hide()
        self._winner_reveal.finished.connect(self._on_reveal_done)

        # 数字时钟（设置里能开关、选四角、选 24 小时制和要不要秒）
        self._clock = QLabel("", self)
        self._clock.setObjectName("stageClock")
        self._clock.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self._clock.hide()
        self._clock_timer = QTimer(self)
        self._clock_timer.setInterval(1000)
        self._clock_timer.timeout.connect(self._tick_clock)
        self._clock_timer.start()

        # 落定后自动接下一个（设置里的 auto_next_ms，0 表示不自动）
        self._auto_timer = QTimer(self)
        self._auto_timer.setSingleShot(True)
        self._auto_timer.timeout.connect(self._on_auto_next)

    def _build_hud_top(self) -> QWidget:
        w = QWidget()
        w.setObjectName("hud")
        w.setFixedHeight(90)
        layout = QHBoxLayout(w)
        layout.setContentsMargins(40, 16, 40, 16)
        layout.setSpacing(20)

        # 品牌
        theme = ThemeManager.current()
        brand_wrap = QWidget()
        bl = QHBoxLayout(brand_wrap)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(12)

        logo = QLabel()
        logo.setObjectName("brandLogo")
        logo.setFixedSize(48, 48)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bl.addWidget(logo)
        self._brand_logo = logo

        text = QWidget()
        tl = QVBoxLayout(text)
        tl.setContentsMargins(0, 0, 0, 0)
        tl.setSpacing(2)
        self._event_title = QLabel(self._copy("event_name", "心飞为你飞 2026 年度盛典"))
        self._event_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #FFFFFF;")
        tl.addWidget(self._event_title)
        self._event_sub = QLabel(self._brand_subtitle())
        self._event_sub.setStyleSheet("font-size: 11px; color: #D8CBC6; letter-spacing: 2px;")
        tl.addWidget(self._event_sub)
        bl.addWidget(text)
        self._event_text_block = text

        self._brand_wrap = brand_wrap
        layout.addWidget(brand_wrap)
        layout.addStretch(1)

        # 当前奖项 + 图片
        right = QWidget()
        right.setFixedWidth(320)
        rl = QHBoxLayout(right)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(12)

        # 奖品图片
        self._prize_image = QLabel()
        self._prize_image.setFixedSize(56, 56)
        self._prize_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._prize_image.setStyleSheet("""
            QLabel {
                background: #7A1A20;
                border: 1px solid #B04A50;
                border-radius: 8px;
                font-size: 11px;
                color: #D8CBC6;
            }
        """)
        self._prize_image.setScaledContents(True)
        rl.addWidget(self._prize_image)

        prize_info = QWidget()
        prize_info.setFixedWidth(240)
        pl = QVBoxLayout(prize_info)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.setSpacing(2)
        pl.setAlignment(Qt.AlignmentFlag.AlignRight)
        lbl = QLabel("当前奖项")
        lbl.setStyleSheet("font-size: 11px; color: #C9B9B4; letter-spacing: 2px;")
        lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        self._prize_caption = lbl
        self._prize_name_lbl = QLabel("—")
        self._prize_name_lbl.setStyleSheet("font-size: 20px; font-weight: 700; color: #FFFFFF;")
        self._prize_name_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        # 固定宽度 + 手动裁断：长奖项名不会把 HUD 顶出屏幕右边
        self._prize_name_lbl.setFixedWidth(240)
        self._prize_name_raw = ""
        self._prize_qty_lbl = QLabel("")
        self._prize_qty_lbl.setStyleSheet("font-size: 13px; color: #D8CBC6;")
        self._prize_qty_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)

        pl.addWidget(lbl)
        pl.addWidget(self._prize_name_lbl)
        pl.addWidget(self._prize_qty_lbl)
        rl.addWidget(prize_info)
        layout.addWidget(right)
        self._prize_block = right

        return w

    def _build_hud_bottom(self) -> QWidget:
        w = QWidget()
        w.setObjectName("hud")
        w.setFixedHeight(70)
        layout = QHBoxLayout(w)
        layout.setContentsMargins(40, 0, 40, 16)
        layout.setSpacing(10)

        # 状态
        self._status_lbl = QLabel(self._hint_text())
        self._status_lbl.setStyleSheet("color: #D8CBC6; font-size: 12px;")
        layout.addWidget(self._status_lbl)

        # 「停」只在两段式滚动时露出来：名字滚起来，主持人喊停，操作员按这个。
        # 平时不显示，底栏就不会多出一个平时用不上、现场又找不到的按钮。
        self._btn_stop = QPushButton("停")
        self._btn_stop.setStyleSheet(self._stop_btn_style())
        self._btn_stop.clicked.connect(self._stop_manual_roll)
        # 底栏的东西多，不给下限的话这个字会被压成省略号
        self._btn_stop.setMinimumWidth(64)
        self._btn_stop.hide()
        layout.addSpacing(12)
        layout.addWidget(self._btn_stop)
        self._btn_list.append(self._btn_stop)

        # 随机种子：开出来是为了让这一轮可以复核，默认藏起来
        self._seed_lbl = QLabel("")
        self._seed_lbl.setStyleSheet(
            "color: #C9B9B4; font-size: 11px; letter-spacing: 1px;"
        )
        self._seed_lbl.hide()
        layout.addSpacing(12)
        layout.addWidget(self._seed_lbl)

        layout.addStretch(1)

        # ---- 轮次导航 ----
        nav_wrap = QWidget()
        nav_l = QHBoxLayout(nav_wrap)
        nav_l.setContentsMargins(0, 0, 0, 0)
        nav_l.setSpacing(4)
        self._round_caption = QLabel("轮次:")
        nav_l.addWidget(self._round_caption)

        self._btn_prev_prize = QPushButton("上一轮")
        self._btn_prev_prize.setStyleSheet(self._nav_btn_style())
        self._btn_prev_prize.clicked.connect(self._go_prev_prize)
        nav_l.addWidget(self._btn_prev_prize)
        self._btn_list.append(self._btn_prev_prize)

        self._round_label = QLabel("— / —")
        self._round_label.setStyleSheet("color: rgba(255,215,0,0.8); font-size: 12px; font-weight: 600; min-width: 50px;")
        self._round_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        nav_l.addWidget(self._round_label)

        self._btn_next_prize = QPushButton("下一轮")
        self._btn_next_prize.setStyleSheet(self._nav_btn_style())
        self._btn_next_prize.clicked.connect(self._go_next_prize)
        nav_l.addWidget(self._btn_next_prize)
        self._btn_list.append(self._btn_next_prize)

        layout.addWidget(nav_wrap)
        self._nav_wrap = nav_wrap

        layout.addSpacing(16)

        # ---- 速度控制 ----
        speed_wrap = QWidget()
        sl = QHBoxLayout(speed_wrap)
        sl.setContentsMargins(0, 0, 0, 0)
        sl.setSpacing(4)
        self._speed_caption = QLabel("速度:")
        sl.addWidget(self._speed_caption)
        self._speed_btns = []
        for i, label in enumerate(["慢", "中", "快"]):
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setStyleSheet(self._nav_btn_style())
            btn.clicked.connect(lambda _c=False, idx=i: self._set_speed(idx))
            sl.addWidget(btn)
            self._speed_btns.append(btn)
            self._btn_list.append(btn)
        self._speed_btns[self._roll_speed].setChecked(True)
        layout.addWidget(speed_wrap)
        self._speed_wrap = speed_wrap

        layout.addSpacing(16)

        # ---- 动效切换 ----
        self._effect_btns: list[QPushButton] = []
        for label, widget in (
            ("大字号滚动", self._scroll),
            ("九宫格", self._grid),
            ("老虎机", self._slot),
        ):
            btn = QPushButton(label)
            btn.setStyleSheet(self._effect_btn_style())
            btn.setCheckable(True)
            btn.clicked.connect(lambda _c=False, w=widget: self._switch_effect(w))
            layout.addWidget(btn)
            self._effect_btns.append(btn)
            self._btn_list.append(btn)

        # ---- 音效开关 ----
        self._btn_mute = QPushButton("静音")
        self._btn_mute.setStyleSheet(self._nav_btn_style())
        self._btn_mute.setCheckable(True)
        self._btn_mute.clicked.connect(self._toggle_mute)
        layout.addWidget(self._btn_mute)
        self._btn_list.append(self._btn_mute)

        # 中间那串控制靠两侧留白顶到正中间，退出按钮单独占最右
        layout.addStretch(1)

        # 退出按钮
        btn_quit = QPushButton(self._copy("text_fullscreen_exit", "ESC 退出全屏"))
        btn_quit.setStyleSheet("""
            QPushButton {
                background: #8E1F26;
                border: 1px solid #d42424;
                color: #FFFFFF;
                border-radius: 8px;
                padding: 6px 14px;
                font-size: 12px;
                font-weight: 700;
            }
            QPushButton:hover { background: #A8303A; }
        """)
        btn_quit.clicked.connect(self.exit_fullscreen)
        layout.addWidget(btn_quit)
        self._btn_quit = btn_quit
        self._btn_list.append(btn_quit)

        return w

    @staticmethod
    def _effect_btn_style(skin: StageSkin | None = None) -> str:
        s = skin or resolve("deep")
        return f"""
            QPushButton {{
                background: transparent;
                border: 1px solid {s.line};
                color: {s.muted};
                border-radius: 8px;
                padding: 6px 14px;
                font-size: 12px;
            }}
            QPushButton:hover {{
                border-color: {s.fg};
                color: {s.fg};
            }}
            QPushButton:checked {{
                background: {s.panel};
                border-color: {s.accent};
                color: {s.fg};
            }}
        """

    @staticmethod
    def _nav_btn_style(skin: StageSkin | None = None) -> str:
        s = skin or resolve("deep")
        return f"""
            QPushButton {{
                background: {s.panel};
                border: 1px solid {s.line};
                color: {s.muted};
                border-radius: 6px;
                padding: 4px 10px;
                font-size: 11px;
            }}
            QPushButton:hover {{
                border-color: {s.fg};
                color: {s.fg};
            }}
            QPushButton:checked {{
                background: {s.panel};
                border-color: {s.accent};
                color: {s.fg};
            }}
        """

    @staticmethod
    def _stop_btn_style(skin: StageSkin | None = None) -> str:
        s = skin or resolve("deep")
        return f"""
            QPushButton {{
                background: transparent;
                border: 1px solid {s.accent};
                color: {s.accent};
                border-radius: 6px;
                padding: 4px 14px;
                font-size: 12px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background: {s.accent};
                color: {s.bg};
            }}
        """

    def _stop_manual_roll(self, _checked: bool = False) -> bool:
        """喊停。没在滚就什么都不做，返回 False，让空格落到「开始抽」。"""
        if self._scroll.is_manual_rolling:
            self._scroll.release()
            self._btn_stop.hide()
            return True
        return False

    def _switch_effect(self, widget: QWidget) -> None:
        self._effects_stack.setCurrentWidget(widget)
        order = (self._scroll, self._grid, self._slot)
        for i, btn in enumerate(self._effect_btns):
            btn.setChecked(widget is order[i])

    # ---------------- 皮肤 / 显隐 / 时钟 ----------------

    def _brand_subtitle(self) -> str:
        """活动名下面那行小字。没填副标题时用软件的英文名。"""
        return (brand_mod.app_name_en() or "XINFEI LOTTERY").upper()

    def _paint_brand_logo(self, skin) -> None:
        """大屏左上角的品牌块。有图标就贴图标，没有就画个反色方块字。"""
        pix = brand_mod.logo_pixmap_for(
            self._brand_logo.width() or 48, self.devicePixelRatioF())
        if pix is not None:
            self._brand_logo.setText("")
            self._brand_logo.setPixmap(pix)
            self._brand_logo.setStyleSheet("QLabel#brandLogo { background: transparent; }")
        else:
            self._brand_logo.clear()
            self._brand_logo.setText(brand_mod.logo_text())
            self._brand_logo.setStyleSheet(
                "QLabel#brandLogo {"
                f" background: {skin.fg}; color: {skin.bg};"
                " border-radius: 10px; font-size: 22px; font-weight: 800; }"
            )

    def apply_skin(self) -> None:
        """按设置重刷大屏的配色、字号、显隐。

        设置页里改完点保存，主窗口会调这里；不调的话，
        用户改了「舞台配色」也看不到任何变化 —— 之前就是这样。
        """
        stage = self._stage_settings()
        skin = resolve(
            getattr(stage, "theme", "deep"),
            getattr(stage, "bg_override", None),
            getattr(stage, "fg_override", None),
        )
        self._skin = skin
        font_scale = float(getattr(stage, "font_scale", 1.0) or 1.0)
        align = getattr(stage, "align", "center")

        # 整屏底色
        self.setStyleSheet(f"QWidget#stage {{ background: {skin.bg}; }}")

        # 品牌块：logo 反色，活动名用主文字色
        self._paint_brand_logo(skin)
        self._event_title.setStyleSheet(
            f"font-size: 20px; font-weight: 700; color: {skin.fg};"
        )
        self._event_sub.setStyleSheet(
            f"font-size: 11px; color: {skin.muted}; letter-spacing: 2px;"
        )

        # 右上奖项块
        self._prize_caption.setStyleSheet(
            f"font-size: 11px; color: {skin.muted}; letter-spacing: 2px;"
        )
        self._prize_name_lbl.setStyleSheet(
            f"font-size: 20px; font-weight: 700; color: {skin.fg};"
        )
        self._prize_qty_lbl.setStyleSheet(f"font-size: 13px; color: {skin.muted};")
        self._prize_image.setStyleSheet(
            "QLabel {"
            f" background: {skin.panel}; border: 1px solid {skin.line};"
            f" border-radius: 8px; font-size: 11px; color: {skin.muted}; }}"
        )

        # 底栏
        self._status_lbl.setStyleSheet(f"color: {skin.muted}; font-size: 12px;")
        self._round_caption.setStyleSheet(f"color: {skin.muted}; font-size: 12px;")
        self._speed_caption.setStyleSheet(f"color: {skin.muted}; font-size: 12px;")
        self._round_label.setStyleSheet(
            f"color: {skin.accent}; font-size: 12px; font-weight: 600; min-width: 50px;"
        )
        nav_style = self._nav_btn_style(skin)
        effect_style = self._effect_btn_style(skin)
        for btn in self._btn_list:
            if btn is self._btn_stop:
                btn.setStyleSheet(self._stop_btn_style(skin))
                continue
            btn.setStyleSheet(effect_style if btn in self._effect_btns else nav_style)
        self._btn_quit.setStyleSheet(
            "QPushButton {"
            f" background: {skin.panel}; border: 1px solid {skin.accent};"
            f" color: {skin.accent}; border-radius: 8px; padding: 6px 14px;"
            " font-size: 12px; font-weight: 700; }"
            "QPushButton:hover {"
            f" background: {skin.accent}; color: {skin.bg}; }}"
        )

        # 动效层。字距只对滚动的大名字有意义，翻牌和老虎机里塞不加。
        spacing = float(getattr(stage, "letter_spacing_em", 0.0) or 0.0)
        self._scroll.set_skin(skin, font_scale, align, letter_spacing=spacing)
        for eff in (self._grid, self._slot):
            eff.set_skin(skin, font_scale, align)
        self._countdown.set_skin(skin)
        self._winner_reveal.set_skin(skin)

        anim = self._animation_settings()
        self._winner_reveal.apply_animation(anim)
        self._scroll.set_decay(bool(getattr(anim, "decay", True)))
        self._particles.set_skin(skin, enabled=bool(getattr(anim, "particles", True)))

        # 封面里选的背景图，大屏这边也要用上。以前只有封面页自己预览，
        # 真正投出去的时候根本没画，等于那个设置项白给。
        try:
            cover = (AppContext.json_repo.load_settings() or {}).get("cover") or {}
            self.set_backdrop(cover.get("background_image"))
        except Exception:  # noqa: BLE001
            self.set_backdrop(None)

        # 倒计时秒数存在封面配置里（裸 dict 的 cover 段，不在 Settings 模型里）
        try:
            cover = (AppContext.json_repo.load_settings() or {}).get("cover") or {}
            secs = int(cover.get("countdown_seconds", 3) or 0)
        except Exception:  # noqa: BLE001
            secs = 3
        self._countdown.set_seconds(secs)

        self._apply_visibility(stage)
        self._refresh_clock()
        self._show_idle()
        self.update()

    def _stage_settings(self):
        settings = getattr(AppContext, "settings", None)
        if settings is None:
            return None
        return getattr(settings, "stage", None)

    def _wording(self):
        """文案组。设置里改了哪句，这里就显示哪句。"""
        settings = getattr(AppContext, "settings", None)
        return getattr(settings, "wording", None) if settings else None

    def _copy(self, key: str, default: str) -> str:
        """取一条文案。没设置、或用户清空了，就回默认，不能空着。"""
        w = self._wording()
        value = getattr(w, key, None) if w is not None else None
        if isinstance(value, str) and value.strip():
            return value.strip()
        return default

    def _hint_text(self) -> str:
        """底栏左侧提示：先讲这一步做什么，再讲键盘怎么按。"""
        return (f"{self._copy('text_draw', '抽下一位')} · "
                f"{self._copy('text_hint_space', '按空格键也可以')}")

    def _term(self, key: str, default: str) -> str:
        """称谓。「位 / 已中 / 部门」这些跟着机构类型走。"""
        w = self._wording()
        if w is None:
            return default
        try:
            value = w.term(key)
        except Exception:  # noqa: BLE001 —— 称谓配错不能把大屏带崩
            return default
        return value.strip() if isinstance(value, str) and value.strip() else default

    def _qty_text(self, drawn: int) -> str:
        unit = self._term("unit", "位")
        won = self._term("won", "已中")
        return f"共 {self._winners_count} {unit} · {won} {drawn} / {self._winners_count}"

    def _animation_settings(self):
        settings = getattr(AppContext, "settings", None)
        return getattr(settings, "animation", None) if settings else None

    def _draw_settings(self):
        settings = getattr(AppContext, "settings", None)
        return getattr(settings, "draw", None) if settings else None

    def set_backdrop(self, source: Optional[str]) -> None:
        """设大屏背景图，传 None 就回到纯色底。"""
        self._bg_source = source if source else None
        self._render_backdrop()

    def _render_backdrop(self) -> None:
        """按当前窗口尺寸重算背景。全屏那一下尺寸变化最明显，必须重算。"""
        from app.ui.stage_paint import set_backdrop_pixmap
        if not self._bg_source:
            self._bg_pixmap = None
            set_backdrop_pixmap(None)
            self.update()
            return
        from app.ui.vector import render_background

        self._bg_pixmap = render_background(
            self._bg_source, self.width(), self.height(), self.devicePixelRatioF()
        )
        if self._bg_pixmap.isNull():
            print(f"[大屏] 背景图读不出来：{self._bg_source}")
            self._bg_pixmap = None
        # 交给所有自绘层共用：每层都整块重绘，图必须画进每一层
        set_backdrop_pixmap(self._bg_pixmap, self._skin.bg)
        self.update()

    def _apply_visibility(self, stage) -> None:
        """按设置显隐各块。结构不动，只决定哪块不显示。"""
        if stage is None:
            return
        self._event_text_block.setVisible(bool(getattr(stage, "show_event", True)))
        # 副标题是附加信息，单独归 show_meta 管
        self._event_sub.setVisible(bool(getattr(stage, "show_meta", True)))
        self._prize_block.setVisible(bool(getattr(stage, "show_prize", True)))
        self._nav_wrap.setVisible(bool(getattr(stage, "show_round", True)))
        self._prize_qty_lbl.setVisible(bool(getattr(stage, "show_stats", True)))
        self._status_lbl.setVisible(bool(getattr(stage, "show_hint", True)))
        self._update_seed_label()

    def _update_seed_label(self) -> None:
        """种子只在打开「显示随机种子」时出现在底栏。

        「允许查看种子」关着的时候只显示「已隐藏」——
        对主持人来说，能看到有种子但看不到值，比什么都不显示更可信。
        """
        stage = self._stage_settings()
        if stage is None or not getattr(stage, "show_seed", False):
            self._seed_lbl.hide()
            return
        draw = getattr(getattr(AppContext, "settings", None), "draw", None)
        if draw is not None and not bool(getattr(draw, "seed_visible", False)):
            self._seed_lbl.setText("种子 已隐藏")
        else:
            seed = getattr(self._engine, "seed", None)
            self._seed_lbl.setText(f"种子 {seed}" if seed is not None else "种子 —")
        self._seed_lbl.show()

    def _refresh_clock(self) -> None:
        stage = self._stage_settings()
        if self._clock is None:
            return
        if stage is None or not getattr(stage, "clock_show", True):
            self._clock.hide()
            return
        self._clock.setStyleSheet(
            f"color: {self._skin.muted}; font-size: 22px; letter-spacing: 1px;"
            "background: transparent;"
        )
        self._clock.show()
        self._tick_clock()
        self._place_clock()

    def _tick_clock(self) -> None:
        from datetime import datetime

        if self._clock is None:
            return
        stage = self._stage_settings()
        use_24h = bool(getattr(stage, "clock_24h", True))
        with_seconds = bool(getattr(stage, "clock_seconds", True))
        fmt = "%H:%M:%S" if use_24h else "%I:%M:%S %p"
        if not with_seconds:
            fmt = fmt.replace(":%S", "")
        self._clock.setText(datetime.now().strftime(fmt))

    def _place_clock(self) -> None:
        """四角定位，但避开顶/底 HUD 的内容区，不叠到奖项名和状态栏上。

        不看 widget 是否可见 —— 窗口还没 show 时 isVisible() 就是 False，
        用可见性当门槛会让首次定位算不出来，时钟就钉在左上角压住活动名。
        """
        if self._clock is None:
            return
        stage = self._stage_settings()
        if stage is not None and not getattr(stage, "clock_show", True):
            return
        pos = getattr(stage, "clock_pos", "tr")
        w, h = self.width(), self.height()
        cw, ch = 200, 40
        margin = 40
        x = margin if pos.endswith("l") else w - cw - margin
        # 顶部 HUD 高 90，底部高 70，时钟落在两者之内侧
        y = 96 if pos[0] == "t" else h - 78 - ch
        self._clock.setGeometry(int(x), int(y), cw, ch)
        self._clock.setAlignment(
            Qt.AlignmentFlag.AlignRight if pos.endswith("r") else Qt.AlignmentFlag.AlignLeft
        )

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._place_clock()

    def mousePressEvent(self, event) -> None:
        # 点中央也能喊停。现场常见一只手拿话筒、一只手点鼠标，
        # 键盘被台上的设备挡住时还得靠鼠标。
        if self._stop_manual_roll():
            event.accept()
            return
        super().mousePressEvent(event)

    def set_event(self, title: str, subtitle: str = "") -> None:
        self._event_title.setText(title)
        self._event_sub.setText(subtitle or self._brand_subtitle())
        # 文案组改了之后，重刷这一下才会显示新文案
        self._status_lbl.setText(self._hint_text())
        self._btn_quit.setText(self._copy("text_fullscreen_exit", "ESC 退出全屏"))

    def _show_idle(self) -> None:
        """待抽状态：中央给一句占位文案。"""
        # 正在抽的时候别把滚动中的名字换成占位
        if self._pending_results or self._countdown.isVisible():
            return
        self._scroll.show_placeholder(self._copy("stage_placeholder", "请上台"))

    def set_session(
        self,
        session: LotterySession,
        prize: Prize,
        winners_count: int = 1,
        privacy_mode: bool = False,
        department: str | None = None,
    ) -> None:
        """配置本轮抽奖。"""
        self._session = session
        self._engine = LotteryEngine(session, draw_cfg=self._draw_settings())
        self._privacy_mode = privacy_mode
        self._department_filter = department
        self._current_prize_id = prize.id
        self._winners_count = winners_count
        # 按部门筛选活跃参与者。这里走引擎的规则过滤，
        # 滚动里出现的人，一定是真能抽出来的人。奖项自己的范围也一起套上，
        # 不然「一等奖只给正式工」的场子里会滚出不该出现的人。
        eligible = self._engine.eligible(prize)
        if department:
            eligible = [p for p in eligible if p.department == department]
        raw_names = [p.name for p in eligible]
        self._candidate_names = raw_names
        self._candidate_names_masked = [mask_name(n) for n in raw_names]
        dept_label = f" [{department}]" if department else ""
        self._set_prize_name(f"{prize.name}{dept_label}")
        self._prize_qty_lbl.setText(self._qty_text(0))
        # 奖品图片
        self._show_prize_image(prize)
        # 轮次导航
        self._update_round_label()
        self._update_seed_label()
        self._show_idle()

    def _set_prize_name(self, text: str) -> None:
        """奖项名按控件宽度截断，超长加省略号。"""
        self._prize_name_raw = text
        fm = QFontMetrics(self._prize_name_lbl.font())
        self._prize_name_lbl.setText(
            fm.elidedText(text, Qt.TextElideMode.ElideRight, 236)
        )

    def _show_prize_image(self, prize: Prize) -> None:
        """显示奖品图片（如有）。SVG 按 56 的框实时栅格化，位图按像素比平滑缩放。"""
        from app.ui.vector import render_icon

        if prize.image_path:
            from pathlib import Path
            img_path = Path(prize.image_path)
            if not img_path.is_absolute():
                img_path = Path.cwd() / img_path
            if img_path.exists():
                pix = render_icon(img_path, 56, self.devicePixelRatioF())
                if not pix.isNull():
                    self._prize_image.setPixmap(pix)
                    self._prize_image.setText("")
                    return
        self._prize_image.setPixmap(QPixmap())
        self._prize_image.setText("奖品")

    def _update_round_label(self) -> None:
        """更新轮次显示。"""
        session = self._session
        if not session or not session.prizes:
            self._round_label.setText("— / —")
            return
        available = [p for p in session.prizes if p.total_quantity > 0]
        try:
            idx = next(i for i, p in enumerate(available) if p.id == self._current_prize_id)
            self._round_label.setText(f"{idx + 1} / {len(available)}")
            self._round_index = idx
        except (StopIteration, AttributeError):
            self._round_label.setText(f"? / {len(available)}")
            self._round_index = 0
        self._available_prizes = available

    # ---------------- 抽奖流程 ----------------

    def start_draw(self) -> None:
        """开始本轮抽奖。"""
        if not self._engine or not self._candidate_names:
            self._status_lbl.setText(self._copy("text_no_eligible", "没有可抽的人了"))
            return
        prize = next(
            (p for p in (self._session.prizes if self._session else [])
             if p.id == self._current_prize_id),
            None,
        )
        if prize is not None and getattr(prize, "remaining_quantity", 1) <= 0:
            self._status_lbl.setText(self._copy("text_prize_empty", "这个奖项已经抽完"))
            return
        # 现场把「本轮人数」调到比候选还多是很常见的操作失误：
        # 真抽到一半没人才停，前面抽出来的人会卡在「抽奖失败」里不揭晓。
        # 开抽之前先把人数压到实际够抽的位数。
        cap = len(self._candidate_names)
        if prize is not None:
            cap = min(cap, max(0, getattr(prize, "remaining_quantity", cap)))
        capped = self._winners_count > cap > 0
        if capped:
            self._winners_count = cap
        # 「抽出 {n} 位」这类模板能被用户改，占位符缺失时原样显示，不能崩
        hint = self._copy("text_draw_batch", "抽出 {n} 位").replace(
            "{n}", str(max(1, self._winners_count)))
        if capped:
            hint += f"（只够 {cap} 位）"
        self._status_lbl.setText(hint)
        self._audio.play("start")
        # 新一轮开始：清掉上一轮累计，顺手取消可能还挂着的自动接续
        self._round_drawn = 0
        self._auto_timer.stop()
        # 上一轮揭晓时收起了动效区，这里把它放回来
        self._effects_stack.show()
        self._btn_stop.hide()
        self._countdown.start()
        self._countdown.raise_()

    def _on_countdown_done(self) -> None:
        self._run_effect(0)

    def _run_effect(self, idx: int) -> None:
        """执行第 idx 个中奖者的动效。"""
        if idx >= self._winners_count or not self._engine:
            self._finish_round()
            return

        # 滚动音效
        self._audio.play("rolling")

        try:
            result = self._engine.draw_one(self._current_prize_id)
        except EngineError as e:
            # 抽不出来就先停手。已经抽到手的人不能跟着一起丢 ——
            # 引擎那边结果已经落库，界面这边清空的话就是「系统说没抽，
            # 名单里却有他」，现场最难解释的那种。
            self._audio.release("rolling")
            if self._pending_results:
                self._finish_round()
                return
            self._status_lbl.setText(f"抽奖失败：{e}")
            return

        self._pending_results.append(result)

        # 选择动效使用的名字列表（根据隐私模式切换）
        display_names = self._candidate_names_masked if self._privacy_mode else self._candidate_names
        winner_idx = next(
            (i for i, n in enumerate(self._candidate_names) if n == result.participant.name),
            0,
        )
        winner_name = display_names[winner_idx]

        # 动效节奏：取设置里的毫秒参数，舞台上的快/中/慢再乘一个系数
        anim = AppContext.settings.animation
        base_tick = max(20, int(anim.tick_ms))
        speed_factor = {0: 1.8, 1: 1.0, 2: 0.6}.get(self._roll_speed, 1.0)
        interval = max(12, int(base_tick * speed_factor))
        total_ticks = max(20, int(max(200, anim.roll_ms) / max(1, interval)))

        # 选动效对应的 start 方法（结束信号在 __init__ 里已连好，这里不要再连）
        current = self._effects_stack.currentWidget()
        if current is self._scroll:
            # 两段式：滚起来就不停，等现场喊停。九宫格和老虎机没这个节奏，
            # 它们本来就有固定圈数，所以只对滚动生效。
            manual = bool(getattr(anim, "manual_stop", True))
            self._scroll.set_interval(interval)
            self._scroll.start(display_names, winner_name, total_ticks, manual=manual)
            if manual:
                self._btn_stop.show()
                self._status_lbl.setText(
                    self._copy("text_manual_stop", "喊停后按空格")
                )
            else:
                self._btn_stop.hide()
        elif current is self._grid:
            winners_so_far_masked = [display_names[
                next((i for i, n in enumerate(self._candidate_names) if n == r.participant.name), 0)
            ] for r in self._pending_results]
            self._grid.set_interval(interval)
            self._grid.start(display_names, winners_so_far_masked)
        elif current is self._slot:
            winners_so_far_masked = [display_names[
                next((i for i, n in enumerate(self._candidate_names) if n == r.participant.name), 0)
            ] for r in self._pending_results]
            self._slot.set_interval(interval)
            self._slot.start(display_names, winners_so_far_masked)

        self._prize_qty_lbl.setText(self._qty_text(len(self._pending_results)))

    def _on_effect_done(self) -> None:
        """任一动效跑完：已抽到几个就接着抽下一个。"""
        self._run_effect(len(self._pending_results))

    def _finish_round(self) -> None:
        self._audio.release("rolling")
        self._btn_stop.hide()
        self._audio.play("winner")
        self._audio.play("applause")
        display_names = self._candidate_names_masked if self._privacy_mode else self._candidate_names
        winner_names = [display_names[
            next((i for i, n in enumerate(self._candidate_names) if n == r.participant.name), 0)
        ] for r in self._pending_results]
        self._status_lbl.setText(self._copy("text_round_full", "本轮已开完，切下一个奖项"))
        self._prize_qty_lbl.setText(self._qty_text(len(self._pending_results)))
        # 揭晓层盖上去之前先收起中央动效区：
        # 不收起的话，底下那个大字号名字会透过半透明面板露出来，看着像重影。
        self._effects_stack.hide()
        self._winner_reveal.show_winners(winner_names)

    def _on_reveal_done(self) -> None:
        results = self._pending_results
        self._pending_results = []
        self._round_drawn = len(results)
        self.draw_finished.emit(results)
        self._schedule_auto_next()

    def _schedule_auto_next(self) -> None:
        """揭晓看完，如果本轮还没开满，按设置等几秒自己接上。"""
        anim = self._animation_settings()
        delay = int(getattr(anim, "auto_next_ms", 0) or 0) if anim else 0
        if delay <= 0 or self._round_drawn >= self._winners_count:
            return
        prize = next(
            (p for p in (self._session.prizes if self._session else [])
             if p.id == self._current_prize_id),
            None,
        )
        if prize is not None and getattr(prize, "remaining_quantity", 1) <= 0:
            return
        self._auto_timer.start(delay)

    def _on_auto_next(self) -> None:
        # 人已经走完了，就别再凭空开一轮
        if self._round_drawn >= self._winners_count:
            return
        if self._countdown.isVisible():
            return
        self.start_draw()

    # ---------------- 全屏控制 ----------------

    def enter_fullscreen(self) -> None:
        self.showFullScreen()
        self._apply_fullscreen_mute(True)

    def exit_fullscreen(self) -> None:
        self._apply_fullscreen_mute(False)
        self.showNormal()
        self.close()

    # ---------------- 音效 ----------------

    def configure_audio(self) -> None:
        """把设置里的音效项灌进管理器，并决定静音按钮能不能点。"""
        settings = getattr(AppContext, "settings", None)
        if settings is None:
            return
        configure_from_settings(settings, self._audio)
        audio_cfg = settings.audio
        usable = self._audio.available and audio_cfg.enabled
        if hasattr(self, "_btn_mute"):
            self._btn_mute.setEnabled(usable)
            if not usable:
                self._btn_mute.setText(
                    "静音" if not audio_cfg.enabled else "无音频设备"
                )
                self._btn_mute.setToolTip(
                    "设置 → 音效 里启用后才能用" if not audio_cfg.enabled
                    else "这台机器没找到可用的音频输出"
                )

    def _apply_fullscreen_mute(self, fullscreen: bool) -> None:
        settings = getattr(AppContext, "settings", None)
        if settings is None:
            return
        if not getattr(settings.audio, "mute_on_fullscreen", False):
            return
        self._audio.muted = fullscreen
        if hasattr(self, "_btn_mute"):
            self._btn_mute.setText("静音" if fullscreen else "声音")

    # ---------------- 速度控制 ----------------

    def _set_speed(self, idx: int) -> None:
        self._roll_speed = idx
        for i, btn in enumerate(self._speed_btns):
            btn.setChecked(i == idx)

    def _toggle_mute(self, checked: bool) -> None:
        self._audio.muted = checked
        self._btn_mute.setText("静音" if checked else "声音")
    # ---------------- 轮次导航 ----------------

    def _go_prev_prize(self) -> None:
        if not hasattr(self, '_available_prizes') or not self._available_prizes:
            return
        if self._round_index <= 0:
            return
        prev = self._available_prizes[self._round_index - 1]
        prize = next((p for p in self._session.prizes if p.id == prev.id), None)
        if prize and prize.is_available:
            dept = getattr(self, '_department_filter', None)
            self.set_session(self._session, prize, self._winners_count, self._privacy_mode, department=dept)
            self._status_lbl.setText(f"已切换至 {prize.name}")

    def _go_next_prize(self) -> None:
        if not hasattr(self, '_available_prizes') or not self._available_prizes:
            return
        if self._round_index >= len(self._available_prizes) - 1:
            return
        nxt = self._available_prizes[self._round_index + 1]
        prize = next((p for p in self._session.prizes if p.id == nxt.id), None)
        if prize and prize.is_available:
            dept = getattr(self, '_department_filter', None)
            self.set_session(self._session, prize, self._winners_count, self._privacy_mode, department=dept)
            self._status_lbl.setText(f"已切换至 {prize.name}")

    # ---------------- 尺寸 & 快捷键 ----------------

    def resizeEvent(self, event) -> None:
        # HUD 跟随
        self._hud_top.setGeometry(0, 0, self.width(), 90)
        self._hud_bottom.setGeometry(0, self.height() - 70, self.width(), 70)
        self._effects_stack.setGeometry(0, 90, self.width(), self.height() - 160)
        # 倒计时只铺中央区：它现在是不透明整块重绘（防残影），
        # 铺满全屏会把顶栏的奖项名、底栏的退出按钮一起盖掉 3 秒。
        self._countdown.setGeometry(0, 90, self.width(), self.height() - 160)
        self._particles.setGeometry(0, 0, self.width(), self.height())
        self._winner_reveal.setGeometry(0, 0, self.width(), self.height())
        self._place_clock()
        # 换尺寸了，背景图要按新像素重画一遍（矢量图在这里才真正无损）
        self._render_backdrop()
        # 奖项名重新按新宽度截断
        raw = getattr(self, "_prize_name_raw", "")
        if raw:
            self._set_prize_name(raw)
        super().resizeEvent(event)

    # ---------------- 快捷键 ----------------

    def _bind_keys(self) -> None:
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        win = getattr(getattr(AppContext, "settings", None), "window", None)
        esc_ok = bool(getattr(win, "esc_exit_fullscreen", True)) if win else True
        space_ok = bool(getattr(win, "space_draws", True)) if win else True
        hotkey = str(getattr(win, "fullscreen_hotkey", "F11") or "") if win else ""

        # 退出全屏的快捷键可以先被改掉：有人用 F11，有人习惯 Esc
        if hotkey:
            try:
                if event.matches(QKeySequence(hotkey)):
                    self.exit_fullscreen()
                    return
            except Exception:  # noqa: BLE001 —— 快捷键填错不该让按键失灵
                pass

        if event.key() == Qt.Key.Key_Escape:
            if esc_ok:
                self.exit_fullscreen()
        elif event.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return, Qt.Key.Key_Enter):
            # 同一个键在三种状态下有三个意思，按优先级判断：
            # 中奖面板挂着 → 收面板；名字在滚 → 喊停；其余 → 开始这一轮。
            # 面板只认手动关闭 —— 主持人要念名字，不能自己数秒就没了。
            if self._winner_reveal.isVisible():
                self._winner_reveal.advance()
            elif self._stop_manual_roll():
                pass
            elif space_ok:
                self.start_draw()
        elif event.key() == Qt.Key.Key_Left:
            # 面板还挂着就按方向键：先把它收掉，再切奖项 —— 不然按键像失灵
            if self._winner_reveal.isVisible():
                self._winner_reveal.advance()
            self._go_prev_prize()
        elif event.key() == Qt.Key.Key_Right:
            if self._winner_reveal.isVisible():
                self._winner_reveal.advance()
            self._go_next_prize()