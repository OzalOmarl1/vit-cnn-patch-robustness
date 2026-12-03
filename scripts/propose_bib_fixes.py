"""Propose (NOT apply) corrections to references.bib from verified API records.

Usage:
  python scripts/propose_bib_fixes.py
Writes:
  results/bib_fix_evidence.json  raw Crossref / arXiv fields used as evidence
  references.proposed.bib        full bib with the proposed entries replaced
The user reviews `git diff --no-index references.bib references.proposed.bib`
before anything is applied.

Year rule (user decision 2026-11-10): the year of the official published
version being cited. Interpretation used here (to be confirmed by the user):
for journal articles, the year of the journal volume/issue (Crossref
"published-print"); if absent, Crossref "published-online". For conference
papers, the Crossref "published-print"/"issued" year. If no venue version can
be verified, keep the arXiv year and mark the entry as a preprint.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import littools as lt  # noqa: E402
import verify_refs as vr  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

TARGETS = {  # key -> DOI of the published version (from refs_check.json Crossref MATCH/MISMATCH)
    "paul2022robustlearners": "10.1609/aaai.v36i2.20103",
    "liu2023aresbench": "10.1007/s11263-024-02196-3",
    "tian2024vitdesign": "10.1109/tmm.2024.3521721",
    "liu2023transformerrobust": "10.1016/j.neunet.2023.12.045",
    "soniya2024vitpatch": "10.1109/smc54092.2024.10831775",
}
ARXIV_ONLY = {"shao2022vitadv": "2103.15670"}  # check journal_ref for TMLR


def date_year(item: dict, key: str) -> int | None:
    parts = (item.get(key) or {}).get("date-parts") or [[None]]
    return parts[0][0] if parts and parts[0] and parts[0][0] else None


def crossref_work(doi: str) -> dict:
    raw = lt.http_get(f"{lt.CROSSREF_API}/{urllib.parse.quote(doi)}")
    return json.loads(lt.require_json(raw, "crossref"))["message"]


def bib_entry(key: str, w: dict, entry_type: str, year: int) -> str:
    authors = " and ".join(f"{a.get('family', '')}, {a.get('given', '')}".strip(", ")
                           for a in w.get("author") or [])
    title = (w.get("title") or [""])[0]
    venue = (w.get("container-title") or [""])[0]
    field = "journal" if entry_type == "article" else "booktitle"
    lines = [f"@{entry_type}{{{key},",
             f"  title     = {{{title}}},",
             f"  author    = {{{authors}}},",
             f"  {field:9s} = {{{venue}}},",
             f"  year      = {{{year}}},"]
    if w.get("volume"):
        lines.append(f"  volume    = {{{w['volume']}}},")
    if w.get("issue"):
        lines.append(f"  number    = {{{w['issue']}}},")
    if w.get("page"):
        lines.append(f"  pages     = {{{w['page'].replace('-', '--')}}},")
    lines.append(f"  doi       = {{{w['DOI'].lower()}}},")
    lines.append(f"  note      = {{Metadata from verified Crossref record (DOI above); "
                 f"applied 2026-11-10 after user approval}},")
    lines.append("}")
    return "\n".join(lines)


def openreview_tmlr(title: str) -> dict | None:
    """Look up a TMLR publication on OpenReview (public API) by exact title."""
    import datetime as dt
    raw = lt.http_get("https://api2.openreview.net/notes/search",
                      {"term": title, "type": "terms", "content": "title",
                       "source": "forum", "limit": 5})
    for n in json.loads(lt.require_json(raw, "openreview")).get("notes", []):
        c = n.get("content", {})
        if (lt.title_similarity(title, c.get("title", {}).get("value")) >= 0.99
                and c.get("venueid", {}).get("value") == "TMLR" and n.get("pdate")):
            year = dt.datetime.fromtimestamp(n["pdate"] / 1000, dt.timezone.utc).year
            return {"id": n["id"], "venueid": "TMLR", "pdate_ms": n["pdate"], "year": year}
    return None


def main() -> None:
    bib_text = (ROOT / "references.bib").read_text(encoding="utf-8")
    entries = {e["key"]: e for e in vr.parse_bib(bib_text)}
    evidence, replacements = {}, {}
    for key, doi in TARGETS.items():
        w = crossref_work(doi)
        ys = {k: date_year(w, k) for k in ("published-print", "published-online", "issued",
                                            "published")}
        container = (w.get("container-title") or [""])[0]
        # Crossref registers AAAI proceedings as "journal-article"; a container named
        # "Proceedings of ..." is cited as a conference paper (@inproceedings).
        etype = ("inproceedings" if container.lower().startswith("proceedings of")
                 else "article" if w.get("type") == "journal-article" else "inproceedings")
        # User decision 2026-11-10 (liu2023aresbench -> online 2024): use the Crossref
        # "issued" year = first publication of the version of record (print or online).
        year = ys["issued"] or ys["published-online"] or ys["published-print"]
        # verification against the bib claim: title + first author must agree
        claimed = vr.claimed_from_entry(entries[key])
        sim = lt.title_similarity(claimed["title"], (w.get("title") or [""])[0])
        first_ok = lt.surname(claimed["authors"][0]) == lt.surname(
            f"{(w.get('author') or [{}])[0].get('family', '')}")
        evidence[key] = {"doi": doi, "crossref_type": w.get("type"), "years": ys,
                         "title": (w.get("title") or [""])[0],
                         "container": (w.get("container-title") or [""])[0],
                         "authors": [f"{a.get('given', '')} {a.get('family', '')}".strip()
                                     for a in w.get("author") or []],
                         "volume": w.get("volume"), "issue": w.get("issue"),
                         "page": w.get("page"), "title_similarity_to_bib": round(sim, 4),
                         "first_author_matches_bib": first_ok, "chosen_year": year,
                         "chosen_type": etype}
        if sim >= 0.95 and first_ok:
            replacements[key] = bib_entry(key, w, etype, year)
        print(f"{key}: type={w.get('type')} years={ys} -> {etype} {year} "
              f"(sim={sim:.3f}, first_author_ok={first_ok})")
    for key, arx in ARXIV_ONLY.items():
        rec = lt.arxiv_by_id(arx)[0]
        jref = rec["venue"] if rec["venue"] != "arXiv" else ""
        evidence[key] = {"arxiv": arx, "arxiv_journal_ref": jref, "arxiv_year": rec["year"],
                         "authors": rec["authors"], "title": rec["title"]}
        print(f"{key}: arXiv journal_ref={jref!r} arXiv_year={rec['year']}")
        comment = rec["extra"].get("comment", "")
        orv = openreview_tmlr(rec["title"]) if "machine learning research" in comment.lower() else None
        evidence[key].update({"arxiv_comment": comment, "openreview": orv})
        print(f"{key}: arXiv comment={comment[:80]!r} openreview={orv}")
        if orv:
            authors = " and ".join(rec["authors"])
            replacements[key] = "\n".join([
                f"@article{{{key},", f"  title     = {{{rec['title']}}},",
                f"  author    = {{{authors}}},",
                "  journal   = {Transactions on Machine Learning Research},",
                f"  year      = {{{orv['year']}}},", f"  eprint    = {{{arx}}},",
                "  archivePrefix = {arXiv},",
                f"  note      = {{Venue from the arXiv author comment; venue id and publication "
                f"date from OpenReview record {orv['id']} (venueid {orv['venueid']}); "
                f"applied 2026-11-10 after user approval}},", "}"])
            continue
        m = re.search(r"(19|20)\d\d", jref or "")
        if jref and m and "machine learning research" in jref.lower():
            authors = " and ".join(rec["authors"])
            replacements[key] = "\n".join([
                f"@article{{{key},", f"  title     = {{{rec['title']}}},",
                f"  author    = {{{authors}}},",
                "  journal   = {Transactions on Machine Learning Research},",
                f"  year      = {{{m.group(0)}}},", f"  eprint    = {{{arx}}},",
                "  archivePrefix = {arXiv},",
                f"  note      = {{Venue and year from the arXiv journal-ref: {jref}; "
                f"applied 2026-11-10 after user approval}},", "}"])
        else:
            replacements[key] = "\n".join([
                f"@misc{{{key},", f"  title     = {{{rec['title']}}},",
                f"  author    = {{{' and '.join(rec['authors'])}}},",
                f"  year      = {{{rec['year']}}},", f"  eprint    = {{{arx}}},",
                "  archivePrefix = {arXiv},",
                "  note      = {Preprint: venue version could not be verified from an API "
                "record (rule of 2026-11-10)},", "}"])
    out = bib_text
    for key, new in replacements.items():
        pat = re.compile(r"@\w+\{" + re.escape(key) + r",.*?\n\}", re.S)
        if not pat.search(out):
            raise SystemExit(f"entry {key} not found")
        out = pat.sub(lambda _m: new, out, count=1)
    (ROOT / "references.proposed.bib").write_text(out, encoding="utf-8", newline="\n")
    (ROOT / "results" / "bib_fix_evidence.json").write_text(
        json.dumps(evidence, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print(f"proposed replacements: {sorted(replacements)}")


if __name__ == "__main__":
    main()
