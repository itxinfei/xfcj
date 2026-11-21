"""主题：token 完整性、换肤、对比度、偏好持久化。

这里不测「代码跑起来了」，只测肉眼与用户能感知的结果：
样式表里有没有漏填的颜色、字在底上到底能不能看清、重启后主题还在不在。
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import pytest

from app.ui.theme_manager import (
    LEGACY,
    THEMES_DIR,
    ThemeManager,
    all_themes,
    get_theme,
    palette_for,
)

PLACEHOLDER = re.compile(r"\{\{([a-zA-Z0-9_]+)\}\}")


def _template() -> str:
    return (THEMES_DIR / "base.qss").read_text(encoding="utf-8")


def _luminance(hex_color: str) -> float:
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def _contrast(a: str, b: str) -> float:
    la, lb = _luminance(a), _luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


# ---------- 注册表 ----------
def test_five_themes_with_stable_ids():
    ids = [t.id for t in all_themes()]
    # 亮色排第一：主题下拉的首项就是默认项
    assert ids == ["light", "xinfei", "cinnabar", "celadon", "ink"]
    names = [t.name for t in all_themes()]
    assert names == ["明亮", "暗黑", "朱砂", "青瓷", "徽墨"]


def test_each_theme_is_dark_or_light_consistently():
    """on_dark 不能和底色亮度打架：标成深底的，底色必须真的暗。"""
    for t in all_themes():
        lightness = _luminance(t.tokens["bg_base"])
        if t.on_dark:
            assert lightness < 0.05, f"{t.name} 标成深底但底色太亮：{t.tokens['bg_base']}"
        else:
            assert lightness > 0.5, f"{t.name} 标成浅底但底色太暗：{t.tokens['bg_base']}"


# ---------- token 完整性 ----------
def test_template_placeholders_all_exist():
    """样式表里每一个 {{token}} 都必须有人填，漏一个就会在界面上留下字面占位符。"""
    needed = set(PLACEHOLDER.findall(_template()))
    for t in all_themes():
        missing = needed - set(t.tokens) - {"theme_dir"}
        assert not missing, f"{t.name} 缺 token：{sorted(missing)}"


def test_render_qss_leaves_no_placeholder():
    for t in all_themes():
        qss = ThemeManager.render_qss(t)
        assert "{{" not in qss and "}}" not in qss, f"{t.name} 渲染后仍有占位符"
        assert t.tokens["bg_base"] in qss
        assert "url(\"" in qss and "check" in qss


def test_icon_files_exist():
    for t in all_themes():
        icon = THEMES_DIR / t.tokens["icon_check"]
        assert icon.is_file(), f"{t.name} 的勾图标不存在：{icon}"
    for name in ("arrow-up.svg", "arrow-down.svg", "chevron-down.svg"):
        assert (THEMES_DIR / name).is_file(), name


# ---------- palette ----------
def test_palette_follows_tokens():
    from PySide6.QtGui import QPalette as P

    for t in all_themes():
        pal = palette_for(t.tokens)
        assert pal.color(P.ColorRole.Window).name().upper() == t.tokens["bg_base"].upper()
        assert pal.color(P.ColorRole.Base).name().upper() == t.tokens["input"].upper()
        assert pal.color(P.ColorRole.WindowText).name().upper() == t.tokens["text"].upper()
        assert pal.color(P.ColorRole.Highlight).name().upper() == t.tokens["accent"].upper()


# ---------- 可读性 ----------
def test_body_text_contrast_is_enough():
    """正文与次级文字在各自底色上都要过 WCAG AA。"""
    for t in all_themes():
        body = _contrast(t.tokens["text"], t.tokens["bg_base"])
        dim = _contrast(t.tokens["text_dim"], t.tokens["bg_base"])
        assert body >= 10.0, f"{t.name} 正文对比只有 {body:.2f}"
        assert dim >= 4.5, f"{t.name} 次级文字对比只有 {dim:.2f}"


def test_text_on_cards_is_readable():
    """卡片底色比页面底亮/暗一档，字在卡片上同样要看得清。"""
    for t in all_themes():
        c = _contrast(t.tokens["text"], t.tokens["panel_a"])
        assert c >= 8.0, f"{t.name} 卡片正文对比只有 {c:.2f}"
        c2 = _contrast(t.tokens["text_dim"], t.tokens["panel_b"])
        assert c2 >= 4.5, f"{t.name} 卡片次级文字对比只有 {c2:.2f}"


def test_accent_text_is_visible_on_background():
    """强调色当文字用在底上时不能糊（侧栏选中项就是这个用法）。"""
    for t in all_themes():
        c = _contrast(t.tokens["accent_text"], t.tokens["bg_base"])
        assert c >= 4.5, f"{t.name} 强调文字对比只有 {c:.2f}"


def test_primary_button_text_contrast():
    for t in all_themes():
        c = _contrast(t.tokens["on_accent"], t.tokens["accent_btn_b"])
        assert c >= 4.5, f"{t.name} 主按钮字对比只有 {c:.2f}"


# ---------- 回退与持久化 ----------
def test_legacy_and_unknown_ids_fall_back():
    for old in ("ocean", "violet", "ember", "dark"):
        assert LEGACY[old] == "xinfei"
    assert get_theme("ocean").id == "xinfei"
    # 没写过主题的老配置落到默认（亮色）
    assert LEGACY["default"] == "light"
    assert get_theme("没有这套").id == "light"


def test_preference_roundtrip(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    ThemeManager.save_preference("cinnabar")
    pref = tmp_path / "data" / "ui_theme.json"
    assert pref.is_file()
    assert ThemeManager.load_preference() == "cinnabar"

    ThemeManager.save_preference("不存在的主题")   # 写进来也要能读回合法主题
    assert ThemeManager.load_preference() == "light"


def test_preference_missing_file_is_safe(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert ThemeManager.load_preference() == "light"


def test_preference_broken_file_is_safe(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    d = tmp_path / "data"
    d.mkdir()
    (d / "ui_theme.json").write_text("{ 这不是 json ", encoding="utf-8")
    assert ThemeManager.load_preference() == "light"
