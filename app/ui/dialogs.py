"""应用自己的弹窗。

Qt 自带的 QMessageBox / QInputDialog 走的是系统样式：蓝色问号图标、
英文 Yes / No、按钮上还带下划线助记符。放在这套亮色界面里，
一眼就看出是「外挂进来的另一套东西」，所以这里统一重画一版：

- 只有正文，不放图标（提示、警告、错误靠标题栏和按钮文案区分）
- 正文与按钮之间一条 1px 分隔线，按钮靠右下，主按钮走品牌红
- 表单弹窗一个字段一行：12px 标签 + 36 高控件，跟主界面同一套尺寸

巡检脚本习惯 monkeypatch QMessageBox.information / question 这类静态方法。
这里动手前先看一眼：要是那几个函数已经被换成 Python 函数，
就把调用原样转给它们，测试脚本不用跟着改。
"""
from __future__ import annotations

import types
from typing import Optional, Tuple

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


def _pyside_static_replaced(cls, name: str) -> bool:
    """这个静态方法是不是被测试方替换过。

    PySide6 的静态方法取出来是 builtin_function_or_method，
    一旦被 monkeypatch 成 staticmethod(lambda ...) 就变成普通函数。
    """
    fn = getattr(cls, name, None)
    return isinstance(fn, types.FunctionType)


class _Base(QDialog):
    """弹窗骨架：正文区 + 分隔线 + 右下按钮。"""

    def __init__(self, parent, title: str, width: int) -> None:
        super().__init__(parent)
        self.setObjectName("appDialog")
        self.setWindowTitle(title)
        # 标题栏右侧那个「?」是给上下文帮助用的，这里的弹窗没有上下文帮助
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self.setMinimumWidth(width)

        self._v = QVBoxLayout(self)
        self._v.setContentsMargins(24, 20, 24, 18)
        self._v.setSpacing(0)

    def _text(self, text: str, name: str = "dialogBody") -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName(name)
        lbl.setWordWrap(True)
        lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        return lbl

    def _rule(self) -> QFrame:
        line = QFrame()
        line.setObjectName("dialogRule")
        line.setFixedHeight(1)
        return line

    def _buttons(self, ok_text: str, cancel_text: Optional[str]) -> QPushButton:
        self._v.addSpacing(16)
        self._v.addWidget(self._rule())
        self._v.addSpacing(14)

        row = QHBoxLayout()
        row.setSpacing(8)
        row.addStretch(1)

        ok = QPushButton(ok_text)
        ok.setObjectName("btnPrimary")
        ok.setMinimumWidth(88)
        ok.setDefault(True)
        ok.clicked.connect(self.accept)
        row.addWidget(ok)

        if cancel_text:
            cancel = QPushButton(cancel_text)
            cancel.setMinimumWidth(88)
            cancel.clicked.connect(self.reject)
            row.addWidget(cancel)

        self._v.addLayout(row)
        return ok


class MessageDialog(_Base):
    """一条消息 + 一个/两个按钮。"""

    def __init__(self, parent, title: str, text: str, ok_text: str,
                 cancel_text: Optional[str]) -> None:
        super().__init__(parent, title, 420)
        self._v.addWidget(self._text(text))
        self._buttons(ok_text, cancel_text)


class FormDialog(_Base):
    """表单弹窗。字段按「标签 + 控件」竖排，一次填完，不用连开几个框。"""

    def __init__(self, parent, title: str, subtitle: str = "", width: int = 520) -> None:
        super().__init__(parent, title, width)
        # 按添加顺序留一份字段清单：巡检脚本要在不点鼠标的情况下把值填进去
        self._fields: list[Tuple[str, QWidget]] = []
        if subtitle:
            self._v.addWidget(self._text(subtitle, "dialogHint"))
            self._v.addSpacing(14)

    def _field_box(self, label: str, widget: QWidget, hint: str = "") -> QWidget:
        box = QWidget()
        v = QVBoxLayout(box)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(6)

        lbl = QLabel(label)
        lbl.setObjectName("dialogFieldLabel")
        v.addWidget(lbl)

        # 复选框本来就只有十几像素高，拉到 36 会在框里飘着，反而难看
        if not isinstance(widget, (QCheckBox, QRadioButton)):
            widget.setMinimumHeight(36)
        v.addWidget(widget)

        if hint:
            tip = QLabel(hint)
            tip.setObjectName("dialogHint")
            tip.setWordWrap(True)
            v.addWidget(tip)
        return box

    def add_field(self, label: str, widget: QWidget, hint: str = "") -> QWidget:
        if self._v.count() and self._v.itemAt(self._v.count() - 1).spacerItem() is None:
            self._v.addSpacing(12)
        self._v.addWidget(self._field_box(label, widget, hint))
        self._fields.append((label, widget))
        return widget

    def add_row(self, *fields) -> None:
        """同一行摆两个字段：数量这种窄的没必要各占一行。"""
        if self._v.count():
            self._v.addSpacing(12)
        row = QHBoxLayout()
        row.setSpacing(12)
        for label, widget, hint in fields:
            row.addWidget(self._field_box(label, widget, hint), 1)
            self._fields.append((label, widget))
        self._v.addLayout(row)

    def add_note(self, text: str) -> QLabel:
        self._v.addSpacing(12)
        note = self._text(text, "dialogHint")
        self._v.addWidget(note)
        return note

    def buttons(self, ok_text: str = "保存", cancel_text: str = "取消") -> QPushButton:
        return self._buttons(ok_text, cancel_text)

    def run(self) -> bool:
        return self.exec() == QDialog.DialogCode.Accepted


# ---------------------------------------------------------------- 消息框

def info(parent, title: str, text: str, ok: str = "知道了") -> None:
    if _pyside_static_replaced(QMessageBox, "information"):
        QMessageBox.information(parent, title, text)
        return
    MessageDialog(parent, title, text, ok, None).exec()


def warn(parent, title: str, text: str, ok: str = "知道了") -> None:
    if _pyside_static_replaced(QMessageBox, "warning"):
        QMessageBox.warning(parent, title, text)
        return
    MessageDialog(parent, title, text, ok, None).exec()


def error(parent, title: str, text: str, ok: str = "关闭") -> None:
    if _pyside_static_replaced(QMessageBox, "critical"):
        QMessageBox.critical(parent, title, text)
        return
    MessageDialog(parent, title, text, ok, None).exec()


def confirm(parent, title: str, text: str,
            ok: str = "确定", cancel: str = "取消") -> bool:
    """确认框，返回 True 表示用户点了左边那个按钮。"""
    if _pyside_static_replaced(QMessageBox, "question"):
        return QMessageBox.question(parent, title, text) == QMessageBox.StandardButton.Yes
    dlg = MessageDialog(parent, title, text, ok, cancel)
    return dlg.exec() == QDialog.DialogCode.Accepted


# ---------------------------------------------------------------- 输入框

def ask_text(parent, title: str, label: str, text: str = "",
             ok: str = "确定") -> Tuple[str, bool]:
    """单行文本。返回 (内容, 是否确认)，跟 QInputDialog.getText 一个手感。"""
    if _pyside_static_replaced(QInputDialog, "getText"):
        return QInputDialog.getText(parent, title, label, text=text)
    dlg = FormDialog(parent, title, width=460)
    edit = dlg.add_field(label, QLineEdit())
    edit.setText(text)
    edit.setPlaceholderText(label)
    edit.selectAll()
    dlg.buttons(ok)
    if not dlg.run():
        return "", False
    return edit.text(), True


def ask_int(parent, title: str, label: str, value: int = 1,
            minimum: int = 1, maximum: int = 9999,
            ok: str = "确定") -> Tuple[int, bool]:
    if _pyside_static_replaced(QInputDialog, "getInt"):
        return QInputDialog.getInt(parent, title, label, value=value, min=minimum)
    dlg = FormDialog(parent, title, width=460)
    spin = QSpinBox()
    spin.setRange(minimum, maximum)
    spin.setValue(value)
    dlg.add_field(label, spin)
    dlg.buttons(ok)
    if not dlg.run():
        return value, False
    return spin.value(), True
