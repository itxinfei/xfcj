"""大屏皮肤。

大屏上的颜色原来散落在 stage_window 和几个动效控件里，改设置也不生效。
这里收敛成一份：四套纯色主题 + 两处手动覆盖，谁要用颜色就查这张表。

纯色，不做渐变 —— 渐变文字在投影上糊成一片，而且在强光场地会掉对比度。
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class StageSkin:
    """一套大屏配色。字段名对应"用在哪"，不是对应色相。"""

    key: str
    bg: str           # 整屏底色
    fg: str           # 主文字（活动名、奖项名、中奖者）
    muted: str        # 次要文字（副标题、提示、计数）
    panel: str        # 按钮、格子、奖品图块的填充
    line: str         # 分割线、按钮描边
    accent: str       # 唯一点缀色（轮次、倒计时、高亮）
    on_dark: bool     # 底色是深的吗（决定粒子用亮色还是暗色）
    glow: str = ""    # 背景光晕色（比底色亮一档，空表示不画）
    backdrop: str = ""  # 背景暗部色（比底色暗一档）


_SKINS = {
    "deep": StageSkin(
        key="deep",
        bg="#6E1015",
        fg="#FFFFFF",
        muted="#D8CBC6",
        panel="#7A1A20",
        line="#B04A50",
        accent="#FFD700",
        on_dark=True,
        glow="#9A2029",
        backdrop="#4C090D",
    ),
    "ink": StageSkin(
        key="ink",
        bg="#14161A",
        fg="#FFFFFF",
        muted="#A1A1AA",
        panel="#1F2229",
        line="#3F3F46",
        # 原先的 #C0272D 压在 #14161A 上只有 3.08，投影再发一层灰就认不出名字了。
        # 提亮到 5.93，朱红的感觉还在，滚动的名字才是先被看见的东西。
        accent="#FF5A61",
        on_dark=True,
        glow="#242A33",
        backdrop="#0C0D10",
    ),
    "paper": StageSkin(
        key="paper",
        bg="#F7F7F8",
        fg="#18181B",
        muted="#71717A",
        panel="#FFFFFF",
        line="#D4D4D8",
        accent="#C0272D",
        on_dark=False,
        glow="#FFFFFF",
        backdrop="#E9E9EC",
    ),
    "white": StageSkin(
        key="white",
        bg="#FFFFFF",
        fg="#18181B",
        muted="#71717A",
        panel="#F4F4F5",
        line="#E4E4E7",
        accent="#C0272D",
        on_dark=False,
        glow="#FFFFFF",
        backdrop="#F2F2F4",
    ),
}

ALL_SKINS = tuple(_SKINS)


def resolve(
    theme: str,
    bg_override: Optional[str] = None,
    fg_override: Optional[str] = None,
) -> StageSkin:
    """按设置算出一套配色。

    bg / fg 手动填了就盖掉主题里的同名字段，其它（面板、描边、点缀）
    继续跟着主题走 —— 用户想改的通常就是"底色太红"或"字不够白"。
    """
    base = _SKINS.get(theme, _SKINS["deep"])
    if not bg_override and not fg_override:
        return base

    bg = bg_override or base.bg
    fg = fg_override or base.fg
    on_dark = _is_dark(bg)
    return StageSkin(
        key=base.key,
        bg=bg,
        fg=fg,
        muted=_shift(base.muted, fg, 0.62) if fg_override else base.muted,
        panel=_shift(base.panel, bg, 0.12),
        line=_shift(base.line, bg, 0.32),
        accent=base.accent,
        on_dark=on_dark,
        # 自定义底色后，光晕跟着新底色走，否则会露出一块不属于这套色的亮斑
        glow=_shift(base.glow or base.bg, bg, 0.45),
        backdrop=_shift(base.backdrop or base.bg, bg, 0.25),
    )


# ---------------- 小工具 ----------------

def _rgb(hex_color: str) -> tuple[int, int, int]:
    c = hex_color.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _hex(r: float, g: float, b: float) -> str:
    return "#{:02X}{:02X}{:02X}".format(
        max(0, min(255, int(round(r)))),
        max(0, min(255, int(round(g)))),
        max(0, min(255, int(round(b)))),
    )


def _is_dark(hex_color: str) -> bool:
    r, g, b = _rgb(hex_color)
    # ITU-R BT.601 亮度，够判断深浅了
    return (r * 299 + g * 587 + b * 114) / 1000 < 128


def _shift(hex_color: str, toward: str, amount: float) -> str:
    """把 hex_color 朝 toward 混 amount（0~1），用来从底色推导面板/描边。"""
    r1, g1, b1 = _rgb(hex_color)
    r2, g2, b2 = _rgb(toward)
    return _hex(
        r1 + (r2 - r1) * amount,
        g1 + (g2 - g1) * amount,
        b1 + (b2 - b1) * amount,
    )


def rgba(hex_color: str, alpha: float) -> str:
    r, g, b = _rgb(hex_color)
    return f"rgba({r},{g},{b},{alpha})"
