import sys, os, json, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "my-euler-app" / "src"))

from core.gaudi_coprocessor import GaudiProcessor

DB_PATH = ROOT / "db" / "babylon.db"

def sync_euler_to_babylon():
    modules = ["Euler-Kernel", "Quantum-Field", "Info-Field"]
    mode = "STANDALONE_FALLBACK"

    try:
        import bridge
        if bridge.OS_DIR.exists():
            modules = sorted([d.name for d in bridge.OS_DIR.iterdir() if d.is_dir() and not d.name.startswith(".")])
            mode = "LIVE_OS_LINKED"
    except Exception:
        pass

    conn = sqlite3.connect(str(DB_PATH))
    cur = conn.cursor()

    # Берём следующий такт макроцикла M504
    prev_ticks = cur.execute("SELECT COUNT(*) FROM euler_kernel_links").fetchone()[0]
    tick = (prev_ticks % 504) + 1
    klein_id = ((tick - 1) % 125) + 1
    twist = cur.execute("SELECT is_mobius_twist FROM klein_nodes WHERE id = ?", (klein_id,)).fetchone()[0]

    # Вычисляем инвариант через процессор GAUDI (!i) с весом 100% (полный контур Эйлера)
    g = GaudiProcessor.step_m504(tick, 100, twist)
    inv_hex = g["invariant_hex"]
    short_hash = "EULER_" + inv_hex[2:10]

    cur.execute(
        "INSERT INTO euler_kernel_links (macro_tick, active_modules, invariant_hex, klein_node_id) VALUES (?, ?, ?, ?)",
        (tick, json.dumps(modules), inv_hex, klein_id)
    )
    cur.execute(
        "INSERT INTO gaudi_states (quorum_act_id, macro_tick, sector_168, phase_24, phase_21, invariant_hex, cache_line_hex, klein_node_id) VALUES (NULL, ?, ?, ?, ?, ?, ?, ?)",
        (g["macro_tick"], g["sector_168"], g["phase_24"], g["phase_21"], inv_hex, g["cache_line_hex"], klein_id)
    )
    cur.execute(
        "UPDATE klein_nodes SET acts_count = acts_count + 1, last_act_hash = ? WHERE id = ?",
        (short_hash, klein_id)
    )

    conn.commit()
    conn.close()
    print(f"[EULER-BRIDGE | {mode}] Такт M504 #{tick} | Модули: {modules} | Инвариант GAUDI: {inv_hex} -> Узел Клейна #{klein_id}")

if __name__ == "__main__":
    sync_euler_to_babylon()
