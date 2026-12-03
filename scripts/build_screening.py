"""Build docs/lit_screening.tsv: union of stage-1-kept search candidates and
snowball works, joined with manual stage-2 decisions.

Manual decisions live in configs/screening_decisions.tsv (columns: key,
decision, reason). Every stage-1-kept item MUST have a manual decision; the
script fails if one is missing, so nothing is screened by default.
Decisions: CORE (directly overlapping), RELATED, CONTEXT, EXCLUDE.

Usage: python scripts/build_screening.py --run-id 2026-11-10 [--list-missing]
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import littools as lt  # noqa: E402
from lit_search import stage1_rule_v2  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
VALID = {"CORE", "RELATED", "CONTEXT", "EXCLUDE"}


def key_of(title: str, arxiv: str | None) -> str:
    if arxiv:
        return "arxiv:" + re.sub(r"v\d+$", "", arxiv)
    return "title:" + lt.normalize_title(title)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--list-missing", action="store_true")
    args = ap.parse_args()
    run = ROOT / "results" / "lit_search" / args.run_id
    items: dict[str, dict] = {}
    tindex: dict[str, str] = {}

    def add(title, year, venue, arxiv, doi, origin, abstract):
        k = key_of(title, arxiv)
        tk = lt.normalize_title(title)
        if k not in items and tk in tindex:
            k = tindex[tk]
        it = items.setdefault(k, {"key": k, "title": title, "year": year, "venue": venue,
                                  "arxiv": arxiv or "", "doi": doi or "", "origin": [],
                                  "abstract": abstract or ""})
        it["origin"].append(origin)
        if not it["doi"] and doi:
            it["doi"] = doi
        if not it["abstract"] and abstract:
            it["abstract"] = abstract
        tindex.setdefault(tk, k)

    def why(m) -> str | None:
        """Stage-1 route: v1 (original rule), v2 (extended rule) or noabs
        (no abstract -> manual review). None = not sent to stage 2."""
        if m["stage1_keep"]:
            return "v1"
        if stage1_rule_v2(m["title"], m["abstract"] or "")[0]:
            return "v2"
        if not (m["abstract"] or "").strip():
            return "noabs"
        return None

    cands = json.loads((run / "candidates.json").read_text(encoding="utf-8"))["candidates"]
    for m in cands:
        route = why(m)
        if route:
            add(m["title"], m["year"], m["venue"], m["ids"].get("arxiv"), m["ids"].get("doi"),
                f"search:{m['cand_id']}[{route}]", m["abstract"])
    snow = json.loads((run / "snowball.json").read_text(encoding="utf-8"))["works"]
    for m in snow:
        route = why(m)
        if route:
            add(m["title"], m["year"], m["venue"], m["arxiv"], m["doi"],
                f"snowball:{m['snow_id']}[{route}]", m["abstract"])

    dec_path = ROOT / "configs" / "screening_decisions.tsv"
    decisions = {}
    if dec_path.exists():
        with dec_path.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                decisions[r["key"]] = r
    missing = [it for k, it in items.items() if k not in decisions]
    if args.list_missing:
        for it in sorted(missing, key=lambda x: (-(x["year"] or 0), x["title"])):
            print(f"{it['key']}\t{it['year']}\t{it['title']}")
        print(f"missing={len(missing)} total={len(items)}", file=sys.stderr)
        return
    if missing:
        raise SystemExit(f"{len(missing)} items lack a manual decision; run with --list-missing")
    bad = [k for k, r in decisions.items() if r["decision"] not in VALID]
    if bad:
        raise SystemExit(f"invalid decision codes for: {bad[:5]}")
    unused = sorted(set(decisions) - set(items))
    out = ROOT / "docs" / "lit_screening.tsv"
    cols = ["key", "decision", "reason", "year", "title", "venue", "arxiv", "doi", "origin"]
    with out.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        order = {"CORE": 0, "RELATED": 1, "CONTEXT": 2, "EXCLUDE": 3}
        for it in sorted(items.values(), key=lambda x: (order[decisions[x["key"]]["decision"]],
                                                        -(x["year"] or 0), x["title"])):
            d = decisions[it["key"]]
            w.writerow([it["key"], d["decision"], d["reason"], it["year"], it["title"],
                        it["venue"], it["arxiv"], it["doi"], ";".join(it["origin"])])
    counts = {}
    for it in items.values():
        counts[decisions[it["key"]]["decision"]] = counts.get(decisions[it["key"]]["decision"], 0) + 1
    print(f"wrote {out.relative_to(ROOT)}: {len(items)} items {counts}; "
          f"unused decision keys={len(unused)}")


if __name__ == "__main__":
    main()
