"""Planning table (NOT a result) for preregistration v0.5 (prereg-v1).

Primary interval (prereg v0.5, Sec. 5.1): t-based CI on a contrast of cell
means with Welch-Satterthwaite df. For planning we assume equal between-seed
SD sigma in all cells and ignore the extra image-sampling variance, so the
real detectable effects are LARGER than shown.

  SE  = sigma * sqrt(sum(w^2) / S)
  df  = Welch df for 4 cells with equal variances = 4 (S - 1)
  half-width = t_{1-alpha/2, df} * SE
  MDE(80%)   ~ (t_{1-alpha/2, df} + t_{0.8, df}) * SE   (criterion: CI excludes 0)

Note: the SUPPORTED label also needs the point estimate >= delta; at a true
effect exactly equal to delta that happens with probability ~50% at most.

The equivalence column assumes a point estimate of 0 (best case), so it is a
necessary, not a sufficient, condition for the EQUIVALENT label.

Usage: python scripts/power_table.py
Writes results/planning/power_table.csv and results/planning/power_table.md
(UTF-8 without BOM, LF line endings) and prints the markdown table.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stats_utils import t_ppf, welch_df  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
# (family, CI alpha, contrast label, per-cell weight^2, seeds per cell for the 4 cells)
FAMILY_CONF = "confirmatory H1-H3 (Bonferroni, 3)"
FAMILY_SEC = "secondary H4 (95%)"
SPECS = []
for _s in (3, 5):
    SPECS += [(FAMILY_CONF, 0.05 / 3, "main effect (H1 arch, H2 recipe)", 0.25, (_s,) * 4),
              (FAMILY_CONF, 0.05 / 3, "interaction (H3)", 1.0, (_s,) * 4)]
for _s in (3, 5):
    SPECS.append((FAMILY_SEC, 0.05, "CutMix contrast (H4, Delta_cm)", 0.25, (_s,) * 4))
# budget fallback step (1): R-Bm and V-Bm at S = 3, R-B and V-B at S = 5
SPECS.append((FAMILY_SEC, 0.05, "CutMix contrast (H4, Delta_cm), fallback (1)", 0.25, (5, 5, 3, 3)))


def rows_raw():
    """Unrounded rows (Appendix B multiplies these by the measured sigma; audit finding 4)."""
    out = []
    for fam, alpha, name, w2, seeds in SPECS:
        terms = [(w2 / n, n) for n in seeds]          # v_i = w_i^2 sigma^2 / n_i, sigma = 1
        df = welch_df(terms)
        se = sum(v for v, _ in terms) ** 0.5
        t_ci = t_ppf(1 - alpha / 2, df)
        t_pow = t_ppf(0.8, df)
        out.append({"family": fam, "ci_level_pct": round(100 * (1 - alpha), 2),
                    "seeds_per_cell": "/".join(str(n) for n in seeds) if len(set(seeds)) > 1 else seeds[0],
                    "welch_df": df, "t_quantile": t_ci, "contrast": name,
                    "ci_halfwidth_in_sigma": t_ci * se, "mde80_in_sigma": (t_ci + t_pow) * se,
                    "max_sigma_for_equivalence_at_delta3": 3.0 / (t_ci * se)})
    return out


def rows():
    nd = {"welch_df": 1, "t_quantile": 3, "ci_halfwidth_in_sigma": 2, "mde80_in_sigma": 2,
          "max_sigma_for_equivalence_at_delta3": 2}
    return [{k: (round(v, nd[k]) if k in nd else v) for k, v in r.items()} for r in rows_raw()]


def main() -> None:
    rs = rows()
    out = ROOT / "results" / "planning"
    out.mkdir(parents=True, exist_ok=True)
    with (out / "power_table.csv").open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(rs[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rs)
    lines = ["| Aile | GA % | Seed/hücre | df | t | Karşıtlık | GA yarı genişliği (σ) | MDE80 (σ) | Eşdeğerlik için en büyük σ (δ=3) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rs:
        lines.append(f"| {r['family']} | {r['ci_level_pct']} | {r['seeds_per_cell']} | {r['welch_df']} | "
                     f"{r['t_quantile']} | {r['contrast']} | {r['ci_halfwidth_in_sigma']} | "
                     f"{r['mde80_in_sigma']} | {r['max_sigma_for_equivalence_at_delta3']} |")
    lines += ["", "Planlama tablosu, sonuç değil (`scripts/power_table.py`). Görüntü varyansı dahil değil. "
              "Son sütun θ̂ = 0 olan en iyi durumu varsayar: eşdeğerlik için gerekli koşuldur, yeterli değildir. "
              "H5 model içi eşleştirilmiş farklar kullandığı için tabloda yok. "
              "Son satır: bütçe geri çekilme adımı (1), R-Bm ve V-Bm için S = 3."]
    text = "\n".join(lines) + "\n"
    (out / "power_table.md").write_text(text, encoding="utf-8", newline="\n")
    print(text, end="")


if __name__ == "__main__":
    main()
