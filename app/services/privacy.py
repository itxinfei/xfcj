"""隐私屏蔽服务。

手机号、身份证号、姓名等敏感信息在公开场合（大屏 / 投影）
默认脱敏显示。
"""
from __future__ import annotations

import re
from typing import Optional


PHONE_RE = re.compile(r"(\d{3})\d{4}(\d{4})")
ID_CARD_RE = re.compile(r"(\d{4})\d{10}(\w{4})")


def mask_phone(s: Optional[str]) -> Optional[str]:
    """13312345678 → 133****5678。"""
    if not s:
        return s
    digits = re.sub(r"\D", "", s)
    if len(digits) == 11:
        return f"{digits[:3]}****{digits[7:]}"
    return s


def mask_id_card(s: Optional[str]) -> Optional[str]:
    """110101199001011234 → 1101**********1234。"""
    if not s:
        return s
    s = s.strip()
    if len(s) >= 16:
        return f"{s[:4]}{'*' * (len(s) - 8)}{s[-4:]}"
    return s


def mask_name(name: Optional[str]) -> Optional[str]:
    """姓名脱敏：李四 → 李*；张三丰 → 张*丰。"""
    if not name:
        return name
    n = name.strip()
    if len(n) <= 1:
        return n
    if len(n) == 2:
        return n[0] + "*"
    return n[0] + "*" * (len(n) - 2) + n[-1]


def mask_phone_in_text(text: str) -> str:
    """文本中所有手机号脱敏。"""
    return PHONE_RE.sub(lambda m: f"{m.group(1)}****{m.group(2)}", text)


def mask_id_card_in_text(text: str) -> str:
    return ID_CARD_RE.sub(lambda m: f"{m.group(1)}{'*' * 10}{m.group(2)}", text)


def mask_all(text: str) -> str:
    """手机号 + 身份证号全部脱敏。先处理更长的身份证号，避免手机号正则误匹配。"""
    text = mask_id_card_in_text(text)
    text = mask_phone_in_text(text)
    return text