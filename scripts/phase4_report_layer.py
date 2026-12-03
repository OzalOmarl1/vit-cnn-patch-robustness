"""Phase 4 reporting layer (DV32 c, d; Phase 4 audit findings 3 and 4). CPU only; reads committed results.

Input: results/phase4_analysis.json (frozen analysis output; not changed here).
Output: results/phase4_report_layer.json with
  1. `hypotheses`: H1-H5 (+ H3-logit) label table. Each row carries the label from the frozen analysis,
     the clean-accuracy flag of its family (H1-H3 -> "H1/H2/H3", H4 -> "H4"; H5 and H3-logit have no
     flag in prereg 6), and the S2 common-correct estimate next to it (finding 3). Labels are copied, never
     recomputed or changed. p-values below 1e-6 are also given as the string "< 1e-6" (audit finding 9).
  2. `holm_dv8`: Holm over the DV8 family = all secondary contrasts that were run, WITHOUT the primary c*
     configuration (`per_config|{arch,rec,int}|s{c*}a|best`, which are H1-H3) and WITHOUT the noise
     controls (not in the DV8 list) (finding 4).
  3. `holm_noise`: a separate Holm over the noise controls (gradient-masking diagnostic, prereg 4.8).
The frozen file's own `holm_adjusted_p` (87 entries) stays as it is; this file says how it differs.
Descriptive; no decision is taken on p-values (DV8).

Usage: python scripts/phase4_report_layer.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

from phase4_analysis import holm  # noqa: E402  (frozen helper)

IN = ROOT / "results" / "phase4_analysis.json"
OUT = ROOT / "results" / "phase4_report_layer.json"
FLAG_FAMILY = {"H1": "H1/H2/H3", "H2": "H1/H2/H3", "H3": "H1/H2/H3", "H4": "H4"}


def p_text(p: float) -> str:
    return "< 1e-6" if p < 1e-6 else f"{p:.2g}"


def split_families(a: dict) -> tuple[dict, dict, list[str]]:
    """Raw p-values of the DV8 family and of the noise family (pure; tested)."""
    sec = a["secondary"]
    cs = f"s{a['c_star']}a"
    primary = [f"per_config|{nm}|{cs}|best" for nm in ("arch", "rec", "int")]
    dv8 = {}
    for h in ("H4", "H5"):
        if h in sec:
            dv8[h] = sec[h]["p_two_sided"]
    dv8.update({f"per_config|{k}": v["p_two_sided"] for k, v in sec["per_config"].items()
                if f"per_config|{k}" not in primary})
    dv8.update({f"gu|{k}": v["p_two_sided"] for k, v in sec["gu_style_FR"].items()})
    noise = {f"noise|{k}": v["p_two_sided"] for k, v in sec["noise_control_opt_minus_noise"].items()}
    return dv8, noise, primary


def hypothesis_rows(a: dict) -> dict:
    flags = a["clean_accuracy"]["flags"]
    s2 = a["clean_accuracy"].get("S2_common_correct", {})
    rows = {}
    for h in ("H1", "H2", "H3"):
        rows[h] = a["confirmatory"][h]
    for h in ("H3-logit", "H4", "H5"):
        if h in a["secondary"]:
            rows[h] = a["secondary"][h]
    out = {}
    for h, r in rows.items():
        fam = FLAG_FAMILY.get(h)
        out[h] = {"theta": r["theta"], "ci": r["ci"], "level": r["level"], "p_two_sided": r["p_two_sided"],
                  "p_text": p_text(r["p_two_sided"]), "label": r["label"],
                  "clean_accuracy_flag": bool(flags[fam]["flag"]) if fam else None,
                  "clean_accuracy_max_pairwise_diff_pt": flags[fam]["max_pairwise_diff_pt"] if fam else None,
                  "label_display": r["label"] + (" [clean-accuracy flagged]" if fam and flags[fam]["flag"] else ""),
                  "S2_common_correct": ({k: s2[h][k] for k in ("theta", "ci", "level")} if h in s2 else None)}
    return out


def main() -> int:
    from vitcnn.provenance import atomic_write_json
    a = json.loads(IN.read_text(encoding="utf-8"))
    dv8, noise, primary = split_families(a)
    out = {"note": "DV32 c, d; descriptive reporting layer over results/phase4_analysis.json (unchanged); "
                   "labels copied, not recomputed",
           "hypotheses": hypothesis_rows(a),
           "holm_dv8": {"rule": "DV8: all secondary contrasts run, without the c* primary configuration "
                                "(H1-H3) and without noise controls", "excluded_primary": primary,
                        "m": len(dv8), "raw_p": dv8, "holm_p": holm(dv8)},
           "holm_noise": {"rule": "separate family: optimised minus noise ASR per (cell, configuration)",
                          "m": len(noise), "raw_p": noise, "holm_p": holm(noise)},
           "frozen_holm_m": len(a["secondary"]["holm_adjusted_p"])}
    atomic_write_json(OUT, out)
    for h, r in out["hypotheses"].items():
        print(h, round(r["theta"], 2), [round(x, 2) for x in r["ci"]], r["label_display"])
    print("holm_dv8 m =", out["holm_dv8"]["m"], "| holm_noise m =", out["holm_noise"]["m"],
          "| frozen m =", out["frozen_holm_m"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
