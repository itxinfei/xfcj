"""主题管理器：注册 / 应用 / 切换 QSS 主题。

主题以资源目录下的 .qss 文件形式存放，每个主题一个完整样式表。
切换主题只需重新设置 QApplication 的样式表。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from PySide6.QtWidgets import QApplication


@dataclass(frozen=True)
class Theme:
    """主题描述。"""
    id: str                 # 内部 id
    name: str               # 显示名（按钮标签）
    qss_filename: str       # 相对路径（themes/xxx.qss）
    accent: str             # 强调色（用于按钮 active 状态等）
    scene_label: str         # 大屏投影时的活动主题名

    @property
    def qss_path(self) -> Path:
        return THEMES_DIR / self.qss_filename


THEMES_DIR = Path(__file__).parent / "themes"


# 注册三套现代主题
REGISTRY: Dict[str, Theme] = {
    "ocean": Theme(
        id="ocean",
        name="海洋蓝",
        qss_filename="modern_ocean.qss",
        accent="#3b82f6",
        scene_label="LUCKY DRAW",
    ),
    "violet": Theme(
        id="violet",
        name="紫罗兰",
        qss_filename="modern_violet.qss",
        accent="#8b5cf6",
        scene_label="TECH SUMMIT",
    ),
    "ember": Theme(
        id="ember",
        name="暖橙",
        qss_filename="modern_ember.qss",
        accent="#f59e0b",
        scene_label="GALA NIGHT",
    ),
}


def all_themes() -> List[Theme]:
    """按固定顺序返回所有主题。"""
    return [REGISTRY[k] for k in ("ocean", "violet", "ember")]


def get_theme(theme_id: str) -> Theme:
    """按 id 取主题，未知时回退到红金。"""
    return REGISTRY.get(theme_id, REGISTRY["ocean"])


class ThemeManager:
    """应用级单例，记录当前主题。"""

    _current_id: str = "ocean"

    @classmethod
    def current(cls) -> Theme:
        return get_theme(cls._current_id)

    @classmethod
    def current_id(cls) -> str:
        return cls._current_id

    @classmethod
    def apply(cls, app: QApplication, theme_id: str) -> None:
        """应用主题到 QApplication。"""
        theme = get_theme(theme_id)
        qss = theme.qss_path.read_text(encoding="utf-8")
        app.setStyleSheet(qss)
        cls._current_id = theme_id

    @classmethod
    def toggle_to(cls, app: QApplication, theme_id: str) -> None:
        """同 apply，但若已应用则跳过。"""
        if theme_id == cls._current_id:
            return
        cls.apply(app, theme_id)