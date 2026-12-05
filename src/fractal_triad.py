from dataclasses import dataclass, field
from concern_fsm import ConcernEngine, Vote
from klein_ledger import FractalKleinLedger

def fib(n: int) -> int:
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a

@dataclass
class FibonacciCell:
    """
    Замкнутая фрактальная ячейка с масштабом Фибоначчи F_n = F_{n-1} + F_{n-2}.
    Рекурсивно порождает вложенные подструктуры по золотому сечению (Major ~61.8%, Minor ~38.2%).
    """
    cell_id: str
    fib_index: int
    depth: int = 0
    major_subcell: "FibonacciCell | None" = None
    minor_subcell: "FibonacciCell | None" = None
    value: int = 0

    @property
    def scale(self) -> int:
        return fib(self.fib_index)

    def unfold_recursive(self, min_index: int = 3) -> "FibonacciCell":
        """Рекурсивная распаковка вложенных подструктур до квантового порога min_index."""
        if self.fib_index > min_index:
            self.major_subcell = FibonacciCell(
                cell_id=f"{self.cell_id}.F{self.fib_index - 1}",
                fib_index=self.fib_index - 1,
                depth=self.depth + 1,
            ).unfold_recursive(min_index)
            self.minor_subcell = FibonacciCell(
                cell_id=f"{self.cell_id}.F{self.fib_index - 2}",
                fib_index=self.fib_index - 2,
                depth=self.depth + 1,
            ).unfold_recursive(min_index)
        return self

    def distribute_by_golden_ratio(self, amount: int) -> dict:
        """Фрактальное распределение ресурса внутри замкнутой ячейки (F_{n-1}/F_n и F_{n-2}/F_n)."""
        self.value = amount
        if not self.major_subcell or not self.minor_subcell:
            return {"cell": self.cell_id, "scale": self.scale, "value": amount}
        f_total = self.scale
        major_amt = (amount * self.major_subcell.scale) // f_total
        minor_amt = amount - major_amt  # Замкнутый баланс без потерь
        return {
            "cell": self.cell_id,
            "scale": f_total,
            "value": amount,
            "major": self.major_subcell.distribute_by_golden_ratio(major_amt),
            "minor": self.minor_subcell.distribute_by_golden_ratio(minor_amt),
        }

@dataclass
class HarmonicSubNode:
    """Уровень 2: внутренний контур (24 или 21) внутри узла 168 с вложенным фракталом Фибоначчи."""
    node_id: str
    harmonic: int          # 24 или 21 (F_8)
    slots_in_168: int      # 7 или 8 (F_6)
    fib_core: FibonacciCell = field(init=False)
    profit: int = 0

    def __post_init__(self):
        # Для H21 масштаб F_8 = 21 (13 + 8), для H24 масштаб F_7 = 13 (8 + 5) как ядро управления
        start_idx = 8 if self.harmonic == 21 else 7
        self.fib_core = FibonacciCell(cell_id=f"{self.node_id}.Fib", fib_index=start_idx).unfold_recursive(min_index=4)

@dataclass
class Triad168Node:
    """Уровень 1: замкнутая ячейка 168 (LCM(24, 21)), содержащая контуры 24 и 21."""
    node_id: str
    title: str
    parent: "Root504Node"
    cycle_ticks: int = 168
    engine: ConcernEngine = field(default_factory=ConcernEngine)
    contour_24: HarmonicSubNode = field(init=False)
    contour_21: HarmonicSubNode = field(init=False)

    def __post_init__(self):
        self.contour_24 = HarmonicSubNode(node_id=f"{self.node_id}.H24", harmonic=24, slots_in_168=7)
        self.contour_21 = HarmonicSubNode(node_id=f"{self.node_id}.H21", harmonic=21, slots_in_168=8)

    def resolve_with_plan_b(self, votes: dict[str, Vote], ledger: FractalKleinLedger, root_votes: dict[str, Vote] | None = None) -> dict:
        res = self.engine.evaluate_resolution(votes)
        res["node_id"] = self.node_id
        if res["decision"] == "DEADLOCK_33_VS_33" and root_votes is not None:
            root_res = self.parent.engine.evaluate_resolution(root_votes)
            res["final_decision"] = f"ESCALATED_TO_504:{root_res['decision']}"
        else:
            res["final_decision"] = res["decision"]
        res["klein"] = ledger.commit_decision(f"VOTE_168_{self.node_id}", res)
        return res

    def collect_168_profit(self, ledger: FractalKleinLedger) -> dict:
        fib_24 = self.contour_24.fib_core.distribute_by_golden_ratio(self.contour_24.profit)
        fib_21 = self.contour_21.fib_core.distribute_by_golden_ratio(self.contour_21.profit)
        total = self.contour_24.profit + self.contour_21.profit
        dist = self.engine.distribute_dividends(total)
        klein_ref = ledger.commit_decision(f"ROLLUP_168_{self.node_id}", {
            "node_168": self.node_id,
            "total_168": total,
            "fib_21_tree": fib_21,
            "dist_33_33_33_1": dist,
        })
        return {"node_id": self.node_id, "total": total, "fib_21": fib_21, "fib_24": fib_24, "klein": klein_ref}

@dataclass
class Root504Node:
    """Уровень 0: корневая замкнутая ячейка 504 = 3 * 168."""
    node_id: str = "ROOT_504"
    cycle_ticks: int = 504
    engine: ConcernEngine = field(default_factory=lambda: ConcernEngine(plan_b_holder="Global_Plan_B"))
    nodes_168: list[Triad168Node] = field(default_factory=list)

    def __post_init__(self):
        for code, title in [("A", "Триада 168-A"), ("B", "Триада 168-B"), ("C", "Триада 168-C")]:
            nid = f"N168_{code}"
            self.nodes_168.append(Triad168Node(node_id=nid, title=title, parent=self, engine=ConcernEngine(plan_b_holder=f"PlanB_{nid}")))

    def rollup_504(self, ledger: FractalKleinLedger) -> dict:
        sub_reports = [n.collect_168_profit(ledger) for n in self.nodes_168]
        total_504 = sum(r["total"] for r in sub_reports)
        root_dist = self.engine.distribute_dividends(total_504)
        klein_ref = ledger.commit_decision("ROLLUP_504_ROOT", {"root": self.node_id, "total_504": total_504, "dist": root_dist})
        return {"total_504": total_504, "root_dist": root_dist, "sub_reports": sub_reports, "klein": klein_ref}
