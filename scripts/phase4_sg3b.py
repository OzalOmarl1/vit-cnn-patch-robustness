"""S-G3b sensitivity arm (DV27 c, e): restarts r = R..2R-1 at c* aligned for the four
confirmatory cells (R-A, R-B, V-A, V-B), all five seeds, on the DV25 test subset.

Rules (DV27 c):
- runs only AFTER the Phase 4 confirmatory analysis (results/phase4_analysis.json) is committed;
- never writes into results/phase4/ (the Phase 4 cache is read-only here; restarts r0..R-1 and
  clean_correct are read from it); new restarts go to results/phase4_sg3b/raw/<commit>/...;
- same attack code as Phase 4 (the `phase4_eval` freeze is verified, unchanged), same alpha, K,
  early stop, DV13 restart rule (restart r of a loss attacks only initially correct images this
  loss has not broken yet) and the Phase 4 error rule (error after retry counts as success);
- primary labels stay those of R restarts; this arm only reports H1-H3 with 2R restarts next to
  them, with the SAME bootstrap draws (configs/analysis.json seed), so the shift is due to the
  extra restarts only.

Outputs: results/phase4_sg3b/per_model.json (attack summary) and
results/phase4_sg3b_analysis.json (H1-H3 at R and 2R, shift). No hypothesis label changes.

Usage:
  python scripts/phase4_sg3b.py --dry-run                 # plan only, no test access
  python scripts/phase4_sg3b.py --phase4 --deviation DV27  # attack + analysis
  python scripts/phase4_sg3b.py --analysis-only            # CPU; after the attack part is done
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
sys.path.insert(0, str(ROOT / "scripts"))

import phase4 as P4  # noqa: E402  (frozen; only helpers are used)
import phase4_analysis as A  # noqa: E402  (frozen; only helpers are used)

FREEZE_NAME = "phase4_sg3b"
OUT = RES / "phase4_sg3b"
ANALYSIS_OUT = RES / "phase4_sg3b_analysis.json"
CELLS = list(P4.MAIN4)


def plan(mods: list[dict]) -> list[dict]:
    """The four confirmatory cells, all slots, seed-major order (pure; tested)."""
    return [m for m in mods if m["cell"] in CELLS]


def extended_success(base_runs: list[dict], extra_runs: list[dict], correct: np.ndarray) -> np.ndarray:
    """Per-loss success over restarts 0..2R-1 (Phase 4 rule: error after retry = success),
    restricted to initially correct images (pure; tested)."""
    return P4.effective_success(base_runs + extra_runs) & correct


def active_mask(correct: np.ndarray, runs_so_far: list[dict]) -> np.ndarray:
    """DV13 (ii): restart r attacks only correct images this loss has not broken yet."""
    return correct & ~P4.effective_success(runs_so_far)


def committed(rel: str) -> bool:
    from vitcnn.provenance import _git
    return _git("ls-files", "--error-unmatch", rel).returncode == 0 and _git("diff", "--quiet", "--", rel).returncode == 0


def load_npz(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f"missing Phase 4 cache file {path}")
    with np.load(path) as z:
        return {k: z[k] for k in z.files}


def attack(args, summ4: dict) -> None:
    meta4 = summ4["meta"]
    alpha, K, R, cstar = meta4["alpha"], meta4["K"], meta4["R"], meta4["c_star"]
    cfg = f"s{cstar}a"
    cache4 = ROOT / meta4["cache"]
    from vitcnn import data as D
    from vitcnn import evaluation as EV
    from vitcnn import provenance as PV
    PV.verify_freeze("phase4_eval", expected_files=PV.ATTACK_FILES)   # attack code unchanged since Phase 4
    P4.check_attack_code_matches_phase2()
    P4.set_numerics(meta4["mode"])
    rec = PV.record_freeze(FREEZE_NAME, ["scripts/phase4_sg3b.py"], deviation=args.deviation,
                           artefact_dirs=(OUT,))
    rec_path = RES / f"code_freeze_{FREEZE_NAME}.json"
    if not committed(rec_path.relative_to(ROOT).as_posix()):
        PV.commit_record(rec_path, "S-G3b sensitivity arm code freeze (DV27)", None)
    lock = P4.jload(ROOT / "configs" / "budget_lock.json")
    p1, p3 = P4.jload(RES / "phase1_runs.json"), P4.jload(RES / "phase3_runs.json")
    mods = plan(P4.models(p1, p3, lock["S"]))
    full = P4.jload(ROOT / "configs" / "test_subset_indices.json")["test_subset"]
    idxs = np.asarray(P4.subset_dv25(full))
    if D.canonical_sha256(idxs.tolist()) != meta4["test_subset_sha256"]:
        raise SystemExit("test subset differs from Phase 4")
    cache = OUT / "raw" / rec["commit"][:12]
    spath = OUT / "per_model.json"
    summ = P4.jload(spath) if spath.exists() else {}
    meta = {"alpha": alpha, "K": K, "R": R, "restarts_extra": list(range(R, 2 * R)), "c_star": cstar,
            "config": cfg, "n_images": int(len(idxs)), "test_subset_sha256": meta4["test_subset_sha256"],
            "phase4_cache": meta4["cache"], "cache": cache.relative_to(ROOT).as_posix(), "mode": meta4["mode"],
            "freeze_commit": rec["commit"], "deviation": "DV27 (c, e)"}
    old = summ.get("meta")
    if old and any(old.get(k) != meta.get(k) for k in ("alpha", "K", "R", "c_star", "test_subset_sha256", "cache")):
        raise SystemExit("phase4_sg3b/per_model.json was produced with different settings")
    todo = [m for m in mods if m["run_id"] not in summ.get("units", {})]
    if todo:
        xt_all, yt_all = D.load_test_images("S-G3b: extra restarts r3-r5 at c* (DV27 c)", phase4=True)
        x, y = xt_all[idxs], yt_all[idxs]
    import torch
    for m in todo:
        rid = m["run_id"]
        unit4 = load_npz(cache4 / rid / cfg / "unit.npz")
        cc = load_npz(cache4 / rid / "clean_correct.npz")
        if not np.array_equal(cc["idxs"], idxs) or not np.array_equal(unit4["correct"], cc["correct"]):
            raise SystemExit(f"Phase 4 cache of {rid} does not match the subset")
        correct = cc["correct"]
        model = None
        torch.cuda.empty_cache()
        model = EV.load_model(rid, lock["E"])
        if not np.array_equal(EV.clean_correct(model, x, y), correct):
            raise SystemExit(f"{rid}: clean predictions differ from Phase 4 (checkpoint or numerics changed)")
        per_loss, per_loss_R = {}, {}
        for loss in P4.LOSSES:
            base = [load_npz(cache4 / rid / cfg / loss / f"a{alpha}_K{K}_r{r}.npz") for r in range(R)]
            per_loss_R[loss] = P4.effective_success(base) & correct
            if not np.array_equal(per_loss_R[loss], unit4[loss]):
                raise SystemExit(f"{rid}|{loss}: recomputed R-restart success differs from Phase 4 unit.npz")
            extra = []
            for r in range(R, 2 * R):
                path = cache / rid / cfg / loss / f"a{alpha}_K{K}_r{r}.npz"
                P4.quarantine_if_corrupt(path)
                z = EV.pgd_run(model, x, y, idxs, "test", cfg, loss, K, alpha, r, path,
                               active=active_mask(correct, base + extra), early_stop=True)
                extra.append(z)
            per_loss[loss] = extended_success(base, extra, correct)
        best2 = per_loss["ce"] | per_loss["margin"]
        P4.atomic_savez(cache / rid / cfg / "unit_2R.npz", idxs=idxs, correct=correct, best=best2,
                        ce=per_loss["ce"], margin=per_loss["margin"], noise=unit4["noise"])
        summ.setdefault("units", {})[rid] = {
            "cell": m["cell"], "slot": m["slot"], "run_id": rid, "config": cfg, "n_correct": int(correct.sum()),
            "asr_best_R_pt": EV.asr(unit4["best"], correct), "asr_best_2R_pt": EV.asr(best2, correct),
            "asr_ce_2R_pt": EV.asr(per_loss["ce"], correct), "asr_margin_2R_pt": EV.asr(per_loss["margin"], correct),
            "new_successes": int((best2 & ~unit4["best"]).sum())}
        summ["meta"] = meta
        P4.jdump(spath, summ)
        u = summ["units"][rid]
        print(rid, round(u["asr_best_R_pt"], 2), "->", round(u["asr_best_2R_pt"], 2), flush=True)
    summ["meta"] = {**meta, "status": "done"}
    P4.jdump(spath, summ)
    print("S-G3b attack part finished", flush=True)


def analyse(d_R: A.Data, d_2R: A.Data, cstar: int, cfg: dict) -> dict:
    """H1-H3 at c* with R and with 2R restarts, same bootstrap draws (pure given data; tested)."""
    cs = f"s{cstar}a"
    if d_R.n != d_2R.n:
        raise ValueError("different image counts")
    W = A.boot_weights(d_R.n, cfg["bootstrap_B"], np.random.default_rng(cfg["seed"]))  # same as phase4_analysis
    fam = {"H1": (A.W_ARCH, None), "H2": (A.W_REC, -1), "H3": (A.W_INT, None)}
    out = {}
    for h, (w, sgn) in fam.items():
        res = {}
        for nm, d in (("R", d_R), ("2R", d_2R)):
            r = A.contrast(d, w, A.m_asr(d, cs), W, cfg["alpha_confirmatory"], strict=True)
            r["label"] = A.label(r["theta"], *r["ci"], cfg["delta_pt"], sgn)
            res[nm] = r
        res["shift_theta_pt"] = res["2R"]["theta"] - res["R"]["theta"]
        res["label_changes"] = res["2R"]["label"] != res["R"]["label"]
        out[h] = res
    return out


def analysis_main() -> None:
    from vitcnn.provenance import atomic_write_json, verify_freeze
    verify_freeze(FREEZE_NAME, expected_files=["scripts/phase4_sg3b.py"])
    cfg = P4.jload(ROOT / "configs" / "analysis.json")
    summ = P4.jload(OUT / "per_model.json")
    if summ["meta"].get("status") != "done":
        raise SystemExit("S-G3b attack part is not finished")
    main4 = P4.jload(RES / "phase4_analysis.json")
    d4, summ4 = A.load_data(RES / "phase4" / "per_model.json")
    cstar = summ["meta"]["c_star"]
    cs = f"s{cstar}a"
    units = {k: u for k, u in summ4["units"].items() if u["cell"] in CELLS and u["config"] == cs}
    arr_R = {(u["run_id"], cs): d4.get(u["run_id"], cs) for u in units.values()}
    cache = ROOT / summ["meta"]["cache"]
    arr_2R = {}
    for u in units.values():
        with np.load(cache / u["run_id"] / cs / "unit_2R.npz") as z:
            arr_2R[(u["run_id"], cs)] = {k: z[k] for k in z.files}
    res = analyse(A.Data(units, arr_R), A.Data(units, arr_2R), cstar, cfg)
    for h, r in res.items():   # the R arm must reproduce the committed confirmatory numbers exactly
        if not np.isclose(r["R"]["theta"], main4["confirmatory"][h]["theta"]) or \
                not np.allclose(r["R"]["ci"], main4["confirmatory"][h]["ci"]):
            raise SystemExit(f"{h}: R-restart recomputation differs from results/phase4_analysis.json")
    res = {"hypotheses": res, "meta": {**summ["meta"], "note": "sensitivity only; primary labels are those of "
                                       "results/phase4_analysis.json (R restarts), DV27 (c)"}}
    atomic_write_json(ANALYSIS_OUT, res)
    for h, r in res["hypotheses"].items():
        print(h, "R", round(r["R"]["theta"], 2), r["R"]["label"], "| 2R", round(r["2R"]["theta"], 2),
              [round(x, 2) for x in r["2R"]["ci"]], r["2R"]["label"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase4", action="store_true", help="required to open the test images")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--analysis-only", action="store_true")
    ap.add_argument("--deviation", default=None)
    args = ap.parse_args()
    if args.dry_run:
        lock = P4.jload(ROOT / "configs" / "budget_lock.json")
        n = sum(lock["S"][c] for c in CELLS)
        print(f"S-G3b: {n} models x 2 losses x R extra restarts at c* aligned; output {OUT.relative_to(ROOT)}")
        return
    if not args.analysis_only:
        if not args.phase4:
            raise SystemExit("pass --phase4 to open the test images")
        if args.deviation != "DV27":
            raise SystemExit("this arm is defined by DV27 (c); pass --deviation DV27")
        summ4 = P4.jload(RES / "phase4" / "per_model.json")
        if summ4.get("meta", {}).get("status") != "done":
            raise SystemExit("Phase 4 attack evaluation is not finished")
        if not (RES / "phase4_analysis.json").exists() or not committed("results/phase4_analysis.json"):
            raise SystemExit("commit results/phase4_analysis.json first (DV27 c: arm runs after the confirmatory analysis)")
        attack(args, summ4)
    analysis_main()


if __name__ == "__main__":
    main()
