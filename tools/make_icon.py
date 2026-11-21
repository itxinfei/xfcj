"""把设计稿里的品牌图裁成程序要用的几个尺寸。

生成两样东西：
  app/resources/logo.png   512×512，顶栏、大屏、封面预览共用
  app/resources/app.ico    多尺寸图标，PyInstaller 打包和 Windows 任务栏用

源图留在 app/resources/logo-source.png，以后要换 logo 直接替换它再跑一遍。
"""
from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QImage

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "app" / "resources"
SOURCE = RES / "logo-source.png"


def main() -> int:
    if not SOURCE.exists():
        print(f"找不到源图：{SOURCE}")
        return 1
    app = QGuiApplication(sys.argv[:1])

    src = QImage(str(SOURCE))
    if src.isNull():
        print("源图读不出来")
        return 1

    big = src.scaled(
        512, 512,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
    big.save(str(RES / "logo.png"), "PNG")
    print(f"logo.png  {big.width()}x{big.height()}")

    # Qt 的 ICO 写入器只写一层，打包时够用；多尺寸留给系统自行缩放。
    ico = src.scaled(
        256, 256,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
    ico.save(str(RES / "app.ico"), "ICO")
    print(f"app.ico   {ico.width()}x{ico.height()}")

    app.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
