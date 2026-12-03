"""X code freeze, step 4 (prereg addendum v1 X4; addendum v2 X8-S: "X kod dondurması (X8
modülleri dahil)"). Writes results/code_freeze_x.json, commits it and tags `x-freeze-v1`.

Preconditions: the Phase 4 confirmatory analysis (results/phase4_analysis.json) and the
X0/X3 analysis (results/x0_x3_analysis.json) are committed (addendum order steps 2-3).
Covered files: the frozen main training, attack and Phase 4 evaluation/analysis files (their
hashes are recorded again, addendum v1 N8d) and every X file. The X3b location cut points
(addendum v1 X3b, N7) are written into the record. X8's data-derived configs are NOT in the
record (created at X8 step 5); they are verified against results/x8/data_provenance.json.

X-alpha (scripts/phase2_xalpha.py) is NOT in the X freeze (re-audit 2026-11-28 N2, DV33): it is a CIFAR-10
attack-val check of the main study (DV27 g iii, DV32 a), verifies the phase2_attack freeze itself and records
its code commit; it is counted in the X budget only.
A re-freeze with --compatible (only under a DV that states the change cannot alter X results) keeps the
lineage, so existing X artefacts stay valid (`x_common.freeze_lineage`; re-audit N3).

Usage: python scripts/x_freeze.py [--deviation DVxx [--compatible]]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

X_FILES = ["src/vitcnn/x_common.py", "src/vitcnn/x_study.py", "src/vitcnn/x_data.py", "src/vitcnn/x8_data.py",
           "scripts/x_train_one.py", "scripts/x_orchestrate.py", "scripts/x_attackval_lib.py",
           "scripts/x_eval_lib.py", "scripts/x_analysis_lib.py", "scripts/x_make_seeds.py",
           "scripts/x_budget.py", "scripts/x_holm.py", "scripts/x_freeze.py", "scripts/x0_x3_analysis.py",
           "scripts/x1.py", "scripts/x1_train_one.py", "scripts/x1_setup_data.py", "scripts/x1_attackval.py",
           "scripts/x1_eval_test.py", "scripts/x1_analysis.py",
           "scripts/x8.py", "scripts/x8_train_one.py", "scripts/x8_convert_svhn.py", "scripts/x8_make_test_subset.py",
           "scripts/x8_attackval.py", "scripts/x8_eval_test.py", "scripts/x8_analysis.py",
           "scripts/dv25_estimate.py",
           "configs/seeds_x.json", "configs/split_indices_x1.json", "configs/normalization_x1.json",
           "configs/test_subset_indices_x1.json"]


def freeze_files() -> list[str]:
    from vitcnn.provenance import ATTACK_FILES, TRAINING_FILES
    import phase4 as P4
    return list(dict.fromkeys(TRAINING_FILES + ATTACK_FILES + P4.freeze_files() + X_FILES))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--deviation", default=None)
    ap.add_argument("--compatible", action="store_true")
    args = ap.parse_args()
    if args.compatible and not args.deviation:
        raise SystemExit("--compatible needs --deviation DVxx")
    from vitcnn import provenance as PV
    for rel in ("results/phase4_analysis.json", "results/x0_x3_analysis.json"):
        if PV._git("ls-files", "--error-unmatch", rel).returncode != 0 or PV._git("diff", "--quiet", "--", rel).returncode:
            raise SystemExit(f"{rel} must be committed before the X freeze (addendum X4 steps 2-3)")
    files = freeze_files()
    rec = PV.record_freeze("x", files, deviation=args.deviation,
                           artefact_dirs=(RES / "runs" / "x1", RES / "runs" / "x8", ROOT / "checkpoints" / "x1",
                                          ROOT / "checkpoints" / "x8", RES / "x1" / "attackval", RES / "x8"),
                           compatible=args.compatible)
    import x0_x3_analysis as X3
    cstar = json.loads((RES / "phase4_analysis.json").read_text(encoding="utf-8"))["c_star"]
    cuts, _ = X3.location_bins(cstar)
    path = RES / "code_freeze_x.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["x3b_cut_points"] = {"c_star": cstar, "cuts": cuts.tolist()}
    PV.atomic_write_json(path, data)
    rel = path.relative_to(ROOT).as_posix()
    if PV._git("ls-files", "--error-unmatch", rel).returncode != 0 or PV._git("diff", "--quiet", "--", rel).returncode:
        PV.commit_record(path, f"X code freeze ({args.deviation or 'addendum v1 X4 / v2 X8-S step 4'})",
                         "x-freeze-v1" if not args.deviation else f"x-freeze-{args.deviation}")
    print("X freeze", rec["commit"], len(files), "files")


if __name__ == "__main__":
    main()
