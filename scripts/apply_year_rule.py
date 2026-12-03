"""Apply the user's year rule (approved 2026-11-10) to every references.bib entry.

Rule: cite the official published version with its year, taken from a
verified API record; if no venue version can be verified, keep the arXiv year
and label the entry as a preprint. Entries without an arXiv id that cannot be
verified are left unchanged and reported (UNVERIFIED-NO-ARXIV).

Order of evidence per entry:
  1. already applied with user approval (6 entries, 2026-11-10) -> skip
  2. Crossref: refs_check.json Crossref MATCH with a non-arXiv container; the
     work is re-fetched by DOI and its "issued" year is used
  3. OpenReview (ICLR / NeurIPS / TMLR accepted papers): venue id + year
  4. OpenAlex: same title (>= 0.95), same first author, non-arXiv source
  5. arXiv id present -> @misc, arXiv first-version year, "preprint" note
  6. otherwise -> unchanged, reported

Usage:  python scripts/apply_year_rule.py [--dry-run]
Writes results/year_rule_evidence.json and (unless --dry-run) references.bib.
Keys are never changed (stable keys).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import littools as lt  # noqa: E402
import verify_refs as vr  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OR_VENUES = {"ICLR.cc": ("inproceedings", "International Conference on Learning Representations (ICLR)"),
             "NeurIPS.cc": ("inproceedings", "Advances in Neural Information Processing Systems (NeurIPS)"),
             "TMLR": ("article", "Transactions on Machine Learning Research")}
DBLP_NAMES = {  # canonical booktitle for DBLP venue keys (name only; year comes from record)
    "ICLR": "International Conference on Learning Representations (ICLR)",
    "NIPS": "Advances in Neural Information Processing Systems (NeurIPS)",
    "NEURIPS": "Advances in Neural Information Processing Systems (NeurIPS)",
    "ICML": "International Conference on Machine Learning (ICML)",
    "CVPR": "IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)",
    "ICCV": "IEEE/CVF International Conference on Computer Vision (ICCV)",
    "ECCV": "European Conference on Computer Vision (ECCV)",
    "AAAI": "AAAI Conference on Artificial Intelligence",
    "SP": "IEEE Symposium on Security and Privacy (S&P)",
}
NET_ERRORS: list[str] = []  # network failures during the current entry's lookups

USER_KEEP = {"krizhevsky2009cifar": "kept as 2009 tech report by user decision (2026-11-10)"}


def esc(s: str) -> str:
    return s.replace("&", r"\&") if "\\&" not in s else s


def openreview_lookup(title: str) -> dict | None:
    for base in ("https://api2.openreview.net", "https://api.openreview.net"):
        try:
            raw = lt.http_get(f"{base}/notes/search", {"term": title, "type": "terms",
                                                       "content": "title", "source": "forum",
                                                       "limit": 10}, retries=2)
            notes = json.loads(lt.require_json(raw, "openreview")).get("notes", [])
        except lt.NetworkError as err:
            NET_ERRORS.append(f"openreview {base}: {str(err)[:80]}")
            continue
        for n in notes:
            c = n.get("content", {})
            t = c.get("title", {})
            t = t.get("value") if isinstance(t, dict) else t
            vid = c.get("venueid", {})
            vid = vid.get("value") if isinstance(vid, dict) else vid
            ven = c.get("venue", {})
            ven = ven.get("value") if isinstance(ven, dict) else ven
            if not t or lt.title_similarity(title, t) < 0.97 or not vid:
                continue
            ven_l = (ven or "").lower()
            if "submitted" in ven_l or "reject" in ven_l or "withdrawn" in ven_l:
                continue
            # DBLP records mirrored by OpenReview: venueid "dblp.org/conf/<V>/<YYYY>" or
            # "dblp.org/journals/<J>/<YYYY>"; CoRR (arXiv) records are not venues.
            m = re.match(r"dblp\.org/(conf|journals)/([^/]+)/(\d{4})$", vid)
            if m and m.group(2).upper() != "CORR":
                kind, vkey, year = m.group(1), m.group(2), int(m.group(3))
                name = DBLP_NAMES.get(vkey.upper(), re.sub(r"\s*\d{4}$", "", ven or vkey))
                if vkey.upper() == "NIPS" and year < 2018:  # conference renamed NeurIPS in 2018
                    name = "Advances in Neural Information Processing Systems (NIPS)"
                return {"source": f"openreview-hosted DBLP record ({base})", "id": n.get("id"),
                        "venueid": vid, "venue_text": ven, "year": year,
                        "type": "article" if kind == "journals" else "inproceedings",
                        "venue": name}
            for prefix, (etype, name) in OR_VENUES.items():
                if vid.startswith(prefix):
                    m = re.search(r"/(\d{4})/", vid)
                    year = int(m.group(1)) if m else None
                    if year is None and n.get("pdate"):
                        import datetime as dt
                        year = dt.datetime.fromtimestamp(n["pdate"] / 1000, dt.timezone.utc).year
                    if year:
                        return {"source": f"openreview ({base})", "id": n.get("id"),
                                "venueid": vid, "venue_text": ven, "year": year,
                                "type": etype, "venue": name}
    return None


def openalex_lookup(c: dict) -> dict | None:
    try:
        recs = lt.openalex_search(c["title"], 5)[1]
    except lt.NetworkError as err:
        NET_ERRORS.append(f"openalex: {str(err)[:80]}")
        return None
    for r in recs:
        v = (r["venue"] or "")
        if (lt.title_similarity(c["title"], r["title"]) >= 0.95 and r["authors"]
                and c["authors"] and lt.surname(r["authors"][0]) == lt.surname(c["authors"][0])
                and v and "arxiv" not in v.lower() and v.strip().lower() not in ("corr", "")
                and r["year"]):
            etype = "article" if re.search(r"journal|transactions|annals|letters|review",
                                           v, re.I) else "inproceedings"
            return {"source": "openalex", "id": r["ids"].get("openalex"), "venue": v,
                    "year": r["year"], "type": etype, "doi": r["ids"].get("doi", "")}
    return None


def crossref_lookup(key: str, refs: dict) -> dict | None:
    r = refs.get(key)
    if not r:
        return None
    s = r["sources"].get("crossref", {})
    ret = s.get("returned") or {}
    doi = (ret.get("ids") or {}).get("doi")
    if s.get("status") != "MATCH" or not doi or not ret.get("venue"):
        return None
    w = json.loads(lt.require_json(lt.http_get(f"{lt.CROSSREF_API}/{urllib.parse.quote(doi)}"),
                                   "crossref"))["message"]
    return crossref_record(w, doi)


def crossref_record(w: dict, doi: str) -> dict | None:
    issued = ((w.get("issued") or {}).get("date-parts") or [[None]])[0][0]
    venue = pick_container(w.get("container-title") or [])
    if not issued or not venue:
        return None
    etype = ("inproceedings" if w.get("type") in ("proceedings-article", "book-chapter")
             or venue.lower().startswith("proceedings of") else "article")
    return {"source": "crossref", "id": doi, "venue": venue, "year": issued, "type": etype,
            "doi": doi.lower(), "crossref_type": w.get("type")}


def pick_container(titles: list[str]) -> str:
    """Springer chapters list the book series first ('Lecture Notes in Computer
    Science') and the proceedings title second ('Computer Vision - ECCV 2022');
    the proceedings title is the venue."""
    non_series = [t for t in titles if t.strip().lower() != "lecture notes in computer science"]
    return (non_series or titles or [""])[0]


def crossref_author_lookup(c: dict) -> dict | None:
    """Crossref search by title AND first-author surname; picks the earliest
    journal/proceedings record (avoids later reprints such as book chapters)."""
    if not c["authors"]:
        return None
    try:
        raw = lt.http_get(lt.CROSSREF_API, {"query.bibliographic": c["title"],
                                            "query.author": lt.surname(c["authors"][0]),
                                            "rows": 10}, retries=2)
    except lt.NetworkError as err:
        NET_ERRORS.append(f"crossref-author: {str(err)[:80]}")
        return None
    best = None
    for it in json.loads(lt.require_json(raw, "crossref"))["message"].get("items", []):
        t = (it.get("title") or [""])[0]
        a = (it.get("author") or [{}])[0].get("family", "")
        if (lt.title_similarity(c["title"], t) < 0.95
                or lt.surname(a) != lt.surname(c["authors"][0])
                or it.get("type") not in ("journal-article", "proceedings-article")):
            continue
        rec = crossref_record(it, it["DOI"])
        if rec and (best is None or rec["year"] < best["year"]):
            best = rec
    return best


def render(key: str, c: dict, fields: dict, etype: str) -> str:
    lines = [f"@{etype}{{{key},", f"  title     = {{{fields['title']}}},",
             f"  author    = {{{fields['author']}}},"]
    if fields.get("venue_field"):
        lines.append(f"  {fields['venue_field']:9s} = {{{esc(fields['venue'])}}},")
    lines.append(f"  year      = {{{fields['year']}}},")
    if fields.get("doi"):
        lines.append(f"  doi       = {{{fields['doi']}}},")
    if fields.get("eprint"):
        lines += [f"  eprint    = {{{fields['eprint']}}},", "  archivePrefix = {arXiv},"]
    lines.append(f"  note      = {{{fields['note']}}},")
    lines.append("}")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", nargs="*", default=None,
                    help="re-evaluate only these keys, even if already processed")
    args = ap.parse_args()
    bib_path = ROOT / "references.bib"
    text = bib_path.read_text(encoding="utf-8")
    refs = {r["key"]: r for r in json.loads(
        (ROOT / "results" / "refs_check.json").read_text(encoding="utf-8"))["results"]}
    evidence, new_entries = {}, {}
    for e in vr.parse_bib(text):
        key, f = e["key"], e["fields"]
        c = vr.claimed_from_entry(e)
        if args.only is not None and key not in args.only:
            continue
        if args.only is None and "applied 2026-11-10 after user approval" in f.get("note", ""):
            evidence[key] = {"outcome": "SKIP (already applied with approval)"}
            continue
        if key in USER_KEEP:
            evidence[key] = {"outcome": "KEPT", "reason": USER_KEEP[key]}
            continue
        NET_ERRORS.clear()
        base = {"title": f.get("title", ""), "author": f.get("author", "")}
        rec = (crossref_lookup(key, refs) or openreview_lookup(c["title"])
               or crossref_author_lookup(c) or openalex_lookup(c))
        if rec:
            fld = "journal" if rec["type"] == "article" else "booktitle"
            fields = {**base, "venue_field": fld, "venue": rec["venue"], "year": rec["year"],
                      "doi": rec.get("doi") or f.get("doi", ""), "eprint": c.get("arxiv", ""),
                      "note": f"Venue and year verified from {rec['source']} record {rec['id']}; "
                              f"year rule applied 2026-11-10 after user approval"}
            new_entries[key] = render(key, c, fields, rec["type"])
            evidence[key] = {"outcome": "VERIFIED", "record": rec,
                             "old_year": c["year"], "old_venue": c["venue"]}
        elif NET_ERRORS:
            # a lookup failed for network reasons: never downgrade on missing evidence
            evidence[key] = {"outcome": "UNCHANGED (network error; rerun)", "errors": list(NET_ERRORS)}
        elif c.get("arxiv"):
            arx = lt.arxiv_by_id(c["arxiv"])
            if not arx:
                evidence[key] = {"outcome": "UNCHANGED (arXiv lookup failed)"}
                continue
            fields = {**base, "year": arx[0]["year"], "eprint": c["arxiv"],
                      "note": "Preprint: published venue could not be verified from an API record; "
                              "arXiv first-version year (year rule, applied 2026-11-10 after user "
                              "approval)"}
            new_entries[key] = render(key, c, fields, "misc")
            evidence[key] = {"outcome": "PREPRINT", "old_year": c["year"], "old_venue": c["venue"],
                             "arxiv_year": arx[0]["year"]}
        else:
            evidence[key] = {"outcome": "UNVERIFIED-NO-ARXIV (unchanged)", "old_year": c["year"],
                             "old_venue": c["venue"]}
        print(f"{key:30s} {evidence[key]['outcome']}", flush=True)
    out = text
    for key, new in new_entries.items():
        pat = re.compile(r"@\w+\{" + re.escape(key) + r",.*?\n\}", re.S)
        out = pat.sub(lambda _m: new, out, count=1)
    ev_path = ROOT / "results" / "year_rule_evidence.json"
    if args.only is not None and ev_path.exists():  # merge: keep evidence of other entries
        merged = json.loads(ev_path.read_text(encoding="utf-8"))
        merged.update(evidence)
        evidence = merged
    ev_path.write_text(json.dumps(evidence, ensure_ascii=False, indent=1, default=str),
                       encoding="utf-8", newline="\n")
    if not args.dry_run:
        bib_path.write_text(out, encoding="utf-8", newline="\n")
    counts = {}
    for v in evidence.values():
        k = v["outcome"].split(" ")[0]
        counts[k] = counts.get(k, 0) + 1
    print("summary:", json.dumps(counts))


if __name__ == "__main__":
    main()
