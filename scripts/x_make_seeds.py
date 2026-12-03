"""Run seeds of the exploratory replications X1 and X8 -> configs/seeds_x.json.

Seed = first 4 bytes (big-endian) of SHA256("seed|{study}|{cell}|{i}") (addendum v1 X1,
addendum v2 X8.3; same derivation as seeding.run_seed); cells R-A, R-B, V-A, V-B;
i = 1..3 main, 4..5 replacements (prereg 7), 6..20 extra spares (DV16b). Pure: no data is read. Written before the X code
freeze so that the frozen file never changes afterwards. Refuses to change existing values.

Usage: python scripts/x_make_seeds.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vitcnn.provenance import atomic_write_json  # noqa: E402
from vitcnn.x_common import make_seeds  # noqa: E402

RULE = 'SHA256("seed|{study}|{cell}|{i}")[:4] big-endian; i = 1..3 main, 4..5 replacements, 6.. extra spares'


def wanted() -> dict:
    return {s: {"rule": RULE, "S": 3, "seeds": make_seeds(s)} for s in ("x1", "x8")}


def main() -> None:
    p = ROOT / "configs" / "seeds_x.json"
    want = json.loads(json.dumps(wanted()))
    if p.exists():
        old = json.loads(p.read_text(encoding="utf-8"))
        for k, v in want.items():   # existing values may be extended, never changed
            for c, seeds in old.get(k, {}).get("seeds", {}).items():
                if any(v["seeds"][c].get(i) != s for i, s in seeds.items()):
                    raise SystemExit("configs/seeds_x.json has different values; refusing to change them")
    atomic_write_json(p, want)
    print("seeds written:", {k: v["seeds"]["R-A"]["1"] for k, v in want.items()})


if __name__ == "__main__":
    main()
