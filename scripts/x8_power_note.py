"""Planning note (NOT a result) for the exploratory replications X1 (CIFAR-100)
and X8 (SVHN): 4 cells, S seeds per cell, 95% t-interval (prereg 5.1 method),
equal between-seed SD sigma in all cells, image-sampling variance ignored (so
real intervals are WIDER than shown). sigma comes from
results/planning/detectable_effects.json (V-A seeds 1-3, CIFAR-10; DV11).
Whether this sigma transfers to CIFAR-100 or SVHN is unknown.

  SE = sigma * sqrt(sum_cells(w^2) / S);  df = 4 (S - 1)
  half-width = t_{0.975, df} * SE
  MDE(80%)  ~ (t_{0.975, df} + t_{0.8, df}) * SE   (criterion: CI excludes 0)
  "equivalence reachable at delta" = half-width < delta (point estimate 0, best case)

Usage: python scripts/x8_power_note.py
Writes results/planning/x8_power.json and results/planning/x8_power.md.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stats_utils import t_ppf  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DELTA = 3.0
CONTRASTS = (("main effect (Delta_arch, Delta_rec)", 4 * 0.25), ("interaction (Delta_int)", 4 * 1.0))


def rows(sigma: float, s_values=(3, 5)) -> list[dict]:
    out = []
    for s in s_values:
        df = 4 * (s - 1)
        for name, sum_w2 in CONTRASTS:
            se = sigma * (sum_w2 / s) ** 0.5
            hw = t_ppf(0.975, df) * se
            mde = (t_ppf(0.975, df) + t_ppf(0.8, df)) * se
            out.append({"contrast": name, "seeds_per_cell": s, "df": df, "ci_level_pct": 95.0,
                        "ci_halfwidth_pt": round(hw, 2), "mde80_pt": round(mde, 2),
                        "equivalence_reachable_at_delta3": hw < DELTA})
    return out


def main() -> None:
    src = json.loads((ROOT / "results" / "planning" / "detectable_effects.json").read_text(encoding="utf-8"))
    sigma = float(src["sigma_sd_pt"])
    res = {"note": "planning statement, not a result; image variance ignored; sigma from CIFAR-10 V-A seeds 1-3",
           "sigma_sd_pt": sigma, "sigma_source": src["sigma_source"], "delta": DELTA, "rows": rows(sigma)}
    out = ROOT / "results" / "planning"
    (out / "x8_power.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    lines = ["| contrast | S | df | 95% CI half-width (pt) | MDE 80% (pt) | equivalence reachable (delta = 3) |",
             "|---|---|---|---|---|---|"]
    for r in res["rows"]:
        lines.append(f"| {r['contrast']} | {r['seeds_per_cell']} | {r['df']} | {r['ci_halfwidth_pt']} | "
                     f"{r['mde80_pt']} | {'yes' if r['equivalence_reachable_at_delta3'] else 'no'} |")
    md = (f"# X1/X8 planning note (not a result)\n\nsigma = {sigma:.2f} pt ({src['sigma_source']}); "
          "image variance ignored, so real intervals are wider.\n\n" + "\n".join(lines) + "\n")
    (out / "x8_power.md").write_text(md, encoding="utf-8", newline="\n")
    print(md)


if __name__ == "__main__":
    main()
