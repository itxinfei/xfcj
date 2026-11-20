"""主题：只有一套。

之前有三套彩色主题，切来切去反而让界面显得花。现在收敛成一套纯色：
白底、灰线、近黑字，强调色只有一个深红。切主题这件事本身被删掉了，
顶栏的主题按钮组在没有第二套主题时自动隐藏。
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication, QStyleFactory


@dataclass(frozen=True)
class Theme:
    id: str
    name: str
    qss_filename: str
    accent: str
    scene_label: str

    @property
    def qss_path(self) -> Path:
        return THEMES_DIR / self.qss_filename


THEMES_DIR = Path(__file__).parent / "themes"

ACCENT = "#C0272D"

REGISTRY: Dict[str, Theme] = {
    "xinfei": Theme(
        id="xinfei",
        name="心飞",
        qss_filename="xinfei.qss",
        accent=ACCENT,
        scene_label="LUCKY DRAW",
    ),
}

# 旧配置里还留着 ocean / violet / ember，读到时统一落到唯一主题，不报错
LEGACY = {"ocean": "xinfei", "violet": "xinfei", "ember": "xinfei"}


def all_themes() -> List[Theme]:
    return [REGISTRY["xinfei"]]


def get_theme(theme_id: str) -> Theme:
    tid = LEGACY.get(theme_id, theme_id)
    return REGISTRY.get(tid, REGISTRY["xinfei"])


class ThemeManager:
    """应用级单例，记录当前主题。"""

    _current_id: str = "xinfei"

    @classmethod
    def current(cls) -> Theme:
        return get_theme(cls._current_id)

    @classmethod
    def current_id(cls) -> str:
        return cls._current_id

    @classmethod
    def apply(cls, app: QApplication, theme_id: str = "xinfei") -> None:
        theme = get_theme(theme_id)
        # Fusion 是纯色方案的前提：原生样式会和 QSS 打架，
        # 复选框、数字框、表头会各画各的
        app.setStyle(QStyleFactory.create("Fusion"))

        pal = app.palette()
        pal.setColor(QPalette.ColorRole.Highlight, QColor(theme.accent))
        pal.setColor(QPalette.ColorRole.HighlightedText, QColor("#FFFFFF"))
        app.setPalette(pal)

        qss = theme.qss_path.read_text(encoding="utf-8")
        app.setStyleSheet(qss)
        cls._current_id = theme.id

    @classmethod
    def toggle_to(cls, app: QApplication, theme_id: str) -> None:
        if get_theme(theme_id).id == cls._current_id:
            return
        cls.apply(app, theme_id)
