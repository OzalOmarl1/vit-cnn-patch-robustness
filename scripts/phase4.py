"""Phase 4 orchestrator: attack evaluation on the test subset (prereg 4, 5; DV13, DV25). Resumable.

Scope (DV25 b-c):
- test images: the first 100 of each class block of configs/test_subset_indices.json (1,000 images);
- R-A, R-B, V-A, V-B (S = 5 each): all 5 configurations;
- R-Bm, V-Bm (S = 5) and exploratory V-A-long (S = 3, checkpoint at 2E): c* aligned only;
- both losses, restarts r = 0..R-1, calibrated alpha, K, R, c*, c_4 from
  results/phase2/phase2_report.json; early stop per image after its first success (DV13 iii);
  restart r of a loss attacks only initially correct images that this loss has not broken yet (DV13 ii);
- random-noise control (2R draws) for every attacked (model, configuration);
- no worst-of-k, no Bai-style protocol, no S1 checkpoints, no natural occlusion (DV25 c).
Order: pass 1 = configurations needed by the confirmatory and H4/H5 analyses
(c* aligned, c_4 aligned and shifted), pass 2 = the remaining configurations; inside a
pass models go seed-major (all cells' seed 1, then seed 2, ...), V-A-long last.

Attack errors (prereg 4.2): an image whose gradient stayed non-finite after the single
seed+1000 retry counts as a SUCCESS in Phase 4; the count is reported.

Raw per-image arrays: results/phase4/raw/<freeze commit>/<run_id>/<config>/...npz; unit.npz per
(model, config) holds correct, best, ce, margin, noise (input of scripts/phase4_analysis.py).
Summary: results/phase4/per_model.json (no hypothesis tests; see the analysis script).

Numerics: same as Phase 2 (float32, TF32 off for matmul and cuDNN, benchmark off).
Freeze `phase4_eval` = attack files + this script + the analysis script, stats_utils,
configs/analysis.json and configs/test_subset_indices.json (frozen before any test result).
Known limitation of the frozen evaluation.py: the seed+1000 retry replaces the first
attempt's result, so a success at the iterate where the gradient became non-finite can be
overwritten by a failed retry (rare; reported).

Usage:
  python scripts/phase4.py --dry-run          # plan only; no test access
  python scripts/phase4.py --phase4 [--deviation DVxx [--compatible]]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
sys.path.insert(0, str(ROOT / "src"))

CELLS = ["R-A", "R-B", "V-A", "V-B", "R-Bm", "V-Bm"]
MAIN4 = ["R-A", "R-B", "V-A", "V-B"]
CONFIGS = ["s4a", "s4o", "s8a", "s8o", "s12a"]
LOSSES = ("ce", "margin")
PER_CLASS = 100          # DV25 (b)
BLOCK = 200              # configs/test_subset_indices.json: 10 class blocks of 200
FREEZE_NAME = "phase4_eval"
SHARED_WITH_PHASE2 = ["src/vitcnn/__init__.py", "src/vitcnn/attack.py", "src/vitcnn/evaluation.py",
                      "src/vitcnn/models.py", "src/vitcnn/data.py", "src/vitcnn/seeding.py",
                      "src/vitcnn/throttle.py", "configs/normalization.json", "configs/models.json"]


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def jdump(p: Path, obj) -> None:
    from vitcnn.provenance import atomic_write_json
    atomic_write_json(p, obj)


def subset_dv25(full: list[int]) -> list[int]:
    """First PER_CLASS indices of each class block of the 2,000-image subset (pure; tested)."""
    if len(full) != 10 * BLOCK:
        raise ValueError("test subset must have 10 blocks of 200")
    return [i for c in range(10) for i in full[c * BLOCK:c * BLOCK + PER_CLASS]]


def scope(cell: str, cstar: int) -> list[str]:
    return list(CONFIGS) if cell in MAIN4 else [f"s{cstar}a"]


def passes(cstar: int, c4: int) -> tuple[list[str], list[str]]:
    first = [f"s{cstar}a", f"s{c4}a", f"s{c4}o"]
    first = list(dict.fromkeys(first))
    return first, [c for c in CONFIGS if c not in first]


def models(p1: dict, p3: dict, S: dict) -> list[dict]:
    """All final models (status done), one per (cell, slot), seed-major, V-A-long last."""
    done = {}
    for r in p1["runs"] + p3["runs"]:
        if r["status"] == "done":
            if (r["cell"], r["slot"]) in done:   # audit finding 12
                raise RuntimeError(f"two finished models for {r['cell']} slot {r['slot']}")
            done[(r["cell"], r["slot"])] = r["run_id"]
    out = []
    for k in range(1, max(S.values()) + 1):
        for c in CELLS:
            if k <= S[c]:
                if (c, k) not in done:
                    raise RuntimeError(f"missing final model {c} slot {k}")
                out.append({"cell": c, "slot": k, "run_id": done[(c, k)]})
    for k in range(1, S.get("V-A-long", 0) + 1):
        if ("V-A-long", k) not in done:
            raise RuntimeError(f"missing V-A-long slot {k}")
        out.append({"cell": "V-A-long", "slot": k, "run_id": done[("V-A-long", k)]})
    return out


def work_list(mods: list[dict], cstar: int, c4: int) -> list[tuple[dict, str]]:
    p_first, p_rest = passes(cstar, c4)
    out = []
    for group in (p_first, p_rest):
        for m in mods:
            for cfg in group:
                if cfg in scope(m["cell"], cstar):   # V-A-long is not in MAIN4 -> c* only
                    out.append((m, cfg))
    return out


def effective_success(runs: list[dict]) -> np.ndarray:
    """OR over restarts of (success or error-after-retry) (prereg 4.2: Phase 4 counts errors as success)."""
    s = np.zeros_like(runs[0]["success"])
    for z in runs:
        s |= z["success"] | (z["error"] & z["ran"])
    return s


def check_attack_code_matches_phase2() -> None:
    from vitcnn.provenance import file_hashes
    rec = jload(RES / "code_freeze_phase2_attack.json")
    now = file_hashes(SHARED_WITH_PHASE2)
    diff = [p for p in SHARED_WITH_PHASE2 if rec["files"].get(p) != now[p]]
    if diff:
        raise SystemExit(f"attack code differs from the Phase 2 freeze: {diff}")


FREEZE_EXTRA = ["scripts/phase4.py", "scripts/phase4_analysis.py", "scripts/stats_utils.py",
                "configs/analysis.json", "configs/test_subset_indices.json"]   # audit finding 3
META_KEYS = ("alpha", "K", "R", "c_star", "c_4", "n_images", "test_subset_sha256", "cache", "mode")


def freeze_files() -> list[str]:
    from vitcnn.provenance import ATTACK_FILES
    return ATTACK_FILES + FREEZE_EXTRA


def set_numerics(mode: str) -> None:
    """Same numerics as Phase 2 (prereg 4.2, DV4): TF32 off for matmul AND cuDNN, benchmark off
    (audit finding 1: PyTorch's default cudnn.allow_tf32 is True)."""
    import torch
    from vitcnn.seeding import set_execution_mode
    set_execution_mode(mode)
    if torch.backends.cudnn.allow_tf32 or torch.backends.cuda.matmul.allow_tf32 or torch.backends.cudnn.benchmark:
        raise SystemExit("TF32 or cuDNN benchmark still enabled")


def check_meta(old: dict | None, new: dict) -> None:
    """A resumed summary must come from the same settings (audit finding 2)."""
    if not old:
        return
    bad = {k: (old.get(k), new.get(k)) for k in META_KEYS if old.get(k) != new.get(k)}
    if bad:
        raise SystemExit(f"per_model.json was produced with different settings: {bad}; "
                         "move it aside under a DV before re-running")


def atomic_savez(path: Path, **arrays) -> None:
    import os
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.stem + ".tmp.npz")
    np.savez_compressed(tmp, **arrays)
    os.replace(tmp, path)


def quarantine_if_corrupt(path: Path) -> None:
    """evaluation.py (frozen) writes caches non-atomically; a file truncated by a kill is moved
    aside (renamed *.corrupt) so the run is redone instead of crashing (audit finding 13)."""
    if not path.exists():
        return
    import io
    try:
        with np.load(io.BytesIO(path.read_bytes())) as z:   # no open handle on Windows
            for k in z.files:
                z[k]
    except Exception:  # noqa: BLE001
        path.replace(path.with_name(path.name + ".corrupt"))
        print("quarantined truncated cache", path, flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase4", action="store_true", help="required to open the test images (prereg 2.5)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--deviation", default=None)
    ap.add_argument("--compatible", action="store_true")
    args = ap.parse_args()
    p2 = RES / "phase2" / "phase2_report.json"
    if not p2.exists():
        raise SystemExit("Phase 2 is not finished (results/phase2/phase2_report.json missing)")
    rep2 = jload(p2)
    if rep2.get("split") != "attackval":
        raise SystemExit("phase2_report.json is not the attack-val report")
    alpha, K, R = rep2["alpha"]["selected"], rep2["K"]["selected"], rep2["R"]["selected"]
    cstar, c4 = rep2["selection"]["c_star"], rep2["selection"]["c_4"]
    lock = jload(ROOT / "configs" / "budget_lock.json")
    E, S = lock["E"], lock["S"]
    mode = jload(RES / "phase1_state.json")["mode"]
    p1 = jload(RES / "phase1_runs.json")
    p3 = jload(RES / "phase3_runs.json") if (RES / "phase3_runs.json").exists() else {"runs": []}
    if args.dry_run:
        try:
            mods = models(p1, p3, S)
        except RuntimeError as e:
            print("plan incomplete:", e)
            mods = [{"cell": c, "slot": k, "run_id": "?"} for k in range(1, 6) for c in CELLS] + \
                   [{"cell": "V-A-long", "slot": k, "run_id": "?"} for k in range(1, 4)]
        wl = work_list(mods, cstar, c4)
        print(f"alpha {alpha} K {K} R {R} c* {cstar} c_4 {c4}; {len(mods)} models; {len(wl)} (model, config) units")
        print("pass 1 configs:", passes(cstar, c4)[0])
        return
    if not args.phase4:
        raise SystemExit("pass --phase4 to open the test images")
    if jload(RES / "phase3_state.json").get("status") != "done":
        raise SystemExit("phase 3 is not done")
    if not rep2.get("gates", {}).get("all_pass") and not args.deviation:
        raise SystemExit("a Phase 2 gate failed; continue only with a DV id (prereg 9)")
    check_attack_code_matches_phase2()
    set_numerics(mode)   # before any CUDA use
    from vitcnn import data as D
    from vitcnn import evaluation as EV
    from vitcnn import provenance as PV
    rec = PV.record_freeze(FREEZE_NAME, freeze_files(), deviation=args.deviation,
                           artefact_dirs=(RES / "phase4",), compatible=args.compatible)
    rec_path = RES / f"code_freeze_{FREEZE_NAME}.json"
    rel = rec_path.relative_to(ROOT).as_posix()
    if PV._git("ls-files", "--error-unmatch", rel).returncode != 0 or PV._git("diff", "--quiet", "--", rel).returncode != 0:
        PV.commit_record(rec_path, f"Phase 4 evaluation code freeze ({args.deviation or 'DV25'})",
                         "eval-freeze-phase4" if not args.deviation else f"eval-freeze-phase4-{args.deviation}")
    chain = rec.get("compatible_commits") or []
    cache_root = RES / "phase4" / "raw" / (chain[0] if chain else rec["commit"])[:12]
    mods = models(p1, p3, S)
    full = jload(ROOT / "configs" / "test_subset_indices.json")["test_subset"]
    idxs = np.asarray(subset_dv25(full))
    summary_path = RES / "phase4" / "per_model.json"
    summary = jload(summary_path) if summary_path.exists() else {}
    meta = {"alpha": alpha, "K": K, "R": R, "c_star": cstar, "c_4": c4, "n_images": int(len(idxs)),
            "freeze_commit": rec["commit"], "cache": cache_root.relative_to(ROOT).as_posix(),
            "test_subset_sha256": D.canonical_sha256(idxs.tolist()), "mode": mode,
            "numerics": "float32, TF32 off (matmul and cuDNN), cuDNN benchmark off"}
    check_meta(summary.get("meta"), meta)
    todo = [(m, cfg) for m, cfg in work_list(mods, cstar, c4) if f"{m['run_id']}|{cfg}" not in summary.get("units", {})]
    if todo:   # no test access when everything is done (audit finding 13)
        xt_all, yt_all = D.load_test_images("Phase 4: attack evaluation on the DV25 1,000-image test subset",
                                            phase4=True)
        x, y = xt_all[idxs], yt_all[idxs]
        if not all((y[c * PER_CLASS:(c + 1) * PER_CLASS] == c).all() for c in range(10)):
            raise SystemExit("class blocks of the test subset do not match the labels")
    cur = {"run_id": None}
    model = correct = None
    for m, cfg in todo:
        key = f"{m['run_id']}|{cfg}"
        if cur["run_id"] != m["run_id"]:
            import torch
            model = None
            torch.cuda.empty_cache()
            epoch = 2 * E if m["cell"] == "V-A-long" else E
            model = EV.load_model(m["run_id"], epoch)
            cc = cache_root / m["run_id"] / "clean_correct.npz"
            quarantine_if_corrupt(cc)
            if cc.exists() and np.array_equal(np.load(cc)["idxs"], idxs):
                correct = np.load(cc)["correct"]
            elif cc.exists():
                raise SystemExit(f"{cc} was computed on a different image subset")
            else:
                correct = EV.clean_correct(model, x, y)
                atomic_savez(cc, correct=correct, idxs=idxs)
            cur["run_id"] = m["run_id"]
        base = cache_root / m["run_id"] / cfg
        per_loss, err_any = {}, np.zeros(len(idxs), dtype=bool)
        for loss in LOSSES:
            runs, sl = [], np.zeros(len(idxs), dtype=bool)
            for r in range(R):
                path = base / loss / f"a{alpha}_K{K}_r{r}.npz"
                quarantine_if_corrupt(path)
                z = EV.pgd_run(model, x, y, idxs, "test", cfg, loss, K, alpha, r, path,
                               active=correct & ~sl, early_stop=True)
                runs.append(z)
                sl = effective_success(runs)
                err_any |= z["error"] & z["ran"]
            per_loss[loss] = sl & correct
        best = per_loss["ce"] | per_loss["margin"]
        npath = base / f"noise_{2 * R}.npz"
        quarantine_if_corrupt(npath)
        noise = EV.noise_run(model, x, y, idxs, "test", cfg, 2 * R, npath) & correct
        nc = int(correct.sum())
        # per-image arrays for the analysis script (all already restricted to initially correct images)
        atomic_savez(base / "unit.npz", idxs=idxs, correct=correct, best=best, ce=per_loss["ce"],
                     margin=per_loss["margin"], noise=noise)
        summary.setdefault("units", {})[key] = {
            "cell": m["cell"], "slot": m["slot"], "run_id": m["run_id"], "config": cfg,
            "alpha": alpha, "K": K, "R": R,
            "n_images": int(len(idxs)), "n_correct": nc, "clean_acc_pt": 100.0 * nc / len(idxs),
            "asr_best_pt": EV.asr(best, correct), "asr_ce_pt": EV.asr(per_loss["ce"], correct),
            "asr_margin_pt": EV.asr(per_loss["margin"], correct),
            "ra_pt": 100.0 * float((correct & ~best).sum()) / len(idxs),
            "noise_asr_pt": EV.asr(noise, correct),
            "images_with_attack_error_counted_as_success": int((err_any & correct).sum())}
        summary["meta"] = meta
        jdump(summary_path, summary)
        print(key, round(summary["units"][key]["asr_best_pt"], 2), flush=True)
    summary["meta"] = {**meta, "status": "done"}
    jdump(summary_path, summary)
    print("phase 4 attack evaluation finished", flush=True)


if __name__ == "__main__":
    main()
