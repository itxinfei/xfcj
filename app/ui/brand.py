"""品牌信息：软件名、公司名、图标。

顶栏、大屏、封面预览三处都要显示 logo，以前各自写死一个「福」字，
换品牌就得满仓库找。现在统一从这里取：有图片用图片，没有图片退回一个方块字。

logo_path 指向用户自己的 PNG/SVG；留空就用 app/resources/logo.png。
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtGui import QPixmap

# 打包后本文件位于 <产物根>/app/ui/brand.py，资源在 <产物根>/app/resources，
# 相对路径算法在源码和 PyInstaller 目录模式下都成立。
RESOURCES_DIR = Path(__file__).resolve().parent.parent / "resources"
DEFAULT_LOGO = RESOURCES_DIR / "logo.png"
DEFAULT_ICO = RESOURCES_DIR / "app.ico"


def brand():
    """当前品牌设置。取不到就给一份默认的，界面不能因为读配置失败而空白。"""
    from app.context import AppContext
    from app.core.settings import BrandSettings

    s = getattr(AppContext, "settings", None)
    b = getattr(s, "brand", None) if s is not None else None
    return b if b is not None else BrandSettings()


def app_name() -> str:
    return (brand().app_name or "心飞抽奖").strip()


def app_name_en() -> str:
    return (brand().app_name_en or "Xinfei Lottery").strip()


def company() -> str:
    return (brand().company or "心飞为你飞").strip()


def logo_text() -> str:
    return (brand().logo_text or "心").strip()[:2]


def logo_file() -> Optional[Path]:
    """用户指定的 logo 文件；没指定或文件不在，就回落到内置图标。"""
    custom = (brand().logo_path or "").strip()
    if custom:
        p = Path(custom)
        if p.is_file():
            return p
    return DEFAULT_LOGO if DEFAULT_LOGO.is_file() else None


def logo_pixmap(size: int) -> Optional[QPixmap]:
    """按目标边长取一张等比缩放的 logo。文件坏了返回 None，调用方退回文字。"""
    path = logo_file()
    if path is None:
        return None
    pix = QPixmap(str(path))
    if pix.isNull():
        return None
    from PySide6.QtCore import Qt

    return pix.scaled(
        size, size,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )


def logo_pixmap_for(label_size: int, dpr: float = 1.0) -> Optional[QPixmap]:
    """给固定边长的控件用。按屏幕缩放倍率多取几倍像素，
    150% 缩放的显示器上才不会糊成一团。"""
    scale = max(1.0, float(dpr or 1.0))
    pix = logo_pixmap(int(round(label_size * scale)))
    if pix is not None:
        pix.setDevicePixelRatio(scale)
    return pix


def app_icon():
    """窗口图标。有 .ico 用 .ico，没有就用 png，再没有就空图标。"""
    from PySide6.QtGui import QIcon

    path = logo_file()
    if DEFAULT_ICO.is_file() and path == DEFAULT_LOGO:
        return QIcon(str(DEFAULT_ICO))
    if path is not None:
        return QIcon(str(path))
    return QIcon()
