from dataclasses import dataclass
from enum import Enum

class Vote(Enum):
    APPROVE = 1
    REJECT = -1
    ABSTAIN = 0

@dataclass
class Stakeholder:
    name: str
    share: int
    cycle_ticks: int
    is_plan_b: bool = False

class ConcernEngine:
    def __init__(self, plan_b_holder: str = "Arbiter_Alpha"):
        self.owners = [
            Stakeholder("Owner_A", 33, 166),
            Stakeholder("Owner_B", 33, 166),
            Stakeholder("Owner_C", 33, 166),
            Stakeholder("Plan_B", 1, 6, is_plan_b=True),
        ]
        self.plan_b_holder = plan_b_holder
        self.tick = 0
        self.plan_b_active = False

    def evaluate_resolution(self, votes: dict[str, Vote], strategic_veto_enabled: bool = False) -> dict:
        major_yes = sum(o.share for o in self.owners if not o.is_plan_b and votes.get(o.name) == Vote.APPROVE)
        major_no = sum(o.share for o in self.owners if not o.is_plan_b and votes.get(o.name) == Vote.REJECT)
        plan_b_vote = votes.get("Plan_B", Vote.ABSTAIN)

        if strategic_veto_enabled:
            self.plan_b_active = False
            if major_no > 0:
                return {"tick_504": self.tick % 504, "yes_share": major_yes, "decision": "BLOCKED_BY_STRATEGIC_VETO"}
            if major_yes == 99:
                return {"tick_504": self.tick % 504, "yes_share": 99, "decision": "PASSED_UNANIMOUS_99"}
            return {"tick_504": self.tick % 504, "yes_share": major_yes, "decision": "INSUFFICIENT_STRATEGIC_QUORUM"}

        if major_yes >= 66:
            self.plan_b_active = False
            total_yes = major_yes + (1 if plan_b_vote == Vote.APPROVE else 0)
            status = "PASSED_MAJORITY_66"
        elif major_no >= 66:
            self.plan_b_active = False
            total_yes = major_yes
            status = "REJECTED_MAJORITY_66"
        elif major_yes == 33 and major_no == 33:
            self.plan_b_active = True
            if plan_b_vote == Vote.APPROVE:
                total_yes, status = 34, "PASSED_BY_PLAN_B_34_VS_33"
            elif plan_b_vote == Vote.REJECT:
                total_yes, status = 33, "REJECTED_BY_PLAN_B_33_VS_34"
            else:
                total_yes, status = 33, "DEADLOCK_33_VS_33"
        else:
            self.plan_b_active = False
            total_yes, status = major_yes, "NO_QUORUM"

        return {
            "tick_504": self.tick % 504,
            "yes_share": total_yes,
            "plan_b_triggered": self.plan_b_active,
            "decision": status,
        }

    def distribute_dividends(self, net_profit: int) -> dict:
        if net_profit < 0:
            raise ValueError("Чистая прибыль не может быть отрицательной")
        owner_payout = (net_profit * 33) // 100
        plan_b_base = (net_profit * 1) // 100
        remainder = net_profit - (3 * owner_payout + plan_b_base)
        plan_b_total = plan_b_base + remainder
        assert 3 * owner_payout + plan_b_total == net_profit
        return {
            "Owner_A": owner_payout,
            "Owner_B": owner_payout,
            "Owner_C": owner_payout,
            "Plan_B_Reserve": plan_b_total,
            "remainder_absorbed": remainder,
        }

    def replace_plan_b(self, votes: dict[str, Vote], new_holder: str) -> dict:
        major_yes = sum(o.share for o in self.owners if not o.is_plan_b and votes.get(o.name) == Vote.APPROVE)
        if major_yes >= 66:
            old_holder = self.plan_b_holder
            self.plan_b_holder = new_holder
            return {"status": "REPLACED", "old_holder": old_holder, "new_holder": new_holder, "quorum": major_yes}
        return {"status": "DENIED_INSUFFICIENT_QUORUM", "current_holder": self.plan_b_holder, "quorum": major_yes}
