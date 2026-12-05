PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS hierarchy_nodes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    parent_code TEXT,
    ticks INTEGER NOT NULL,
    structure_formula TEXT,
    FOREIGN KEY (parent_code) REFERENCES hierarchy_nodes(code)
);

CREATE TABLE IF NOT EXISTS klein_nodes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    x INTEGER NOT NULL CHECK(x BETWEEN 0 AND 4),
    y INTEGER NOT NULL CHECK(y BETWEEN 0 AND 4),
    z INTEGER NOT NULL CHECK(z BETWEEN 0 AND 4),
    is_mobius_twist INTEGER DEFAULT 0,
    acts_count INTEGER DEFAULT 0,
    last_act_hash TEXT,
    UNIQUE(x, y, z)
);

CREATE TABLE IF NOT EXISTS quorum_acts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cycle_tick INTEGER NOT NULL,
    owner_a TEXT CHECK(owner_a IN ('FOR', 'AGAINST', 'ABSTAIN')),
    owner_b TEXT CHECK(owner_b IN ('FOR', 'AGAINST', 'ABSTAIN')),
    owner_c TEXT CHECK(owner_c IN ('FOR', 'AGAINST', 'ABSTAIN')),
    plan_b TEXT CHECK(plan_b IN ('FOR', 'AGAINST', 'ESCALATE_504', 'NONE')),
    total_weight INTEGER NOT NULL,
    decision TEXT NOT NULL,
    klein_node_id INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (klein_node_id) REFERENCES klein_nodes(id)
);

CREATE TABLE IF NOT EXISTS fibonacci_distributions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quorum_act_id INTEGER,
    net_profit REAL NOT NULL,
    f_13 REAL NOT NULL,
    f_8 REAL NOT NULL,
    f_5 REAL NOT NULL,
    f_3 REAL NOT NULL,
    f_2 REAL NOT NULL,
    recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (quorum_act_id) REFERENCES quorum_acts(id)
);

CREATE TABLE IF NOT EXISTS gaudi_states (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quorum_act_id INTEGER,
    macro_tick INTEGER NOT NULL,
    sector_168 INTEGER NOT NULL,
    phase_24 INTEGER NOT NULL,
    phase_21 INTEGER NOT NULL,
    invariant_hex TEXT NOT NULL,
    cache_line_hex TEXT NOT NULL,
    klein_node_id INTEGER,
    recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (quorum_act_id) REFERENCES quorum_acts(id),
    FOREIGN KEY (klein_node_id) REFERENCES klein_nodes(id)
);

CREATE TABLE IF NOT EXISTS gaudi_specs (
    key TEXT PRIMARY KEY,
    value_json TEXT
);

CREATE TABLE IF NOT EXISTS gaudi_states (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quorum_act_id INTEGER,
    macro_tick INTEGER NOT NULL,
    sector_168 INTEGER NOT NULL,
    phase_24 INTEGER NOT NULL,
    phase_21 INTEGER NOT NULL,
    invariant_hex TEXT NOT NULL,
    cache_line_hex TEXT NOT NULL,
    klein_node_id INTEGER,
    recorded_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS gaudi_specs (
    key TEXT PRIMARY KEY,
    value_json TEXT
);

CREATE TABLE IF NOT EXISTS euler_kernel_links (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    macro_tick INTEGER NOT NULL,
    active_modules TEXT NOT NULL,
    invariant_hex TEXT NOT NULL,
    klein_node_id INTEGER,
    synced_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
