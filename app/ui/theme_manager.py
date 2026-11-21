"""主题：暗黑、明亮，加三套传统色。

每个主题就是一组颜色 token。样式表 `base.qss` 只有结构、没有颜色，
apply() 把 token 注入进去，再配一份完整的 QPalette。
原生控件（下拉箭头、数字框按钮、复选框、占位符、选中文字）靠 palette，
其余靠 QSS —— 两边必须同源，否则暗色皮肤上会出现白底的零件。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication, QStyleFactory


THEMES_DIR = Path(__file__).parent / "themes"

# 品牌红在暗底上要提亮成文字色，在亮底上要压深，否则小字都糊
ACCENT = "#C0272D"
ACCENT_TEXT_DARK = "#FF7B80"
ACCENT_TEXT_LIGHT = "#B01F26"
ACCENT_CYAN = "#2DD4BF"


def _tokens(**kw) -> Dict[str, str]:
    """把一组核心色铺开成样式表要用的全部 token。

    派生关系是刻意固定的：按钮＝面板色上下压一档，表头＝面板色再压一档，
    卡片顶边＝线色提亮。这样加一套新主题只要给 20 来个基色。
    """
    t = dict(kw)
    t.setdefault("on_accent", "#FFFFFF")
    t.setdefault("icon_check", "check.svg")
    # 侧栏悬停底色：跟选中的同一色相，只是更淡。悬停用另一个色相（比如青色）
    # 会让红底主题的菜单看着脏，所以按主题各自给。
    t.setdefault("nav_hover", t.get("accent2_soft", "transparent"))
    # 选中项的字色：浅底主题要压深，否则白字贴在近白底上读不出来。
    # 下面五套主题各自写死了值，这里的兜底只在新增主题漏配时兜住。
    t.setdefault("nav_sel_text", t.get("text_strong", "#FFFFFF"))
    return t


# ── 1. 暗黑（默认）────────────────────────────────────────────
DARK = _tokens(
    key="xinfei", name="暗黑", on_dark=True,
    bg_base="#05070B", text="#E7ECF7", text_dim="#93A0B8",
    text_strong="#F4F7FF", text_mute="#7E8AA0",
    topbar_a="#0C1119", topbar_b="#07090E", line_hair="#1A2233",
    accent="#C0272D", accent_hi="#FF4E56", accent_deep="#8A0F15",
    accent_ring="#FF8A8E", accent_text=ACCENT_TEXT_DARK,
    accent2=ACCENT_CYAN, accent2_text=ACCENT_CYAN,
    accent2_soft="rgba(45, 212, 191, 7%)",
    accent2_soft2="rgba(45, 212, 191, 14%)",
    accent2_line="rgba(45, 212, 191, 28%)",
    input="#080C14", input_focus="#0B1119", line="#232D40", line_strong="#2C3548",
    sidebar_a="#090C13", sidebar_b="#04060A", nav_text="#A9B5C9",
    nav_sel_a="rgba(229, 72, 77, 13%)", nav_sel_b="rgba(229, 72, 77, 4%)",
    nav_sel_c="rgba(229, 72, 77, 0%)", nav_hover="rgba(229, 72, 77, 6%)",
    nav_sel_text="#F4F7FF",
    btn_a="#141C2B", btn_b="#0D131F", btn_text="#DDE4F0",
    btn_line="#232D40", btn_line_top="#303C55",
    btn_hover_a="#1C2637", btn_hover_b="#131B29",
    btn_press="#080C14", btn_disabled="#0A0E15",
    accent_btn_a="#C62B33", accent_btn_b="#8A0F15", accent_btn_press="#6A0A10",
    spin_btn="#0E1522", menu_bg="#0B1119", tap_line="#37455F",
    table_bg="#080C14", table_alt="#0B1019", table_grid="#161E2E",
    sel_bg="#16233A", sel_text="#FFFFFF",
    thead_a="#121A28", thead_b="#0C1220", thead_text="#A6B2C8",
    card_line="#1D2537", card_line_top="#2E3C58", card_line_hover="#3A4A6B",
    panel_mid="#0B1018", panel_a="#18222F", panel_b="#111A28", panel_c="#0C1320",
    preview_a="#8E1A21", preview_b="#741116", preview_c="#3E070A",
    gold="#FFC85C", progress_bg="#0B1019", scroll="#1D2638", status_bg="#06080D",
    accent_off="#1A0D10", accent_off_text="#7A5A5D",
    stage_fallback="#6E1015", stage_btn="#8E1F26",
    stage_btn_line="#B04A50", stage_btn_hover="#A8303A",
)

# ── 2. 明亮 ──────────────────────────────────────────────────
LIGHT = _tokens(
    key="light", name="明亮", on_dark=False,
    bg_base="#F2F4F7", text="#1B1F27", text_dim="#5A6272",
    text_strong="#10131A", text_mute="#6E7686",
    topbar_a="#FFFFFF", topbar_b="#F4F6F9", line_hair="#E3E6EC",
    accent="#C0272D", accent_hi="#E5484D", accent_deep="#8E1218",
    accent_ring="#F0A9AC", accent_text=ACCENT_TEXT_LIGHT,
    accent2="#0E8C7F", accent2_text="#0B6F65",
    accent2_soft="rgba(14, 140, 127, 7%)",
    accent2_soft2="rgba(14, 140, 127, 13%)",
    accent2_line="rgba(14, 140, 127, 30%)",
    input="#FFFFFF", input_focus="#FFFFFF", line="#D2D7E0", line_strong="#B4BBC8",
    sidebar_a="#FFFFFF", sidebar_b="#F7F8FA", nav_text="#4C5364",
    nav_sel_a="rgba(192, 39, 45, 12%)", nav_sel_b="rgba(192, 39, 45, 4%)",
    nav_sel_c="rgba(192, 39, 45, 0%)", nav_hover="rgba(192, 39, 45, 7%)",
    nav_sel_text="#8E1218",
    btn_a="#FFFFFF", btn_b="#F2F4F7", btn_text="#2A2F3A",
    btn_line="#DDE1E8", btn_line_top="#FFFFFF",
    btn_hover_a="#FFFFFF", btn_hover_b="#EDF1F6",
    btn_press="#E4E8EF", btn_disabled="#EDEFF3",
    accent_btn_a="#C93036", accent_btn_b="#96161C", accent_btn_press="#7C1016",
    spin_btn="#F5F7FA", menu_bg="#FFFFFF", tap_line="#A8AFBC",
    icon_check="check-dark.svg",
    table_bg="#FFFFFF", table_alt="#F6F8FA", table_grid="#DEE3EA",
    sel_bg="#EAEDF2", sel_text="#14171E",
    thead_a="#F3F5F8", thead_b="#E8ECF2", thead_text="#3C4453",
    card_line="#D3D9E3", card_line_top="#FFFFFF", card_line_hover="#B7BFCB",
    panel_mid="#FFFFFF", panel_a="#FFFFFF", panel_b="#FBFCFD", panel_c="#F4F6F9",
    preview_a="#8E1A21", preview_b="#741116", preview_c="#4E0A0E",
    gold="#B4801F", progress_bg="#E4E8EF", scroll="#C9CFDA", status_bg="#FFFFFF",
    accent_off="#F3E9E9", accent_off_text="#B08C8C",
    stage_fallback="#6E1015", stage_btn="#8E1F26",
    stage_btn_line="#B04A50", stage_btn_hover="#A8303A",
)

# ── 3. 朱砂（深红底 + 金）────────────────────────────────────
CINNABAR = _tokens(
    key="cinnabar", name="朱砂", on_dark=True,
    bg_base="#2A0C0E", text="#F7E9DF", text_dim="#DFC0B4",
    text_strong="#FFF6EE", text_mute="#BC9C92",
    topbar_a="#3A1416", topbar_b="#260A0C", line_hair="#55262A",
    accent="#E8B04B", accent_hi="#FFD27A", accent_deep="#A87A22",
    accent_ring="#FFE2A8", accent_text="#FFD27A", on_accent="#2A0C0E",
    accent2="#6FD3C2", accent2_text="#92E3D4",
    accent2_soft="rgba(111, 211, 194, 8%)",
    accent2_soft2="rgba(111, 211, 194, 16%)",
    accent2_line="rgba(111, 211, 194, 30%)",
    input="#331113", input_focus="#3A1618", line="#5A2C30", line_strong="#6E3A3E",
    sidebar_a="#331114", sidebar_b="#1F0709", nav_text="#E8CDC4",
    nav_sel_a="rgba(232, 176, 75, 16%)", nav_sel_b="rgba(232, 176, 75, 5%)",
    nav_sel_c="rgba(232, 176, 75, 0%)", nav_hover="rgba(232, 176, 75, 8%)",
    nav_sel_text="#FFF6EE",
    btn_a="#43191C", btn_b="#341113", btn_text="#F7E9DF",
    btn_line="#5A2C30", btn_line_top="#74403F",
    btn_hover_a="#522226", btn_hover_b="#3C1517",
    btn_press="#2A0C0E", btn_disabled="#2C1013",
    accent_btn_a="#F0BB58", accent_btn_b="#C08C2A", accent_btn_press="#A87A22",
    spin_btn="#3A1618", menu_bg="#331113", tap_line="#7A464A",
    icon_check="check-dark.svg",
    table_bg="#2E0F11", table_alt="#361517", table_grid="#4A2024",
    sel_bg="#5C2A2A", sel_text="#FFF6EE",
    thead_a="#43201F", thead_b="#33120F", thead_text="#E0BFB2",
    card_line="#55282A", card_line_top="#7A3E3C", card_line_hover="#93524C",
    panel_mid="#351315", panel_a="#4A1C1E", panel_b="#3C1416", panel_c="#2C0E10",
    preview_a="#8E1A21", preview_b="#6A1218", preview_c="#3A0A0E",
    gold="#FFD27A", progress_bg="#331113", scroll="#5A2C30", status_bg="#260A0C",
    accent_off="#3A2020", accent_off_text="#9C8070",
    stage_fallback="#6E1015", stage_btn="#8E1F26",
    stage_btn_line="#B04A50", stage_btn_hover="#A8303A",
)

# ── 4. 青瓷（浅青灰底 + 青瓷绿，朱红做信号）────────────────────
CELADON = _tokens(
    key="celadon", name="青瓷", on_dark=False,
    bg_base="#E8EFEA", text="#1B2B24", text_dim="#4C5E55",
    text_strong="#0F1E18", text_mute="#7D8E85",
    topbar_a="#FBFDFB", topbar_b="#ECF2EE", line_hair="#D5E0D9",
    accent="#2E7D6B", accent_hi="#46A08B", accent_deep="#1F5D4F",
    accent_ring="#8CCBBE", accent_text="#23675A",
    accent2="#B5462F", accent2_text="#9C3A26",
    accent2_soft="rgba(181, 70, 47, 7%)",
    accent2_soft2="rgba(181, 70, 47, 13%)",
    accent2_line="rgba(181, 70, 47, 28%)",
    input="#FFFFFF", input_focus="#FFFFFF", line="#CAD8D1", line_strong="#ADBFB6",
    sidebar_a="#F9FCFA", sidebar_b="#E4EDE7", nav_text="#3E5049",
    nav_sel_a="rgba(46, 125, 107, 14%)", nav_sel_b="rgba(46, 125, 107, 5%)",
    nav_sel_c="rgba(46, 125, 107, 0%)", nav_hover="rgba(46, 125, 107, 7%)",
    nav_sel_text="#1F5D4F",
    btn_a="#FFFFFF", btn_b="#EFF5F1", btn_text="#21332C",
    btn_line="#CAD8D1", btn_line_top="#FFFFFF",
    btn_hover_a="#FFFFFF", btn_hover_b="#E4EDE7",
    btn_press="#DAE6DE", btn_disabled="#E9EFEB",
    accent_btn_a="#35907B", accent_btn_b="#235F52", accent_btn_press="#1B4C41",
    spin_btn="#F2F7F4", menu_bg="#FFFFFF", tap_line="#96A9A0",
    icon_check="check-dark.svg",
    table_bg="#FFFFFF", table_alt="#F6FAF7", table_grid="#DEE9E2",
    sel_bg="#E1EFE8", sel_text="#10241C",
    thead_a="#F3F8F5", thead_b="#E8F0EB", thead_text="#3E5049",
    card_line="#D6E2DA", card_line_top="#FFFFFF", card_line_hover="#B9CCC2",
    panel_mid="#FFFFFF", panel_a="#FFFFFF", panel_b="#F7FBF8", panel_c="#EEF5F1",
    preview_a="#2E7D6B", preview_b="#1F5D4F", preview_c="#12403A",
    gold="#A97C2F", progress_bg="#EAF1EC", scroll="#B9CCC2", status_bg="#F2F8F4",
    accent_off="#DDEAE3", accent_off_text="#8AA298",
    stage_fallback="#164F45", stage_btn="#1F5D4F",
    stage_btn_line="#3E7D6C", stage_btn_hover="#2A7060",
)

# ── 5. 徽墨（宣纸底 + 朱印红 + 墨青）────────────────────────
INK = _tokens(
    key="ink", name="徽墨", on_dark=False,
    bg_base="#F2EDE3", text="#1D1A15", text_dim="#55504A",
    text_strong="#121009", text_mute="#857E73",
    topbar_a="#FBF8F1", topbar_b="#F1EBDF", line_hair="#DFD7C7",
    accent="#A62B25", accent_hi="#C94A3E", accent_deep="#7D1D18",
    accent_ring="#E0A9A2", accent_text="#8E211C",
    accent2="#3C4A56", accent2_text="#313D48",
    accent2_soft="rgba(60, 74, 86, 7%)",
    accent2_soft2="rgba(60, 74, 86, 13%)",
    accent2_line="rgba(60, 74, 86, 26%)",
    input="#FDFBF6", input_focus="#FFFDF9", line="#D6CEBE", line_strong="#BDB3A2",
    sidebar_a="#FAF6EE", sidebar_b="#F0EADD", nav_text="#454038",
    nav_sel_a="rgba(166, 43, 37, 12%)", nav_sel_b="rgba(166, 43, 37, 4%)",
    nav_sel_c="rgba(166, 43, 37, 0%)", nav_hover="rgba(166, 43, 37, 7%)",
    nav_sel_text="#7D1D18",
    btn_a="#FEFCF7", btn_b="#F4EFE5", btn_text="#2A2620",
    btn_line="#D6CEBE", btn_line_top="#FFFFFF",
    btn_hover_a="#FFFEFA", btn_hover_b="#EDE6D8",
    btn_press="#E4DCCB", btn_disabled="#F1ECE1",
    accent_btn_a="#AF332C", accent_btn_b="#871B16", accent_btn_press="#6E1310",
    spin_btn="#F7F2E8", menu_bg="#FDFBF6", tap_line="#9E9484",
    icon_check="check-dark.svg",
    table_bg="#FDFBF6", table_alt="#FAF6EC", table_grid="#E5DDCD",
    sel_bg="#EDE5D5", sel_text="#1B1813",
    thead_a="#F7F2E6", thead_b="#EFE8D8", thead_text="#4A443A",
    card_line="#DDD4C2", card_line_top="#FFFFFF", card_line_hover="#C4B9A5",
    panel_mid="#FDFBF6", panel_a="#FFFDF8", panel_b="#FAF6ED", panel_c="#F2ECDF",
    preview_a="#7D1D18", preview_b="#641712", preview_c="#3E0D0A",
    gold="#8A6A2F", progress_bg="#F0EADB", scroll="#C4B9A5", status_bg="#F7F2E6",
    accent_off="#EDE4D8", accent_off_text="#9A9082",
    stage_fallback="#5A1613", stage_btn="#7D1D18",
    stage_btn_line="#A63B33", stage_btn_hover="#92231D",
)


@dataclass(frozen=True)
class Theme:
    id: str
    name: str
    on_dark: bool
    tokens: Dict[str, str] = field(default_factory=dict)
    scene_label: str = "XINFEI LOTTERY"

    @property
    def accent(self) -> str:
        return self.tokens["accent"]

    @property
    def qss_path(self) -> Path:
        return THEMES_DIR / "base.qss"


# 默认主题。开会现场多是亮着灯的会议室、宴会厅，投屏前自己盯着看的那块屏
# 用亮色更省眼；暗色留给关灯的舞台层。
DEFAULT_THEME_ID = "light"

REGISTRY: Dict[str, Theme] = {
    t["key"]: Theme(
        id=t["key"], name=t["name"], on_dark=t["on_dark"], tokens=t,
    )
    for t in (DARK, LIGHT, CINNABAR, CELADON, INK)
}

# 旧配置里还留着 ocean / violet / ember / dark，读到时统一落到暗黑，不报错。
# default 是更早的"没选过"，按新默认走亮色。
LEGACY = {
    "ocean": "xinfei", "violet": "xinfei", "ember": "xinfei",
    "dark": "xinfei", "default": DEFAULT_THEME_ID,
}


def all_themes() -> List[Theme]:
    return [REGISTRY[k] for k in (DEFAULT_THEME_ID, "xinfei", "cinnabar", "celadon", "ink")]


def get_theme(theme_id: str) -> Theme:
    tid = LEGACY.get(theme_id, theme_id)
    return REGISTRY.get(tid, REGISTRY[DEFAULT_THEME_ID])


def palette_for(tokens: Dict[str, str]) -> QPalette:
    """给 Fusion 一套跟样式表同源的 palette。

    QSS 管得了自己画的控件，管不了原生绘制的部分：
    下拉箭头、数字框上下按钮、复选框的勾、选中文字、占位符颜色。
    不设 palette 这些就会保持浅色默认，深色皮肤上直接破功。
    """
    pal = QPalette()
    roles = {
        QPalette.ColorRole.Window: tokens["bg_base"],
        QPalette.ColorRole.WindowText: tokens["text"],
        QPalette.ColorRole.Base: tokens["input"],
        QPalette.ColorRole.AlternateBase: tokens["table_alt"],
        QPalette.ColorRole.Text: tokens["text"],
        QPalette.ColorRole.Button: tokens["btn_b"],
        QPalette.ColorRole.ButtonText: tokens["btn_text"],
        QPalette.ColorRole.BrightText: "#FFFFFF",
        QPalette.ColorRole.Highlight: tokens["accent"],
        QPalette.ColorRole.HighlightedText: tokens["on_accent"],
        QPalette.ColorRole.ToolTipBase: tokens["menu_bg"],
        QPalette.ColorRole.ToolTipText: tokens["text"],
        QPalette.ColorRole.PlaceholderText: tokens["text_dim"],
        QPalette.ColorRole.Link: tokens["accent_text"],
        QPalette.ColorRole.Mid: tokens["line"],
        QPalette.ColorRole.Dark: tokens["line"],
        QPalette.ColorRole.Light: tokens["line_strong"],
        QPalette.ColorRole.Shadow: tokens["line_hair"],
        QPalette.ColorRole.Midlight: tokens["line_strong"],
    }
    for role, color in roles.items():
        pal.setColor(role, QColor(color))

    # 禁用态单独给一组，否则灰字会在底上糊成一片
    for group in (QPalette.ColorGroup.Disabled, QPalette.ColorGroup.Inactive):
        pal.setColor(group, QPalette.ColorRole.WindowText, QColor(tokens["text_mute"]))
        pal.setColor(group, QPalette.ColorRole.Text, QColor(tokens["text_mute"]))
        pal.setColor(group, QPalette.ColorRole.ButtonText, QColor(tokens["text_mute"]))
        pal.setColor(group, QPalette.ColorRole.Base, QColor(tokens["input"]))
        pal.setColor(group, QPalette.ColorRole.Window, QColor(tokens["bg_base"]))
    return pal


class ThemeManager:
    """应用级单例，记录当前主题。"""

    _current_id: str = DEFAULT_THEME_ID

    @classmethod
    def current(cls) -> Theme:
        return get_theme(cls._current_id)

    @classmethod
    def current_id(cls) -> str:
        return cls._current_id

    @classmethod
    def tokens(cls) -> Dict[str, str]:
        return cls.current().tokens

    # ---------- 记住上次选的 ----------
    @classmethod
    def _pref_path(cls) -> Path:
        return Path("data") / "ui_theme.json"

    @classmethod
    def load_preference(cls) -> str:
        """上次用哪套主题。读不到就回默认亮色，绝不因为一个配色让程序起不来。"""
        try:
            import json
            raw = json.loads(cls._pref_path().read_text(encoding="utf-8"))
            return get_theme(str(raw.get("theme", ""))).id
        except Exception:
            return cls._current_id

    @classmethod
    def save_preference(cls, theme_id: str) -> None:
        try:
            import json
            path = cls._pref_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps({"theme": get_theme(theme_id).id}, ensure_ascii=False),
                encoding="utf-8",
            )
        except Exception:
            pass

    @classmethod
    def render_qss(cls, theme: Theme) -> str:
        qss = theme.qss_path.read_text(encoding="utf-8")
        # 图标走绝对路径：url() 是相对当前工作目录解析的，打包后 cwd 不一定对
        qss = qss.replace("{{theme_dir}}", THEMES_DIR.as_posix())
        for k, v in theme.tokens.items():
            qss = qss.replace("{{" + k + "}}", str(v))
        return qss

    @classmethod
    def apply(cls, app: QApplication, theme_id: str = DEFAULT_THEME_ID) -> None:
        theme = get_theme(theme_id)
        # Fusion 是纯色方案的前提：原生样式会和 QSS 打架，
        # 复选框、数字框、表头会各画各的
        app.setStyle(QStyleFactory.create("Fusion"))
        app.setPalette(palette_for(theme.tokens))
        app.setStyleSheet(cls.render_qss(theme))
        cls._current_id = theme.id

    @classmethod
    def toggle_to(cls, app: QApplication, theme_id: str) -> None:
        if get_theme(theme_id).id == cls._current_id:
            return
        cls.apply(app, theme_id)
