"""Fill {{file.key}} placeholders of paper/manuscript.{en,tr}.md from recorded results.

CLAUDE.md rule 2: every number in a document comes from a script that reads recorded
results. This script never edits the source manuscripts. It writes
  paper/build/manuscript.<lang>.md        (filled copy)
  paper/build/fill_report.<lang>.json     (each placeholder: source file, path, value, status)

Placeholders are resolved only through the explicit REGISTRY below (no generic lookup),
so every filled value has an auditable source. Unresolved placeholders stay in the
output unchanged and are listed with status MISSING (source file absent, e.g. Phase 2
not finished), INCONSISTENT (source disagrees with the text's assumption) or UNKNOWN_KEY
(no registry entry). The legend placeholders {{file.key}} / {{dosya.anahtar}} are kept.

Usage: python -X utf8 scripts/fill_manuscript.py --lang {en,tr,both} [--strict]
--strict exits with code 1 if any placeholder is unresolved.
Read-only with respect to results/; not part of any code freeze.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDER = re.compile(r"\{\{([^{}]+)\}\}")
LEGEND = {"file.key", "dosya.anahtar"}
CONFIRMATORY = ("R-A", "R-B", "V-A", "V-B")
ALL_CELLS = ("R-A", "R-B", "V-A", "V-B", "R-Bm", "V-Bm")


class Missing(Exception):
    """Source file absent."""


class Inconsistent(Exception):
    """Source exists but does not support the value the text expects."""


def load_labels(lang: str) -> dict:
    labels = yaml.safe_load((ROOT / "i18n" / "labels.yaml").read_text(encoding="utf-8"))
    return labels[lang]


class Ctx:
    def __init__(self, root: Path, lang: str):
        self.root = root
        self.lang = lang
        self.L = load_labels(lang)
        self._cache: dict[str, dict] = {}
        self.sources: list[str] = []

    def json(self, rel: str) -> dict:
        if rel not in self._cache:
            p = self.root / rel
            if not p.is_file():
                raise Missing(rel)
            self._cache[rel] = json.loads(p.read_text(encoding="utf-8"))
        return self._cache[rel]

    def get(self, rel: str, *path):
        """Value at path in a JSON file; records the source."""
        o = self.json(rel)
        for k in path:
            if not isinstance(o, dict) or k not in o:
                raise Missing(f"{rel}:{'.'.join(map(str, path))}")
            o = o[k]
        self.sources.append(f"{rel}:{'.'.join(map(str, path))}")
        return o

    # ---- number formatting (locale from i18n/labels.yaml) ----
    def num(self, x, nd: int = 1) -> str:
        if isinstance(x, bool):
            raise Inconsistent(f"boolean where a number was expected: {x}")
        if isinstance(x, int) or (isinstance(x, float) and nd == 0):
            s = f"{int(round(x)):,}"
        else:
            s = f"{float(x):,.{nd}f}"
        return s.translate(str.maketrans({",": self.L["thousands_sep"], ".": self.L["decimal_sep"]}))

    def pct(self, x, nd: int = 1) -> str:
        """Percentage with the locale's sign position (en 79.8%, tr %79,8)."""
        return self.L["pct_format"].format(self.num(x, nd))

    def plain(self, x) -> str:
        """Number as recorded, shortest form (e.g. 0.05, 4, 0.25), locale decimal separator."""
        if isinstance(x, float) and x.is_integer():
            x = int(x)
        return str(x).replace(".", self.L["decimal_sep"])


# ---------------------------------------------------------------- resolvers
BL = "configs/budget_lock.json"
ARCH = "results/phase0/arch_selection.json"
BE = "results/phase0/budget_estimate.json"
LR = "results/lr_selection.json"
DG = "results/determinism_gate.json"
P1S = "results/phase1_summary.json"
P1R = "results/phase1_report.json"
P2 = "results/phase2/phase2_report.json"


def r_S(c: Ctx) -> str:
    s = c.get(BL, "S")
    vals = {s[k] for k in ALL_CELLS}
    if len(vals) != 1:
        raise Inconsistent(f"S differs across confirmatory/secondary cells: {s}")
    return c.num(vals.pop())


def r_S_cell(cell: str):
    return lambda c: c.num(c.get(BL, "S", cell))


def r_micro(c: Ctx) -> str:
    m = c.get(BL, "micro_batch_recipe_B")
    if all(v is None for v in m.values()):
        return c.L["micro_batch_none"]
    return "; ".join(f"{a}: {c.L['micro_batch_used']} {v}" if v is not None
                     else f"{a}: {c.L['micro_batch_none']}" for a, v in m.items())


def r_flops(c: Ctx) -> str:
    f = c.get(ARCH, "flops_forward_per_image")
    return (f"ResNet-18 {c.num(f['resnet18'] / 1e9, 2)} GFLOPs, ViT {c.num(f['vit'] / 1e9, 2)} GFLOPs "
            f"({c.L['per_image_forward']})")


def r_lr(c: Ctx) -> str:
    cells = c.get(LR, "cells")
    return ", ".join(f"{k} {c.plain(cells[k]['selected'])}×" for k in ALL_CELLS)


def r_gate_status(c: Ctx) -> str:
    v = c.get(DG, "status")
    return {"pass": c.L["pass"], "fail": c.L["fail"]}.get(v, v)


def r_gate_mode(c: Ctx) -> str:
    v = c.get(DG, "mode")
    return {"default": c.L["mode_default"], "deterministic": c.L["mode_deterministic"]}.get(v, v)


def r_p2(*path):
    def f(c: Ctx) -> str:
        if c.get(P2, "split") == "train":
            raise Inconsistent("phase2_report.json comes from the smoke split")
        return c.plain(c.get(P2, *path))
    return f


def r_sigma(c: Ctx) -> str:
    if c.get(P2, "split") == "train":
        raise Inconsistent("phase2_report.json comes from the smoke split")
    sig = c.get(P2, "sigma")
    if sig is None:
        raise Inconsistent("sigma is null in phase2_report.json")
    return f"{c.num(sig['sd'], 2)} {c.L['pt']} (df = {sig['df']})"


def r_flag(c: Ctx) -> str:
    fl = c.get(P1S, "clean_accuracy_flag_preliminary")
    out = []
    for fam, lab in (("H1/H2/H3", "family_h123"), ("H4", "family_h4")):
        d = fl[fam]
        w = c.L["warning"] if d["warning"] else c.L["no_warning"]
        out.append(f"{c.L[lab]}: {c.L['max_pairwise_diff']} {c.num(d['max_pairwise_diff_pt'])} {c.L['pt']} ({w})")
    return "; ".join(out)


def r_s1(c: Ctx) -> str:
    pv = c.get(P1R, "s1_preview_val_only")
    out = []
    for fam, lab in (("H1/H2/H3", "family_h123"), ("H4", "family_h4")):
        d = pv[fam]
        parts = []
        for run, v in d["nearest"].items():
            cell = run.split("/")[2]
            parts.append(f"{cell} {v['checkpoint']} {c.pct(v['val_clean_pt'])} "
                         f"({c.L['residual']} {c.num(v['residual_pt'])} {c.L['pt']})")
        out.append(f"{c.L[lab]}, {c.L['target']} {d['target_cell']} {c.pct(d['target_pt'])}: " + ", ".join(parts))
    return "; ".join(out)


REGISTRY = {
    "budget_lock.S": r_S,
    **{f"budget_lock.S.{k}": r_S_cell(k) for k in (*ALL_CELLS, "V-A-long")},
    "budget_lock.E": lambda c: c.num(c.get(BL, "E")),
    "budget_lock.T_max_hours": lambda c: c.num(c.get(BL, "T_max_hours"), 0),
    "budget_lock.micro_batch_recipe_B": r_micro,
    "phase0.arch_selection.resnet18_params": lambda c: c.num(c.get(ARCH, "resnet18_params")),
    "phase0.arch_selection.vit_selected_params": lambda c: c.num(c.get(ARCH, "selected", "params")),
    "phase0.flops": r_flops,
    "budget_estimate.table.E200_full.central_info_only.total_hours":
        lambda c: c.num(c.get(BE, "table", "E200_full", "central_info_only", "total_hours"), 0),
    "budget_estimate.table.E200_full.upper.total_hours":
        lambda c: c.num(c.get(BE, "table", "E200_full", "upper", "total_hours"), 0),
    "lr_selection.cells.*.selected": r_lr,
    "determinism_gate.status": r_gate_status,
    "determinism_gate.mode": r_gate_mode,
    "attack_calibration.alpha": r_p2("alpha", "selected"),
    "attack_calibration.K": r_p2("K", "selected"),
    "attack_calibration.R": r_p2("R", "selected"),
    "attack_calibration.c_star": r_p2("selection", "c_star"),
    "attack_calibration.c_4": r_p2("selection", "c_4"),
    "phase2_report.sigma.sd": r_sigma,
    "phase1_summary.clean_accuracy_flag_preliminary": r_flag,
    "phase1_report.s1_preview_val_only": r_s1,
}


def fill_text(text: str, ctx: Ctx) -> tuple[str, list[dict]]:
    report: list[dict] = []
    seen: dict[str, dict] = {}

    def sub(m: re.Match) -> str:
        key = m.group(1).strip()
        if key in LEGEND:
            return m.group(0)
        if key not in seen:
            ctx.sources = []
            entry = {"key": key}
            if key not in REGISTRY:
                entry["status"] = "UNKNOWN_KEY"
            else:
                try:
                    entry["value"] = REGISTRY[key](ctx)
                    entry["status"] = "FILLED"
                except Missing as e:
                    entry["status"], entry["detail"] = "MISSING", str(e)
                except Inconsistent as e:
                    entry["status"], entry["detail"] = "INCONSISTENT", str(e)
            entry["sources"] = list(dict.fromkeys(ctx.sources))
            entry["occurrences"] = 0
            seen[key] = entry
            report.append(entry)
        seen[key]["occurrences"] += 1
        return seen[key].get("value", m.group(0))

    return PLACEHOLDER.sub(sub, text), report


def run(lang: str, root: Path = ROOT, out_dir: Path | None = None) -> list[dict]:
    src = root / "paper" / f"manuscript.{lang}.md"
    out_dir = out_dir or root / "paper" / "build"
    out_dir.mkdir(parents=True, exist_ok=True)
    filled, report = fill_text(src.read_text(encoding="utf-8"), Ctx(root, lang))
    (out_dir / f"manuscript.{lang}.md").write_text(filled, encoding="utf-8", newline="\n")
    (out_dir / f"fill_report.{lang}.json").write_text(
        json.dumps({"source": src.relative_to(root).as_posix(), "placeholders": report},
                   ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return report


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=("en", "tr", "both"), default="both")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    bad = 0
    for lang in (("en", "tr") if a.lang == "both" else (a.lang,)):
        rep = run(lang)
        n_bad = sum(e["status"] != "FILLED" for e in rep)
        bad += n_bad
        print(f"[{lang}] {len(rep)} keys, {len(rep) - n_bad} filled, {n_bad} unresolved")
        for e in rep:
            if e["status"] != "FILLED":
                print(f"  {e['status']:<12} {e['key']}  {e.get('detail', '')}")
    return 1 if (a.strict and bad) else 0


if __name__ == "__main__":
    sys.exit(main())
