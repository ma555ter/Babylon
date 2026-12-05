import sys, os, json, sqlite3
sys.path.insert(0, os.path.abspath('.'))
from http.server import HTTPServer, SimpleHTTPRequestHandler
from core.gaudi_coprocessor import GaudiProcessor
from scripts.euler_bridge import sync_euler_to_babylon

DB_PATH = 'db/babylon.db'

class BabylonHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/state':
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            q_acts = cur.execute("SELECT COUNT(*) FROM quorum_acts").fetchone()[0]
            e_acts = cur.execute("SELECT COUNT(*) FROM euler_kernel_links").fetchone()[0]
            nodes = [dict(r) for r in cur.execute("SELECT id, x, y, z, is_mobius_twist, acts_count, last_act_hash FROM klein_nodes ORDER BY id")]
            last_gaudi = cur.execute("SELECT * FROM gaudi_states ORDER BY id DESC LIMIT 1").fetchone()
            last_euler = cur.execute("SELECT * FROM euler_kernel_links ORDER BY id DESC LIMIT 1").fetchone()
            conn.close()
            self.send_json({
                'total_acts': q_acts + e_acts,
                'quorum_acts': q_acts,
                'euler_acts': e_acts,
                'nodes': nodes,
                'last_gaudi': dict(last_gaudi) if last_gaudi else None,
                'last_euler': dict(last_euler) if last_euler else None
            })
        else:
            super().do_GET()

    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        raw = self.rfile.read(length).decode('utf-8') if length > 0 else '{}'
        data = json.loads(raw)
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()

        if self.path == '/api/vote':
            w = sum(33 for k in ('owner_a', 'owner_b', 'owner_c') if data[k] == 'FOR') + (1 if data['plan_b'] == 'FOR' else 0)
            decision = 'ACCEPTED (≥67%)' if w >= 67 else ('ESCALATED TO 504' if data['plan_b'] == 'ESCALATE_504' else 'REJECTED (<67%)')
            tick = (cur.execute("SELECT COUNT(*) FROM quorum_acts").fetchone()[0] % 504) + 1
            klein_id = ((tick - 1) % 125) + 1
            twist = cur.execute("SELECT is_mobius_twist FROM klein_nodes WHERE id = ?", (klein_id,)).fetchone()[0]

            g = GaudiProcessor.step_m504(tick, w, twist)
            act_hash = g['invariant_hex'][2:14]

            cur.execute("INSERT INTO quorum_acts (cycle_tick, owner_a, owner_b, owner_c, plan_b, total_weight, decision, klein_node_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (tick, data['owner_a'], data['owner_b'], data['owner_c'], data['plan_b'], w, decision, klein_id))
            act_id = cur.lastrowid
            cur.execute("INSERT INTO gaudi_states (quorum_act_id, macro_tick, sector_168, phase_24, phase_21, invariant_hex, cache_line_hex, klein_node_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (act_id, g['macro_tick'], g['sector_168'], g['phase_24'], g['phase_21'], g['invariant_hex'], g['cache_line_hex'], klein_id))
            cur.execute("UPDATE klein_nodes SET acts_count = acts_count + 1, last_act_hash = ? WHERE id = ?", (act_hash, klein_id))
            conn.commit()
            conn.close()
            self.send_json({'status': 'ok', 'tick': tick, 'weight': w, 'decision': decision, 'klein_id': klein_id, 'gaudi': g})

        elif self.path == '/api/euler':
            conn.close()
            sync_euler_to_babylon()
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            last_e = dict(conn.execute("SELECT * FROM euler_kernel_links ORDER BY id DESC LIMIT 1").fetchone())
            conn.close()
            self.send_json({'status': 'ok', 'euler': last_e})

        elif self.path == '/api/distribute':
            profit = float(data.get('net_profit', 2700050))
            u = profit / 21.0
            res = {'net_profit': profit, 'f_13': round(u*13, 2), 'f_8': round(u*8, 2), 'f_5': round(u*5, 2), 'f_3': round(u*3, 2), 'f_2': round(u*2, 2)}
            last_act = cur.execute("SELECT MAX(id) FROM quorum_acts").fetchone()[0]
            cur.execute("INSERT INTO fibonacci_distributions (quorum_act_id, net_profit, f_13, f_8, f_5, f_3, f_2) VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (last_act, res['net_profit'], res['f_13'], res['f_8'], res['f_5'], res['f_3'], res['f_2']))
            conn.commit()
            conn.close()
            self.send_json(res)

    def send_json(self, obj):
        body = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

def ensure_db():
    os.makedirs('db', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    with open('db/schema.sql', 'r', encoding='utf-8') as sf:
        conn.executescript(sf.read())
    cur = conn.cursor()
    if cur.execute("SELECT COUNT(*) FROM hierarchy_nodes").fetchone()[0] == 0:
        cur.executemany("INSERT INTO hierarchy_nodes VALUES (NULL, ?, ?, ?, ?)", [
            ('ROOT_504', None, 504, '3 x 168t • Global Plan B'),
            ('N168_A', 'ROOT_504', 168, '[H24: 7x24] ⊗ [H21: 8x21]'),
            ('N168_B', 'ROOT_504', 168, '[H24: 7x24] ⊗ [H21: 8x21]'),
            ('N168_C', 'ROOT_504', 168, '[H24: 7x24] ⊗ [H21: 8x21]')
        ])
    if cur.execute("SELECT COUNT(*) FROM klein_nodes").fetchone()[0] == 0:
        cur.executemany("INSERT INTO klein_nodes (x,y,z,is_mobius_twist) VALUES (?,?,?,?)",
                        [(x, y, z, 1 if z in (1, 3) else 0) for x in range(5) for y in range(5) for z in range(5)])
    conn.commit()
    conn.close()

if __name__ == '__main__':
    ensure_db()
    port = int(os.environ.get('PORT', 8080))
    print(f"Babylon !i GAUDI + Euler-OS Server запущен на порту {port}")
    HTTPServer(('0.0.0.0', port), BabylonHandler).serve_forever()
