"""导入器：把外部数据源转成参与者列表。

支持：
- CSV  文件（utf-8 / utf-8-sig）
- Excel 文件（.xlsx）
- txt 文件，每行一条
- 手机号池（每行一个手机号，自动转 Participant）
- 图片文件夹（每张图自动用文件名生成头像）
"""
from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import List, Optional

from openpyxl import load_workbook

from app.core.models import LotteryMode, Prize, PrizeCategory, Participant


# 手机号正则（11 位，1 开头）
PHONE_RE = re.compile(r"^1[3-9]\d{9}$")

# 身份证号正则（18 位，最后一位可能 X）
ID_CARD_RE = re.compile(r"^\d{17}[\dXx]$")


class ImporterError(Exception):
    """导入失败。"""


def _is_phone(s: str) -> bool:
    return bool(PHONE_RE.match(s.strip()))


def _is_id_card(s: str) -> bool:
    return bool(ID_CARD_RE.match(s.strip()))


def _mask_phone(s: str) -> str:
    s = s.strip()
    if len(s) == 11:
        return f"{s[:3]}****{s[7:]}"
    return s


# ============================================================
# CSV
# ============================================================

def import_csv(path: str | Path) -> List[Participant]:
    """CSV 至少包含 name 列；可选 employee_id / department / phone / email / weight。

    兼容 BOM：
        utf-8-sig 自动剥离 BOM
    """
    p = Path(path)
    if not p.exists():
        raise ImporterError(f"文件不存在: {path}")

    items: List[Participant] = []
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row:
                continue
            name = (row.get("name") or row.get("姓名") or "").strip()
            if not name:
                continue
            items.append(_row_to_participant(row, name))
    return items


# ============================================================
# Excel
# ============================================================

def import_excel(path: str | Path) -> List[Participant]:
    p = Path(path)
    if not p.exists():
        raise ImporterError(f"文件不存在: {path}")

    wb = load_workbook(p, read_only=True, data_only=True)
    ws = wb.active

    rows_iter = ws.iter_rows(values_only=True)
    header_row = next(rows_iter, None)
    if not header_row:
        return []

    # 列索引
    header = [(str(h or "").strip()) for h in header_row]
    idx = {name: i for i, name in enumerate(header)}

    items: List[Participant] = []
    for row in rows_iter:
        if not row or row[0] is None:
            continue
        name = str(row[idx.get("name", idx.get("姓名", 0))] or "").strip()
        if not name:
            continue
        row_dict = {h: row[i] if i < len(row) else None for h, i in idx.items()}
        items.append(_row_to_participant(row_dict, name))
    return items


def _row_to_participant(row: dict, name: str) -> Participant:
    """根据一行 dict 构造 Participant。"""
    def _g(key: str) -> Optional[str]:
        for alias in _aliases(key):
            v = row.get(alias)
            if v is not None and str(v).strip():
                return str(v).strip()
        return None

    weight_raw = row.get("weight") or row.get("权重")
    try:
        weight = float(weight_raw) if weight_raw else 1.0
    except (TypeError, ValueError):
        weight = 1.0

    return Participant(
        name=name,
        employee_id=_g("employee_id"),
        department=_g("department"),
        phone=_g("phone"),
        email=_g("email"),
        weight=weight,
    )


_ALIASES = {
    "name": ("姓名", "Name", "name"),
    "employee_id": ("工号", "编号", "员工编号", "EmployeeID", "employee_id"),
    "department": ("部门", "Department", "department"),
    "phone": ("手机号", "电话", "Phone", "phone"),
    "email": ("邮箱", "Email", "email"),
    "weight": ("权重", "Weight", "weight"),
}


def _aliases(key: str) -> tuple:
    """返回某字段的所有别名（含自身）。"""
    return _ALIASES.get(key, (key,))


# ============================================================
# TXT（每行一个）
# ============================================================

def import_txt(path: str | Path) -> List[Participant]:
    """每行一条记录：自动识别 手机号 / 身份证号 / 姓名。"""
    p = Path(path)
    if not p.exists():
        raise ImporterError(f"文件不存在: {path}")

    items: List[Participant] = []
    with p.open("r", encoding="utf-8-sig") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            line = line.lstrip("\ufeff")
            if _is_phone(line):
                items.append(Participant(name=_mask_phone(line), phone=line))
            elif _is_id_card(line):
                masked = line[:4] + "**********" + line[14:]
                items.append(Participant(name=masked))
            else:
                # 智能拆：名字 与 手机号 / 编号
                parts = re.split(r"[\s,，\t]+", line, maxsplit=1)
                name = parts[0]
                meta = parts[1] if len(parts) > 1 else None
                emp_id = None
                phone = None
                if meta:
                    if _is_phone(meta):
                        phone = meta
                    else:
                        emp_id = meta
                items.append(Participant(
                    name=name,
                    employee_id=emp_id,
                    phone=phone,
                ))
    return items


# ============================================================
# 图片文件夹（每张图一个参与者）
# ============================================================

IMG_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif"}


def import_image_folder(path: str | Path) -> List[Participant]:
    """把文件夹里的图片作为参与者（每张图 = 一名），name = 文件名 stem。"""
    p = Path(path)
    if not p.exists() or not p.is_dir():
        raise ImporterError(f"文件夹不存在: {path}")

    items: List[Participant] = []
    for f in sorted(p.iterdir()):
        if f.suffix.lower() not in IMG_EXTS:
            continue
        items.append(Participant(
            name=f.stem,
            avatar_path=str(f),
        ))
    return items


# ============================================================
# 智能入口
# ============================================================

def import_any(path: str | Path) -> List[Participant]:
    """根据后缀自动选择导入器。"""
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".csv":
        return import_csv(p)
    if suffix in (".xlsx", ".xlsm"):
        return import_excel(p)
    if suffix in (".txt",):
        return import_txt(p)
    if p.is_dir():
        return import_image_folder(p)
    raise ImporterError(f"无法识别的格式: {path}")


# ============================================================
# 奖品导入
# ============================================================

PRIZE_ALIASES = {
    "name": ("奖品名称", "奖项名称", "奖品", "奖项", "名称", "name"),
    "quantity": ("数量", "份数", "个数", "名额", "quantity", "qty"),
    "category": ("类别", "等级", "奖项等级", "category"),
    "value": ("价值", "金额", "单价", "value"),
    "description": ("描述", "说明", "备注", "description"),
}

# 中文奖项名 → 枚举，顺序敏感：先匹配长的
_CATEGORY_WORDS = [
    ("特等奖", PrizeCategory.GRAND),
    ("一等奖", PrizeCategory.FIRST),
    ("二等奖", PrizeCategory.SECOND),
    ("三等奖", PrizeCategory.THIRD),
    ("纪念奖", PrizeCategory.CONSOLATION),
    ("参与奖", PrizeCategory.CONSOLATION),
    ("安慰奖", PrizeCategory.CONSOLATION),
]


def parse_category(text: str) -> PrizeCategory:
    """把「一等奖」「first」「GRAND」这类写法统一成枚举。"""
    raw = (text or "").strip()
    if not raw:
        return PrizeCategory.CUSTOM
    for word, cat in _CATEGORY_WORDS:
        if word in raw:
            return cat
    low = raw.lower()
    for cat in PrizeCategory:
        if low == cat.value or low == cat.name.lower():
            return cat
    return PrizeCategory.CUSTOM


def _prize_from_row(row: dict) -> Optional[Prize]:
    def _get(key: str) -> str:
        for alias in PRIZE_ALIASES[key]:
            for k in (alias, alias.lower(), alias.upper()):
                v = row.get(k)
                if v is not None and str(v).strip():
                    return str(v).strip()
        return ""

    name = _get("name")
    if not name:
        return None

    try:
        qty = int(float(_get("quantity") or 1))
    except (TypeError, ValueError):
        qty = 1
    qty = max(1, qty)

    value_raw = _get("value")
    try:
        value = float(value_raw) if value_raw else 0.0
    except (TypeError, ValueError):
        value = 0.0

    return Prize(
        name=name,
        total_quantity=qty,
        remaining_quantity=qty,
        category=parse_category(_get("category")),
        value=value,
        description=_get("description"),
    )


def import_prizes(path: str | Path) -> List[Prize]:
    """读奖品表（CSV / XLSX）。

    必须有一列奖品名称，别名见 PRIZE_ALIASES；数量缺省为 1。
    """
    p = Path(path)
    if not p.exists():
        raise ImporterError(f"文件不存在: {path}")

    suffix = p.suffix.lower()
    rows: List[dict] = []

    if suffix == ".csv":
        with p.open("r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    elif suffix in (".xlsx", ".xlsm"):
        wb = load_workbook(p, read_only=True, data_only=True)
        ws = wb.active
        it = ws.iter_rows(values_only=True)
        header = next(it, None)
        if not header:
            return []
        names = [str(h or "").strip() for h in header]
        for row in it:
            if not row:
                continue
            rows.append({
                names[i]: row[i]
                for i in range(min(len(names), len(row)))
            })
    else:
        raise ImporterError(f"奖品表只支持 CSV / Excel: {path}")

    items: List[Prize] = []
    for row in rows:
        if not row:
            continue
        prize = _prize_from_row(row)
        if prize is not None:
            items.append(prize)
    return items


# ============================================================
# 去重 / 打乱
# ============================================================

def deduplicate(items: List[Participant]) -> List[Participant]:
    """按 (name, employee_id, phone) 去重，保留首次出现的。"""
    seen = set()
    out = []
    for p in items:
        key = (p.name, p.employee_id, p.phone)
        if key in seen:
            continue
        seen.add(key)
        out.append(p)
    return out


def shuffle(items: List[Participant], seed: Optional[int] = None) -> List[Participant]:
    """打乱顺序（不修改原列表）。"""
    import random as _r
    out = list(items)
    if seed is not None:
        _r.seed(seed)
    _r.shuffle(out)
    return out