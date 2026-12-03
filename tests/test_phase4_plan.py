"""Phase 4 orchestrator rules (DV25): test subset, scope, order, error-as-success."""
import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("phase4", ROOT / "scripts" / "phase4.py")
P4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P4)
S = {"R-A": 5, "R-B": 5, "V-A": 5, "V-B": 5, "R-Bm": 5, "V-Bm": 5, "V-A-long": 3}


def test_subset_first_100_per_block():
    full = list(range(2000))
    sub = P4.subset_dv25(full)
    assert len(sub) == 1000 and sub[:100] == list(range(100)) and sub[100:200] == list(range(200, 300))


def test_subset_on_real_index_file_is_unique():
    import json
    full = json.loads((ROOT / "configs" / "test_subset_indices.json").read_text(encoding="utf-8"))["test_subset"]
    sub = P4.subset_dv25(full)
    assert len(set(sub)) == 1000 and set(sub) < set(full)


def _runs():
    p1 = {"runs": [{"cell": c, "slot": 1, "run_id": f"p1/{c}/1", "status": "done"} for c in P4.CELLS]
          + [{"cell": "V-A", "slot": k, "run_id": f"p1/V-A/{k}", "status": "done"} for k in (2, 3)]}
    p3 = {"runs": [{"cell": c, "slot": k, "run_id": f"p3/{c}/{k}", "status": "done"}
                   for k in range(2, 6) for c in P4.CELLS if (c, k) not in {("V-A", 2), ("V-A", 3)}]
          + [{"cell": "V-A-long", "slot": k, "run_id": f"p3/VAL/{k}", "status": "done"} for k in (1, 2, 3)]}
    return p1, p3


def test_models_and_work_list_scope():
    p1, p3 = _runs()
    mods = P4.models(p1, p3, S)
    assert len(mods) == 33 and mods[-1]["cell"] == "V-A-long"
    wl = P4.work_list(mods, cstar=4, c4=4)
    n = {}
    for m, cfg in wl:
        n.setdefault(m["cell"], set()).add(cfg)
    for c in P4.MAIN4:
        assert n[c] == set(P4.CONFIGS)
    for c in ("R-Bm", "V-Bm", "V-A-long"):
        assert n[c] == {"s4a"}
    assert len(wl) == 4 * 5 * 5 + 2 * 5 + 3                 # 113 units
    first = P4.passes(4, 4)[0]
    k = sum(1 for m, cfg in wl if cfg in first)
    assert all(cfg in first for _, cfg in wl[:k])           # pass 1 before pass 2


def test_passes_dedup_and_cover():
    a, b = P4.passes(8, 4)
    assert a == ["s8a", "s4a", "s4o"] and set(a) | set(b) == set(P4.CONFIGS)


def test_error_after_retry_counts_as_success():
    z = {"success": np.array([0, 0, 1, 0], bool), "error": np.array([1, 0, 0, 1], bool),
         "ran": np.array([1, 1, 1, 0], bool)}
    assert P4.effective_success([z]).tolist() == [True, False, True, False]
