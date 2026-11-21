"""抽奖引擎。

负责：
- 选择获奖者（随机 / 权重 / 顺序）
- 选择奖品（按优先级）
- 消费奖品库存
- 标记 / 取消中奖状态
- 作废 / 补抽
- 统计

引擎不可变状态：session 的副本在 _draw* 时不会改变原 session，
结果通过返回值给出，由调用方决定如何写入。
"""
from __future__ import annotations

import random
import secrets
from typing import List, Optional

from .models import (
    LotteryMode,
    LotteryResult,
    LotterySession,
    Participant,
    ParticipantStatus,
    Prize,
    PrizeCategory,
)


# ============================================================
# 异常
# ============================================================

class EngineError(Exception):
    """抽奖引擎错误。"""


class NoEligibleParticipant(EngineError):
    """没有可用参与者。"""


class NoAvailablePrize(EngineError):
    """没有可用奖品。"""


# ============================================================
# 引擎
# ============================================================

class LotteryEngine:
    """单次抽奖执行器。

    同一个 session 可反复复用。draw_* 会修改传入 session 的状态。
    """

    def __init__(
        self,
        session: LotterySession,
        seed: Optional[int] = None,
        draw_cfg=None,
    ) -> None:
        self.session = session
        # 种子留着。大屏可以开「显示随机种子」，事后要复核某一轮是怎么抽的，
        # 靠的就是这一串数字；不留下来就永远查不回去。
        self.seed = seed if seed is not None else secrets.randbits(32)
        random.seed(self.seed)
        # 抽奖规则（每人最多中几次、每组名额）。传 None 就是老行为
        self.draw_cfg = draw_cfg

    # ---------------- 规则过滤 ----------------
    def eligible(self, prize: Optional[Prize] = None) -> List[Participant]:
        """当前真正能被抽中的人（已套上设置里的规矩）。

        界面上「还有几个人能抽」「预览名单」都要看这个，
        而不是看 session 的原始活跃人数。

        传了 prize 就会再套一层这个奖项自己的范围。不传＝只看全局规矩，
        用于「全场还剩多少人能抽」这类问题。
        """
        return self._apply_prize_rule(self._eligible(), prize)

    def _apply_prize_rule(
        self, people: List[Participant], prize: Optional[Prize]
    ) -> List[Participant]:
        """奖项级限定：部门、工号段、只抽未中过的人。

        现场问得最多的三句就是「一等奖只给正式工」「资深员工奖只给老工号」
        「福利轮不算之前中过的」，对应这里三条。
        """
        rule = getattr(prize, "eligibility", None) if prize is not None else None
        if rule is None or rule.is_empty:
            return people

        out = people
        if rule.departments:
            allowed = set(rule.departments)
            out = [p for p in out if (p.department or "").strip() in allowed]
        if rule.employee_id_prefix:
            prefix = rule.employee_id_prefix
            out = [p for p in out if (p.employee_id or "").startswith(prefix)]
        if rule.only_unwon:
            won = {r.participant.id for r in self.session.results if not r.is_voided}
            out = [p for p in out if p.id not in won]
        return out

    def _eligible(self) -> List[Participant]:
        """先按 session 状态筛，再按设置里的规矩筛。

        这两层以前只有第一层，设置页里「每人最多中 N 次」「每组名额」
        填了也不管用 —— 抽到的人该重复还是重复。
        """
        people = self.session.eligible_participants()
        cfg = self.draw_cfg
        if cfg is None:
            return people

        max_win = int(getattr(cfg, "max_win_per_person", 1) or 0)
        if max_win > 0:
            counts: dict = {}
            for r in self.session.results:
                if not r.is_voided:
                    pid = r.participant.id
                    counts[pid] = counts.get(pid, 0) + 1
            people = [p for p in people if counts.get(p.id, 0) < max_win]

        quota = str(getattr(cfg, "quota", "none") or "none")
        per_group = int(getattr(cfg, "quota_per_group", 0) or 0)
        if quota in ("even", "manual") and per_group > 0:
            used: dict = {}
            for r in self.session.results:
                if not r.is_voided:
                    key = r.participant.department or "未分组"
                    used[key] = used.get(key, 0) + 1
            people = [
                p for p in people
                if used.get(p.department or "未分组", 0) < per_group
            ]
        return people

    # ---------------- 选择参与者 ----------------

    def _select_participant(self, participants: List[Participant]) -> Participant:
        if not participants:
            raise NoEligibleParticipant("没有可用参与者")

        mode = self.session.mode
        if mode == LotteryMode.WEIGHTED:
            return self._weighted_pick(participants)
        if mode == LotteryMode.SEQUENTIAL:
            return self._sequential_pick(participants)
        return random.choice(participants)

    @staticmethod
    def _weighted_pick(participants: List[Participant]) -> Participant:
        """按权重抽一个。

        权重 0 表示「不参与加权」，不能拿 0.001 兜底硬塞进去 ——
        那样填 0 的人还是有机会中，界面上的「权重」就成了假开关。
        所有人都填 0 时退回等概率，否则一个人都抽不出来。
        """
        pool = [p for p in participants if p.weight and p.weight > 0]
        if not pool:
            return random.choice(participants)
        weights = [p.weight for p in pool]
        return random.choices(pool, weights=weights, k=1)[0]

    @staticmethod
    def _sequential_pick(participants: List[Participant]) -> Participant:
        return min(participants, key=lambda p: p.created_at)

    # ---------------- 选择奖品 ----------------

    def _select_prize(self, prize_id: Optional[str]) -> Prize:
        if prize_id:
            for p in self.session.prizes:
                if p.id == prize_id:
                    if not p.is_available:
                        raise NoAvailablePrize(f"奖品 {p.name} 已抽完")
                    return p
            raise EngineError(f"未找到奖品: {prize_id}")

        # 按优先级（数字越大越靠前），稳定的随机
        available = [p for p in self.session.prizes if p.is_available]
        if not available:
            raise NoAvailablePrize("所有奖品都已抽完")
        available.sort(key=lambda p: p.priority, reverse=True)
        return available[0]

    # ---------------- 主流程 ----------------

    def draw_one(
        self,
        prize_id: Optional[str] = None,
    ) -> LotteryResult:
        """抽 1 名。返回 LotteryResult，已自动写入 session。"""
        prize = self._select_prize(prize_id)

        # 奖项自己的范围也在里面：滚动里出现的人，一定是能抽给这个奖的人
        eligible = self.eligible(prize)
        if not eligible:
            raise NoEligibleParticipant("没有符合条件（活跃、未中奖）的参与者")

        winner = self._select_participant(eligible)

        # 消费库存
        if not prize.consume(1):
            raise NoAvailablePrize(f"奖品 {prize.name} 库存不足")

        # 标记中奖。允许重复中奖时也照标 —— 能不能再被抽到由
        # eligible_participants() 决定（那个模式压根不看 status），
        # 跟这里标不标是两件事。不标的话参与者页状态列永远是「活跃」，
        # 现场核对名单还以为没抽着。
        winner.status = ParticipantStatus.WINNER

        # 写结果
        result = LotteryResult(
            session_id=self.session.id,
            participant=winner,
            prize=prize,
            draw_mode=self.session.mode,
        )
        self.session.results.append(result)
        self.session.updated_at = result.draw_time
        return result

    def draw_batch(
        self,
        count: int,
        prize_id: Optional[str] = None,
    ) -> List[LotteryResult]:
        """抽 N 名。失败时已抽到的会保留。"""
        if count <= 0:
            raise EngineError("count 必须 > 0")

        out: List[LotteryResult] = []
        for _ in range(count):
            try:
                out.append(self.draw_one(prize_id))
            except (NoEligibleParticipant, NoAvailablePrize):
                break  # 人抽完或奖品抽完，把已抽到的原样交回去
        return out

    # ---------------- 作废 / 补抽 ----------------

    def void_result(
        self,
        result_id: str,
        reason: str = "",
    ) -> LotteryResult:
        """作废某条中奖记录，恢复库存与参与者状态。"""
        for r in self.session.results:
            if r.id != result_id:
                continue
            if r.is_voided:
                raise EngineError(f"记录 {result_id} 已作废")
            r.is_voided = True
            r.void_reason = reason
            # 恢复库存。总数量中途被改小过时，剩余不能反弹到总数之外，
            # 否则「剩余 3 / 共 2」这种数字会直接印在界面上。
            if r.prize.remaining_quantity < r.prize.total_quantity:
                r.prize.remaining_quantity += 1
            # 恢复参与者：只有他一条有效记录都不剩了才放回池子。
            # 允许重复中奖 / 一人多奖的场子里，作废其中一条不代表他没中过，
            # 之前无条件置 ACTIVE，会把已经中过奖的人重新丢进抽奖池。
            still_won = any(
                x.participant.id == r.participant.id and not x.is_voided
                for x in self.session.results
            )
            if not still_won and r.participant.status == ParticipantStatus.WINNER:
                r.participant.status = ParticipantStatus.ACTIVE
            return r
        raise EngineError(f"未找到中奖记录: {result_id}")

    def redraw(
        self,
        result_id: str,
        reason: str = "",
    ) -> LotteryResult:
        """作废 + 补抽 1 名。返回新结果。"""
        original = next(
            (r for r in self.session.results if r.id == result_id), None)
        if original is None:
            raise EngineError(f"未找到中奖记录: {result_id}")
        prize_id = original.prize.id
        # 仅当尚未作废时才执行 void（避免重复作废导致库存重复恢复）
        if not original.is_voided:
            self.void_result(result_id, reason)
        return self.draw_one(prize_id)

    # ---------------- 统计 ----------------

    def statistics(self) -> dict:
        s = self.session.statistics()
        s["active_prizes"] = sum(1 for p in self.session.prizes if p.is_available)
        s["voided_results"] = sum(1 for r in self.session.results if r.is_voided)
        # 按有效记录去重算人，不看 status。允许重复中奖的场子里中奖者状态
        # 一直是 ACTIVE（他要留在池子里），照 status 数会恒等于 0。
        s["winners"] = len({
            r.participant.id for r in self.session.results if not r.is_voided
        })
        return s

    # ---------------- 重置 ----------------

    def reset_session(self) -> None:
        """重置 session 到初始状态：清空结果、恢复参与者、恢复库存。"""
        for participant in self.session.participants:
            participant.status = ParticipantStatus.ACTIVE
        for prize in self.session.prizes:
            prize.reset()
        self.session.results.clear()