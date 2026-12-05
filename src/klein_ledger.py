import hashlib
import json
from dataclasses import dataclass, field

@dataclass
class KleinNode:
    coords: tuple[int, int, int]
    record: dict | None = None
    subcluster: dict[int, "KleinNode"] = field(default_factory=dict)

class FractalKleinLedger:
    """
    Топологический 3D-реестр (бутылка Клейна 5x5x5, 125 узлов)
    для неизменяемой фиксации протоколов концерна Babylon.
    """
    def __init__(self):
        self.root_cluster: dict[int, KleinNode] = {}
        self.total_records = 0

    @staticmethod
    def _hash_key(payload: dict) -> int:
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
        return int.from_bytes(hashlib.blake2b(raw, digest_size=8).digest(), "little")

    @staticmethod
    def key_to_klein_coords(key: int) -> tuple[int, tuple[int, int, int]]:
        idx = key % 125
        z = idx // 25
        rem = idx % 25
        y = rem // 5
        x = rem % 5
        # Перекрут Мёбиуса по четности слоя Z
        if z % 2 == 1:
            x = 4 - x
        return idx, (x, y, z)

    def commit_decision(self, category: str, data: dict) -> dict:
        entry = {"seq": self.total_records + 1, "category": category, "data": data}
        key = self._hash_key(entry)
        idx, coords = self.key_to_klein_coords(key)

        depth = 0
        cluster = self.root_cluster
        current_key = key

        # Фрактальная распаковка дочернего кластера при коллизии (аналог db_fractal_unpack)
        while idx in cluster and cluster[idx].record is not None:
            node = cluster[idx]
            cluster = node.subcluster
            current_key = (current_key // 125) ^ 0x5A
            idx, coords = self.key_to_klein_coords(current_key)
            depth += 1

        cluster[idx] = KleinNode(coords=coords, record=entry)
        self.total_records += 1

        return {
            "seq": entry["seq"],
            "klein_key_hex": hex(key),
            "cluster_idx_125": idx,
            "coords_5x5x5": coords,
            "fractal_depth": depth,
        }
