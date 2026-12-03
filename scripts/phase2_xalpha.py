"""Exploratory check X-alpha (DV27 g iii): is the calibrated step size alpha = 0.05 limiting
the attack, especially in the ViT cells?

Attack-val only (no test images), seed-1 models of the six Phase 2 cells, c* aligned (s4a),
both losses, restart r0, K = 1,000, alpha = 0.025. Compared with the cached Phase 2 runs
`a0.05_K1000_r0` (same images, same restart seed, same early-stop setting as Phase 2: off).
Success = ce | margin among initially correct images (the Phase 2 definition).
Descriptive; changes no selection, gate, analysis or label.

Rules: runs only after results/phase4_analysis.json is committed (DV27 g iii); the Phase 2
attack freeze is verified unchanged; the Phase 2 cache is READ-ONLY (if a needed alpha = 0.05
file is missing the script stops instead of attacking); new runs are cached under
results/phase2_xr/xalpha_raw/<commit>/. Output: results/phase2_xr/x_alpha.json.

--config s4o (DV32 a, post hoc, exploratory; Phase 4 audit finding 1): the same check at the
shifted c* configuration, so the aligned/shifted step-size asymmetry behind H5 and the H3 sign can be
read side by side. Output: results/phase2_xr/x_alpha_s4o.json. s4a stays the DV27 g iii arm.

Usage: python scripts/phase2_xalpha.py [--dry-run] [--config {s4a,s4o}]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from phase2_g3_sensitivity import contrasts  # noqa: E402

CELLS = ["R-A", "R-B", "V-A", "V-B", "R-Bm", "V-Bm"]
LOSSES = ["ce", "margin"]
CONFIG, K, R0 = "s4a", 1000, 0
ALPHA_REF, ALPHA_NEW = 0.05, 0.025
OUT = ROOT / "results" / "phase2_xr"


def summarise(correct: np.ndarray, ref: dict, new: dict) -> dict:
    """ref/new: loss -> success array (pure; tested). ASR in points among correct images."""
    n = int(correct.sum())

    def asr(s):
        return 100.0 * float((s & correct).sum()) / n if n else float("nan")
    b_ref = (ref["ce"] | ref["margin"]) & correct
    b_new = (new["ce"] | new["margin"]) & correct
    row = {"n_correct": n, "asr_ref_pt": asr(b_ref), "asr_new_pt": asr(b_new),
           "only_ref": int((b_ref & ~b_new).sum()), "only_new": int((b_new & ~b_ref).sum())}
    for loss in LOSSES:
        row[f"asr_{loss}_ref_pt"] = asr(ref[loss])
        row[f"asr_{loss}_new_pt"] = asr(new[loss])
    row["diff_new_minus_ref_pt"] = row["asr_new_pt"] - row["asr_ref_pt"]
    return row


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--config", choices=["s4a", "s4o"], default=CONFIG,
                    help="s4a = DV27 g iii arm; s4o = DV32 a post-hoc arm")
    args = ap.parse_args()
    cfg = args.config
    out_name = "x_alpha.json" if cfg == "s4a" else f"x_alpha_{cfg}.json"
    if args.dry_run:
        print(f"X-alpha: {len(CELLS)} seed-1 models x {len(LOSSES)} losses, {cfg}, K={K}, r{R0}, "
              f"alpha {ALPHA_NEW} vs cached {ALPHA_REF}; output {OUT.relative_to(ROOT)}/{out_name}")
        return 0
    import phase2 as P2
    from vitcnn import evaluation as EV
    from vitcnn import provenance as PV
    from vitcnn.provenance import _git, atomic_write_json
    rel = "results/phase4_analysis.json"
    if not (ROOT / rel).exists() or _git("ls-files", "--error-unmatch", rel).returncode != 0 \
            or _git("diff", "--quiet", "--", rel).returncode != 0:
        print("STOP: commit results/phase4_analysis.json first (DV27 g iii: X-alpha runs after the confirmatory analysis)")
        return 2
    rec = json.loads((ROOT / "results" / "code_freeze_phase2_attack.json").read_text(encoding="utf-8"))
    PV.verify_freeze("phase2_attack")
    from vitcnn.seeding import set_execution_mode
    p = P2.Phase2(smoke=False, code_commit=rec["commit"], cache_commit_=P2.cache_commit(rec))
    set_execution_mode(p.mode)
    ref_files = {(c, loss): p.cache / f"{c}_s1" / cfg / loss / f"a{ALPHA_REF}_K{K}_r{R0}.npz"
                 for c in CELLS for loss in LOSSES}
    missing = [str(f) for f in ref_files.values() if not f.exists()]
    if missing:
        print(f"STOP: {len(missing)} reference npz missing, e.g. {missing[0]}; this script never writes into results/phase2/")
        return 2
    cache = OUT / "xalpha_raw" / PV.head()[:12]
    rows = {}
    for c in CELLS:
        m = p.model(c, 1)
        correct = p.correct[(c, 1)]
        ref, new = {}, {}
        for loss in LOSSES:
            with np.load(ref_files[(c, loss)]) as z:
                ref[loss] = z["success"].copy()
            new[loss] = EV.pgd_run(m, p.x, p.y, p.idxs, p.split_name, cfg, loss, K, ALPHA_NEW, R0,
                                   cache / f"{c}_s1" / cfg / loss / f"a{ALPHA_NEW}_K{K}_r{R0}.npz",
                                   active=correct)["success"]
        rows[c] = summarise(correct, ref, new)
        print(c, round(rows[c]["asr_ref_pt"], 2), "->", round(rows[c]["asr_new_pt"], 2), flush=True)
    c_ref = contrasts({c: r["asr_ref_pt"] for c, r in rows.items()})
    c_new = contrasts({c: r["asr_new_pt"] for c, r in rows.items()})
    out = {"note": ("X-alpha (DV27 g iii)" if cfg == "s4a" else "X-alpha at s4o (DV32 a, post hoc)") + "; exploratory, descriptive; attack-val; seed-1 models; one seed per cell, "
                   "so contrasts are NOT estimates of the Phase 4 contrasts; changes no label",
           "config": cfg, "K": K, "restart": R0, "alpha_ref": ALPHA_REF, "alpha_new": ALPHA_NEW,
           "n_images": int(len(p.idxs)), "phase2_cache": p.cache.relative_to(ROOT).as_posix(),
           "cache": cache.relative_to(ROOT).as_posix(), "code_commit": PV.head(),
           "rows": rows, "contrasts_ref": c_ref, "contrasts_new": c_new,
           "contrast_shift": {k: c_new[k] - c_ref[k] for k in c_ref}}
    atomic_write_json(OUT / out_name, out)
    print(json.dumps(out["contrast_shift"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
