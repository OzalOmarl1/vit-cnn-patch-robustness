"""Descriptive X-wide Holm table (prereg addendum v1 X-M; addendum v2 lists the X8 members).

Collects the two-sided p-values (DV8 definition, from the frozen 5.1 contrast) of all
exploratory contrasts that were run: X0 (L1-L4), X3c, X1 and X8 (Delta_arch, Delta_rec,
Delta_int, Delta_int^logit), and applies the Holm adjustment of the frozen
phase4_analysis.holm. No decision uses a p threshold; labels stay exploratory.
Output: results/x_holm_table.json.

Usage: python scripts/x_holm.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

from phase4_analysis import holm  # noqa: E402

SOURCES = {"X0/X3": RES / "x0_x3_analysis.json", "X1": RES / "x1" / "analysis.json",
           "X8": RES / "x8" / "analysis.json"}


def collect(sources: dict) -> tuple[dict, dict]:
    pv, present = {}, {}
    for name, p in sources.items():
        present[name] = p.exists()
        if p.exists():
            pv.update(json.loads(p.read_text(encoding="utf-8"))["p_values_for_X_holm_table"])
    return pv, present


def main() -> None:
    pv, present = collect(SOURCES)
    out = {"note": "descriptive only (addendum v1 X-M); no decision uses a p threshold",
           "sources_present": present, "p_raw": pv, "p_holm": holm(pv) if pv else {}}
    from vitcnn.provenance import atomic_write_json
    atomic_write_json(RES / "x_holm_table.json", out)
    print(len(pv), "contrasts;", present)


if __name__ == "__main__":
    main()
