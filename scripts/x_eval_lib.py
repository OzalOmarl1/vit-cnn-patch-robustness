"""Test evaluation of the exploratory replications X1 / X8 (addendum v1 X1, X4 step 7;
addendum v2 X8.4, X8-S step 7; DV28, DV29). Resumable.

The test images are opened ONLY by the entry scripts scripts/x1_eval_test.py and
scripts/x8_eval_test.py, which pass a loader callable into `run` (static unit test).

Test subset: configs/test_subset_indices_<study>.json (X1: 2,000 = 20 per class;
X8: 1,000 = 100 per class). Models: the final (epoch E) models of R-A, R-B, V-A, V-B
(S = 3; results/<study>/runs.json). Per (model, configuration), exactly as the frozen
Phase 4 evaluation (scripts/phase4.py): both losses, restarts 0..R-1 with the Phase 2 alpha,
K, R; only initially correct images are attacked; early stop per image after its first
success (DV13 iii, test evaluations only); an image whose gradient stayed non-finite after
the single retry counts as a success (prereg 4.2); random-noise control with 2R draws at the primary configuration only.
Configurations: c*_<study> aligned (primary); the CIFAR-10 c* aligned in addition if it
differs (descriptive only). Order: primary for all models (seed-major), then c*.
X8 only: clean accuracy of the 12 models on the FULL test set (addendum v2 X8.4 (1)).

Frozen code used unchanged: vitcnn.evaluation (pgd_run, noise_run, clean_correct, asr) and
from scripts/phase4.py: effective_success, atomic_savez, quarantine_if_corrupt, check_meta,
check_attack_code_matches_phase2, freeze_files. Only the data loader and the model builder
(vitcnn.x_common.load_model_x, same SHA256 check) are new (addendum v1 X-K, N8d).
Outputs: results/<study>/test/per_model.json and unit.npz files under
results/<study>/test/raw/<freeze commit>/<run_id>/<config>/ (format read by the frozen
scripts/phase4_analysis.load_data). Per-image seed strings use the split "<study>|test".
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import phase4 as P4  # noqa: E402  (frozen; imported unchanged)
from phase4 import atomic_savez, check_meta, effective_success, quarantine_if_corrupt  # noqa: E402

CELLS = ["R-A", "R-B", "V-A", "V-B"]
LOSSES = ("ce", "margin")


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def final_models(runs: list[dict]) -> list[dict]:
    """One done model per (cell, slot), seed-major (pure; tested)."""
    done = {}
    for r in runs:
        if r["status"] == "done":
            if (r["cell"], r["slot"]) in done:
                raise RuntimeError(f"two finished models for {r['cell']} slot {r['slot']}")
            done[(r["cell"], r["slot"])] = r["run_id"]
    slots = sorted({k for _, k in done})
    return [{"cell": c, "slot": k, "run_id": done[(c, k)]} for k in slots for c in CELLS if (c, k) in done]


def work_list(mods: list[dict], cstar_x: int, cstar10: int) -> list[tuple[dict, str]]:
    cfgs = list(dict.fromkeys([f"s{cstar_x}a", f"s{cstar10}a"]))
    return [(m, cfg) for cfg in cfgs for m in mods]


def check_subset_labels(y: np.ndarray, n_classes: int, per_class: int) -> None:
    if not (np.bincount(y, minlength=n_classes) == per_class).all():
        raise SystemExit(f"test subset labels are not {per_class} per class")


def run(study_name: str, open_test) -> None:
    """open_test(purpose) -> (x_all, y_all): the guarded test loader passed in by the entry script."""
    from vitcnn import evaluation as EV
    from vitcnn import provenance as PV
    from vitcnn import x_common as XC
    from vitcnn.data import canonical_sha256
    from vitcnn.seeding import set_execution_mode
    from vitcnn.x_study import STUDIES
    study = STUDIES[study_name]
    XD = study.data()
    OUT = RES / study.name
    av = jload(OUT / "attackval_report.json")      # addendum order: step 6 before step 7
    XC.step_gate(study.name, 7)
    freeze = PV.verify_freeze(XC.X_FREEZE_NAME, expected_files=P4.freeze_files() + study.eval_files()
                              + ["src/vitcnn/x_common.py", "src/vitcnn/x_study.py",
                                 f"src/vitcnn/{study.data_module.split('.')[-1]}.py"])
    XC.verify_data_configs(study)
    if av["freeze_commit"] not in XC.freeze_lineage(freeze):
        raise SystemExit("attack-val step was run under a different X freeze")
    P4.check_attack_code_matches_phase2()
    alpha, K, R = av["alpha"], av["K"], av["R"]
    cstar_x, cstar10 = av["selection"]["c_star"], av["selection"]["c_star_cifar10"]
    E, mode = av["E"], av["mode"]
    set_execution_mode(mode)
    mods = final_models(jload(OUT / "runs.json")["runs"])
    full = jload(ROOT / study.test_subset_file)["test_subset"]
    idxs = np.asarray(full)
    cache_root = OUT / "test" / "raw" / XC.artefact_commit(freeze)[:12]
    summary_path = OUT / "test" / "per_model.json"
    summary = jload(summary_path) if summary_path.exists() else {}
    meta = {"alpha": alpha, "K": K, "R": R, "c_star": cstar_x, "c_star_cifar10": cstar10, "c_4": None,
            "n_images": int(len(idxs)), "freeze_commit": freeze["commit"],
            "cache": cache_root.relative_to(ROOT).as_posix(), "test_subset_sha256": canonical_sha256(full),
            "mode": mode, "split": XD.SPLIT_TEST, "dataset": XD.DATASET, "study": study.name,
            "numerics": "float32, TF32 off (matmul and cuDNN), cuDNN benchmark off"}
    check_meta(summary.get("meta"), meta)
    todo = [(m, cfg) for m, cfg in work_list(mods, cstar_x, cstar10)
            if f"{m['run_id']}|{cfg}" not in summary.get("units", {})]
    need_full = study.full_test_clean and len(summary.get("full_test_clean_acc_pt", {})) < len(mods)
    if todo or need_full:
        xt_all, yt_all = open_test(f"{study.name}: test evaluation ({len(idxs)}-image subset"
                                          + ("; full-test clean accuracy" if need_full else "") + ")")
        x, y = xt_all[idxs], yt_all[idxs]
        check_subset_labels(y, study.n_classes, study.test_per_class)
    cur, model, correct = None, None, None
    for m, cfg in todo:
        key = f"{m['run_id']}|{cfg}"
        if cur != m["run_id"]:
            import torch
            model = None
            torch.cuda.empty_cache()
            model = XC.load_model_x(m["run_id"], E, study.n_classes)
            cc = cache_root / m["run_id"] / "clean_correct.npz"
            quarantine_if_corrupt(cc)
            if cc.exists() and np.array_equal(np.load(cc)["idxs"], idxs):
                correct = np.load(cc)["correct"]
            elif cc.exists():
                raise SystemExit(f"{cc} was computed on a different image subset")
            else:
                correct = EV.clean_correct(model, x, y)
                atomic_savez(cc, correct=correct, idxs=idxs)
            cur = m["run_id"]
        base = cache_root / m["run_id"] / cfg
        per_loss, err_any = {}, np.zeros(len(idxs), dtype=bool)
        for loss in LOSSES:
            runs, sl = [], np.zeros(len(idxs), dtype=bool)
            for r in range(R):
                path = base / loss / f"a{alpha}_K{K}_r{r}.npz"
                quarantine_if_corrupt(path)
                z = EV.pgd_run(model, x, y, idxs, XD.SPLIT_TEST, cfg, loss, K, alpha, r, path,
                               active=correct & ~sl, early_stop=True)
                runs.append(z)
                sl = effective_success(runs)
                err_any |= z["error"] & z["ran"]
            per_loss[loss] = sl & correct
        best = per_loss["ce"] | per_loss["margin"]
        primary = cfg == f"s{cstar_x}a"
        if primary:   # noise control only at the primary configuration (addendum v2 X8.4 (4))
            npath = base / f"noise_{2 * R}.npz"
            quarantine_if_corrupt(npath)
            noise = EV.noise_run(model, x, y, idxs, XD.SPLIT_TEST, cfg, 2 * R, npath) & correct
        else:
            noise = np.zeros(len(idxs), dtype=bool)
        nc = int(correct.sum())
        atomic_savez(base / "unit.npz", idxs=idxs, correct=correct, best=best, ce=per_loss["ce"],
                     margin=per_loss["margin"], noise=noise)
        summary.setdefault("units", {})[key] = {
            "cell": m["cell"], "slot": m["slot"], "run_id": m["run_id"], "config": cfg,
            "alpha": alpha, "K": K, "R": R, "n_images": int(len(idxs)), "n_correct": nc,
            "clean_acc_pt": 100.0 * nc / len(idxs), "asr_best_pt": EV.asr(best, correct),
            "asr_ce_pt": EV.asr(per_loss["ce"], correct), "asr_margin_pt": EV.asr(per_loss["margin"], correct),
            "ra_pt": 100.0 * float((correct & ~best).sum()) / len(idxs), "noise_asr_pt": EV.asr(noise, correct) if primary else None,
            "images_with_attack_error_counted_as_success": int((err_any & correct).sum()),
            "role": "primary" if primary else "descriptive (CIFAR-10 c*; no noise control)"}
        summary["meta"] = meta
        PV.atomic_write_json(summary_path, summary)
        print(key, round(summary["units"][key]["asr_best_pt"], 2), flush=True)
    if need_full:
        full_acc = summary.setdefault("full_test_clean_acc_pt", {})
        for m in mods:
            if m["run_id"] in full_acc:
                continue
            import torch
            model = None
            torch.cuda.empty_cache()
            model = XC.load_model_x(m["run_id"], E, study.n_classes)
            full_acc[m["run_id"]] = 100.0 * float(EV.clean_correct(model, xt_all, yt_all).mean())
            summary["meta"] = meta
            PV.atomic_write_json(summary_path, summary)
    summary["meta"] = {**meta, "status": "done"}
    PV.atomic_write_json(summary_path, summary)
    print(f"{study.name} test evaluation finished", flush=True)
