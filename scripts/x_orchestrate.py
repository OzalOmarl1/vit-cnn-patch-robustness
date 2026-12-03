"""Training orchestrator of the exploratory replications X1 / X8 (addendum v1 X1, X4 step 5;
addendum v2 X8.3, X8-S step 5; DV28, DV29). Resumable. Entry points: scripts/x1.py, scripts/x8.py.

Steps (training images and val-clean only; no attack, no test data):
1. LR pilots per cell on the study's val-clean: main prereg 2.4 rule re-applied (grid
   {0.5, 1, 2} x base LR, seed index 1, floor(E/4) epochs, recipe-B warmup 2, edge
   extension, tie tolerance 0.5 points, DV9, DV16c, DV17); the pure rule `choose_lr` is
   imported unchanged from the frozen scripts/phase1.py. No transfer of CIFAR-10 LRs.
2. Determinism re-run: the R-A 1x pilot (or the selected-LR pilot if 1x is NaN, DV9) is run
   once more with the same seed in the main mode; criterion |diff| <= 0.1 points (prereg
   2.6). If it fails the mode is NOT changed; reproducibility is reported "not verified".
3. Training: R-A, R-B, V-A, V-B, S = 3, E epochs, seed-major order. Broken run (non-finite
   loss, or final val-clean below the study threshold: X1 10 %, X8 40 %): re-run with the next
   pre-defined seed, at most 2 replacements per cell (prereg 7: indices S+1, S+2 = 4, 5). A third
   failure drops that slot and the cell continues with fewer seeds (DV16b, S_c reduction,
   reported); only if a cell ends with fewer than 2 valid runs are extra spares S+3, S+4, ...
   used until it has 2 (DV16b).
Outputs: results/<study>/{lr_selection,determinism,runs,state}.json; result JSONs
results/runs/<study>/...; compute rows "<study>,<run_id>,<hours>" in results/compute_log.csv.

Preconditions (addendum v1 X4, v2 X8-S): the Phase 4 confirmatory analysis is committed
(results/phase4_analysis.json tracked and unmodified), the X code freeze
results/code_freeze_x.json verifies, and the study's data files match its provenance.
X8 also requires X1 training to be finished (X8 runs after X1 at every step).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
PY = sys.executable
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from phase1 import acc_pt, choose_lr  # noqa: E402  (frozen pure rule, imported unchanged)

CELLS = ["R-A", "R-B", "V-A", "V-B"]
RECIPE_OF = {"R-A": "A", "R-B": "B", "V-A": "A", "V-B": "B"}
GRID = [0.5, 1.0, 2.0]
DET_TOL_PT = 0.1
S = 3
MAX_REPLACEMENTS = 2      # prereg 7
CTX = {"study": None, "commit": None, "lineage": []}


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def jdump(p: Path, obj) -> None:
    from vitcnn.provenance import atomic_write_json
    atomic_write_json(p, obj)


def out_dir() -> Path:
    return RES / CTX["study"].name


def run(cell, seed_index, epochs, lr_mult, run_id, mode, kind, warmup=None, ckpt=True) -> dict:
    out = RES / "runs" / f"{run_id}.json"
    if out.exists() and jload(out).get("status") in ("done", "broken"):
        res = jload(out)
        c = res["config"]
        want = {"mode": mode, "epochs": epochs, "lr_mult": lr_mult, "warmup_epochs": warmup,
                "save_checkpoints": ckpt}
        bad = {k: (c.get(k), v) for k, v in want.items() if c.get(k) != v}
        if (res.get("code_freeze") or {}).get("commit") not in CTX["lineage"]:
            bad["code_freeze"] = ((res.get("code_freeze") or {}).get("commit"), CTX["lineage"])
        if bad:
            raise RuntimeError(f"cached run {run_id} does not match the request/freeze: {bad}")
        return res
    args = [PY, "-X", "utf8", str(ROOT / "scripts" / f"{CTX['study'].name}_train_one.py"), "--cell", cell,
            "--seed-index", str(seed_index), "--epochs", str(epochs), "--lr-mult", str(lr_mult),
            "--run-id", run_id, "--mode", mode, "--kind", kind]
    if warmup is not None:
        args += ["--warmup", str(warmup)]
    if not ckpt:
        args += ["--no-checkpoints"]
    print(">>", run_id, flush=True)
    rc = subprocess.call(args, cwd=ROOT)
    if rc != 0 or not out.exists():
        raise RuntimeError(f"run {run_id} failed with exit code {rc}")
    res = jload(out)
    log_compute(run_id, res.get("wall_seconds", 0.0))
    return res


def log_compute(run_id: str, seconds: float) -> None:
    p = RES / "compute_log.csv"
    line = f"{CTX['study'].name},{run_id},{seconds / 3600:.3f}\n"
    if p.exists() and line in p.read_text(encoding="utf-8"):
        return
    with open(p, "a", encoding="utf-8", newline="\n") as f:
        f.write(line)


def lr_select(cell: str, E: int, mode: str) -> dict:
    P = E // 4
    warm = 2 if RECIPE_OF[cell] == "B" else None
    name = CTX["study"].name

    def evaluate(m):
        return acc_pt(run(cell, 1, P, m, f"{name}/lr/{cell}/x{m}", mode, "pilot", warm, ckpt=False))

    pts = {m: evaluate(m) for m in GRID}
    sel, log = choose_lr(pts, evaluate)
    return {"cell": cell, "points": pts, "selected": sel, "status": "ok" if sel is not None else "excluded_DV16c",
            "log": log}


def weight_linf(run_a: str, run_b: str) -> float:
    import torch
    a = torch.load(ROOT / "checkpoints" / run_a / "last.pt", map_location="cpu", weights_only=False)["model"]
    b = torch.load(ROOT / "checkpoints" / run_b / "last.pt", map_location="cpu", weights_only=False)["model"]
    return max(float((a[k].float() - b[k].float()).abs().max()) for k in a if a[k].is_floating_point())


def determinism(E: int, lr: dict, mode: str) -> dict:
    if lr["R-A"]["selected"] is None:
        return {"status": "not run (R-A excluded)"}
    name = CTX["study"].name
    m = 1.0 if lr["R-A"]["points"].get(1.0) is not None else lr["R-A"]["selected"]
    orig = f"{name}/lr/R-A/x{m}"
    rer = f"{name}/detgate/R-A/x{m}_rerun"
    r = run("R-A", 1, E // 4, m, rer, mode, "determinism", None, ckpt=False)
    o = jload(RES / "runs" / f"{orig}.json")
    d = abs(100 * (r["final_val_clean_acc"] - o["final_val_clean_acc"]))
    return {"cell": "R-A", "lr_mult": m, "runs": [orig, rer], "diff_pt": d, "tolerance_pt": DET_TOL_PT,
            "weight_linf": weight_linf(orig, rer), "mode": mode,
            "status": "verified" if d <= DET_TOL_PT else "not verified (mode unchanged)"}


def plan_train(lr: dict) -> list[tuple[str, int]]:
    live = [c for c in CELLS if lr[c]["selected"] is not None]
    return [(c, k) for k in range(1, S + 1) for c in live]


def next_seed_index(runs: list[dict], cell: str, k: int) -> tuple[int | None, str]:
    """Seed index for planned slot k of a cell (pure; prereg 7 + DV16b). Main index k first;
    after a broken run the next replacement index S + 1 + (replacements recorded for the cell),
    at most MAX_REPLACEMENTS per cell; after that the slot is dropped. A run that was
    interrupted has no record yet, so the same index is chosen again and resumes."""
    mine = [r for r in runs if r["cell"] == cell]
    if any(r["slot"] == k and r["status"] == "done" for r in mine):
        return None, "done"
    if not any(r["slot"] == k for r in mine):
        return k, "main"
    if any(r["slot"] == k and r.get("seed_role") == "dropped" for r in mine):
        return None, "dropped"
    n_rep = sum(1 for r in mine if r.get("seed_role") == "replacement")
    if n_rep < MAX_REPLACEMENTS:
        return S + 1 + n_rep, "replacement"
    return None, "dropped"


def extra_seed_index(runs: list[dict], cell: str) -> int | None:
    """DV16b: after all planned slots, while the cell has < 2 valid runs, extra spares
    S + 3, S + 4, ... (no fixed cap) (pure)."""
    mine = [r for r in runs if r["cell"] == cell]
    if sum(r["status"] == "done" for r in mine) >= 2:
        return None
    n_extra = sum(1 for r in mine if r.get("seed_role") == "extra")
    return S + 1 + MAX_REPLACEMENTS + n_extra


def check_preconditions(study) -> dict:
    from vitcnn import x_common as XC
    from vitcnn.data import file_digest
    from vitcnn.provenance import TRAINING_FILES, _git, verify_freeze
    rel = "results/phase4_analysis.json"
    if _git("ls-files", "--error-unmatch", rel).returncode != 0 or _git("diff", "--quiet", "--", rel).returncode != 0:
        raise SystemExit("addendum X4: the Phase 4 confirmatory analysis must be committed first")
    XC.step_gate(study.name, 5)
    freeze = verify_freeze(XC.X_FREEZE_NAME, expected_files=TRAINING_FILES + study.train_files())
    XC.verify_data_configs(study)
    prov = jload(out_dir() / "data_provenance.json")
    D = study.data()
    for name, path in D.train_data_files().items():
        if file_digest(path, "sha256") != prov["files_sha256"][name]:
            raise SystemExit(f"{name} does not match results/{study.name}/data_provenance.json")
    return freeze


def main(study_name: str, argv=None) -> None:
    from vitcnn.x_study import STUDIES
    CTX["study"] = study = STUDIES[study_name]
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    E = jload(ROOT / "configs" / "budget_lock.json")["E"]
    mode = jload(RES / "phase1_state.json")["mode"]
    if args.dry_run:
        print(f"{study.name}: E {E}, pilots {E // 4} epochs, mode {mode}; cells {CELLS}; S {S}; "
              f"broken < {study.broken_acc:.0%}; no_flip {study.no_flip}; "
              f"train order {[(c, k) for k in range(1, S + 1) for c in CELLS]}")
        return
    freeze = check_preconditions(study)
    CTX["commit"] = freeze["commit"]
    from vitcnn import x_common as XC_
    from vitcnn.provenance import require_clean
    CTX["lineage"] = XC_.freeze_lineage(freeze)
    require_clean(["results/phase1_state.json", "configs/budget_lock.json"])   # re-audit N5
    state_path = out_dir() / "state.json"
    jdump(state_path, {"status": "running", "E": E, "mode": mode, "freeze_commit": freeze["commit"]})
    lr = {c: lr_select(c, E, mode) for c in CELLS}
    jdump(out_dir() / "lr_selection.json", {"mode": mode, "E": E, "pilot_epochs": E // 4, "cells": lr})
    det = determinism(E, lr, mode)
    jdump(out_dir() / "determinism.json", det)
    runs_path = out_dir() / "runs.json"
    log = jload(runs_path) if runs_path.exists() else {"runs": []}
    rule = f"nonfinite loss or final val-clean < {study.broken_acc:.0%}"
    seeds_max = max(int(i) for i in jload(ROOT / "configs" / "seeds_x.json")[study.name]["seeds"]["R-A"])

    def train(cell, k, idx, why):
        if idx > seeds_max:
            raise SystemExit(f"{cell}: seed index {idx} exceeds configs/seeds_x.json ({seeds_max}); STOP")
        rid = f"{study.name}/train/{cell}/s{idx}"
        res = run(cell, idx, E, lr[cell]["selected"], rid, mode, "train")
        log["runs"].append({"cell": cell, "slot": k, "seed_index": idx, "run_id": rid, "status": res["status"],
                            "final_val_clean_acc": res["final_val_clean_acc"], "seed_role": why,
                            "broken_rule": rule})
        jdump(runs_path, log)

    for cell, k in plan_train(lr):
        while True:
            idx, why = next_seed_index(log["runs"], cell, k)
            if why == "dropped" and not any(r["slot"] == k and r.get("seed_role") == "dropped"
                                            for r in log["runs"] if r["cell"] == cell):
                log["runs"].append({"cell": cell, "slot": k, "seed_index": None, "run_id": None,
                                    "status": "dropped", "seed_role": "dropped",
                                    "note": "third failure in the cell: slot dropped (prereg 7, DV16b)"})
                jdump(runs_path, log)
            if idx is None:
                break
            train(cell, k, idx, why)
    for cell in [c for c in CELLS if lr[c]["selected"] is not None]:
        while (idx := extra_seed_index(log["runs"], cell)) is not None:
            slot = max(r["slot"] for r in log["runs"] if r["cell"] == cell) + 1
            train(cell, slot, idx, "extra")
    done = {c: sorted(r["slot"] for r in log["runs"] if r["cell"] == c and r["status"] == "done") for c in CELLS}
    jdump(state_path, {"status": "done", "E": E, "mode": mode, "freeze_commit": freeze["commit"],
                       "S_c": {c: len(v) for c, v in done.items()}, "determinism": det.get("status")})
    print(f"{study.name} training finished", {c: len(v) for c, v in done.items()}, flush=True)
