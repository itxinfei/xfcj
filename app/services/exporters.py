"""导出器：把抽奖结果导出为 CSV / Excel。"""
from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import List

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from app.core.models import LotteryResult, category_label


def export_csv(results: List[LotteryResult], path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(exist_ok=True, parents=True)

    with p.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "抽奖时间", "中奖者", "工号", "部门", "手机号",
            "奖品", "等级", "抽奖模式", "是否作废", "作废原因",
        ])
        for r in results:
            writer.writerow([
                r.draw_time.strftime("%Y-%m-%d %H:%M:%S"),
                r.participant.name,
                r.participant.employee_id or "",
                r.participant.department or "",
                r.participant.phone or "",
                r.prize.name,
                category_label(r.prize.category),
                r.draw_mode,
                "是" if r.is_voided else "否",
                r.void_reason or "",
            ])
    return p


def export_excel(results: List[LotteryResult], path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(exist_ok=True, parents=True)

    wb = Workbook()
    ws = wb.active
    ws.title = "中奖名单"

    # 标题样式
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="D42424", end_color="D42424", fill_type="solid")
    center = Alignment(horizontal="center", vertical="center")

    headers = [
        "抽奖时间", "中奖者", "工号", "部门", "手机号",
        "奖品", "等级", "抽奖模式", "是否作废", "作废原因",
    ]
    for col, h in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center

    # 数据
    for i, r in enumerate(results, start=2):
        row = [
            r.draw_time.strftime("%Y-%m-%d %H:%M:%S"),
            r.participant.name,
            r.participant.employee_id or "",
            r.participant.department or "",
            r.participant.phone or "",
            r.prize.name,
            category_label(r.prize.category),
            r.draw_mode,
            "是" if r.is_voided else "",
            r.void_reason or "",
        ]
        for col, val in enumerate(row, start=1):
            ws.cell(row=i, column=col, value=val)

    # 列宽
    widths = [20, 20, 12, 15, 15, 25, 10, 10, 8, 20]
    for col, w in enumerate(widths, start=1):
        ws.column_dimensions[chr(64 + col)].width = w

    # 作废的行变灰
    for i, r in enumerate(results, start=2):
        if r.is_voided:
            for col in range(1, len(headers) + 1):
                ws.cell(row=i, column=col).font = Font(italic=True, color="999999")

    wb.save(p)
    return p


def export_auto(results: List[LotteryResult], path: str | Path) -> Path:
    """根据后缀自动选 CSV / Excel。"""
    p = Path(path)
    if p.suffix.lower() == ".xlsx":
        return export_excel(results, p)
    return export_csv(results, p)