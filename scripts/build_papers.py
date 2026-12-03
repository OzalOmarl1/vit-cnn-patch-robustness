"""Build the two TMLR manuscripts (academic English and academic Turkish) in sonuçlarım/.

CLAUDE.md rule 2: no number is typed by hand. The sources sonuçlarım/makale/{en,tr}/main.tex contain
{{key}} placeholders. Keys resolve only through the explicit registry below (each key is one JSON path
in results/) plus the registry of scripts/fill_manuscript.py (method constants). Tables and figures are
generated here from results/ with words from i18n/paper_labels.yaml (--lang {en,tr}).
A key whose source does not exist yet (e.g. X1/X8 before their runs finish) is typeset as a red
"pending" box and listed with status MISSING; rerunning this script after new results fills it.

Outputs
  sonuçlarım/Makale_EN.pdf, sonuçlarım/Makale_TR.pdf
  sonuçlarım/build/<lang>/        filled main.tex, figures, LaTeX logs (not committed)
  sonuçlarım/build/fill_report_<lang>.json   every key: status, value, JSON sources

Usage: python -X utf8 scripts/build_papers.py [--lang en|tr|both] [--no-pdf] [--strict]
--strict exits 1 if any key is UNKNOWN_KEY or INCONSISTENT (MISSING is allowed: pending results).
Read-only with respect to results/; not part of any code freeze.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import fill_manuscript as FM  # noqa: E402

OUT = ROOT / "sonuçlarım"
SRC = OUT / "makale"
BUILD = OUT / "build"
PLACEHOLDER = re.compile(r"\{\{([^{}]+)\}\}")
Missing, Inconsistent = FM.Missing, FM.Inconsistent

P4 = "results/phase4_analysis.json"
SG = "results/phase4_sg3b_analysis.json"
XA = {"s4a": "results/phase2_xr/x_alpha.json", "s4o": "results/phase2_xr/x_alpha_s4o.json"}
FT = "results/phase4_fulltest_clean.json"
X03 = "results/x0_x3_analysis.json"
CC = "results/compute_cumulative.json"
P2 = FM.P2
XS = {"x1": "results/x1/analysis.json", "x8": "results/x8/analysis.json"}
CELLS = ("R-A", "R-B", "V-A", "V-B", "R-Bm", "V-Bm")
CELLS7 = CELLS + ("V-A-long",)
SIMPLE = {"VA-RA": "V-A - R-A", "VB-RB": "V-B - R-B", "RB-RA": "R-B - R-A", "VB-VA": "V-B - V-A"}
GU = {"VB-RB": "V-B vs R-B", "VB-RA": "V-B vs R-A"}
COLOR = {"R": "#257de0", "V": "#f47230"}      # dataviz default slots 1-2, validated (light)
MARKER = {"R": "o", "V": "^"}                 # secondary encoding (orange contrast 2.88:1)


class Ctx(FM.Ctx):
    def __init__(self, root: Path, lang: str, figdir: Path | None = None):
        super().__init__(root, lang)
        self.P = yaml.safe_load((root / "i18n" / "paper_labels.yaml").read_text(encoding="utf-8"))[lang]
        self.figdir = figdir

    def f(self, x, nd: int = 1) -> str:
        s = self.num(x, nd)
        return "\\textminus{}" + s[1:] if s.startswith("-") else s

    def ci(self, lo, hi, nd: int = 1) -> str:
        return f"[{self.f(lo, nd)}{self.P['ci_sep']}{self.f(hi, nd)}]"

    def lab(self, s: str) -> str:
        exp = s.endswith(" [exploratory]")
        base = s.replace(" [exploratory]", "")
        if base not in self.P["decision"]:
            raise Inconsistent(f"unknown label {s!r}")
        return self.P["decision"][base] + (f" [{self.P['decision']['exploratory']}]" if exp else "")

    def p(self, x) -> str:
        if x < 1e-6:
            return "$<10^{-6}$"
        if x < 1e-3:
            m, e = f"{x:.1e}".split("e")
            return f"${m.replace('.', self.L['decimal_sep'])}\\times10^{{{int(e)}}}$"
        return self.num(x, 3)

    def pending(self, what: str) -> str:
        return f"\\pending{{{what}}}"


# ---------------------------------------------------------------- registry
REG: dict[str, tuple] = {}          # key -> (function(ctx) -> str, raw_tex: bool)


def reg(key: str, fn, raw: bool = False):
    if key in REG:
        raise RuntimeError(f"duplicate key {key}")
    REG[key] = (fn, raw)


def add_est(prefix: str, rel: str, path: tuple, nd: int = 1, label: str | None = "label"):
    reg(f"{prefix}.theta", lambda c: c.f(c.get(rel, *path, "theta"), nd))
    reg(f"{prefix}.ci", lambda c: c.ci(*c.get(rel, *path, "ci"), nd))
    reg(f"{prefix}.est", lambda c: f"{c.f(c.get(rel, *path, 'theta'), nd)} {c.ci(*c.get(rel, *path, 'ci'), nd)}")
    if label:
        reg(f"{prefix}.label", lambda c: c.lab(c.get(rel, *path, label)))


for H in ("H1", "H2", "H3"):
    add_est(f"p4.{H}", P4, ("confirmatory", H))
    reg(f"p4.{H}.p", lambda c, H=H: c.p(c.get(P4, "confirmatory", H, "p_two_sided")), raw=True)
    reg(f"p4.{H}.nu", lambda c, H=H: c.f(c.get(P4, "confirmatory", H, "nu")))
    for d in ("2.0", "5.0"):
        reg(f"p4.{H}.delta{d[0]}", lambda c, H=H, d=d: c.lab(c.get(P4, "confirmatory", H, "label_delta_sensitivity", d)))
    add_est(f"p4.noseed1.{H}", P4, ("sensitivity", H, "without_seed1"), label="label_descriptive")
    reg(f"p4.twostage.{H}.ci", lambda c, H=H: c.ci(*c.get(P4, "sensitivity", H, "two_stage_percentile_ci")))
    add_est(f"sg3b.{H}", SG, ("hypotheses", H, "2R"))
    reg(f"sg3b.{H}.shift", lambda c, H=H: c.f(c.get(SG, "hypotheses", H, "shift_theta_pt"), 2))
    reg(f"sg3b.{H}.changes", lambda c, H=H: c.P["yes"] if c.get(SG, "hypotheses", H, "label_changes") else c.P["no"])
for H in ("H4", "H5"):
    add_est(f"p4.{H}", P4, ("secondary", H))
    reg(f"p4.{H}.p", lambda c, H=H: c.p(c.get(P4, "secondary", H, "p_two_sided")), raw=True)
add_est("p4.H3logit", P4, ("secondary", "H3-logit"), nd=2)
for k, v in SIMPLE.items():
    add_est(f"p4.simple.{k}", P4, ("secondary", "simple_effects_c_star", v), label=None)
for k, v in GU.items():
    add_est(f"p4.gu.{k}", P4, ("secondary", "gu_style_FR", v), label=None)
for H in ("H1", "H2", "H3", "H4", "H5"):
    add_est(f"p4.s2.{H}", P4, ("clean_accuracy", "S2_common_correct", H), label=None)
for k in ("n_images", "c_star", "c_4"):
    reg(f"p4.{k}", lambda c, k=k: c.num(c.get(P4, k)))
for k in ("alpha", "K", "R"):
    reg(f"p4.meta.{k}", lambda c, k=k: c.plain(c.get(P4, "meta", k)))
for cell in CELLS7:
    reg(f"clean.sub.{cell}", lambda c, cell=cell: c.f(c.get(P4, "clean_accuracy", "cell_mean_pt", cell)))
    reg(f"clean.full.{cell}", lambda c, cell=cell: c.f(c.get(FT, "cells", cell, "mean_pt")))
for fam, key in (("h123", "H1/H2/H3"), ("h4", "H4")):
    reg(f"clean.sub.flag.{fam}", lambda c, key=key: c.f(c.get(P4, "clean_accuracy", "flags", key, "max_pairwise_diff_pt")))
    reg(f"clean.full.flag.{fam}", lambda c, key=key: c.f(c.get(FT, "families", key, "max_pairwise_diff_pt")))
for L in ("L1", "L2", "L3", "L4"):
    add_est(f"x0.{L}", X03, ("X0", L), label="label" if L == "L1" else None)
add_est("x3c", X03, ("X3c_probit_d_int",), nd=2, label=None)
for cell in CELLS7:
    for b in range(4):
        reg(f"x3b.{cell}.b{b}", lambda c, cell=cell, b=b: c.f(c.get(X03, "X3b", "bins", str(b), cell, "theta")))
for cell in CELLS:
    reg(f"x3a.within.{cell}", lambda c, cell=cell: c.f(c.get(X03, "X3a", "within_cell", cell, "value"), 2))
for pair in ("R-A|V-A", "R-B|V-B", "R-A|R-B", "V-A|V-B"):
    reg(f"x3a.between.{pair}", lambda c, pair=pair: c.f(c.get(X03, "X3a", "between_cells", pair, "value"), 2))
for cfg, rel in XA.items():
    for cell in CELLS:
        reg(f"xalpha.{cfg}.{cell}.diff", lambda c, rel=rel, cell=cell: c.f(c.get(rel, "rows", cell, "diff_new_minus_ref_pt")))
    for d in ("d_arch", "d_rec", "d_int", "d_cm"):
        reg(f"xalpha.{cfg}.shift.{d}", lambda c, rel=rel, d=d: c.f(c.get(rel, "contrast_shift", d)))
reg("compute.total", lambda c: c.num(c.get(CC, "cumulative_upper_h"), 0))
reg("compute.tmax", lambda c: c.num(c.get(CC, "T_max_h"), 0))
reg("p2.G3.max", lambda c: c.f(max(c.get(P2, "gates", "G3", "increase_at_2R").values()), 2))
reg("p2.G6.gu.VB", lambda c: c.f(c.get(P2, "gates", "G6", "gu_FR", "V-B")))
reg("p2.G6.gu.RB", lambda c: c.f(c.get(P2, "gates", "G6", "gu_FR", "R-B")))
reg("p2.G6.bai.VB", lambda c: c.f(c.get(P2, "gates", "G6", "bai_RA", "V-B")))
reg("p2.G6.bai.RA", lambda c: c.f(c.get(P2, "gates", "G6", "bai_RA", "R-A")))
reg("p2.n_images", lambda c: c.num(c.get(P2, "n_images")))
for st, rel in XS.items():
    for nm in ("arch", "rec", "int"):
        add_est(f"{st}.{nm}", rel, ("primary", nm))
        reg(f"{st}.{nm}.pair", lambda c, rel=rel, nm=nm: c.lab(c.get(rel, "concordance", "cifar10", nm, "pair_label")))
    reg(f"{st}.intlogit.label", lambda c, rel=rel: c.lab(c.get(rel, "primary", "int_logit", "label")))
    reg(f"{st}.cleanflag", lambda c, rel=rel: c.f(c.get(rel, "clean_accuracy", "max_pairwise_diff_pt")))
    reg(f"{st}.c_star", lambda c, rel=rel: c.num(c.get(rel, "c_star_study")))
    for cell in ("R-A", "R-B", "V-A", "V-B"):
        reg(f"{st}.clean.{cell}", lambda c, rel=rel, cell=cell: c.f(c.get(rel, "clean_accuracy", "cell_mean_pt", cell)))
    for nm in ("arch", "rec", "int"):
        add_est(f"{st}.s2.{nm}", rel, ("clean_accuracy", "S2_common_correct", nm), label=None)
    for k, v in SIMPLE.items():
        add_est(f"{st}.simple.{k}", rel, ("simple_effects", "values", v), label=None)
    av = f"results/{st}/attackval_report.json"
    reg(f"{st}.xt.restart.max", lambda c, av=av: c.f(max(
        v["i_restart"]["increase"] for v in c.get(av, "xt_checks", "per_cell").values()), 1))
    reg(f"{st}.xt.restart.n", lambda c, av=av: c.num(int(sum(
        bool(v["i_restart"]["note"]) for v in c.get(av, "xt_checks", "per_cell").values())), 0))
    for cell in ("R-A", "R-B", "V-A", "V-B"):
        reg(f"{st}.asr.{cell}", lambda c, rel=rel, cell=cell: c.f(c.get(rel, "primary", "arch", "cells", cell, "mean")))
    for nm in ("arch", "rec", "int"):
        reg(f"{st}.noseed1.{nm}.label",
            lambda c, rel=rel, nm=nm: c.lab(c.get(rel, "sensitivity_without_seed1", nm, "label_descriptive")))
    add_est(f"{st}.intlogit", rel, ("primary", "int_logit"), nd=2, label=None)
    reg(f"{st}.intlogit.sign", lambda c, rel=rel: c.lab(c.get(rel, "concordance", "cifar10", "int_logit", "sign_label")))
    reg(f"{st}.xt.steps.max", lambda c, av=av: c.f(max(
        v["ii_steps"]["increase"] for v in c.get(av, "xt_checks", "per_cell").values()), 2))
reg("x1.lr.VA.sel", lambda c: c.num(float(c.get("results/x1/lr_selection.json", "cells", "V-A", "selected")), 2))
reg("x8.lr.VA.p05", lambda c: c.f(c.get("results/x8/lr_selection.json", "cells", "V-A", "points", "0.5")))
for nm in ("arch", "rec", "int"):   # CIFAR-10 at the 95 % level (the level the X concordance labels use)
    add_est(f"p4.c95.{nm}", P4, ("secondary", "per_config", f"{nm}|s4a|best"), label=None)
HOLM = "results/x_holm_table.json"
for hk in ("x1|arch", "x1|rec", "x1|int", "x1|int_logit", "x8|arch", "x8|rec", "x8|int", "x8|int_logit"):
    reg(f"xholm.{hk.replace('|', '.')}", lambda c, hk=hk: c.p(c.get(HOLM, "p_holm", hk)), raw=True)


# ---------------------------------------------------------------- tables (raw LaTeX)
def _cell_or_pending(c: Ctx, fn) -> str:
    try:
        return fn()
    except (Missing, Inconsistent, KeyError, TypeError):
        return c.pending(c.P["pending"])


def t_confirmatory(c: Ctx) -> str:
    T = c.P["tab"]
    rows = []
    for H, sect, key in (("H1", "confirmatory", "H1"), ("H2", "confirmatory", "H2"), ("H3", "confirmatory", "H3"),
                         ("H4", "secondary", "H4"), ("H5", "secondary", "H5")):
        r = c.get(P4, sect, key)
        lvl = c.num(100 * r["level"], 2) + "\\%"
        s2 = c.get(P4, "clean_accuracy", "S2_common_correct", H)
        r2 = (f"{c.f(c.get(SG, 'hypotheses', H, '2R', 'theta'))} {c.ci(*c.get(SG, 'hypotheses', H, '2R', 'ci'))}"
              if H in ("H1", "H2", "H3") else "--")
        rows.append(f"{tx(c.P['contrast_short'][H])} & {c.f(r['theta'])} {c.ci(*r['ci'])} & {lvl} & "
                    f"{c.lab(r['label'])}$^\\dagger$ & {c.f(s2['theta'])} {c.ci(*s2['ci'])} & {r2} \\\\")
    lg = c.get(P4, "secondary", "H3-logit")
    rows.append(f"H3-logit & {c.f(lg['theta'], 2)} {c.ci(*lg['ci'], 2)} & {c.num(100 * lg['level'], 2)}\\% & "
                f"{c.lab(lg['label'])} & -- & -- \\\\")
    head = f"{T['hyp']} & {T['estimate']} {T['ci']} & {T['level']} & {T['label']} & {T['s2']} & {T['r2']} \\\\"
    return ("\\begin{tabular}{lC{0.17\\linewidth}cC{0.17\\linewidth}C{0.17\\linewidth}C{0.17\\linewidth}}\n\\toprule\n" + tx(head) + "\n\\midrule\n" + "\n".join(rows)
            + "\n\\bottomrule\n\\end{tabular}")


def _cell_values(c: Ctx) -> dict:
    """Seed-level ASR at c* per cell from the committed analyses (no recomputation)."""
    v = {}
    for cell, w in c.get(P4, "confirmatory", "H1", "cells").items():
        v[cell] = w["values"]
    for cell, w in c.get(P4, "secondary", "H4", "cells").items():
        v.setdefault(cell, w["values"])
    v["V-A-long"] = c.get(X03, "X0", "L1", "cells", "V-A-long", "values")
    return v


def t_clean(c: Ctx) -> str:
    import numpy as np
    T = c.P["tab"]
    vals = _cell_values(c)
    rows = []
    for cell in CELLS7:
        a = np.asarray(vals[cell])
        full = c.get(FT, "cells", cell)
        rows.append(f"{cell} & {len(a)} & {c.f(c.get(P4, 'clean_accuracy', 'cell_mean_pt', cell))} & "
                    f"{c.f(full['mean_pt'])} $\\pm$ {c.f(full['sd_pt'])} & {c.f(a.mean())} $\\pm$ {c.f(a.std(ddof=1))} \\\\")
    head = f"{T['cell']} & {T['seeds']} & {T['clean_sub']} & {T['clean_full']} & {T['asr']} \\\\"
    return ("\\begin{tabular}{lcC{0.2\\linewidth}C{0.2\\linewidth}C{0.2\\linewidth}}\n\\toprule\n" + tx(head) + "\n\\midrule\n" + "\n".join(rows)
            + "\n\\bottomrule\n\\end{tabular}")


def t_gates(c: Ctx) -> str:
    T, G = c.P["tab"], c.P["gates"]
    g = c.get(P2, "gates")

    def pf(ok):
        return c.P["pass"] if ok else c.P["fail"]
    g3max = c.f(max(g["G3"]["increase_at_2R"].values()), 2)
    g6 = g["G6"]
    rows = [(G["G1"], pf(g["G1_pass"])), (G["G2"], pf(g["G2_pass"])),
            (G["G3"], f"{pf(g['G3']['pass'])} (max {g3max} {c.L['pt']})"),
            (G["G4"], pf(g["G4"]["pass"])), (G["G5"], pf(g["G5"]["pass"])),
            (G["G6"], f"{pf(g['G6_pass'])} (Gu: {pf(g6['gu_pass'])}; Bai: {pf(g6['bai_pass'])})"),
            (G["errors"], c.num(g["attack_errors_after_retry"]))]
    head = f"{T['gate']} & {T['outcome']} \\\\"
    return ("\\begin{tabular}{lc}\n\\toprule\n" + tx(head) + "\n\\midrule\n"
            + "\n".join(f"{a} & {b} \\\\" for a, b in rows) + "\n\\bottomrule\n\\end{tabular}")


def t_xalpha(c: Ctx) -> str:
    T = c.P["tab"]
    rows = []
    for cell in CELLS:
        rows.append(f"{cell} & " + " & ".join(c.f(c.get(XA[k], "rows", cell, "diff_new_minus_ref_pt")) for k in XA) + " \\\\")
    rows.append("\\midrule")
    for d, H in (("d_arch", "H1"), ("d_rec", "H2"), ("d_int", "H3"), ("d_cm", "H4")):
        rows.append(f"{tx(c.P['contrast_names'][H])} & " + " & ".join(c.f(c.get(XA[k], "contrast_shift", d)) for k in XA) + " \\\\")
    head = f"{T['cell']} / {T['contrast']} & s4a {T['diff']} & s4o {T['diff']} \\\\"
    return ("\\begin{tabular}{lcc}\n\\toprule\n" + tx(head) + "\n\\midrule\n" + "\n".join(rows)
            + "\n\\bottomrule\n\\end{tabular}")


def t_xrep(c: Ctx) -> str:
    T = c.P["tab"]
    rows = []
    for nm, H in (("arch", "H1"), ("rec", "H2"), ("int", "H3")):
        # 95 % CI (secondary.per_config), the level the concordance labels are computed at (audit 2026-12-03, 1)
        c10 = c.get(P4, "secondary", "per_config", f"{nm}|s4a|best")
        cols = [f"{c.f(c10['theta'])} {c.ci(*c10['ci'])}"]
        for st, rel in XS.items():
            cols.append(_cell_or_pending(c, lambda rel=rel, nm=nm: (
                f"{c.f(c.get(rel, 'primary', nm, 'theta'))} {c.ci(*c.get(rel, 'primary', nm, 'ci'))}\\newline "
                f"{c.lab(c.get(rel, 'primary', nm, 'label'))}; {c.lab(c.get(rel, 'concordance', 'cifar10', nm, 'pair_label'))}")))
        rows.append(f"{tx(c.P['contrast_names'][H])} & " + " & ".join(cols) + " \\\\")
    ref = c.get(XS["x1"], "concordance", "cifar10", "int_logit", "reference")   # CIFAR-10 logit reference, 95 %
    cols = [f"{c.f(ref['theta'], 2)} {c.ci(*ref['ci'], 2)}"]
    for st, rel in XS.items():
        cols.append(_cell_or_pending(c, lambda rel=rel: (
            f"{c.f(c.get(rel, 'primary', 'int_logit', 'theta'), 2)} {c.ci(*c.get(rel, 'primary', 'int_logit', 'ci'), 2)}\\newline "
            f"{c.lab(c.get(rel, 'primary', 'int_logit', 'label'))}; "
            f"{c.lab(c.get(rel, 'concordance', 'cifar10', 'int_logit', 'sign_label'))}")))
    rows.append(f"{tx(c.P['contrast_names']['H3logit'])} & " + " & ".join(cols) + " \\\\")
    head = f"{T['contrast']} & CIFAR-10 & CIFAR-100 (X1) & SVHN (X8) \\\\"
    return ("\\begin{tabular}{p{0.22\\linewidth}p{0.18\\linewidth}p{0.24\\linewidth}p{0.24\\linewidth}}\n\\toprule\n"
            + tx(head) + "\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}")


for k, fn in (("table.confirmatory", t_confirmatory), ("table.clean", t_clean), ("table.gates", t_gates),
              ("table.xalpha", t_xalpha), ("table.xrep", t_xrep)):
    reg(k, fn, raw=True)


# ---------------------------------------------------------------- figures (PDF, per language)
def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#666666", "axes.labelcolor": "#191919", "xtick.color": "#666666",
                         "ytick.color": "#666666", "pdf.fonttype": 42, "axes.grid": True, "grid.color": "#e6e6e6",
                         "grid.linewidth": 0.6, "axes.axisbelow": True})
    return plt


def _fam(cell: str) -> str:
    return cell[0]


def f_cells(c: Ctx) -> str:
    import numpy as np
    plt = _plt()
    vals = _cell_values(c)
    fig, ax = plt.subplots(figsize=(6.0, 2.6))
    for i, cell in enumerate(CELLS7):
        a = np.asarray(vals[cell])
        fam = _fam(cell)
        jitter = np.linspace(-0.12, 0.12, len(a))
        ax.scatter(i + jitter, a, s=22, marker=MARKER[fam], color=COLOR[fam], edgecolor="white", linewidth=0.8, zorder=3)
        ax.plot([i - 0.25, i + 0.25], [a.mean()] * 2, color="#191919", linewidth=2, zorder=4)
        ax.annotate(c.f(a.mean()).replace("\\textminus{}", "−"), (i + 0.28, a.mean()), fontsize=7, va="center", color="#191919")
    ax.set_xticks(range(len(CELLS7)), CELLS7)
    ax.set_ylabel(c.P["fig"]["asr"])
    ax.set_ylim(0, 100)
    fig.tight_layout()
    return _save(c, fig, "fig_cells")


def f_contrasts(c: Ctx) -> str:
    plt = _plt()
    rows = []
    for H, sect in (("H1", "confirmatory"), ("H2", "confirmatory"), ("H3", "confirmatory"), ("H4", "secondary"), ("H5", "secondary")):
        r = c.get(P4, sect, H)
        s2 = c.get(P4, "clean_accuracy", "S2_common_correct", H)
        r2 = c.get(SG, "hypotheses", H, "2R") if H in ("H1", "H2", "H3") else None
        rows.append((mt(c.P["contrast_names"][H]), r, s2, r2))
    for k, v in SIMPLE.items():
        rows.append((mt(c.P["contrast_names"][k]), c.get(P4, "secondary", "simple_effects_c_star", v), None, None))
    fig, ax = plt.subplots(figsize=(6.0, 3.0))
    n = len(rows)
    for i, (name, r, s2, r2) in enumerate(rows):
        y = n - 1 - i
        ax.errorbar(r["theta"], y, xerr=[[r["theta"] - r["ci"][0]], [r["ci"][1] - r["theta"]]], fmt="o", color="#191919",
                    ms=5, capsize=2, linewidth=1.5, label=c.P["fig"]["primary"] if i == 0 else None)
        if r2 is not None:
            ax.errorbar(r2["theta"], y + 0.22, xerr=[[r2["theta"] - r2["ci"][0]], [r2["ci"][1] - r2["theta"]]], fmt="s",
                        color=COLOR["R"], ms=4, capsize=2, linewidth=1, label=c.P["fig"]["r2"] if i == 0 else None)
        if s2 is not None:
            ax.errorbar(s2["theta"], y - 0.22, xerr=[[s2["theta"] - s2["ci"][0]], [s2["ci"][1] - s2["theta"]]], fmt="^",
                        color=COLOR["V"], ms=4, capsize=2, linewidth=1, label=c.P["fig"]["s2"] if i == 0 else None)
    for x in (-3, 3):
        ax.axvline(x, color="#9c9c9c", linewidth=0.8, linestyle=":")
    ax.axvline(0, color="#666666", linewidth=0.8)
    ax.set_yticks(range(n), [r[0] for r in rows][::-1])
    ax.set_xlabel(c.P["fig"]["contrast_axis"])
    ax.legend(loc="lower right", frameon=False, fontsize=7)
    fig.tight_layout()
    return _save(c, fig, "fig_contrasts")


def f_location(c: Ctx) -> str:
    plt = _plt()
    bins = c.get(X03, "X3b", "bins")
    fig, ax = plt.subplots(figsize=(6.0, 2.6))
    xs = range(4)
    styles = {"R-A": ("-", "R"), "R-B": ("--", "R"), "V-A": ("-", "V"), "V-B": ("--", "V")}
    for cell, (ls, fam) in styles.items():
        ys = [bins[str(b)][cell]["theta"] for b in xs]
        ax.plot(xs, ys, ls, marker=MARKER[fam], color=COLOR[fam], linewidth=2, ms=6, markeredgecolor="white")
        ax.annotate(cell, (3.08, ys[-1]), fontsize=7, va="center", color="#191919")
    ax.set_xticks(list(xs), [f"Q{b + 1}" for b in xs])
    ax.set_xlim(-0.2, 3.5)
    ax.set_xlabel(f"{c.P['fig']['distance']}\n({c.P['fig']['bin']}: Q1 = {c.P['fig']['near']}, Q4 = {c.P['fig']['far']})")
    ax.set_ylabel(c.P["fig"]["asr"])
    ax.set_ylim(0, 100)
    fig.tight_layout()
    return _save(c, fig, "fig_location")


def _save(c: Ctx, fig, name: str) -> str:
    import matplotlib.pyplot as plt
    if c.figdir is None:
        plt.close(fig)
        return f"\\includegraphics[width=\\linewidth]{{{name}}}"
    c.figdir.mkdir(parents=True, exist_ok=True)
    fig.savefig(c.figdir / f"{name}.pdf")
    fig.savefig(c.figdir / f"{name}.png", dpi=200)   # README/repository copy (scripts/build_release.py)
    plt.close(fig)
    return f"\\includegraphics[width=\\linewidth]{{{name}}}"


for k, fn in (("fig.cells", f_cells), ("fig.contrasts", f_contrasts), ("fig.location", f_location)):
    reg(k, fn, raw=True)


# ---------------------------------------------------------------- filling and building
def tex_escape(s: str) -> str:
    return re.sub(r"(?<!\\)([%&#_])", r"\\\1", s)


def tx(s: str) -> str:
    """Label text for tables: Δ_name -> math mode, other TeX specials escaped."""
    parts = re.split(r"(Δ_\w+)", s)
    return "".join("$\\Delta_{\\mathrm{" + x[2:] + "}}$" if x.startswith("Δ_")
                   else re.sub(r"(?<!\\)([%#_])", r"\\\1", x) for x in parts)   # '&' kept: column separator


def mt(s: str) -> str:
    """Matplotlib mathtext for Δ_name."""
    return re.sub(r"Δ_(\w+)", lambda m: "$\\Delta_{\\rm " + m.group(1) + "}$", s)


def resolve(key: str, c: Ctx) -> dict:
    c.sources = []
    e = {"key": key}
    if key in REG:
        fn, raw = REG[key]
    elif key in FM.REGISTRY:
        fn, raw = FM.REGISTRY[key], False
    else:
        e["status"] = "UNKNOWN_KEY"
        return e
    try:
        v = fn(c)
        e["value"] = v if raw else tex_escape(v)
        e["status"] = "FILLED"
    except Missing as ex:
        e["status"], e["detail"] = "MISSING", str(ex)
    except Inconsistent as ex:
        e["status"], e["detail"] = "INCONSISTENT", str(ex)
    e["sources"] = list(dict.fromkeys(c.sources))
    return e


def fill(text: str, c: Ctx) -> tuple[str, list[dict]]:
    seen: dict[str, dict] = {}

    def sub(m: re.Match) -> str:
        key = m.group(1).strip()
        if key not in seen:
            seen[key] = resolve(key, c)
            seen[key]["occurrences"] = 0
        seen[key]["occurrences"] += 1
        e = seen[key]
        if e["status"] == "FILLED":
            return e["value"]
        return c.pending(tex_escape(key) if e["status"] != "MISSING" else f"{c.P['pending']}: {tex_escape(key)}")

    return PLACEHOLDER.sub(sub, text), list(seen.values())


def paper_bib(text: str) -> str:
    """Copy of references.bib for typesetting: drops the internal `note` fields (verification notes,
    not bibliographic data). references.bib itself is never changed."""
    out, i = [], 0
    for m in re.finditer(r"^[ \t]*note[ \t]*=[ \t]*\{", text, flags=re.M):
        if m.start() < i:
            continue
        depth, j = 1, m.end()
        while depth:
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            j += 1
        while j < len(text) and text[j] in " \t,":
            j += 1
        if j < len(text) and text[j] == "\n":
            j += 1
        out.append(text[i:m.start()])
        i = j
    out.append(text[i:])
    return "".join(out)


def compile_pdf(d: Path) -> tuple[bool, str]:
    log = []
    for ext in ("aux", "bbl", "blg", "out", "pdf"):
        (d / f"main.{ext}").unlink(missing_ok=True)
    for cmd in (["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"], ["bibtex", "main"],
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"]):
        r = subprocess.run(cmd, cwd=d, capture_output=True, text=True, encoding="utf-8", errors="replace")
        log.append(f"$ {' '.join(cmd)} -> {r.returncode}")
        if r.returncode != 0 and cmd[0] == "pdflatex":
            tail = "\n".join(r.stdout.splitlines()[-25:])
            return False, "\n".join(log) + "\n" + tail
    return True, "\n".join(log)


# Documents: name -> (source, number language, build dir, output PDF). The defence handbook is Turkish
# (with English rebuttal drafts that carry no numbers) and uses the same registry, tables and figures.
DOCS = {
    "en": (SRC / "en" / "main.tex", "en", BUILD / "en", OUT / "Makale_EN.pdf"),
    "tr": (SRC / "tr" / "main.tex", "tr", BUILD / "tr", OUT / "Makale_TR.pdf"),
    "handbook": (OUT / "el_kitabi" / "main.tex", "tr", BUILD / "handbook", OUT / "Savunma_El_Kitabi.pdf"),
    "slides_en": (OUT / "sunum" / "en" / "main.tex", "en", BUILD / "slides_en", OUT / "Sunum_EN.pdf"),
    "slides_tr": (OUT / "sunum" / "tr" / "main.tex", "tr", BUILD / "slides_tr", OUT / "Sunum_TR.pdf"),
}


def build(doc: str, pdf: bool = True) -> list[dict]:
    src, lang, d, out_pdf = DOCS[doc]
    d.mkdir(parents=True, exist_ok=True)
    c = Ctx(ROOT, lang, figdir=d)
    text, report = fill(src.read_text(encoding="utf-8"), c)
    (d / "main.tex").write_text(text, encoding="utf-8", newline="\n")
    for f in (SRC / "tmlr").iterdir():
        shutil.copy(f, d / f.name)
    (d / "references.bib").write_text(paper_bib((ROOT / "references.bib").read_text(encoding="utf-8")),
                                      encoding="utf-8", newline="\n")
    (BUILD / f"fill_report_{doc}.json").write_text(json.dumps(
        {"source": src.relative_to(ROOT).as_posix(), "keys": report}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8", newline="\n")
    if pdf:
        ok, log = compile_pdf(d)
        (d / "build_log.txt").write_text(log + "\n", encoding="utf-8")
        if not ok:
            raise SystemExit(f"[{doc}] LaTeX failed:\n{log}")
        shutil.copy(d / "main.pdf", out_pdf)
    return report


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=("en", "tr", "both", "handbook", "slides", "slides_en", "slides_tr", "all"),
                    default="all", help="en, tr, both (= the two papers), handbook, slides (= both decks), all (default)")
    ap.add_argument("--no-pdf", action="store_true")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    bad = 0
    docs = {"both": ("en", "tr"), "slides": ("slides_en", "slides_tr"),
            "all": ("en", "tr", "handbook", "slides_en", "slides_tr")}.get(a.lang, (a.lang,))
    for lang in docs:
        if not DOCS[lang][0].exists():
            print(f"[{lang}] source missing, skipped")
            continue
        rep = build(lang, pdf=not a.no_pdf)
        st = {}
        for e in rep:
            st[e["status"]] = st.get(e["status"], 0) + 1
        print(f"[{lang}] {len(rep)} keys: {st}")
        for e in rep:
            if e["status"] != "FILLED":
                print(f"  {e['status']:<12} {e['key']}  {e.get('detail', '')}")
        bad += sum(e["status"] in ("UNKNOWN_KEY", "INCONSISTENT") for e in rep)
    return 1 if (a.strict and bad) else 0


if __name__ == "__main__":
    sys.exit(main())
