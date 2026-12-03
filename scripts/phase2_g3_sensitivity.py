"""G3 failure follow-up (DV27): how much do the preregistered contrasts move when the
calibrated attack (R restarts) is replaced by the G3 attack (2R restarts)?

Attack-val only, seed-1 models, the cached Phase 2 runs (READ-ONLY: never attacks; stops
with exit 2 if a needed npz is missing; never writes into results/phase2/). Descriptive;
changes no selection, gate or analysis. One seed per cell, so these are NOT estimates of
the Phase 4 contrasts; they show only the size and sign of the shift caused by the extra
restarts (a lower-bound attack can bias contrasts when cells are under-attacked unequally).

Contrasts (prereg 3): d_arch, d_rec, d_int, d_cm on every configuration; d_align on the
size-4 pair (c_4 = 4). Output: results/phase2_xr/g3_sensitivity.json
Usage: python scripts/phase2_g3_sensitivity.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import phase2 as P2  # noqa: E402
from vitcnn import RESULTS_DIR  # noqa: E402
from vitcnn.provenance import atomic_write_json  # noqa: E402


def contrasts(a: dict) -> dict:
    """a: cell -> ASR (points). Prereg 3 definitions."""
    return {"d_arch": 0.5 * ((a["V-A"] - a["R-A"]) + (a["V-B"] - a["R-B"])),
            "d_rec": 0.5 * ((a["R-B"] - a["R-A"]) + (a["V-B"] - a["V-A"])),
            "d_int": (a["V-B"] - a["R-B"]) - (a["V-A"] - a["R-A"]),
            "d_cm": 0.5 * ((a["R-Bm"] - a["R-B"]) + (a["V-Bm"] - a["V-B"]))}


def d_align(al: dict, sh: dict) -> float:
    return 0.5 * sum((al[f"V-{r}"] - sh[f"V-{r}"]) - (al[f"R-{r}"] - sh[f"R-{r}"]) for r in ("A", "B"))


def main() -> int:
    rec = json.loads((RESULTS_DIR / "code_freeze_phase2_attack.json").read_text(encoding="utf-8"))
    rep = json.loads((RESULTS_DIR / "phase2" / "phase2_report.json").read_text(encoding="utf-8"))
    alpha, K, R = rep["alpha"]["selected"], rep["K"]["selected"], rep["R"]["selected"]
    p = P2.Phase2(smoke=False, code_commit=rec["commit"], cache_commit_=P2.cache_commit(rec))
    need = [p.cache / f"{c}_s1" / cfg / loss / f"a{alpha}_K{K}_r{r}.npz"
            for c in P2.CELLS for cfg in P2.CONFIGS for loss in P2.LOSSES for r in range(2 * R)]
    missing = [f for f in need if not f.exists()]
    if missing:
        print(f"STOP: {len(missing)} npz missing, e.g. {missing[0]}; this script never attacks.")
        return 2
    asr = {Rr: {cfg: {c: p.asr(c, p.success(c, cfg, K, alpha, Rr)) for c in P2.CELLS} for cfg in P2.CONFIGS}
           for Rr in (R, 2 * R)}
    out = {"note": "DV27; attack-val, seed 1, cached runs; descriptive", "alpha": alpha, "K": K, "R": R,
           "asr": {str(Rr): v for Rr, v in asr.items()}, "contrasts": {}}
    for cfg in P2.CONFIGS:
        cr, c2 = contrasts(asr[R][cfg]), contrasts(asr[2 * R][cfg])
        out["contrasts"][cfg] = {k: {"R": cr[k], "2R": c2[k], "shift": c2[k] - cr[k]} for k in cr}
    al = {Rr: d_align(asr[Rr]["s4a"], asr[Rr]["s4o"]) for Rr in (R, 2 * R)}
    out["d_align_c4"] = {"R": al[R], "2R": al[2 * R], "shift": al[2 * R] - al[R]}
    out["max_abs_shift"] = max(abs(v["shift"]) for cfg in out["contrasts"].values() for v in cfg.values())
    atomic_write_json(RESULTS_DIR / "phase2_xr" / "g3_sensitivity.json", out)
    print(json.dumps({"c_star_s4a": out["contrasts"]["s4a"], "d_align_c4": out["d_align_c4"],
                      "max_abs_shift": out["max_abs_shift"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
