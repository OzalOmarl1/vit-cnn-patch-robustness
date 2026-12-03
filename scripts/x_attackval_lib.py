"""Attack-val step of the exploratory replications X1 / X8 (addendum v1 X1, X-T, X4 step 6;
addendum v2 X8.4, X8-S step 6; DV28, DV29). Resumable. Entry points: scripts/x{1,8}_attackval.py.

On the study's attack-val (1,000 images), with the seed-1 (slot 1) models of R-A, R-B,
V-A and V-B, using alpha, K and R selected in Phase 2 (no re-calibration):
1. Calibrated ASR at the aligned sizes s4a, s8a, s12a (both losses, restarts
   0..R-1, DV13 i-ii; NO early stop: DV13 iii is applied only in X test evaluations).
2. c*_<study> with the main prereg 4.5 rule (incl. DV17c), `x_common.select_cstar`.
3. X-T checks at c*_<study> (descriptive; nothing is re-run or changed):
   (i)   restarts: 2R nested vs R; note if ASR increase >= 1.0 point;
   (ii)  steps: next K of the Phase 2 K sequence with R; if K = 1,000 was selected,
         the 800 -> 1,000 increase with R; note if >= 0.5 point;
   (iii) noise: 2R random-noise draws (prereg 4.8); note if optimised ASR <= noise ASR
         or the difference < 5 points;
   (iv)  gradient-free random search (G5 definition, 1,000 queries) on the X-T (iv) subset
         (X1: first 2 attack-val images per class; X8: first 20; 200 images); note if its
         ASR exceeds PGD by > 1 point.
   Plus the [10, 90] band report.
Per-image seed strings use the split name "<study>|attackval" (frozen string formats); cache
paths: results/<study>/attackval/raw/<freeze commit>/<cell>_s1/<config>/...
Output: results/<study>/attackval_report.json. Training images only (attack-val is a training split).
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

from phase4 import quarantine_if_corrupt  # noqa: E402  (frozen helper; re-audit 2026-11-28 N8)

CELLS = ["R-A", "R-B", "V-A", "V-B"]
LOSSES = ("ce", "margin")
K_SEQ = [100, 200, 400, 800, 1000]       # frozen Phase 2 sequence (scripts/phase2.py)
NOTE = {"restart_pt": 1.0, "step_pt": 0.5, "noise_gap_pt": 5.0, "rs_excess_pt": 1.0}


def jload(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def next_k(K: int) -> tuple[int, int]:
    """(lower, upper) K pair for X-T (ii): selected K -> next K; K = 1,000 -> (800, 1,000)."""
    i = K_SEQ.index(K)
    return (K, K_SEQ[i + 1]) if i + 1 < len(K_SEQ) else (K_SEQ[i - 1], K)


class AV:
    def __init__(self, study, cache: Path, alpha: float, E: int):
        XD = study.data()
        self.study = study
        split = jload(ROOT / study.split_file)
        x, y = XD.load_train()
        self.idxs = np.asarray(split["attack_val"])
        self.x, self.y = x[self.idxs], y[self.idxs]
        order = {int(v): k for k, v in enumerate(self.idxs)}
        self.iv_pos = np.asarray([order[int(i)] for i in XD.xt_iv_subset(split["attack_val"])])
        self.split = XD.SPLIT_ATTACKVAL
        self.cache, self.alpha, self.E = cache, alpha, E
        runs = jload(RES / study.name / "runs.json")["runs"]
        self.run_of = {r["cell"]: r["run_id"] for r in runs if r["slot"] == 1 and r["status"] == "done"}
        self.models, self.correct = {}, {}

    def model(self, cell):
        from vitcnn import evaluation as EV
        from vitcnn import x_common as XC
        if cell not in self.models:
            import torch
            self.models.clear()
            torch.cuda.empty_cache()
            self.models[cell] = XC.load_model_x(self.run_of[cell], self.E, self.study.n_classes)
        if cell not in self.correct:
            self.correct[cell] = EV.clean_correct(self.models[cell], self.x, self.y)
        return self.models[cell]

    def success(self, cell, config, K, R):
        from vitcnn import evaluation as EV
        m = self.model(cell)
        corr = self.correct[cell]
        s = np.zeros(len(self.idxs), dtype=bool)
        for loss in LOSSES:
            sl = np.zeros(len(self.idxs), dtype=bool)
            for r in range(R):
                c = self.cache / f"{cell}_s1" / config / loss / f"a{self.alpha}_K{K}_r{r}.npz"
                quarantine_if_corrupt(c)   # re-audit N8: frozen pgd_run writes non-atomically
                sl |= EV.pgd_run(m, self.x, self.y, self.idxs, self.split, config, loss, K, self.alpha, r, c,
                                 active=corr & ~sl)["success"]
            s |= sl
        return s

    def asr(self, cell, succ, pos=None):
        from vitcnn import evaluation as EV
        self.model(cell)
        corr = self.correct[cell] if pos is None else self.correct[cell][pos]
        return EV.asr(succ if pos is None else succ[pos], corr)


def main(study_name: str) -> None:
    from vitcnn import evaluation as EV
    from vitcnn import provenance as PV
    from vitcnn import x_common as XC
    from vitcnn.seeding import set_execution_mode
    from vitcnn.x_study import STUDIES
    study = STUDIES[study_name]
    OUT = RES / study.name
    if jload(OUT / "state.json").get("status") != "done":
        raise SystemExit(f"{study.name} training is not done")
    XC.step_gate(study.name, 6)
    freeze = PV.verify_freeze(XC.X_FREEZE_NAME, expected_files=PV.ATTACK_FILES + study.eval_files())
    XC.verify_data_configs(study)
    PV.require_clean(["results/phase2/phase2_report.json", "results/phase1_state.json",
                      "configs/budget_lock.json"])   # re-audit N5
    rep2 = jload(RES / "phase2" / "phase2_report.json")
    alpha, K, R = rep2["alpha"]["selected"], rep2["K"]["selected"], rep2["R"]["selected"]
    E = jload(ROOT / "configs" / "budget_lock.json")["E"]
    mode = jload(RES / "phase1_state.json")["mode"]
    set_execution_mode(mode)     # float32 attack, TF32 off, benchmark off (prereg 4.2, DV4)
    av = AV(study, OUT / "attackval" / "raw" / XC.artefact_commit(freeze)[:12], alpha, E)
    missing = [c for c in CELLS if c not in av.run_of]
    if missing:
        raise SystemExit(f"no seed-1 model for {missing}")
    rep = {"study": study.name, "alpha": alpha, "K": K, "R": R, "E": E, "mode": mode, "freeze_commit": freeze["commit"],
           "split": av.split, "n_images": int(len(av.idxs)), "models": av.run_of}
    cal = {(c, cfg): av.asr(c, av.success(c, cfg, K, R)) for c in CELLS for cfg in XC.SIZE_CFG.values()}
    rep["calibrated_asr"] = {f"{c}|{cfg}": v for (c, cfg), v in cal.items()}
    rep["clean_acc_attackval_pt"] = {c: 100.0 * float(av.correct[c].mean()) for c in CELLS}
    sel = XC.select_cstar(cal, CELLS)
    cstar = sel["c_star"]
    cfg_star = XC.SIZE_CFG[cstar]
    rep["selection"] = {**sel, "c_star_cifar10": rep2["selection"]["c_star"]}
    xt = {}
    for c in CELLS:
        base = cal[(c, cfg_star)]
        more = av.asr(c, av.success(c, cfg_star, K, 2 * R))
        k_lo, k_hi = next_k(K)
        a_lo = av.asr(c, av.success(c, cfg_star, k_lo, R))
        a_hi = av.asr(c, av.success(c, cfg_star, k_hi, R))
        m = av.model(c)
        npath = av.cache / f"{c}_s1" / cfg_star / f"noise_{2 * R}.npz"
        quarantine_if_corrupt(npath)
        noise = EV.noise_run(m, av.x, av.y, av.idxs, av.split, cfg_star, 2 * R, npath)
        a_noise = av.asr(c, noise)
        pos = av.iv_pos
        rpath = av.cache / f"{c}_s1" / cfg_star / "random_search.npz"
        quarantine_if_corrupt(rpath)
        rs = EV.random_search_run(m, av.x[pos], av.y[pos], av.idxs[pos], av.split, cfg_star, rpath)
        a_rs = EV.asr(rs, av.correct[c][pos])
        a_pgd_iv = av.asr(c, av.success(c, cfg_star, K, R), pos)
        xt[c] = {
            "i_restart": {"asr_R": base, "asr_2R": more, "increase": more - base,
                          "note": more - base >= NOTE["restart_pt"]},
            "ii_steps": {"K": [k_lo, k_hi], "asr": [a_lo, a_hi], "increase": a_hi - a_lo,
                         "note": a_hi - a_lo >= NOTE["step_pt"]},
            "iii_noise": {"opt": base, "noise": a_noise,
                          "note": (base <= a_noise) or (base - a_noise < NOTE["noise_gap_pt"])},
            "iv_random_search": {"n_images": int(len(pos)), "rs": a_rs, "pgd": a_pgd_iv,
                                 "note": a_rs - a_pgd_iv > NOTE["rs_excess_pt"]},
            "band_10_90": {"asr": base, "inside": XC.BAND[0] <= base <= XC.BAND[1]}}
    rep["xt_checks"] = {"config": cfg_star, "thresholds": NOTE, "per_cell": xt,
                        "any_note": any(v[k]["note"] for v in xt.values()
                                        for k in ("i_restart", "ii_steps", "iii_noise", "iv_random_search"))}
    n_err = 0
    for p in av.cache.rglob("*.npz"):
        with np.load(p) as z:
            if "error" in z.files:
                n_err += int(z["error"].sum())
    rep["attack_errors_after_retry"] = n_err
    PV.atomic_write_json(OUT / "attackval_report.json", rep)
    print(f"{study.name}: c* = {cstar} ({cfg_star}); X-T notes: {rep['xt_checks']['any_note']}", flush=True)
