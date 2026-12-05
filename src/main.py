from bridge import load_native_lib
from klein_ledger import FractalKleinLedger
from fractal_triad import Root504Node

def main():
    print("=== Babylon: Замкнутые фрактальные ячейки 504 -> 3x168 -> (24/21) в масштабе Фибоначчи ===")
    load_native_lib("core/juvenile-sense/build/libjuvenile_sense.dylib")
    ledger = FractalKleinLedger()

    root = Root504Node()
    for idx, n in enumerate(root.nodes_168, start=1):
        n.contour_24.profit = 240_000 * idx
        n.contour_21.profit = 210_000 * idx

    summary = root.rollup_504(ledger)
    first_fib21 = summary["sub_reports"][0]["fib_21"]

    print("1. Фрактальное погружение Фибоначчи внутри N168_A.H21 (масштаб F_8=21 -> 13 + 8 -> ...):")
    print("  ->", first_fib21)
    print("\n2. Консолидированный баланс ROOT_504 (33 + 33 + 33 + 1):")
    print("  -> Итого:", summary["total_504"], "| Выплаты:", summary["root_dist"])
    print("  -> Запись в 3D-реестр Клейна:", summary["klein"])

if __name__ == "__main__":
    main()
