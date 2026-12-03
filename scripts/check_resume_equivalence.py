"""Phase 3 pre-check (Phase 1 audit LOW 8; DV26). Needs the GPU for a few minutes.

For R-A and V-B (seed 1, the exact Phase 1 training config, default mode):
1. old-vs-new code: a fresh 2-epoch run with the CURRENT train.py must reproduce
   the first two epochs of the Phase 1 run (train loss, val-clean accuracy,
   skipped steps) exactly. The LR schedule length is E, as in Phase 1, so the
   first two epochs are the same computation. This shows the DV26 change
   (segment logging) is result-neutral.
2. resume equivalence: a run stopped after epoch 1 and resumed from last.pt in a
   NEW process up to epoch 2 must give bitwise identical model weights and the
   same history as the uninterrupted 2-epoch run.
Each segment runs in its own process (as a real resume does). Training images and
val-clean only. Scratch files go to checkpoints/precheck/ (git-ignored) and are
replaced on every call. Output: results/phase3_precheck.json, with the hashes of all files
that Phase 3 freezes and the software environment (phase3.py requires both to be unchanged).
Optimizer, GradScaler and RNG states are compared too. Refuses to run before Phase 2 ends.

Usage: python scripts/check_resume_equivalence.py
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
TMP = ROOT / "checkpoints" / "precheck"
CELLS = ("R-A", "V-B")
HIST_KEYS = ("train_loss", "val_clean_acc", "skipped_steps_total", "lr_end")


def segment(cell: str, tag: str, stop: int) -> None:
    from vitcnn import data as D
    from vitcnn.provenance import head
    from vitcnn.train import RunConfig, train_run
    ref = json.loads((ROOT / "results" / "runs" / "phase1" / "train" / cell / "s1.json").read_text(encoding="utf-8"))
    cfg = RunConfig(**{**ref["config"], "run_id": f"precheck/{cell}/{tag}", "save_checkpoints": False,
                       "stop_after_epochs": stop, "kind": "precheck"})
    split = json.loads((ROOT / "configs" / "split_indices.json").read_text(encoding="utf-8"))
    x, y = D.load_train()
    res = train_run(cfg, x[split["train"]], y[split["train"]], x[split["val_clean"]], y[split["val_clean"]],
                    results_dir=TMP / "runs", ckpt_root=TMP / "ckpt", log=lambda m: print(m, flush=True),
                    provenance={"name": "precheck", "commit": head()})
    print("SEGMENT", cell, tag, res["status"], len(res["history"]), flush=True)


def call_segment(cell: str, tag: str, stop: int) -> int:
    return subprocess.call([sys.executable, "-X", "utf8", str(Path(__file__)), "--segment", cell, tag, str(stop)],
                           cwd=ROOT)


def weights_equal(a: Path, b: Path) -> tuple[bool, float]:
    import torch
    ma = torch.load(a, map_location="cpu", weights_only=False)["model"]
    mb = torch.load(b, map_location="cpu", weights_only=False)["model"]
    if ma.keys() != mb.keys():
        return False, float("inf")
    linf = 0.0
    same = True
    for k in ma:
        if not torch.equal(ma[k], mb[k]):
            same = False
            if ma[k].is_floating_point():
                linf = max(linf, float((ma[k].float() - mb[k].float()).abs().max()))
    return same, linf


def _equal(a, b) -> bool:
    """Recursive bitwise equality of nested state (tensors, dicts, lists, numpy RNG tuples)."""
    import numpy as np
    import torch
    if isinstance(a, torch.Tensor):
        return isinstance(b, torch.Tensor) and a.dtype == b.dtype and a.shape == b.shape and torch.equal(a, b)
    if isinstance(a, np.ndarray):
        return isinstance(b, np.ndarray) and np.array_equal(a, b)
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    return a == b


def state_equal(a: Path, b: Path) -> dict:
    """Optimizer, GradScaler and RNG states of two last.pt files (audit finding 9)."""
    import torch
    sa = torch.load(a, map_location="cpu", weights_only=False)
    sb = torch.load(b, map_location="cpu", weights_only=False)
    return {k: _equal(sa[k], sb[k]) for k in ("opt", "scaler", "rng", "step")}


def hist(h: list, n: int) -> list:
    return [{k: e[k] for k in HIST_KEYS} for e in h[:n]]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--segment", nargs=3, metavar=("CELL", "TAG", "STOP"))
    ap.add_argument("--cells", nargs="+", default=list(CELLS),
                    help="cells to check (default R-A V-B = the Phase 3 pre-check)")
    ap.add_argument("--out", default="results/phase3_precheck.json",
                    help="output JSON (post-Phase-3 extra check: results/phase3_resume_check_extra.json, "
                         "Phase 3 audit LOW 3)")
    args = ap.parse_args()
    if args.segment:
        c, t, s = args.segment
        segment(c, t, int(s))
        return
    from vitcnn.provenance import TRAINING_FILES, atomic_write_json, environment, file_hashes, head, require_clean
    if not (ROOT / "results" / "phase2" / "phase2_report.json").exists():
        raise SystemExit("Phase 2 is not finished; the pre-check must not share the GPU with it (audit finding 2)")
    if TMP.exists():
        shutil.rmtree(TMP)
    frozen = TRAINING_FILES + ["scripts/phase3.py"]   # = phase3.freeze_files()
    try:
        require_clean(frozen)   # raises if git fails or a frozen file is uncommitted
        committed = True
    except RuntimeError as e:
        print("NOT COMMITTED:", e, flush=True)
        committed = False
    out = {"train_py_sha256": file_hashes(["src/vitcnn/train.py"])["src/vitcnn/train.py"], "git_head": head(),
           "files": file_hashes(frozen), "environment": environment(), "frozen_files_committed": committed,
           "env": {k: os.environ.get(k) for k in ("VITCNN_DUTY", "OMP_NUM_THREADS", "MKL_NUM_THREADS")},
           "cells": {}}
    out_path = ROOT / args.out
    if out_path.resolve() == (ROOT / "results" / "phase3_precheck.json").resolve() and out_path.exists() \
            and json.loads(out_path.read_text(encoding="utf-8")).get("pass"):
        raise SystemExit("results/phase3_precheck.json already passed (Phase 3 gate record); use --out for a new check")
    out["cells_checked"] = list(args.cells)
    for cell in args.cells:
        rcs = [call_segment(cell, "full2", 2), call_segment(cell, "res", 1), call_segment(cell, "res", 2)]
        d = {"exit_codes": rcs}
        if any(rcs):
            d["pass"] = False
            out["cells"][cell] = d
            continue
        ref = json.loads((ROOT / "results" / "runs" / "phase1" / "train" / cell / "s1.json").read_text(encoding="utf-8"))
        full = json.loads((TMP / "runs" / "precheck" / cell / "full2.json").read_text(encoding="utf-8"))
        resd = json.loads((TMP / "runs" / "precheck" / cell / "res.json").read_text(encoding="utf-8"))
        d["old_vs_new_history_equal"] = hist(full["history"], 2) == hist(ref["history"], 2)
        d["phase1_history_2ep"], d["new_history_2ep"] = hist(ref["history"], 2), hist(full["history"], 2)
        same, linf = weights_equal(TMP / "ckpt" / "precheck" / cell / "full2" / "last.pt",
                                   TMP / "ckpt" / "precheck" / cell / "res" / "last.pt")
        d["resume_weights_bitwise_equal"], d["resume_weights_linf"] = same, linf
        d["resume_history_equal"] = hist(resd["history"], 2) == hist(full["history"], 2)
        d["resume_state_equal"] = state_equal(TMP / "ckpt" / "precheck" / cell / "full2" / "last.pt",
                                              TMP / "ckpt" / "precheck" / cell / "res" / "last.pt")
        d["resume_segments"] = [(s["start_epoch"], s["end_epoch"]) for s in resd.get("segments", [])]
        d["segments_recorded"] = d["resume_segments"] == [(0, 1), (1, 2)]
        d["pass"] = all(d[k] for k in ("old_vs_new_history_equal", "resume_weights_bitwise_equal",
                                       "resume_history_equal", "segments_recorded"))             and all(d["resume_state_equal"].values())
        out["cells"][cell] = d
    out["pass"] = all(v["pass"] for v in out["cells"].values()) and out["frozen_files_committed"]
    atomic_write_json(out_path, out)
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["pass"] else 1)


if __name__ == "__main__":
    main()
