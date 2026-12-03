"""Addendum X-R (i): per (cell, configuration) ASR table of the Phase 2 alpha sweep.

Reporting only (prereg_addendum_exploratory X-R): seed-1 models, alpha-stage files
`a{alpha}_K200_r0`, success = union of both losses (ce | margin, the definition in
scripts/phase2.py), ASR among each model's initially correct attack-val images.
Descriptive; changes no selection or gate.

READ-ONLY on the Phase 2 cache: the script never runs an attack. If any required
npz is missing it stops (exit 2) instead of computing it, and it never writes into
results/phase2/ (phase2.py fails closed on foreign files there). Output:
results/phase2_xr/alpha_table.{json,csv}.

Usage: python scripts/phase2_xr.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402

import phase2 as P2  # noqa: E402
from vitcnn import RESULTS_DIR  # noqa: E402
from vitcnn.provenance import atomic_write_json  # noqa: E402

OUT = RESULTS_DIR / "phase2_xr"


def required_files(cache: Path) -> list[Path]:
    return [cache / f"{c}_s1" / cfg / loss / f"a{a}_K{P2.K0}_r0.npz"
            for c in P2.CELLS for cfg in P2.CONFIGS for loss in P2.LOSSES for a in P2.ALPHAS]


def main() -> int:
    rec = json.loads((RESULTS_DIR / "code_freeze_phase2_attack.json").read_text(encoding="utf-8"))
    cache_commit = P2.cache_commit(rec)
    p = P2.Phase2(smoke=False, code_commit=rec["commit"], cache_commit_=cache_commit)
    missing = [f for f in required_files(p.cache) if not f.exists()]
    if missing:
        print(f"STOP: {len(missing)} alpha-stage npz missing, e.g. {missing[0]}; this script never attacks.")
        return 2
    rows = []
    for c in P2.CELLS:
        for cfg in P2.CONFIGS:
            row = {"cell": c, "config": cfg}
            for a in P2.ALPHAS:
                s, per = p.success(c, cfg, P2.K0, a, 1, per_loss=True)
                row[f"asr_a{a}"] = p.asr(c, s)
                row[f"asr_ce_a{a}"] = p.asr(c, per["ce"])
                row[f"asr_margin_a{a}"] = p.asr(c, per["margin"])
            row["n_correct"] = int(p.correct[(c, 1)].sum())
            row["best_alpha"] = max(P2.ALPHAS, key=lambda a: (row[f"asr_a{a}"], -a))
            rows.append(row)
    mean = {str(a): float(np.mean([r[f"asr_a{a}"] for r in rows])) for a in P2.ALPHAS}
    n_best = {str(a): sum(r["best_alpha"] == a for r in rows) for a in P2.ALPHAS}
    out = {"note": "addendum X-R (i); descriptive; seed-1 models; attack-val; K=200, R=1; ce|margin",
           "cache_commit": cache_commit, "n_images": int(len(p.idxs)),
           "mean_asr_by_alpha": mean, "n_pairs_best_at_alpha": n_best, "rows": rows}
    OUT.mkdir(parents=True, exist_ok=True)
    atomic_write_json(OUT / "alpha_table.json", out)
    with open(OUT / "alpha_table.csv", "w", newline="\n", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({"mean_asr_by_alpha": mean, "n_pairs_best_at_alpha": n_best}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
