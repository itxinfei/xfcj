"""设置对话框 —— 所有可改项集中在一处。

左边八组，右边表单，改完这个再改下一个，不用跳窗口。

控件全部由 ``Settings`` 的字段自动生成：模型里加一个字段，界面自动多一行，
不需要在这里再写一遍。字段的中文标签在 ``FIELD_LABELS`` 里补。

布局不在这个对话框里，一个控件也没有。这是故意的。
"""
from __future__ import annotations

import types
from enum import Enum
from typing import Any, Dict, List, Optional, get_args, get_origin

import annotated_types as at
from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox,
    QColorDialog,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.ui import dialogs
from app.core.settings import OrgType, Settings

# ============================================================
# 中文标签 —— 每个字段一句人话
# ============================================================

FIELD_LABELS: Dict[str, str] = {
    # 品牌
    "app_name": "软件名称",
    "app_name_en": "英文名",
    "company": "出品方",
    "logo_text": "图标缺省字",
    "logo_path": "图标文件",
    # 文案
    "org_type": "这是什么单位",
    "term_overrides": "称谓覆盖（JSON）",
    "event_name": "活动名称",
    "event_subtitle": "活动副标题",
    "stage_placeholder": "大屏空闲时显示",
    "text_draw": "抽奖按钮文字",
    "text_draw_batch": "多人抽按钮文字",
    "text_round_full": "本轮抽完提示",
    "text_manual_stop": "喊停提示",
    "text_hint_space": "空格提示",
    "text_no_eligible": "没有可抽的人",
    "text_prize_empty": "奖项已抽完",
    "text_void_note": "作废说明（常驻）",
    "text_stage_idle": "舞台待机文字",
    "text_fullscreen_exit": "全屏退出提示",
    # 动画
    "roll_ms": "滚动总时长（毫秒）",
    "tick_ms": "换字间隔（毫秒）",
    "decay": "越接近落定越慢",
    "manual_stop": "两段式：喊停才落定",
    "reveal": "落定方式",
    "reveal_ms": "落定动画时长",
    "confetti": "落定撒彩带",
    "confetti_count": "彩带数量",
    "particles": "背景粒子",
    "auto_next_ms": "自动接下一个（0 为手动）",
    "shake_on_reveal": "落定时轻微抖动",
    # 舞台
    "theme": "舞台配色",
    "bg_override": "自定义背景色",
    "fg_override": "自定义文字色",
    "font_scale": "姓名字号倍率",
    "letter_spacing_em": "字间距（em）",
    "align": "对齐方式",
    "show_event": "显示活动名",
    "show_prize": "显示奖项名",
    "show_meta": "显示编号/单位/时间",
    "show_round": "显示本轮已开",
    "show_stats": "显示在场/已中",
    "show_seed": "显示随机种子",
    "show_hint": "显示快捷键提示",
    "clock_show": "显示数字时钟",
    "clock_24h": "24 小时制",
    "clock_seconds": "显示秒",
    "clock_pos": "时钟位置",
    # 规则
    "mode": "抽奖方式",
    "batch_count": "每次抽出人数",
    "allow_repeat_winners": "允许重复中奖",
    "max_win_per_person": "每人最多中几次",
    "quota": "名额分配",
    "quota_per_group": "每组保底人数",
    "confirm_before_draw": "抽取前二次确认",
    "block_on_empty": "候选不足时拦住",
    "seed_visible": "允许查看种子",
    # 名单
    "show_code": "显示编号列",
    "show_g1": "显示一级分组",
    "show_g2": "显示二级分组",
    "show_avatar": "显示头像",
    "mask_phone": "手机号脱敏",
    "rows_per_page": "每页行数",
    "default_sort": "默认排序",
    # 导入导出
    "encoding": "文件编码",
    "col_name": "姓名列头",
    "col_g1": "一级分组列头",
    "col_g2": "二级分组列头",
    "col_code": "编号列头",
    "skip_duplicates": "跳过重复行",
    "trim_whitespace": "去掉首尾空格",
    "format": "导出格式",
    "include_voided": "含作废记录",
    "include_sensitive": "含手机号等敏感字段",
    "open_after_export": "导出后打开文件",
    # 音效
    "enabled": "启用音效",
    "volume": "音量",
    "loop_rolling": "滚动音循环播放",
    "sound_start": "开始抽奖音",
    "sound_rolling": "滚动音",
    "sound_winner": "中奖音",
    "sound_applause": "掌声",
    "mute_on_fullscreen": "全屏时静音",
    # 窗口
    "esc_exit_fullscreen": "ESC 可退出全屏",
    "space_draws": "空格键抽奖",
    "fullscreen_hotkey": "全屏快捷键",
    "high_contrast": "高对比模式",
    "min_font_px": "最小字号",
    "remember_geometry": "记住窗口位置",
    "always_on_top": "窗口置顶",
}

ENUM_LABELS: Dict[str, Dict[str, str]] = {
    "org_type": {
        "company": "企业 / 公司", "school": "学校 / 班级", "gov": "机关 / 事业单位",
        "hospital": "医院 / 科室", "community": "社区 / 协会", "store": "门店 / 团队",
    },
    "theme": {"deep": "深红", "ink": "深墨", "paper": "米白", "white": "白"},
    "reveal": {"none": "直接出现", "fade": "淡入", "pop": "弹出", "slide": "滑入"},
    "align": {"center": "居中", "left": "靠左"},
    "clock_pos": {"tr": "右上", "tl": "左上", "br": "右下", "bl": "左下"},
    "mode": {"random": "纯随机", "weighted": "按权重", "sequential": "按顺序"},
    "quota": {"none": "不限制", "even": "按组均分", "manual": "手动指定"},
    "default_sort": {"name": "按姓名", "g1": "按一级分组", "g2": "按二级分组", "code": "按编号", "random": "随机"},
    "encoding": {"utf-8-sig": "UTF-8（带 BOM）", "utf-8": "UTF-8", "gbk": "GBK（老 Excel）"},
    "format": {"xlsx": "Excel", "csv": "CSV"},
}

_NARROW_FIELDS: set[str] = {"fullscreen_hotkey", "logo_text"}

SECTIONS: List[tuple[str, str, str]] = [    ("brand", "品牌", "软件叫什么、谁出的、左上角那个图标"),
    ("wording", "文案与称谓", "屏幕上出现的每一句话"),
    ("animation", "动画", "手感，全部可按毫秒调"),
    ("stage", "舞台", "颜色、字号、露什么"),
    ("draw", "抽奖规则", "怎么抽、抽几个、能不能重复"),
    ("data", "名单显示", "表格里露哪几列"),
    ("importer", "导入", "列头、编码、重复行"),
    ("exporter", "导出", "格式、范围、敏感字段"),
    ("audio", "音效", "开关、音量、文件"),
    ("window", "窗口", "快捷键、置顶、无障碍"),
]


# ============================================================
# 类型 → 控件
# ============================================================

def _numeric_bounds(field) -> tuple[Optional[float], Optional[float]]:
    lo = hi = None
    for m in field.metadata:
        if isinstance(m, at.Ge):
            lo = m.ge
        elif isinstance(m, at.Le):
            hi = m.le
    return lo, hi


def _max_len(field) -> Optional[int]:
    for m in field.metadata:
        if isinstance(m, at.MaxLen):
            return m.max_length
    return None


def _is_optional(ann) -> bool:
    return get_origin(ann) is types.UnionType or str(get_origin(ann)) == "typing.Union"


class SettingsDialog(QDialog):
    """改设置的地方。改完点保存才落盘，中途可以取消。"""

    changed = Signal()          # 任何一项变化，用于实时预览
    saved = Signal()

    def __init__(self, settings: Settings, repo=None, parent=None):
        super().__init__(parent)
        self._settings = settings
        self._repo = repo
        self._widgets: Dict[str, Any] = {}

        self.setWindowTitle("设置")
        self.setModal(True)
        self.resize(920, 700)
        self.setMinimumSize(820, 600)

        self._build()

    # ---------- 骨架 ----------
    def _build(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        self._nav = QListWidget()
        self._nav.setFixedWidth(190)
        self._nav.setObjectName("settingsNav")
        self._nav.setFrameShape(QFrame.Shape.NoFrame)
        self._nav.setSpacing(0)

        self._stack = QStackedWidget()

        for key, title, sub in SECTIONS:
            it = QListWidgetItem(title)
            it.setSizeHint(QSize(0, 34))
            it.setData(Qt.ItemDataRole.UserRole, key)
            it.setToolTip(sub)
            self._nav.addItem(it)
            self._stack.addWidget(self._page_for(key))
        self._nav.currentRowChanged.connect(self._stack.setCurrentIndex)

        body.addWidget(self._nav)
        body.addWidget(self._stack, 1)
        root.addLayout(body, 1)

        root.addWidget(self._footer())

        self._nav.setCurrentRow(0)
        self._apply_style()

    def _footer(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("settingsFooter")
        bar.setFixedHeight(58)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(16, 0, 16, 0)
        lay.setSpacing(10)

        preset_box = QComboBox()
        preset_box.setObjectName("settingsPreset")
        preset_box.setFixedWidth(126)
        for label, key in (
            ("年会大屏", "annual"),
            ("门店促销", "store"),
            ("直播带货", "live"),
            ("会议颁奖", "meet"),
        ):
            preset_box.addItem(label, key)
        lay.addWidget(preset_box)

        preset = QPushButton("套用预设")
        preset.setObjectName("settingsGhost")
        preset.clicked.connect(lambda: self._apply_preset(preset_box.currentData()))
        lay.addWidget(preset)

        lay.addStretch(1)

        # 中间这行不抢位置：出品方和版本号，用户想核对的时候一眼能找到
        from app import __version__
        from . import brand

        meta = QLabel(f"{brand.company()} · v{__version__}")
        meta.setObjectName("settingsMeta")
        lay.addWidget(meta)
        lay.addStretch(1)

        reset = QPushButton("恢复默认")
        reset.setObjectName("settingsGhost")
        reset.clicked.connect(self._reset)
        lay.addWidget(reset)

        cancel = QPushButton("取消")
        cancel.setObjectName("settingsGhost")
        cancel.clicked.connect(self.reject)
        lay.addWidget(cancel)

        ok = QPushButton("保存")
        ok.setObjectName("settingsPrimary")
        ok.setDefault(True)
        ok.clicked.connect(self._save)
        lay.addWidget(ok)
        return bar

    # ---------- 每一组 ----------
    def _page_for(self, key: str) -> QWidget:
        model = getattr(self._settings, key)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        inner = QWidget()
        form = QFormLayout(inner)
        form.setContentsMargins(26, 14, 26, 24)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(8)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)

        title = QLabel(next(t for k, t, _ in SECTIONS if k == key))
        title.setObjectName("settingsSectionTitle")
        form.addRow(title)

        hint = QLabel(next(s for k, _, s in SECTIONS if k == key))
        hint.setObjectName("settingsSectionHint")
        form.addRow(hint)
        form.addRow(_spacer(10))

        for fname, field in model.model_fields.items():
            if fname == "term_overrides":
                continue                      # 单独做成一行按钮
            widget = self._widget_for(key, fname, field, getattr(model, fname))
            if widget is None:
                continue
            self._widgets[f"{key}.{fname}"] = widget
            if not isinstance(widget, QCheckBox):
                widget.setMinimumWidth(200)
            if isinstance(widget, (QSpinBox, QDoubleSpinBox)):
                widget.setMaximumWidth(240)
            elif isinstance(widget, QComboBox):
                widget.setMaximumWidth(240)
            elif fname in _NARROW_FIELDS:
                widget.setMaximumWidth(240)
            label = QLabel(FIELD_LABELS.get(fname, fname))
            label.setObjectName("settingsLabel")
            label.setFixedWidth(150)
            label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            if field.description:
                label.setToolTip(field.description)
            form.addRow(label, widget)

        if key == "wording":
            form.addRow(QLabel("称谓覆盖"), self._override_row())

        scroll.setWidget(inner)
        return scroll

    def _override_row(self) -> QWidget:
        box = QWidget()
        lay = QHBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)

        info = QLabel(self._term_summary())
        info.setObjectName("settingsHint")
        lay.addWidget(info, 1)

        clear = QPushButton("清除覆盖")
        clear.setObjectName("settingsGhost")
        clear.clicked.connect(self._clear_overrides)
        lay.addWidget(clear)
        return box

    def _term_summary(self) -> str:
        t = self._settings.wording.terminology()
        return f"{t.g1} / {t.g2} / {t.code} / {t.member} / {t.present} / {t.won}"

    # ---------- 控件工厂 ----------
    def _widget_for(self, section: str, fname: str, field, value) -> Optional[QWidget]:
        ann = field.annotation
        lo, hi = _numeric_bounds(field)

        # 可选字符串（文件路径、颜色）
        if _is_optional(ann):
            args = [a for a in get_args(ann) if a is not type(None)]
            if args and args[0] is str:
                if fname.startswith("sound_"):
                    return self._sound_row(section, fname, value)
                if fname == "logo_path":
                    return self._logo_row(section, fname, value)
                if "color" in fname or fname.endswith("override"):
                    return self._color_picker(section, fname, value)
                return self._line(section, fname, value, _max_len(field))

        if get_origin(ann) is not None and str(get_origin(ann)) == "typing.Literal":
            choices = list(get_args(ann))
            return self._combo(section, fname, value, choices, ENUM_LABELS.get(fname, {}))

        if isinstance(ann, type) and issubclass(ann, Enum):
            return self._combo(section, fname, value, list(ann),
                               ENUM_LABELS.get(fname, {}))

        if ann is bool:
            return self._check(section, fname, value)
        if ann is int:
            return self._spin(section, fname, value, lo, hi)
        if ann is float:
            return self._dspin(section, fname, value, lo, hi)
        if ann is str:
            return self._line(section, fname, value, _max_len(field))
        return None

    def _check(self, section, fname, value):
        cb = QCheckBox()
        cb.setChecked(bool(value))
        cb.toggled.connect(lambda v, s=section, f=fname: self._set(s, f, v))
        return cb

    def _spin(self, section, fname, value, lo, hi):
        sb = QSpinBox()
        sb.setRange(int(lo) if lo is not None else -2_000_000_000,
                    int(hi) if hi is not None else 2_000_000_000)
        sb.setValue(int(value))
        sb.setKeyboardTracking(False)
        sb.valueChanged.connect(lambda v, s=section, f=fname: self._set(s, f, int(v)))
        return sb

    def _dspin(self, section, fname, value, lo, hi):
        sb = QDoubleSpinBox()
        sb.setDecimals(2)
        sb.setSingleStep(0.05)
        sb.setRange(float(lo) if lo is not None else -1e6,
                    float(hi) if hi is not None else 1e6)
        sb.setValue(float(value))
        sb.valueChanged.connect(lambda v, s=section, f=fname: self._set(s, f, round(float(v), 2)))
        return sb

    def _line(self, section, fname, value, maxlen):
        le = QLineEdit("" if value is None else str(value))
        if maxlen:
            le.setMaxLength(maxlen)
        le.textChanged.connect(
            lambda t, s=section, f=fname: self._set(s, f, (t or None) if fname in ("roll_sound", "win_sound") else t))
        return le

    def _combo(self, section, fname, value, choices, labels):
        cb = QComboBox()
        for c in choices:
            raw = c.value if isinstance(c, Enum) else c
            cb.addItem(labels.get(str(raw), str(raw)), raw)
        idx = cb.findData(value.value if isinstance(value, Enum) else value)
        if idx >= 0:
            cb.setCurrentIndex(idx)
        cb.currentIndexChanged.connect(
            lambda i, s=section, f=fname, w=cb: self._set(s, f, w.itemData(i)))
        return cb

    def _color_picker(self, section, fname, value):
        btn = QPushButton(value or "跟随主题")
        btn.setObjectName("settingsGhost")
        btn.setMinimumWidth(140)

        def pick():
            c = QColorDialog.getColor(QColor(value or "#6E1015"), self, "选择颜色")
            if c.isValid():
                hexv = c.name().upper()
                btn.setText(hexv)
                self._set(section, fname, hexv)

        def clear():
            btn.setText("跟随主题")
            self._set(section, fname, None)

        menu = QPushButton("清除")
        menu.setObjectName("settingsGhost")
        menu.setFixedWidth(72)
        menu.clicked.connect(clear)

        box = QWidget()
        box.setMaximumWidth(240)
        lay = QHBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        btn.clicked.connect(pick)
        lay.addWidget(btn)
        lay.addWidget(menu)
        return box

    def _logo_row(self, section: str, fname: str, value):
        """图标一行：缩略预览 + 文件名 + 换图 / 恢复内置。

        图标是存在设置里的路径，不是嵌进配置的图，所以 U 盘拷过去以后
        程序还认得自己——路径失效就自动退回内置的那张。
        """
        from pathlib import Path
        from PySide6.QtWidgets import QFileDialog

        box = QWidget()
        box.setMaximumWidth(430)
        lay = QHBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)

        thumb = QLabel()
        thumb.setObjectName("settingsLogoThumb")
        thumb.setFixedSize(40, 40)
        thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)

        shown = QLabel(self._logo_caption(value))
        shown.setObjectName("settingsHint")
        shown.setMinimumWidth(80)
        shown.setToolTip(value or "内置图标")

        def paint(path) -> None:
            """缩略图跟当前设置走：选了图显示图，恢复内置显示内置图。

            logo_pixmap 自己会回落内置那张，所以这里不用判断路径。
            """
            from . import brand

            pix = brand.logo_pixmap(40)
            if pix is not None:
                thumb.setText("")
                thumb.setPixmap(pix)
            else:
                thumb.clear()
                thumb.setText(brand.logo_text())
            if path and Path(path).is_file():
                shown.setText(Path(path).name)
                shown.setToolTip(path)
            else:
                shown.setText("内置图标")
                shown.setToolTip("内置图标（随软件分发）")

        def pick() -> None:
            path, _ = QFileDialog.getOpenFileName(
                self, "选择图标", "",
                "图片 (*.png *.ico *.svg *.jpg);;所有文件 (*)",
            )
            if not path:
                return
            self._set(section, fname, path)
            paint(path)

        def restore() -> None:
            self._set(section, fname, None)
            paint(None)

        btn_pick = QPushButton("换图")
        btn_pick.setObjectName("settingsGhost")
        btn_pick.setFixedWidth(64)
        btn_pick.clicked.connect(pick)
        btn_reset = QPushButton("内置")
        btn_reset.setObjectName("settingsGhost")
        btn_reset.setFixedWidth(58)
        btn_reset.clicked.connect(restore)

        lay.addWidget(thumb)
        lay.addWidget(shown, 1)
        lay.addWidget(btn_pick)
        lay.addWidget(btn_reset)
        paint(value)
        return box

    @staticmethod
    def _logo_caption(value) -> str:
        from pathlib import Path
        return Path(value).name if value else "内置图标"

    def _sound_row(self, section: str, fname: str, value):
        """音效一行：显示当前文件名 + 选择 / 试听 / 恢复内置。"""
        from pathlib import Path
        from PySide6.QtWidgets import QFileDialog

        from app.services.audio import get_audio_manager

        name = fname[len("sound_"):]
        box = QWidget()
        box.setMaximumWidth(430)
        lay = QHBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        shown = QLabel(self._sound_caption(value))
        shown.setObjectName("settingsHint")
        shown.setFixedWidth(110)
        shown.setToolTip(value or "内置音效")

        def set_value(v) -> None:
            shown.setText(self._sound_caption(v))
            shown.setToolTip(v or "内置音效")

        def pick() -> None:
            path, _ = QFileDialog.getOpenFileName(
                self, "选择音频", "",
                "音频 (*.wav *.mp3 *.ogg *.flac);;所有文件 (*)",
            )
            if not path:
                return
            set_value(path)
            self._set(section, fname, path)
            self._preview_sound(name, path)

        def preview() -> None:
            self._preview_sound(name, getattr(getattr(self._settings, section), fname))

        def restore() -> None:
            set_value(None)
            self._set(section, fname, None)

        btn_pick = QPushButton("选择音频")
        btn_pick.setObjectName("settingsGhost")
        btn_pick.clicked.connect(pick)
        btn_play = QPushButton("试听")
        btn_play.setObjectName("settingsGhost")
        btn_play.setFixedWidth(58)
        btn_play.clicked.connect(preview)
        btn_reset = QPushButton("内置")
        btn_reset.setObjectName("settingsGhost")
        btn_reset.setFixedWidth(58)
        btn_reset.clicked.connect(restore)

        lay.addWidget(shown)
        lay.addWidget(btn_pick)
        lay.addWidget(btn_play)
        lay.addWidget(btn_reset)
        lay.addStretch(1)
        box.set_value = set_value  # type: ignore[attr-defined]
        return box

    @staticmethod
    def _sound_caption(value) -> str:
        """只留能认出来的部分，长文件名按中段省略。"""
        from pathlib import Path
        if not value:
            return "内置音效"
        name = Path(str(value)).name
        if len(name) <= 16:
            return name
        return f"{name[:8]}…{name[-5:]}"

    def _preview_sound(self, name: str, path) -> None:
        """按当前还没保存的设置试听一次。"""
        from app.services.audio import configure_from_settings, get_audio_manager

        audio = get_audio_manager()
        overrides = self._settings.audio.overrides()
        overrides[name] = path
        audio.configure(
            enabled=True,
            volume=self._settings.audio.volume / 100.0,
            overrides=overrides,
            loop_rolling=False,
        )
        ok = audio.preview(name)
        if not ok:
            dialogs.info(
                self, "试听",
                "这一声没能播放：文件不存在、格式不支持，或者这台机器没有音频输出。",
            )
    def _set(self, section: str, fname: str, value) -> None:
        sub = getattr(self._settings, section)
        setattr(sub, fname, value)
        if section == "wording" and fname == "org_type":
            # 换机构后称谓变了，刷新摘要
            for w in self.findChildren(QLabel):
                if w.objectName() == "settingsHint" and "/" in w.text():
                    w.setText(self._term_summary())
        self.changed.emit()

    def _clear_overrides(self) -> None:
        self._settings.wording.term_overrides = {}
        for w in self.findChildren(QLabel):
            if w.objectName() == "settingsHint" and "/" in w.text():
                w.setText(self._term_summary())
        self.changed.emit()

    def _apply_preset(self, name: str) -> None:
        self._settings.apply_preset(name)
        self._rebuild_controls()
        self.changed.emit()

    def _reset(self) -> None:
        if not dialogs.confirm(
            self, "恢复默认",
            "所有设置回到出厂值，确定吗？已经保存的配置会被覆盖。",
            ok="恢复默认",
        ):
            return
        fresh = Settings()
        self._settings.__dict__.update(fresh.__dict__)
        self._rebuild_controls()
        self.changed.emit()

    def _rebuild_controls(self) -> None:
        """把内存里的值刷回控件，不重建窗口。"""
        for key, _title, _sub in SECTIONS:
            model = getattr(self._settings, key)
            for fname in model.model_fields:
                w = self._widgets.get(f"{key}.{fname}")
                if w is None:
                    continue
                v = getattr(model, fname)
                if isinstance(w, QCheckBox):
                    w.blockSignals(True); w.setChecked(bool(v)); w.blockSignals(False)
                elif isinstance(w, QSpinBox):
                    w.blockSignals(True); w.setValue(int(v)); w.blockSignals(False)
                elif isinstance(w, QDoubleSpinBox):
                    w.blockSignals(True); w.setValue(float(v)); w.blockSignals(False)
                elif isinstance(w, QLineEdit):
                    w.blockSignals(True); w.setText("" if v is None else str(v)); w.blockSignals(False)
                elif isinstance(w, QComboBox):
                    i = w.findData(v.value if isinstance(v, Enum) else v)
                    if i >= 0:
                        w.blockSignals(True); w.setCurrentIndex(i); w.blockSignals(False)
                elif callable(getattr(w, "set_value", None)):
                    w.set_value(v)

    def _save(self) -> None:
        if self._repo is not None:
            try:
                self._settings.save(self._repo)
            except Exception as e:
                dialogs.warn(self, "保存失败", f"设置没写进去：\n{e}")
                return
        self.saved.emit()
        self.accept()

    # ---------- 样式 ----------
    def _apply_style(self) -> None:
        from .theme_manager import ThemeManager
        t = ThemeManager.tokens()
        self.setStyleSheet(f"""
        QDialog {{ background: {t['bg_base']}; }}
        QWidget#settingsFooter {{ background: {t['status_bg']}; border-top: 1px solid {t['line_hair']}; }}
        QListWidget#settingsNav {{
            background: {t['sidebar_a']}; border: none; border-right: 1px solid {t['line_hair']};
            padding: 12px 6px 8px 6px; font-size: 13px; color: {t['nav_text']}; outline: none;
        }}
        QListWidget#settingsNav::item {{
            min-height: 32px; max-height: 32px; border-radius: 6px;
            padding-left: 9px; border: 1px solid transparent;
        }}
        QListWidget#settingsNav::item:hover {{ color: {t['text_strong']}; }}
        QListWidget#settingsNav::item:selected {{
            background: transparent; color: {t['accent_text']}; font-weight: 600;
            border: 1px solid {t['accent']};
        }}
        QLabel#settingsSectionTitle {{
            font-size: 15px; font-weight: 600; color: {t['text_strong']};
        }}
        QLabel#settingsSectionHint {{ font-size: 11px; color: {t['text_mute']}; }}
        QLabel#settingsLabel {{ font-size: 12.5px; color: {t['text']}; }}
        QLabel#settingsHint {{ font-size: 11.5px; color: {t['text_dim']}; }}
        QLabel#settingsMeta {{ font-size: 11px; color: {t['text_mute']}; }}
        QPushButton#settingsPrimary {{
            background: {t['accent']};
            color: {t['on_accent']}; border: 1px solid {t['accent']};
            border-radius: 8px; padding: 6px 20px; font-size: 13px; font-weight: 600;
        }}
        QPushButton#settingsPrimary:hover {{
            background: {t['accent_btn_a']};
            border-color: {t['accent_hi']};
        }}
        QPushButton#settingsPrimary:focus {{ border: 1px solid {t['accent_ring']}; }}
        QPushButton#settingsGhost {{
            background: {t['btn_b']}; color: {t['btn_text']}; border: 1px solid {t['btn_line']};
            border-radius: 8px; padding: 6px 14px; font-size: 12.5px;
        }}
        QPushButton#settingsGhost:hover {{ background: {t['btn_hover_b']}; border-color: {t['line_strong']}; }}
        QPushButton#settingsGhost:focus {{ border: 1px solid {t['accent']}; }}
        QSpinBox, QDoubleSpinBox, QComboBox, QLineEdit {{
            background: {t['input']}; border: 1px solid {t['line']}; border-radius: 8px;
            padding: 5px 8px; font-size: 12.5px; min-height: 22px; color: {t['text']};
            selection-background-color: {t['accent']}; selection-color: {t['on_accent']};
        }}
        QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus, QLineEdit:focus {{
            border: 1px solid {t['accent']}; background: {t['input_focus']};
        }}
        QComboBox::drop-down {{ border: none; width: 20px; }}
        QComboBox QAbstractItemView {{
            background: {t['menu_bg']}; border: 1px solid {t['line_strong']};
            selection-background-color: {t['nav_sel_a']}; selection-color: {t['nav_sel_text']}; outline: none;
        }}
        QCheckBox {{ font-size: 12.5px; color: {t['text']}; spacing: 6px; }}
        QCheckBox:focus {{ color: {t['accent_text']}; }}
        QScrollArea {{ background: {t['bg_base']}; border: none; }}
        QLabel#settingsLogoThumb {{
            background: {t['accent']}; color: {t['on_accent']};
            border: 1px solid {t['accent_ring']}; border-radius: 8px;
            font-size: 16px; font-weight: 700;
        }}
        """)


def _spacer(h: int) -> QWidget:
    w = QWidget()
    w.setFixedHeight(h)
    return w
