"""Full test-set clean accuracy of every final model (prereg 2.5; DV32 e; Phase 4 audit finding 5).

Prereg 2.5 names the full test-set clean accuracy as a Phase 4 quantity. The Phase 4 orchestrator
measured clean accuracy only on the DV25 1,000-image subset. This script measures it on all 10,000
test images, once per model, with the same numerics as Phase 4 (TF32 off, cuDNN benchmark off).
No attack. Test access goes through the gated, logged path (`load_test_images(phase4=True)`).
Checkpoints are loaded with their SHA256 verified (`evaluation.load_model`).
Descriptive; it changes no analysis, label or flag (the confirmatory flags stay those of
results/phase4_analysis.json, computed on the attacked subset).

Output: results/phase4_fulltest_clean.json (per model, cell mean/sd, largest pairwise difference of
cell means for the H1-H3 cells and for the H4 cells, same 3-point rule as the flag).

Usage: python scripts/phase4_fulltest_clean.py --phase4
"""
from __future__ import annotations

import argparse
import statistics
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import phase4 as P4  # noqa: E402  (frozen; only helpers are used)

OUT = ROOT / "results" / "phase4_fulltest_clean.json"
FAMILIES = {"H1/H2/H3": ["R-A", "R-B", "V-A", "V-B"], "H4": ["R-B", "R-Bm", "V-B", "V-Bm"]}


def max_pairwise(means: dict[str, float], cells: list[str]) -> float:
    """Largest absolute difference between two cell means (pure; tested)."""
    return max(abs(means[a] - means[b]) for a, b in combinations(cells, 2))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase4", action="store_true", help="required to open the test images (prereg 2.5)")
    args = ap.parse_args()
    if not args.phase4:
        raise SystemExit("pass --phase4 to open the test images")
    import torch
    from vitcnn import data as D
    from vitcnn import evaluation as EV
    from vitcnn.provenance import atomic_write_json, head
    RES = ROOT / "results"
    lock = P4.jload(ROOT / "configs" / "budget_lock.json")
    mode = P4.jload(RES / "phase1_state.json")["mode"]
    P4.set_numerics(mode)
    mods = P4.models(P4.jload(RES / "phase1_runs.json"), P4.jload(RES / "phase3_runs.json"), lock["S"])
    x, y = D.load_test_images("Phase 4 (DV32 e): full test-set clean accuracy, no attack", phase4=True)
    rows = {}
    for m in mods:
        epoch = 2 * lock["E"] if m["cell"] == "V-A-long" else lock["E"]
        model = EV.load_model(m["run_id"], epoch)
        with torch.no_grad():
            correct = EV.clean_correct(model, x, y)
        rows[m["run_id"]] = {"cell": m["cell"], "slot": m["slot"], "epoch": epoch,
                             "n": int(len(y)), "clean_acc_pt": 100.0 * float(correct.mean())}
        print(m["run_id"], round(rows[m["run_id"]]["clean_acc_pt"], 2), flush=True)
        del model
        torch.cuda.empty_cache()
    cells = {}
    for r in rows.values():
        cells.setdefault(r["cell"], []).append(r["clean_acc_pt"])
    cell_stats = {c: {"S": len(v), "mean_pt": statistics.fmean(v),
                      "sd_pt": statistics.stdev(v) if len(v) > 1 else None} for c, v in cells.items()}
    means = {c: s["mean_pt"] for c, s in cell_stats.items()}
    fam = {k: {"max_pairwise_diff_pt": max_pairwise(means, v), "over_3pt": max_pairwise(means, v) > 3.0}
           for k, v in FAMILIES.items()}
    atomic_write_json(OUT, {"note": "DV32 e; descriptive; full CIFAR-10 test set (10,000 images); no attack; "
                                    "confirmatory flags stay those of results/phase4_analysis.json",
                            "code_commit": head(), "mode": mode, "models": rows, "cells": cell_stats,
                            "families": fam})
    print("done", {k: round(v["max_pairwise_diff_pt"], 2) for k, v in fam.items()}, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
