"""Phase 1 orchestrator (prereg 2.4, 2.6, 7, 9; DV1, DV6, DV9). Resumable.

Steps
1. LR grid pilots ({0.5, 1, 2} x base LR, seed 1, floor(E/4) epochs, B warmup 2)
   for the six cells; edge-extension rule; selection on final val-clean.
2. Determinism gate with the 1x pilots of R-A and V-B (or the selected-LR pilot
   if the 1x point is NaN, DV9): rerun in default mode; if it fails, two
   deterministic runs compared with each other; if those pass, everything is
   redone in deterministic mode (LR pilots included); if they fail: STOP.
3. Seed-1 training of the six cells (E epochs) and V-A seeds 2-3; broken-run
   rule with at most 2 replacements per cell (spare seed indices); a third
   failure is a STOP.
4. Summary: results/phase1_summary.json (val-clean only; no attack, no test data).

A STOP writes results/phase1_state.json with status "STOP" and exits with code 3.
Usage: python scripts/phase1.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
PY = sys.executable
CELLS = ["R-A", "R-B", "V-A", "V-B", "R-Bm", "V-Bm"]
RECIPE_OF = {"R-A": "A", "R-B": "B", "V-A": "A", "V-B": "B", "R-Bm": "Bm", "V-Bm": "Bm"}
GRID = [0.5, 1.0, 2.0]
TIE_PT = 0.5          # percentage points (prereg 2.4)
DET_TOL_PT = 0.1      # prereg 2.6
MAX_REPLACEMENTS = 2  # prereg 7


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def jdump(p: Path, obj) -> None:
    sys.path.insert(0, str(ROOT / "src"))
    from vitcnn.provenance import atomic_write_json
    atomic_write_json(p, obj)


FREEZE = {"commit": None}   # set in main(); cached runs must come from the same freeze


class DeterminismError(RuntimeError):
    """train_one.py exited with code 4: an op without a deterministic implementation (DV3)."""


def run(cell, seed_index, epochs, lr_mult, run_id, mode, kind, warmup=None, ckpt=True, seed_cell=None) -> dict:
    out = RES / "runs" / f"{run_id}.json"
    if out.exists() and jload(out).get("status") in ("done", "broken"):
        res = jload(out)
        c = res["config"]
        want = {"mode": mode, "epochs": epochs, "lr_mult": lr_mult, "warmup_epochs": warmup}
        bad = {k: (c.get(k), v) for k, v in want.items() if c.get(k) != v}
        if (res.get("code_freeze") or {}).get("commit") not in {FREEZE["commit"], *FREEZE.get("compatible", ())}:
            bad["code_freeze"] = ((res.get("code_freeze") or {}).get("commit"), FREEZE["commit"])
        if bad:
            raise RuntimeError(f"cached run {run_id} does not match the request/freeze: {bad}")
        return res
    args = [PY, "-X", "utf8", str(ROOT / "scripts" / "train_one.py"), "--cell", cell, "--seed-index", str(seed_index),
            "--epochs", str(epochs), "--lr-mult", str(lr_mult), "--run-id", run_id, "--mode", mode, "--kind", kind]
    if warmup is not None:
        args += ["--warmup", str(warmup)]
    if not ckpt:
        args += ["--no-checkpoints"]
    if seed_cell:
        args += ["--seed-cell", seed_cell]
    print(">>", run_id, flush=True)
    rc = subprocess.call(args, cwd=ROOT)
    if rc == 4:
        raise DeterminismError(f"run {run_id}: no deterministic implementation (DV3)")
    if rc != 0 or not out.exists():
        raise RuntimeError(f"run {run_id} failed with exit code {rc}")
    res = jload(out)
    log_compute(run_id, res.get("wall_seconds", 0.0))
    return res


def reconcile_compute() -> None:
    """Rewrite the phase-1 rows of compute_log.csv from ALL run JSONs and last.pt
    files (also runs that crashed or exited non-zero)."""
    import torch
    rows = {}
    for jf in (RES / "runs" / "phase1").rglob("*.json"):
        r = jload(jf)
        rows[jf.relative_to(RES / "runs").with_suffix("").as_posix()] = r.get("wall_seconds", 0.0)
    for lp in (ROOT / "checkpoints" / "phase1").rglob("last.pt"):
        rid = lp.parent.relative_to(ROOT / "checkpoints").as_posix()
        if rid not in rows:
            rows[rid] = torch.load(lp, map_location="cpu", weights_only=False).get("wall_seconds", 0.0)
    p = RES / "compute_log.csv"
    keep = [ln for ln in p.read_text(encoding="utf-8").splitlines() if not ln.startswith("phase1,")] if p.exists() else ["phase,item,gpu_hours"]
    keep += [f"phase1,{k},{v / 3600:.3f}" for k, v in sorted(rows.items())]
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text("\n".join(keep) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(p)


def log_compute(run_id: str, seconds: float) -> None:
    """Append GPU wall time of a finished run to results/compute_log.csv (prereg 8)."""
    p = RES / "compute_log.csv"
    line = f"phase1,{run_id},{seconds / 3600:.3f}\n"
    if p.exists() and line in p.read_text(encoding="utf-8"):
        return
    with open(p, "a", encoding="utf-8", newline="\n") as f:
        f.write(line)


def acc_pt(res: dict) -> float | None:
    """Final val-clean accuracy in percentage points; None if the point failed (NaN loss)."""
    if res["nonfinite_steps"]:
        return None
    return 100.0 * res["final_val_clean_acc"]


def choose_lr(pts: dict, evaluate) -> tuple[float | None, list[str]]:
    """Pure LR rule (prereg 2.4, DV9). pts: {mult: acc_pt or None (NaN)} for the
    3-point grid; evaluate(mult) trains one extension point and returns its acc
    (or None). Returns (selected multiplier or None for STOP, log)."""
    valid = {m: a for m, a in pts.items() if a is not None}
    if not valid:  # all failed: one lower point (edge rule direction); DV16(c): then 0.125x
        for low in (0.25, 0.125):
            pts[low] = evaluate(low)
            if pts[low] is not None:
                return low, [f"only {low}x valid"]
        return None, ["all LR points failed incl. 0.25x and 0.125x (DV16c)"]
    best = max(valid, key=lambda m: (valid[m], -abs(m - 1.0)))
    a1 = valid.get(1.0)
    if a1 is None:  # DV9: 1x NaN -> best valid point, no tie tolerance, no extension
        return best, ["1x NaN: best valid point (DV9)"]
    if valid[best] - a1 <= TIE_PT:
        return 1.0, ["tie tolerance -> 1x"]
    if best in (0.5, 2.0):
        ext = 0.25 if best == 0.5 else 4.0
        pts[ext] = evaluate(ext)
        sel = ext if (pts[ext] is not None and pts[ext] > valid[best]) else best
        return sel, [f"edge rule: extension {ext} -> selected {sel}"]
    return best, ["best point (1x NaN)"]


def lr_select(cell: str, E: int, mode: str) -> dict:
    P = E // 4
    warm = 2 if RECIPE_OF[cell] in ("B", "Bm") else None

    def evaluate(m):
        return acc_pt(run(cell, 1, P, m, f"phase1/lr/{mode}/{cell}/x{m}", mode, "pilot", warm, ckpt=False))

    pts = {m: evaluate(m) for m in GRID}
    sel, log = choose_lr(pts, evaluate)
    return {"cell": cell, "points": pts, "selected": sel, "status": "ok" if sel is not None else "STOP", "log": log}


def weight_linf(run_a: str, run_b: str) -> float:
    import torch
    a = torch.load(ROOT / "checkpoints" / run_a / "last.pt", map_location="cpu", weights_only=False)["model"]
    b = torch.load(ROOT / "checkpoints" / run_b / "last.pt", map_location="cpu", weights_only=False)["model"]
    return max(float((a[k].float() - b[k].float()).abs().max()) for k in a if a[k].is_floating_point())


def determinism_gate(E: int, lr_default: dict) -> dict:
    P = E // 4
    gate = {"tolerance_pt": DET_TOL_PT, "attempts": []}
    gate_cells = [c for c in ("R-A", "V-B") if c in lr_default]
    for cell in gate_cells:
        m = 1.0 if lr_default[cell]["points"].get(1.0) is not None else lr_default[cell]["selected"]
        warm = 2 if RECIPE_OF[cell] in ("B", "Bm") else None
        orig = f"phase1/lr/default/{cell}/x{m}"
        rer = f"phase1/detgate/default/{cell}/x{m}_rerun"
        r = run(cell, 1, P, m, rer, "default", "determinism", warm, ckpt=False)
        o = jload(RES / "runs" / f"{orig}.json")
        d = abs(100 * (r["final_val_clean_acc"] - o["final_val_clean_acc"]))
        gate["attempts"].append({"step": 1, "cell": cell, "lr_mult": m, "runs": [orig, rer], "diff_pt": d,
                                 "weight_linf": weight_linf(orig, rer)})
    if all(a["diff_pt"] <= DET_TOL_PT for a in gate["attempts"]):
        gate.update(status="pass", mode="default")
        return gate
    for cell in gate_cells:
        m = next(a["lr_mult"] for a in gate["attempts"] if a["cell"] == cell)
        warm = 2 if RECIPE_OF[cell] in ("B", "Bm") else None
        ids = [f"phase1/detgate/deterministic/{cell}/x{m}_run{k}" for k in (1, 2)]
        try:
            rs = [run(cell, 1, P, m, i, "deterministic", "determinism", warm, ckpt=False) for i in ids]
        except DeterminismError as e:  # DV3: only a missing deterministic implementation is a gate failure
            gate["attempts"].append({"step": 2, "cell": cell, "error": str(e)})
            gate.update(status="STOP", mode=None)
            return gate
        d = abs(100 * (rs[0]["final_val_clean_acc"] - rs[1]["final_val_clean_acc"]))
        gate["attempts"].append({"step": 2, "cell": cell, "lr_mult": m, "runs": ids, "diff_pt": d,
                                 "weight_linf": weight_linf(*ids)})
    if all(a["diff_pt"] <= DET_TOL_PT for a in gate["attempts"] if a["step"] == 2):
        gate.update(status="pass", mode="deterministic")
    else:
        gate.update(status="STOP", mode=None)
    return gate


def verify_data() -> None:
    """Training files must match the Phase 0 provenance hashes."""
    sys.path.insert(0, str(ROOT / "src"))
    from vitcnn import data as D
    prov = jload(RES / "phase0" / "data_provenance.json")
    for name, digest in prov["files_sha256"].items():
        if name == D.TEST_FILE:
            continue  # test file is not opened here
        if D.file_digest(D.DATA_DIR / D.FOLDER / name, "sha256") != digest:
            raise SystemExit(f"data file {name} does not match provenance")


def main() -> None:
    sys.path.insert(0, str(ROOT / "src"))
    import argparse
    from vitcnn.provenance import TRAINING_FILES, record_freeze
    ap = argparse.ArgumentParser()
    ap.add_argument("--compatible", action="store_true",
                    help="the DV declares the code change result-neutral; runs of the previous freeze stay valid")
    ap.add_argument("--deviation", default=None, help="DV id (must exist in docs/deviations.md): re-freeze and/or apply the DV16 continuation paths after a STOP")
    args = ap.parse_args()
    state_path = RES / "phase1_state.json"
    if state_path.exists() and jload(state_path).get("status") == "STOP" and not args.deviation:
        raise SystemExit("phase 1 is in STOP state; continue only with a DV reference (DV6, DV16)")
    from vitcnn import provenance as PV
    rec = record_freeze("phase1_training", TRAINING_FILES, deviation=args.deviation,
                        artefact_dirs=(RES / "runs" / "phase1", ROOT / "checkpoints" / "phase1"),
                        compatible=args.compatible)  # prereg 2.3
    rec_path = RES / "code_freeze_phase1_training.json"
    rel = rec_path.relative_to(ROOT).as_posix()
    if PV._git("ls-files", "--error-unmatch", rel).returncode != 0 or PV._git("diff", "--quiet", "--", rel).returncode != 0:
        tag = "train-freeze-v1" if not args.deviation else f"train-freeze-{args.deviation}"
        PV.commit_record(rec_path, f"Phase 1 training code freeze ({args.deviation or 'prereg 2.3'})", tag)
    FREEZE["commit"] = rec["commit"]
    FREEZE["compatible"] = set(rec.get("compatible_commits", []))
    verify_data()
    dv = args.deviation
    lock = jload(ROOT / "configs" / "budget_lock.json")
    E = lock["E"]
    state = {"E": E}
    lr_def = {c: lr_select(c, E, "default") for c in CELLS}
    jdump(RES / "lr_selection_default_mode.json", lr_def)
    excluded = []
    if any(v["status"] == "STOP" for v in lr_def.values()):
        if not dv:
            jdump(state_path, {**state, "status": "STOP", "reason": "LR grid: all points failed", "lr": lr_def})
            sys.exit(3)
        excluded = [c for c, v in lr_def.items() if v["status"] == "STOP"]   # DV16(c)
    gate = determinism_gate(E, {c: v for c, v in lr_def.items() if c not in excluded})
    if gate["status"] == "STOP" and dv:   # DV16(a): continue in default mode, report the differences
        gate.update(status="STOP_continued_default", mode="default", deviation=dv)
    jdump(RES / "determinism_gate.json", gate)
    if gate["status"] == "STOP":
        jdump(state_path, {**state, "status": "STOP", "reason": "determinism gate failed in both modes"})
        sys.exit(3)
    mode = gate["mode"]
    lr = lr_def if mode == "default" else {c: lr_select(c, E, mode) for c in CELLS if c not in excluded}
    if mode != "default" and any(v["status"] == "STOP" for v in lr.values()):
        if not dv:
            jdump(state_path, {**state, "status": "STOP", "reason": "LR grid (deterministic mode): all points failed"})
            sys.exit(3)
        excluded += [c for c, v in lr.items() if v["status"] == "STOP"]
    jdump(RES / "lr_selection.json", {"mode": mode, "E": E, "pilot_epochs": E // 4, "cells": lr,
                                      "excluded_cells_DV16c": excluded})

    seeds_cfg = jload(ROOT / "configs" / "seeds.json")
    planned = [(c, k) for c, k in [(c, 1) for c in CELLS] + [("V-A", 2), ("V-A", 3)] if c not in excluded]
    runs_log = jload(RES / "phase1_runs.json") if (RES / "phase1_runs.json").exists() else {"runs": [], "replacements": {}}
    for cell, k in planned:
        if any(r["cell"] == cell and r["slot"] == k and r["status"] == "done" for r in runs_log["runs"]):
            continue
        idx = k
        while True:
            rid = f"phase1/train/{cell}/s{idx}"
            res = run(cell, idx, E, lr[cell]["selected"], rid, mode, "train")
            entry = {"cell": cell, "slot": k, "seed_index": idx, "run_id": rid, "status": res["status"],
                     "final_val_clean_acc": res["final_val_clean_acc"], "broken_reason": res["broken_reason"]}
            if entry not in runs_log["runs"]:
                runs_log["runs"].append(entry)
            jdump(RES / "phase1_runs.json", runs_log)
            if res["status"] == "done":
                break
            used = runs_log["replacements"].get(cell, 0)
            if used >= MAX_REPLACEMENTS and not dv:
                jdump(state_path, {**state, "status": "STOP", "reason": f"third broken run in {cell}"})
                sys.exit(3)
            if used >= seeds_cfg["spares"]:
                jdump(state_path, {**state, "status": "STOP", "reason": f"all spare seeds broken in {cell}"})
                sys.exit(3)
            runs_log["replacements"][cell] = used + 1
            idx = seeds_cfg["max_seeds"][cell] + used + 1   # spare seed indices
    accs = {}
    for r in runs_log["runs"]:
        if r["status"] == "done":
            accs.setdefault(r["cell"], []).append(100 * r["final_val_clean_acc"])
    live = [c for c in CELLS if c not in excluded]
    seed1 = {c: next(100 * r["final_val_clean_acc"] for r in runs_log["runs"]
                     if r["cell"] == c and r["slot"] == 1 and r["status"] == "done") for c in live}
    cell_mean = {c: sum(accs[c]) / len(accs[c]) for c in live}   # mean over available seeds (prereg 6)
    contrasts = {"H1/H2/H3": ["R-A", "R-B", "V-A", "V-B"], "H4": ["R-B", "V-B", "R-Bm", "V-Bm"]}
    flag = {k: {"max_pairwise_diff_pt": max(cell_mean[a] - cell_mean[b] for a in v for b in v),
                "warning": max(cell_mean[a] - cell_mean[b] for a in v for b in v) > 3.0}
            for k, v in contrasts.items() if all(c in cell_mean for c in v)}
    jdump(RES / "phase1_summary.json", {"E": E, "mode": mode, "lr_selected": {c: lr[c]["selected"] for c in live},
                                        "excluded_cells_DV16c": excluded,
                                        "val_clean_seed1_pt": seed1, "val_clean_all_pt": accs, "val_clean_cell_mean_pt": cell_mean,
                                        "clean_accuracy_flag_preliminary": flag,
                                        "note": "val-clean only; preliminary flag is a warning, not a decision (prereg 6)"})
    reconcile_compute()
    jdump(state_path, {**state, "status": "done", "mode": mode})
    print("phase 1 finished", flush=True)


if __name__ == "__main__":
    main()
