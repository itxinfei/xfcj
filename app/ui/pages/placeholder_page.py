"""通用占位页面。"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class PlaceholderPage(QWidget):
    """用于未实现页面的占位。"""

    def __init__(self, title: str, hint: str = "本页面将在下一迭代实现。") -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(12)

        title_label = QLabel(title)
        title_label.setObjectName("pageTitle")
        layout.addWidget(title_label)

        hint_label = QLabel(hint)
        hint_label.setObjectName("pageSub")
        hint_label.setWordWrap(True)
        layout.addWidget(hint_label)

        layout.addStretch(1)