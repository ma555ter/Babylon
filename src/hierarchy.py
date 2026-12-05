from dataclasses import dataclass, field
from concern_fsm import ConcernEngine, Vote
from klein_ledger import FractalKleinLedger

@dataclass
class ProjectUnit:
    """Уровень 2 иерархии: проектный юнит / SPV с тактом 24 (операции) или 21 (R&D/аудит)."""
    code: str
    title: str
    division_code: str
    harmonic_ticks: int = 24    # 24 (7 юнитов на 168) или 21 (8 юнитов на 168)
    budget: int = 0
    net_revenue: int = 0

    def execute_contract(self, expense: int, revenue: int, ledger: FractalKleinLedger) -> dict:
        if expense > self.budget:
            raise ValueError(f"Недостаточно бюджета в {self.code}: {self.budget} < {expense}")
        self.budget -= expense
        profit = revenue - expense
        self.net_revenue += profit
        klein_ref = ledger.commit_decision(f"UNIT_EXEC_{self.code}", {
            "level": "TIER_2_UNIT",
            "unit": self.code,
            "division": self.division_code,
            "harmonic": self.harmonic_ticks,
            "expense": expense,
            "revenue": revenue,
            "net_profit": profit,
        })
        return {"unit": self.code, "profit": profit, "remaining_budget": self.budget, "klein": klein_ref}


@dataclass
class Division:
    """Уровень 1 иерархии: операционный дивизион внутри концерна Babylon."""
    code: str
    title: str
    curator_owner: str
    holding_stake: int = 100
    subcycle_ticks: int = 168
    budget: int = 0
    units: dict[str, ProjectUnit] = field(default_factory=dict)

    def allocate_budget(self, amount: int, ledger: FractalKleinLedger) -> dict:
        self.budget += amount
        klein_ref = ledger.commit_decision(f"DIV_BUDGET_{self.code}", {
            "level": "TIER_1_DIVISION",
            "division": self.code,
            "curator": self.curator_owner,
            "allocated": amount,
            "total_budget": self.budget,
            "subcycle_168": self.subcycle_ticks,
        })
        return {"division": self.code, "budget": self.budget, "klein": klein_ref}

    def spawn_unit(self, unit_code: str, title: str, seed_budget: int, harmonic_ticks: int, ledger: FractalKleinLedger) -> ProjectUnit:
        if harmonic_ticks not in (24, 21):
            raise ValueError("Гармоника юнита должна быть 24 (168/7) или 21 (168/8)")
        if seed_budget > self.budget:
            raise ValueError(f"Недостаточно бюджета в дивизионе {self.code}")
        self.budget -= seed_budget
        unit = ProjectUnit(code=unit_code, title=title, division_code=self.code, harmonic_ticks=harmonic_ticks, budget=seed_budget)
        self.units[unit_code] = unit
        ledger.commit_decision(f"SPAWN_UNIT_{unit_code}", {
            "level": "TIER_2_UNIT",
            "unit": unit_code,
            "division": self.code,
            "harmonic": harmonic_ticks,
            "seed_budget": seed_budget,
        })
        return unit

    def harvest_units_profit(self) -> int:
        total = sum(u.net_revenue for u in self.units.values())
        for u in self.units.values():
            u.net_revenue = 0
        return total


class BabylonHierarchy:
    """Полная 3-уровневая вертикаль: Холдинг (0) -> Дивизионы (1) -> Проектные юниты (2)."""
    def __init__(self, holding: ConcernEngine, ledger: FractalKleinLedger):
        self.holding = holding
        self.ledger = ledger
        self.divisions: dict[str, Division] = {}

    def create_division(self, code: str, title: str, curator_owner: str, votes: dict[str, Vote]) -> dict:
        res = self.holding.evaluate_resolution(votes)
        if not res["decision"].startswith("PASSED"):
            return {"status": "REJECTED_BY_HOLDING", "details": res}
        div = Division(code=code, title=title, curator_owner=curator_owner)
        self.divisions[code] = div
        klein_ref = self.ledger.commit_decision("CREATE_DIVISION", {
            "level": "TIER_1_DIVISION",
            "code": code,
            "curator": curator_owner,
        })
        return {"status": "CREATED", "division": div.code, "klein": klein_ref}

    def cascade_funds(self, total_fund: int, weights: dict[str, int]) -> list[dict]:
        assert sum(weights.values()) == 100
        results, allocated_sum = [], 0
        codes = list(weights.keys())
        for i, code in enumerate(codes):
            amt = (total_fund - allocated_sum) if i == len(codes) - 1 else (total_fund * weights[code]) // 100
            allocated_sum += amt
            results.append(self.divisions[code].allocate_budget(amt, self.ledger))
        return results

    def rollup_profit_to_holding(self) -> dict:
        """Консолидация прибыли с Уровня 2 через Уровень 1 в Уровень 0 и выплата 33+33+33+1."""
        div_profits = {code: div.harvest_units_profit() for code, div in self.divisions.items()}
        total_profit = sum(div_profits.values())
        dividends = self.holding.distribute_dividends(total_profit)
        klein_ref = self.ledger.commit_decision("HOLDING_ROLLUP_DIVIDENDS", {
            "level": "TIER_0_HOLDING",
            "by_division": div_profits,
            "total_profit": total_profit,
            "dividends": dividends,
        })
        return {"by_division": div_profits, "total_profit": total_profit, "dividends": dividends, "klein": klein_ref}
