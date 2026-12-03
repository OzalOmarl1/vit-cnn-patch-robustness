"""Print BibTeX entries built ONLY from API records already saved by
lit_search.py / lit_snowball.py (no metadata typed by hand).

Usage:
  python scripts/bib_from_records.py --run-id 2026-11-10 \
      key1=arxiv:2103.15670 key2=doi:10.1109/cvpr52733.2024.02336 ...

For each key the matching record(s) are looked up by arXiv id or DOI. Title,
authors and year come from the record with the most authors listed (arXiv or
OpenAlex); venue/DOI come from a non-arXiv record when present. The output is
printed for review and must still pass scripts/verify_refs.py.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_records(run: Path) -> list[dict]:
    recs = []
    for p in sorted((run / "raw").glob("*.json")):
        recs += json.loads(p.read_text(encoding="utf-8"))
    for w in json.loads((run / "snowball.json").read_text(encoding="utf-8"))["works"]:
        recs.append({"source": "openalex_snowball", "title": w["title"], "authors": w["authors"],
                     "year": w["year"], "venue": w["venue"],
                     "ids": {"arxiv": w["arxiv"], "doi": w["doi"]}})
    return recs


def matches(rec: dict, ident: str) -> bool:
    kind, val = ident.split(":", 1)
    ids = rec.get("ids") or {}
    if kind == "arxiv":
        return re.sub(r"v\d+$", "", ids.get("arxiv") or "") == val
    if kind == "doi":
        return (ids.get("doi") or "").lower() == val.lower()
    raise ValueError(ident)


def bib_escape(s: str) -> str:
    return s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("pairs", nargs="+")
    args = ap.parse_args()
    recs = load_records(ROOT / "results" / "lit_search" / args.run_id)
    for pair in args.pairs:
        key, ident = pair.split("=", 1)
        hits = [r for r in recs if matches(r, ident)]
        if not hits:
            print(f"% {key}: NO RECORD for {ident}", file=sys.stderr)
            continue
        main_rec = max(hits, key=lambda r: (len(r.get("authors") or []), r["source"] == "arxiv"))
        venue_rec = next((r for r in hits if r["source"] != "arxiv" and r.get("venue")
                          and "arxiv" not in r["venue"].lower()), None)
        doi = next(((r.get("ids") or {}).get("doi") for r in hits
                    if (r.get("ids") or {}).get("doi")
                    and not (r["ids"]["doi"].lower().startswith("10.48550"))), "")
        arxiv = next(((r.get("ids") or {}).get("arxiv") for r in hits
                      if (r.get("ids") or {}).get("arxiv")), "")
        etype = "inproceedings" if venue_rec else "misc"
        lines = [f"@{etype}{{{key},",
                 f"  title     = {{{bib_escape(main_rec['title'])}}},",
                 f"  author    = {{{' and '.join(main_rec['authors'])}}},",
                 f"  year      = {{{main_rec['year']}}},"]
        if venue_rec:
            lines.append(f"  booktitle = {{{bib_escape(venue_rec['venue'])}}},")
        if arxiv:
            lines += [f"  eprint    = {{{re.sub(r'v[0-9]+$', '', arxiv)}}},",
                      "  archivePrefix = {arXiv},"]
        if doi:
            lines.append(f"  doi       = {{{doi}}},")
        srcs = sorted({r["source"] for r in hits})
        lines.append(f"  note      = {{Metadata from API records: {', '.join(srcs)}; run {args.run_id}}},")
        lines.append("}")
        print("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
