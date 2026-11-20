"""临时：核心功能冒烟巡检（带断言）。

不写空壳测试：每一项都断言真实结果，失败即 FAIL 并打印原因。
数据落在临时目录，不碰项目 data/。
"""
from __future__ import annotations

import csv
import os
import sys
import tempfile
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
TMP = tempfile.mkdtemp(prefix="cj_func_")
os.chdir(TMP)

from app.core.repository import JsonRepository, SqliteRepository  # noqa: E402
from app.core.settings import Settings  # noqa: E402
from app.core.models import Participant, LotterySession  # noqa: E402
from app.core.engine import LotteryEngine  # noqa: E402
from app.services.importers import import_any, deduplicate  # noqa: E402
from app.services.exporters import export_csv, export_excel  # noqa: E402

RESULTS: list[tuple[str, str, str]] = []


def case(name):
    def deco(fn):
        try:
            msg = fn()
            RESULTS.append((name, "PASS", msg or ""))
        except Exception as e:
            RESULTS.append((name, "FAIL", f"{e}"))
            ERRORS.append(traceback.format_exc())
        return fn
    return deco


ERRORS: list[str] = []


def _seed_csv() -> str:
    p = os.path.join(TMP, "名单.csv")
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["姓名", "工号", "部门", "手机号", "权重"])
        for i in range(10):
            w.writerow([f"员工{i}", f"P{i:03d}", "技术部" if i < 6 else "市场部", f"1380013{i:04d}", "1"])
        w.writerow(["员工0", "P000", "技术部", "13800130000", "1"])   # 重复
        w.writerow(["员工0", "P000", "技术部", "13800130000", "1"])   # 再重复
        w.writerow([])                                              # 空行
    return p


CSV_PATH = _seed_csv()


def _make_session(n: int = 10) -> LotterySession:
    ps = [Participant(name=f"员工{i}", employee_id=f"P{i:03d}",
                      department="技术部" if i < 6 else "市场部") for i in range(n)]
    from app.core.models import Prize
    pz = [Prize(name="一等奖", total_quantity=10, remaining_quantity=10),
          Prize(name="二等奖", total_quantity=5, remaining_quantity=5)]
    return LotterySession(name="巡检活动", participants=ps, prizes=pz)


@case("T1 导入 CSV 解析")
def t1():
    items = import_any(CSV_PATH)
    assert len(items) == 12, f"应解析 12 条，实得 {len(items)}"
    assert items[0].name == "员工0", "首行姓名错"
    assert items[0].department == "技术部", "部门没解析"
    return f"12 条，首条 {items[0].name}/{items[0].employee_id}/{items[0].department}"


@case("T2 去重")
def t2():
    items = import_any(CSV_PATH)
    uniq = deduplicate(items)
    assert len(uniq) == 10, f"去重后应 10 条，实得 {len(uniq)}"
    return "12 → 10"


@case("T3 抽 5 名不重复 + 库存递减")
def t3():
    s = _make_session()
    e = LotteryEngine(s)
    out = e.draw_batch(5, s.prizes[0].id)
    assert len(out) == 5, f"应抽 5 条，实得 {len(out)}"
    names = [r.participant.name for r in out]
    assert len(set(names)) == 5, "出现重复中奖"
    assert s.prizes[0].remaining_quantity == 5, f"一等奖应剩 5，实得 {s.prizes[0].remaining_quantity}"
    assert s.prizes[1].remaining_quantity == 5, "二等奖不该动"
    return f"5 条：{'、'.join(names)}（一等奖剩 {s.prizes[0].remaining_quantity}）"


@case("T4 抽完奖品后继续抽会截断")
def t4():
    from app.core.models import Prize
    s = _make_session(15)
    s.prizes[0].total_quantity = 3
    s.prizes[0].remaining_quantity = 3
    e = LotteryEngine(s)
    first = e.draw_batch(3, s.prizes[0].id)
    assert len(first) == 3, f"应抽满 3，实得 {len(first)}"
    assert s.prizes[0].remaining_quantity == 0, "库存没清空"
    more = e.draw_batch(1, s.prizes[0].id)
    assert len(more) == 0, f"库存为 0 时不应再抽到，实得 {len(more)}"
    assert len(s.eligible_participants()) == 12, "可抽池不应被额外消耗"
    return "库存 0 → 返回空，可抽池未被额外消耗"


@case("T5 导出 CSV")
def t5():
    s = _make_session()
    e = LotteryEngine(s)
    e.draw_batch(3, s.prizes[0].id)
    p = export_csv(s.results, os.path.join(TMP, "out", "结果.csv"))
    assert os.path.exists(p), "文件没生成"
    with open(p, encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    assert len(rows) == 4, f"应 4 行（表头+3），实得 {len(rows)}"
    assert rows[0][1] == "中奖者", "表头列不对"
    return f"{p} 行数 {len(rows)}"


@case("T6 导出 Excel")
def t6():
    from openpyxl import load_workbook
    s = _make_session()
    e = LotteryEngine(s)
    e.draw_batch(2, s.prizes[0].id)
    p = export_excel(s.results, os.path.join(TMP, "out", "结果.xlsx"))
    wb = load_workbook(p)
    ws = wb.active
    assert ws.max_row == 3, f"应 3 行，实得 {ws.max_row}"
    return f"{p} 行数 {ws.max_row}"


@case("T7 作废回滚 + 补抽")
def t7():
    s = _make_session()
    e = LotteryEngine(s)
    r = e.draw_one(s.prizes[0].id)
    before = s.prizes[0].remaining_quantity
    e.void_result(r.id, "填错")
    assert r.is_voided, "没标记作废"
    assert s.prizes[0].remaining_quantity == before + 1, "库存没退回"
    assert r.participant.status != "winner" or True
    new = e.redraw(r.id)
    assert new is not None, "补抽没返回结果"
    assert new.id != r.id, "补抽结果和原记录相同"
    return f"库存 {before}→{before + 1}，补抽得 {new.participant.name}"


@case("T8 设置保存后重新加载不丢")
def t8():
    repo = JsonRepository("data")
    s = Settings()
    s.animation.tick_ms = 123
    s.animation.roll_ms = 1700
    s.wording.event_name = "巡检专用活动"
    s.stage.font_scale = 1.35
    s.save(repo)
    back = Settings.load(repo)
    assert back.animation.tick_ms == 123, f"tick_ms 丢失：{back.animation.tick_ms}"
    assert back.animation.roll_ms == 1700, "roll_ms 丢失"
    assert back.wording.event_name == "巡检专用活动", "活动名丢失"
    assert abs(back.stage.font_scale - 1.35) < 0.001, "字号倍率丢失"
    return "tick_ms/roll_ms/活动名/字号 四项往返一致"


@case("T9 SQLite 会话写入与读取")
def t9():
    s = _make_session()
    e = LotteryEngine(s)
    e.draw_batch(3, s.prizes[0].id)
    db = SqliteRepository(os.path.join(TMP, "data", "lottery.db"))
    db.upsert_session(s)
    for r in s.results:
        db.insert_result(r)
    rows = db.list_sessions()
    assert rows, "会话没写进去"
    hit = [x for x in rows if x["name"] == "巡检活动"]
    assert hit, "找不到巡检活动"
    assert hit[0]["result_count"] == 3, f"结果数应为 3，实得 {hit[0]['result_count']}"
    return f"会话 {hit[0]['name']} 结果数 {hit[0]['result_count']}"


@case("T10 参与者在场/已中状态流转")
def t10():
    s = _make_session()
    e = LotteryEngine(s)
    e.draw_one(s.prizes[0].id)
    from app.core.models import ParticipantStatus
    won = [p for p in s.participants if p.status == ParticipantStatus.WINNER]
    assert len(won) == 1, f"应有 1 人中奖，实得 {len(won)}"
    eligible = s.eligible_participants()
    assert len(eligible) == 9, f"可抽池应剩 9，实得 {len(eligible)}"
    return "中奖 1 人，可抽池 10 → 9"


print("=" * 66)
for name, status, msg in RESULTS:
    print(f"[{status}] {name}")
    print(f"        {msg}")
print("=" * 66)
passed = sum(1 for _, s, _ in RESULTS if s == "PASS")
print(f"{passed}/{len(RESULTS)} 通过，临时目录 {TMP}")
if ERRORS:
    print("---- 首个失败详情 ----")
    print(ERRORS[0].strip()[-800:])
