"""Phase 3 orchestrator: remaining seeds (prereg 2.6, 7, 8, 9; DV13, DV25, DV26). Resumable.

Plan (training images and val-clean only; no attack, no test data):
- seeds 2..S of R-A, R-B, V-B, R-Bm, V-Bm and seeds 4..S of V-A (seed 1 of every
  cell and V-A seeds 2-3 come from Phase 1), E epochs, the LR and execution mode
  selected in Phase 1 (results/lr_selection.json);
- exploratory V-A-long: seeds 1..3, 2E epochs, the LR selected for V-A (prereg 2.1, 2.4).
Order: seed index first, then cell (all cells get seed 2 before any cell gets seed 3),
V-A-long last, so an interruption leaves a balanced design (DV26).

Rules
- Broken-run rule (prereg 7): next spare seed index; at most 2 replacements per cell,
  counted together with Phase 1; a third broken run is a STOP (exit code 3). The number of
  replacements is DERIVED from the recorded broken runs (no separate counter), so a restart
  after a crash resumes the same spare seed (audit finding 1). With --deviation the run
  continues after a STOP (prereg 9 step 3) until the spare seeds are used up.
- Phase 2 must be finished (results/phase2/phase2_report.json); if a gate failed, Phase 3
  starts only with a --deviation id (prereg 9).
- Code freeze `phase3_training` = training files of Phase 1 + this script (DV26).
  The Phase 1 audit LOW 8 pre-check (scripts/check_resume_equivalence.py) must have
  passed with the frozen train.py before any Phase 3 run starts.
- Every launch of train_one.py is logged with UTC start/end and exit code to
  results/logs/phase3_launches.jsonl (Phase 1 audit LOW 7).
- T_max (prereg 8): runs are completed; an overrun is reported, not acted on.

Usage: python scripts/phase3.py [--deviation DVxx [--compatible]] [--dry-run]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
PY = sys.executable
CELLS = ["R-A", "R-B", "V-A", "V-B", "R-Bm", "V-Bm"]
RECIPE_OF = {"R-A": "A", "R-B": "B", "V-A": "A", "V-B": "B", "R-Bm": "Bm", "V-Bm": "Bm", "V-A-long": "A"}
PHASE1_SLOTS = {(c, 1) for c in CELLS} | {("V-A", 2), ("V-A", 3)}
MAX_REPLACEMENTS = 2   # prereg 7
FREEZE_NAME = "phase3_training"
LAUNCH_LOG = RES / "logs" / "phase3_launches.jsonl"
ENV_KEYS = ("VITCNN_DUTY", "OMP_NUM_THREADS", "MKL_NUM_THREADS")
CELL_SPEC = {"R-A": ("resnet18", "A"), "R-B": ("resnet18", "B"), "V-A": ("vit", "A"), "V-B": ("vit", "B"),
             "R-Bm": ("resnet18", "Bm"), "V-Bm": ("vit", "Bm"), "V-A-long": ("vit", "A")}

sys.path.insert(0, str(ROOT / "src"))


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def jdump(p: Path, obj) -> None:
    from vitcnn.provenance import atomic_write_json
    atomic_write_json(p, obj)


def utc() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def freeze_files() -> list[str]:
    from vitcnn.provenance import TRAINING_FILES
    return TRAINING_FILES + ["scripts/phase3.py"]


def plan(S: dict, E: int, lr: dict) -> list[dict]:
    """Ordered list of slots (pure; tested)."""
    out = []
    for k in range(2, max(S[c] for c in CELLS) + 1):
        for c in CELLS:
            if k <= S[c] and (c, k) not in PHASE1_SLOTS:
                out.append({"cell": c, "slot": k, "epochs": E, "lr_mult": lr[c]})
    for k in range(1, S.get("V-A-long", 0) + 1):
        out.append({"cell": "V-A-long", "slot": k, "epochs": 2 * E, "lr_mult": lr["V-A"]})
    return out


def spare_index(max_seeds: dict, cell: str, used: int) -> int:
    """Seed index of the (used+1)-th replacement: S_max + used + 1 (DV10, DV16)."""
    return max_seeds[cell] + used + 1


def n_broken(cell: str, p1: dict, p3: dict) -> int:
    """Distinct broken runs of the cell in Phase 1 and Phase 3 (= replacements needed so far)."""
    return len({r["run_id"] for r in p1["runs"] + p3["runs"] if r["cell"] == cell and r["status"] == "broken"})


def next_index(cell: str, slot: int, p1: dict, p3: dict, max_seeds: dict, spares: int,
               continue_after_stop: bool):
    """Seed index to train next for (cell, slot), "done", or "STOP" (pure; tested).
    Every broken run consumed one spare in recording order, so after the latest broken
    attempt of this slot the next spare is S_max + n_broken(cell)."""
    att = [r for r in p3["runs"] if r["cell"] == cell and r["slot"] == slot]
    if any(r["status"] == "done" for r in att):
        return "done"
    if not att:
        return slot
    nb = n_broken(cell, p1, p3)
    if nb > MAX_REPLACEMENTS and not continue_after_stop:
        return "STOP"
    if nb > spares:
        return "STOP"
    return max_seeds[cell] + nb


def log_launch(entry: dict) -> None:
    LAUNCH_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LAUNCH_LOG, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry) + "\n")
        f.flush()
        os.fsync(f.fileno())


class Runner:
    def __init__(self, freeze: dict, mode: str, seeds: dict, dry_run: bool = False):
        self.commit = freeze["commit"]
        self.compatible = set(freeze.get("compatible_commits", []))
        self.mode, self.seeds, self.dry = mode, seeds, dry_run

    def cached(self, run_id: str, want: dict) -> dict | None:
        out = RES / "runs" / f"{run_id}.json"
        if not out.exists() or jload(out).get("status") not in ("done", "broken"):
            return None
        res = jload(out)
        c = res["config"]
        bad = {k: (c.get(k), v) for k, v in want.items() if c.get(k) != v}
        got = (res.get("code_freeze") or {}).get("commit")
        if got not in {self.commit, *self.compatible}:
            bad["code_freeze"] = (got, self.commit)
        if bad:
            raise RuntimeError(f"cached run {run_id} does not match the request/freeze: {bad}")
        return res

    def run(self, cell: str, seed_index: int, epochs: int, lr_mult: float, run_id: str) -> dict:
        arch, recipe = CELL_SPEC[cell]
        want = {"mode": self.mode, "epochs": epochs, "lr_mult": lr_mult, "warmup_epochs": None,
                "seed": self.seeds[cell][str(seed_index)], "arch": arch, "recipe": recipe,
                "save_checkpoints": True, "kind": "train"}
        res = self.cached(run_id, want)
        if res is not None:
            return res
        args = [PY, "-X", "utf8", str(ROOT / "scripts" / "train_one.py"), "--cell", cell,
                "--seed-index", str(seed_index), "--epochs", str(epochs), "--lr-mult", str(lr_mult),
                "--run-id", run_id, "--mode", self.mode, "--kind", "train", "--freeze-name", FREEZE_NAME]
        print(">>", run_id, flush=True)
        if self.dry:
            return {"status": "dry-run", "final_val_clean_acc": None, "broken_reason": None}
        entry = {"run_id": run_id, "utc_start": utc(), "orchestrator_pid": os.getpid(),
                 "freeze_commit": self.commit, "env": {k: os.environ.get(k) for k in ENV_KEYS}}
        log_launch({**entry, "event": "start"})
        rc = None
        try:
            rc = subprocess.call(args, cwd=ROOT)
        finally:   # also when the orchestrator itself is interrupted (exit_code null)
            log_launch({**entry, "event": "exit", "utc_end": utc(), "exit_code": rc})
        out = RES / "runs" / f"{run_id}.json"
        if rc != 0 or not out.exists():
            raise RuntimeError(f"run {run_id} failed with exit code {rc}")
        res = jload(out)
        log_compute(run_id, res.get("wall_seconds", 0.0))
        return res


def log_compute(run_id: str, seconds: float) -> None:
    p = RES / "compute_log.csv"
    line = f"phase3,{run_id},{seconds / 3600:.3f}\n"
    if p.exists() and line in p.read_text(encoding="utf-8"):
        return
    with open(p, "a", encoding="utf-8", newline="\n") as f:
        f.write(line)


def reconcile_compute() -> None:
    """Rewrite the phase-3 rows of compute_log.csv from ALL run JSONs and last.pt files
    (also interrupted or abandoned runs; prereg 8). Same logic as phase1.reconcile_compute."""
    import torch
    rows = {}
    for jf in (RES / "runs" / "phase3").rglob("*.json"):
        rows[jf.relative_to(RES / "runs").with_suffix("").as_posix()] = jload(jf).get("wall_seconds", 0.0)
    for lp in (ROOT / "checkpoints" / "phase3").rglob("last.pt"):
        rid = lp.parent.relative_to(ROOT / "checkpoints").as_posix()
        if rid not in rows:
            rows[rid] = torch.load(lp, map_location="cpu", weights_only=False).get("wall_seconds", 0.0)
    p = RES / "compute_log.csv"
    keep = [ln for ln in p.read_text(encoding="utf-8").splitlines() if not ln.startswith("phase3,")] \
        if p.exists() else ["phase,item,gpu_hours"]
    keep += [f"phase3,{k},{v / 3600:.3f}" for k, v in sorted(rows.items())]
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text("\n".join(keep) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(p)


def check_phase2(deviation: str | None) -> dict:
    """Prereg 9: Phase 3 follows a finished Phase 2; a failed gate needs a DV continuation."""
    p = RES / "phase2" / "phase2_report.json"
    if not p.exists():
        raise SystemExit("Phase 2 is not finished (results/phase2/phase2_report.json missing)")
    rep = jload(p)
    if rep.get("split") != "attackval":
        raise SystemExit("phase2_report.json is not the attack-val report")
    if not rep.get("gates", {}).get("all_pass") and not deviation:
        raise SystemExit("a Phase 2 gate failed; continue only with a DV id (prereg 9)")
    return rep


def check_precheck(deviation: str | None) -> dict:
    """LOW 8 / DV26: the pre-check must have passed with exactly the files that will be frozen
    and the current software environment; the environment must equal Phase 1's (else a DV)."""
    from vitcnn.provenance import environment, file_hashes
    p = RES / "phase3_precheck.json"
    if not p.exists():
        raise SystemExit("results/phase3_precheck.json missing: run scripts/check_resume_equivalence.py first")
    pc = jload(p)
    env = environment()
    if not pc.get("pass"):
        raise SystemExit("Phase 3 pre-check did not pass (DV26)")
    if pc.get("files") != file_hashes(freeze_files()):
        raise SystemExit("frozen files changed since the Phase 3 pre-check; rerun it (DV26)")
    if pc.get("environment") != env:
        raise SystemExit("software environment changed since the Phase 3 pre-check; rerun it (DV26)")
    if env != jload(RES / "code_freeze_phase1_training.json").get("environment") and not deviation:
        raise SystemExit("software environment differs from the Phase 1 training freeze; needs a DV")
    return pc


def verify_data() -> None:
    from vitcnn import data as D
    prov = jload(RES / "phase0" / "data_provenance.json")
    for name, digest in prov["files_sha256"].items():
        if name == D.TEST_FILE:
            continue
        if D.file_digest(D.DATA_DIR / D.FOLDER / name, "sha256") != digest:
            raise SystemExit(f"data file {name} does not match provenance")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--deviation", default=None)
    ap.add_argument("--compatible", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="print the plan; no freeze, no training")
    args = ap.parse_args()
    from vitcnn import provenance as PV
    state_path = RES / "phase3_state.json"
    if state_path.exists() and jload(state_path).get("status") == "STOP" and not args.deviation:
        raise SystemExit("phase 3 is in STOP state; continue only with a DV reference")
    if jload(RES / "phase1_state.json").get("status") != "done":
        raise SystemExit("phase 1 is not done")
    lock = jload(ROOT / "configs" / "budget_lock.json")
    E, S = lock["E"], lock["S"]
    sel = jload(RES / "lr_selection.json")
    mode = sel["mode"]
    if jload(RES / "determinism_gate.json").get("mode") != mode:
        raise SystemExit("execution mode in lr_selection.json and determinism_gate.json differ")
    lr = {c: v["selected"] for c, v in sel["cells"].items()}
    slots = plan(S, E, lr)
    seeds_cfg = jload(ROOT / "configs" / "seeds.json")
    if args.dry_run:
        for s in slots:
            print(s)
        print(f"{len(slots)} runs; mode {mode}")
        return
    check_phase2(args.deviation)
    check_precheck(args.deviation)   # before the freeze is recorded and tagged (audit finding 4)
    verify_data()
    rec = PV.record_freeze(FREEZE_NAME, freeze_files(), deviation=args.deviation,
                           artefact_dirs=(RES / "runs" / "phase3", ROOT / "checkpoints" / "phase3"),
                           compatible=args.compatible)
    rec_path = RES / f"code_freeze_{FREEZE_NAME}.json"
    rel = rec_path.relative_to(ROOT).as_posix()
    if PV._git("ls-files", "--error-unmatch", rel).returncode != 0 or PV._git("diff", "--quiet", "--", rel).returncode != 0:
        tag = "train-freeze-phase3" if not args.deviation else f"train-freeze-phase3-{args.deviation}"
        PV.commit_record(rec_path, f"Phase 3 training code freeze ({args.deviation or 'DV26'})", tag)
    runner = Runner(rec, mode, seeds_cfg["seeds"])
    p1 = jload(RES / "phase1_runs.json")
    log_path = RES / "phase3_runs.json"
    p3 = jload(log_path) if log_path.exists() else {"runs": []}
    jdump(state_path, {"status": "running", "E": E, "mode": mode, "utc": utc()})
    try:
        for s in slots:
            cell, k = s["cell"], s["slot"]
            while True:
                idx = next_index(cell, k, p1, p3, seeds_cfg["max_seeds"], seeds_cfg["spares"], bool(args.deviation))
                if idx == "done":
                    break
                if idx == "STOP":
                    jdump(state_path, {"status": "STOP", "reason": f"third broken run (or spares used up) in {cell}",
                                       "utc": utc()})
                    sys.exit(3)
                rid = f"phase3/train/{cell}/s{idx}"
                res = runner.run(cell, idx, s["epochs"], s["lr_mult"], rid)
                entry = {"cell": cell, "slot": k, "seed_index": idx, "run_id": rid, "status": res["status"],
                         "final_val_clean_acc": res["final_val_clean_acc"], "broken_reason": res["broken_reason"]}
                if entry not in p3["runs"]:
                    p3["runs"].append(entry)
                jdump(log_path, p3)
    finally:
        reconcile_compute()
    jdump(state_path, {"status": "done", "E": E, "mode": mode, "utc": utc()})
    print("phase 3 finished", flush=True)


if __name__ == "__main__":
    main()
