"""Phase 2 orchestrator: attack calibration, configuration selection, gates,
sigma estimate (prereg 4.4, 4.5, 5.4, 9; DV2, DV4, DV6, DV7, DV11). Resumable.

Uses ONLY attack-val images and the seed-1 models of the six cells (V-A seeds
2-3 only for sigma). Must be run from a committed tree (DV7): the script
refuses to start if src/vitcnn/attack.py or evaluation.py has uncommitted
changes, and records the commit hash.

Usage: python scripts/phase2.py [--smoke]   (--smoke: training images, tiny K; no attack-val)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import torch  # noqa: E402

from vitcnn import RESULTS_DIR  # noqa: E402
from vitcnn import data as D  # noqa: E402
from vitcnn import evaluation as EV  # noqa: E402
from vitcnn.seeding import set_execution_mode  # noqa: E402
from vitcnn.train import git_head  # noqa: E402

CELLS = ["R-A", "R-B", "V-A", "V-B", "R-Bm", "V-Bm"]
CONFIGS = ["s4a", "s4o", "s8a", "s8o", "s12a"]
LOSSES = ["ce", "margin"]
ALPHAS = [0.05, 0.1, 0.2]
K0 = 200
K_SEQ = [100, 200, 400, 800, 1000]
R_SEQ = [1, 3]          # DV25 (compute; was [1, 3, 5, 10]); fallback = last element
STEP_PT = 0.5
BAND = (10.0, 90.0)
SIZE_CFG = {4: "s4a", 8: "s8a", 12: "s12a"}


def jdump(p: Path, obj) -> None:
    from vitcnn.provenance import atomic_write_json
    atomic_write_json(p, obj)


def check_committed(deviation: str | None, compatible: bool = False) -> dict:
    """DV7: refuse to touch attack-val unless all attack-relevant code and configs
    are committed and unchanged since the first freeze (a bug fix re-freezes only
    with a DV id, prereg 9 step 2); records results/code_freeze_phase2_attack.json."""
    from vitcnn.provenance import ATTACK_FILES, record_freeze
    return record_freeze("phase2_attack", ATTACK_FILES, deviation=deviation, compatible=compatible,
                         artefact_dirs=(RESULTS_DIR / "phase2",))


def cache_commit(rec: dict) -> str:
    """Commit that names the npz cache directory. After a re-freeze that a DV
    declares result-neutral for cached runs (compatible=True, e.g. DV25 changes
    only R_SEQ), the cache of the first commit of the compatible chain is reused;
    otherwise the current freeze commit (a non-compatible re-freeze starts a new cache)."""
    chain = rec.get("compatible_commits") or []
    return chain[0] if chain else rec["commit"]


class Phase2:
    def __init__(self, smoke: bool, code_commit: str, cache_commit_: str | None = None):
        self.smoke = smoke
        split = json.loads((ROOT / "configs" / "split_indices.json").read_text(encoding="utf-8"))
        x, y = D.load_train()
        if smoke:   # development check on TRAINING images only (DV7)
            self.split_name, self.idxs = "train", np.asarray(split["train"][:64])
        else:
            self.split_name, self.idxs = "attackval", np.asarray(split["attack_val"])
        self.x, self.y = x[self.idxs], y[self.idxs]
        if smoke:
            self.g5_pos = np.arange(16)
        else:
            order = {int(v): k for k, v in enumerate(self.idxs)}
            self.g5_pos = np.asarray([order[int(i)] for i in D.g5_subset(split["attack_val"])])
        lock = json.loads((ROOT / "configs" / "budget_lock.json").read_text(encoding="utf-8"))
        state = json.loads((RESULTS_DIR / "phase1_state.json").read_text(encoding="utf-8"))
        self.E, self.mode = lock["E"], state["mode"]
        self.out = RESULTS_DIR / ("phase2_smoke" if smoke else "phase2")
        self.cache = self.out / "raw" / (cache_commit_ or code_commit)[:12]   # tied to the frozen attack code (LOW-9, DV25)
        runs = json.loads((RESULTS_DIR / "phase1_runs.json").read_text(encoding="utf-8"))["runs"]
        self.run_of = {(r["cell"], r["slot"]): r["run_id"] for r in runs if r["status"] == "done"}
        self.models, self.correct = {}, {}

    def model(self, cell, slot=1):
        key = (cell, slot)
        if key not in self.models:
            self.models.clear()
            torch.cuda.empty_cache()
            self.models[key] = EV.load_model(self.run_of[key], self.E)
        m = self.models[key]
        if key not in self.correct:
            self.correct[key] = EV.clean_correct(m, self.x, self.y)
        return m

    def pgd(self, cell, config, loss, K, alpha, r, slot=1, cstar=None, active=None):
        m = self.model(cell, slot)
        c = self.cache / f"{cell}_s{slot}" / config / loss / f"a{alpha}_K{K}_r{r}.npz"
        return EV.pgd_run(m, self.x, self.y, self.idxs, self.split_name, config, loss, K, alpha, r, c,
                          cstar=cstar, active=active)

    def success(self, cell, config, K, alpha, R, slot=1, cstar=None, per_loss=False):
        """Image success: OR over both losses and restarts 0..R-1 (DV13: only
        initially correct images are attacked; restart r of a loss skips images
        that already succeeded with that loss)."""
        self.model(cell, slot)
        corr = self.correct[(cell, slot)]
        out = {}
        for loss in LOSSES:
            sl = np.zeros(len(self.idxs), dtype=bool)
            for r in range(R):
                sl |= self.pgd(cell, config, loss, K, alpha, r, slot, cstar, active=corr & ~sl)["success"]
            out[loss] = sl
        s = out["ce"] | out["margin"]
        return (s, out) if per_loss else s

    def asr(self, cell, succ, slot=1):
        self.model(cell, slot)
        return EV.asr(succ, self.correct[(cell, slot)])

    def errors(self) -> int:
        n = 0
        for p in self.cache.rglob("*.npz"):
            z = np.load(p)
            if "error" in z.files:
                n += int(z["error"].sum())
        return n

    def run(self):
        k_seq, k0, r_seq = (K_SEQ, K0, R_SEQ) if not self.smoke else ([2, 4], 2, [1, 2])
        rep = {"mode": self.mode, "E": self.E, "split": self.split_name, "n_images": int(len(self.idxs))}
        # 1. alpha
        mean_asr = {}
        for a in ALPHAS:
            vals = [self.asr(c, self.success(c, cfg, k0, a, 1)) for c in CELLS for cfg in CONFIGS]
            mean_asr[a] = float(np.mean(vals))
        alpha = max(ALPHAS, key=lambda a: (mean_asr[a], -a))
        rep["alpha"] = {"mean_asr_by_alpha": mean_asr, "selected": alpha}
        # 2. K
        asr_k = {(c, cfg, K): self.asr(c, self.success(c, cfg, K, alpha, 1)) for c in CELLS for cfg in CONFIGS
                 for K in k_seq}
        K_sel = k_seq[-1]
        for i in range(len(k_seq) - 1):
            inc = max(asr_k[(c, cfg, k_seq[i + 1])] - asr_k[(c, cfg, k_seq[i])] for c in CELLS for cfg in CONFIGS)
            if inc < STEP_PT:
                K_sel = k_seq[i]
                break
        rep["K"] = {"asr": {f"{c}|{cfg}|{K}": v for (c, cfg, K), v in asr_k.items()}, "selected": K_sel}
        # 3. R (nested restarts, DV4)
        asr_r = {(c, cfg, R): self.asr(c, self.success(c, cfg, K_sel, alpha, R)) for c in CELLS for cfg in CONFIGS
                 for R in r_seq}
        R_sel = r_seq[-1]
        for i in range(len(r_seq) - 1):
            inc = max(asr_r[(c, cfg, r_seq[i + 1])] - asr_r[(c, cfg, r_seq[i])] for c in CELLS for cfg in CONFIGS)
            if inc < STEP_PT:
                R_sel = r_seq[i]
                break
        rep["R"] = {"asr": {f"{c}|{cfg}|{R}": v for (c, cfg, R), v in asr_r.items()}, "selected": R_sel}
        cal = {(c, cfg): self.asr(c, self.success(c, cfg, K_sel, alpha, R_sel)) for c in CELLS for cfg in CONFIGS}
        rep["calibrated_asr"] = {f"{c}|{cfg}": v for (c, cfg), v in cal.items()}
        # 4. c* and c_4 (prereg 4.5)
        def out_band(v):
            return not (BAND[0] <= v <= BAND[1])
        sizes = {}
        for s, cfg in SIZE_CFG.items():
            vals = [cal[(c, cfg)] for c in CELLS]
            sizes[s] = {"n_out": sum(out_band(v) for v in vals), "mean": float(np.mean(vals))}
        ok = [s for s in sizes if sizes[s]["n_out"] == 0]
        cstar = max(ok) if ok else min(sizes, key=lambda s: (sizes[s]["n_out"], abs(sizes[s]["mean"] - 50), -s))
        ok4 = [s for s in (4, 8) if all(not out_band(cal[(c, f"s{s}a")]) and not out_band(cal[(c, f"s{s}o")])
                                         for c in CELLS)]
        c4 = min(ok4) if ok4 else 4
        rep["selection"] = {"sizes": sizes, "c_star": cstar, "c_4": c4}
        # 5. gates
        gates = {}
        gates["G1"] = {c: (cal[(c, "s4a")] <= cal[(c, "s8a")] + 1) and (cal[(c, "s8a")] <= cal[(c, "s12a")] + 1)
                       for c in CELLS}
        g2 = []
        for c in CELLS:
            self.model(c)
            for cfg in CONFIGS:
                for i in range(len(k_seq) - 1):
                    a_ = self.success(c, cfg, k_seq[i], alpha, 1)
                    b_ = self.success(c, cfg, k_seq[i + 1], alpha, 1)
                    se = EV.paired_bootstrap_se(a_, b_, self.correct[(c, 1)])
                    drop = asr_k[(c, cfg, k_seq[i])] - asr_k[(c, cfg, k_seq[i + 1])]
                    g2.append({"cell": c, "config": cfg, "K": [k_seq[i], k_seq[i + 1]], "drop": drop,
                               "tol": max(STEP_PT, 2 * se), "fail": drop > max(STEP_PT, 2 * se)})
        gates["G2"] = g2
        # descriptive only (prereg 9, v0.4): mean best-iterate margin of the margin-loss K runs
        gates["G2_margin_descriptive"] = {
            f"{c}|{cfg}|{K}": float(np.nanmean(self.pgd(c, cfg, "margin", K, alpha, 0,
                                                       active=self.correct[(c, 1)])["best_margin"]))
            for c in CELLS for cfg in CONFIGS for K in k_seq}
        g3 = {}
        for c in CELLS:
            for cfg in CONFIGS:
                more = self.success(c, cfg, K_sel, alpha, 2 * R_sel)
                g3[f"{c}|{cfg}"] = self.asr(c, more) - cal[(c, cfg)]
        gates["G3"] = {"increase_at_2R": g3, "pass": all(v < 1.0 for v in g3.values())}
        g4 = {}
        for c in CELLS:
            m = self.model(c)
            for cfg in CONFIGS:
                ns = EV.noise_run(m, self.x, self.y, self.idxs, self.split_name, cfg, 2 * R_sel,
                                  self.cache / f"{c}_s1" / cfg / f"noise_{2 * R_sel}.npz")
                g4[f"{c}|{cfg}"] = {"opt": cal[(c, cfg)], "noise": self.asr(c, ns)}
        cfg_star = SIZE_CFG[cstar]
        g4_pass = all((v["opt"] > v["noise"]) or (v["opt"] == 100 and v["noise"] == 100) for v in g4.values()) and \
            all(g4[f"{c}|{cfg_star}"]["opt"] - g4[f"{c}|{cfg_star}"]["noise"] >= 5 for c in CELLS)
        gates["G4"] = {"values": g4, "pass": g4_pass}
        g5 = {}
        for c in CELLS:
            m = self.model(c)
            pos = self.g5_pos
            rs = EV.random_search_run(m, self.x[pos], self.y[pos], self.idxs[pos], self.split_name, cfg_star,
                                      self.cache / f"{c}_s1" / cfg_star / "random_search.npz")
            pgd = self.success(c, cfg_star, K_sel, alpha, R_sel)[pos]
            corr = self.correct[(c, 1)][pos]
            g5[c] = {"rs": EV.asr(rs, corr), "pgd": EV.asr(pgd, corr)}
        gates["G5"] = {"values": g5, "pass": all(v["rs"] - v["pgd"] <= 1.0 for v in g5.values())}
        # G6: Gu-style FR on images correct for both models (s4a reuse); Bai-style RA
        gu = {}
        for c in ("V-B", "R-B"):
            self.model(c)
        both = self.correct[("V-B", 1)] & self.correct[("R-B", 1)]
        for c in ("V-B", "R-B"):
            s = self.success(c, "s4a", K_sel, alpha, R_sel)
            gu[c] = 100.0 * float((s & both).sum()) / max(1, int(both.sum()))
        bai = {}
        for c in ("V-B", "R-A"):
            self.model(c)
            s = self.success(c, "bai4x5", K_sel, alpha, R_sel)
            bai[c] = 100.0 * float((self.correct[(c, 1)] & ~s).sum()) / len(self.idxs)
        gates["G6"] = {"gu_FR": gu, "bai_RA": bai, "gu_pass": gu["V-B"] > gu["R-B"], "bai_pass": bai["V-B"] > bai["R-A"]}
        gates["attack_errors_after_retry"] = self.errors()
        gates["G1_pass"] = all(gates["G1"].values())
        gates["G2_pass"] = not any(r["fail"] for r in g2)
        gates["G6_pass"] = gates["G6"]["gu_pass"] and gates["G6"]["bai_pass"]
        gates["all_pass"] = all([gates["G1_pass"], gates["G2_pass"], gates["G3"]["pass"], gates["G4"]["pass"],
                                 gates["G5"]["pass"], gates["G6_pass"], gates["attack_errors_after_retry"] == 0])
        rep["gates"] = gates
        # 6. sigma: V-A seeds 1-3 at c* (DV11 disclosure in Appendix B)
        if not self.smoke:
            vals = []
            for slot in (1, 2, 3):
                s = self.success("V-A", cfg_star, K_sel, alpha, R_sel, slot=slot)
                vals.append(self.asr("V-A", s, slot=slot))
            rep["sigma"] = {"va_asr_seeds_1_3": vals, "sd": float(np.std(vals, ddof=1)), "df": 2}
        jdump(self.out / "phase2_report.json", rep)
        return rep


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--deviation", default=None, help="DV id for a re-freeze after an attack bug fix")
    ap.add_argument("--compatible", action="store_true",
                    help="the DV states cached runs stay valid (reuse the first commit's npz cache)")
    args = ap.parse_args()
    if args.smoke:
        head, cc = git_head(), None
    else:
        rec = check_committed(args.deviation, args.compatible)
        head, cc = rec["commit"], cache_commit(rec)
    state = json.loads((RESULTS_DIR / "phase1_state.json").read_text(encoding="utf-8"))
    set_execution_mode(state["mode"])
    rep = Phase2(args.smoke, head, cc).run()
    rep["code_commit"] = head
    rep["cache_commit"] = cc or head
    out = RESULTS_DIR / ("phase2_smoke" if args.smoke else "phase2") / "phase2_report.json"
    jdump(out, rep)
    print(json.dumps({k: rep[k] for k in ("alpha", "K", "R")} | {"selection": rep["selection"],
                     "all_pass": rep["gates"]["all_pass"]}, default=float)[:2000])


if __name__ == "__main__":
    main()
