"""Verify every entry of references.bib against arXiv, Semantic Scholar,
Crossref, DBLP and OpenAlex (by title; by arXiv id when an eprint field exists).

Usage:
  python scripts/verify_refs.py [--bib references.bib] [--offline]

Outputs:
  results/refs_check.json   all claimed and returned metadata
  docs/refs_check.md        human-readable table (claimed vs returned + status)

Per-source status:
  MATCH      title similarity >= TITLE_MATCH, first-author surname equal,
             year equal (or differs by 1 when either side is a preprint record)
  MISMATCH   a record with title similarity >= TITLE_FOUND exists but title,
             first author or year disagree
  NOT FOUND  no returned record reaches TITLE_FOUND
  UNCHECKED  the request failed (network) or --offline
Overall status: UNCHECKED if every source is UNCHECKED; MISMATCH if any source
is MISMATCH; MATCH if at least one source is MATCH; otherwise NOT FOUND.
Nothing is ever edited automatically. Venue and author-count differences are
reported as notes for human review; they do not change the status.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any, Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import littools as lt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TITLE_MATCH = 0.95
TITLE_FOUND = 0.85
SOURCES = ("arxiv", "semantic_scholar", "crossref", "dblp", "openalex")


# ------------------------------------------------------------------ BibTeX
def parse_bib(text: str) -> list[dict[str, Any]]:
    """Minimal BibTeX parser: @type{key, field = {value} | "value" | number, ...}."""
    entries = []
    i, n = 0, len(text)
    while True:
        at = text.find("@", i)
        if at < 0:
            break
        brace = text.find("{", at)
        if brace < 0:
            break
        etype = text[at + 1:brace].strip().lower()
        if etype in ("comment", "preamble", "string"):
            depth, j = 0, brace
            while j < n:
                depth += {"{": 1, "}": -1}.get(text[j], 0)
                j += 1
                if depth == 0:
                    break
            i = j
            continue
        comma = text.find(",", brace)
        key = text[brace + 1:comma].strip()
        j, fields = comma + 1, {}
        while j < n:
            while j < n and text[j] in " \t\r\n,":
                j += 1
            if j >= n or text[j] == "}":
                j += 1
                break
            eq = text.find("=", j)
            name = text[j:eq].strip().lower()
            j = eq + 1
            while text[j] in " \t\r\n":
                j += 1
            if text[j] == "{":
                depth, start = 0, j
                while j < n:
                    depth += {"{": 1, "}": -1}.get(text[j], 0)
                    j += 1
                    if depth == 0:
                        break
                value = text[start + 1:j - 1]
            elif text[j] == '"':
                end = text.find('"', j + 1)
                value, j = text[j + 1:end], end + 1
            else:
                m = re.match(r"[^,}\s]+", text[j:])
                value = m.group(0) if m else ""
                j += len(value)
            fields[name] = " ".join(value.split())
        entries.append({"type": etype, "key": key, "fields": fields})
        i = j
    return entries


def claimed_from_entry(e: dict[str, Any]) -> dict[str, Any]:
    f = e["fields"]
    authors = [a.strip() for a in re.split(r"\s+and\s+", f.get("author", "")) if a.strip()]
    year = int(f["year"]) if f.get("year", "").isdigit() else None
    eprint = f.get("eprint") or ""
    if not eprint:
        m = re.search(r"arXiv[:\s]*(\d{4}\.\d{4,5})", f.get("journal", "") + f.get("note", ""))
        eprint = m.group(1) if m else ""
    meta = re.search(r"Metadata from API records:\s*([^;}]+)", f.get("note", ""))
    meta_sources = sorted({s.strip().replace("openalex_snowball", "openalex")
                           for s in meta.group(1).split(",")}) if meta else []
    return {"key": e["key"], "type": e["type"], "title": lt.strip_latex(f.get("title", "")),
            "authors": authors, "year": year,
            "venue": lt.strip_latex(f.get("booktitle") or f.get("journal")
                                    or f.get("institution") or f.get("publisher") or ""),
            "arxiv": eprint, "doi": f.get("doi", ""), "metadata_sources": meta_sources}


VENUE_STOP = {"the", "of", "on", "and", "in", "for", "conference", "international", "proceedings",
              "ieee", "cvf", "acm", "journal", "transactions", "advances", "annual", "workshop",
              "workshops", "symposium"}


def venue_tokens(v: str) -> set[str]:
    toks = set(re.findall(r"[a-z]+", lt.strip_latex(v or "").lower())) - VENUE_STOP
    return {t for t in toks if len(t) > 1}


def independence_and_venue(claimed: dict[str, Any], per_source: dict[str, Any]) -> dict[str, Any]:
    """Extra flags that do NOT change the status codes:
    independent_match: a MATCH exists from a source the metadata was NOT copied from.
    venue_check: 'agree' if a matching non-preprint record shares a venue token with the
    claimed venue; 'differs' if matching records have venues but none agree;
    'not available' otherwise (e.g. only preprint records)."""
    matches = [s for s, v in per_source.items() if v["status"] == "MATCH"]
    independent = any(s not in claimed.get("metadata_sources", []) for s in matches)
    cv = venue_tokens(claimed.get("venue", ""))
    seen_venue, agree = False, False
    for s in matches:
        ret = per_source[s].get("returned") or {}
        rv = ret.get("venue") or ""
        if not rv or "arxiv" in rv.lower() or rv.strip().lower() == "corr":
            continue
        seen_venue = True
        if cv & venue_tokens(rv):
            agree = True
    venue_check = "agree" if agree else ("differs" if seen_venue and cv else "not available")
    return {"independent_match": independent, "venue_check": venue_check}


# ------------------------------------------------------------------ matching
def is_preprint(rec: dict[str, Any]) -> bool:
    doi = (rec.get("ids") or {}).get("doi", "") or ""
    venue = (rec.get("venue") or "").lower()
    return (rec.get("source") == "arxiv" or doi.lower().startswith("10.48550")
            or "arxiv" in venue or "corr" == venue.strip())


def compare(claimed: dict[str, Any], rec: dict[str, Any]) -> dict[str, Any]:
    sim = lt.title_similarity(claimed["title"], rec["title"])
    c_first = lt.surname(claimed["authors"][0]) if claimed["authors"] else ""
    r_first = lt.surname(rec["authors"][0]) if rec["authors"] else ""
    author_ok = bool(c_first) and c_first == r_first
    if claimed["year"] is None or rec["year"] is None:
        year_ok, year_note = False, "year missing"
    else:
        diff = abs(claimed["year"] - rec["year"])
        year_ok = diff == 0 or (diff == 1 and is_preprint(rec))
        year_note = "preprint year differs by 1" if diff == 1 and year_ok else ""
    notes = []
    if year_note:
        notes.append(year_note)
    if claimed["authors"] and rec["authors"] and len(claimed["authors"]) != len(rec["authors"]):
        notes.append(f"author count {len(claimed['authors'])} vs {len(rec['authors'])}")
    if sim >= TITLE_MATCH and author_ok and year_ok:
        status = "MATCH"
    elif sim < TITLE_MATCH and not author_ok:
        # Rule approved by the user (2026-11-10): a record whose title is not a
        # near-exact match AND whose first author differs is a different paper
        # (e.g. "Adam: ..." vs "madgrad: 'MADGRAD' ..."), so this search did not
        # find the claimed work. NOT FOUND means "not matched by this search",
        # never "fabricated".
        return {"status": "NOT FOUND", "title_similarity": round(sim, 4),
                "notes": [f"closest record differs (title similarity {sim:.3f}, "
                          f"first author '{c_first}' vs '{r_first}')"],
                "returned": None}
    else:
        status = "MISMATCH"
        if sim < TITLE_MATCH:
            notes.append(f"title similarity {sim:.3f}")
        if not author_ok:
            notes.append(f"first author '{c_first}' vs '{r_first}'")
        if not year_ok:
            notes.append(f"year {claimed['year']} vs {rec['year']}")
    return {"status": status, "title_similarity": round(sim, 4), "notes": notes,
            "returned": {k: rec.get(k) for k in ("title", "authors", "year", "venue", "ids")}}


def judge_source(claimed: dict[str, Any], records: list[dict[str, Any]]) -> dict[str, Any]:
    scored = sorted(records, key=lambda r: lt.title_similarity(claimed["title"], r["title"]),
                    reverse=True)
    if claimed.get("arxiv"):  # an exact arXiv-id hit takes priority
        for r in records:
            if (r.get("ids") or {}).get("arxiv", "").split("v")[0] == claimed["arxiv"]:
                scored = [r] + [x for x in scored if x is not r]
                break
    if not scored or lt.title_similarity(claimed["title"], scored[0]["title"]) < TITLE_FOUND:
        best = scored[0] if scored else None
        return {"status": "NOT FOUND", "title_similarity":
                round(lt.title_similarity(claimed["title"], best["title"]), 4) if best else 0.0,
                "notes": [], "returned": None}
    return compare(claimed, scored[0])


def overall(statuses: list[str]) -> str:
    if all(s == "UNCHECKED" for s in statuses):
        return "UNCHECKED"
    if "MISMATCH" in statuses:
        return "MISMATCH"
    if "MATCH" in statuses:
        return "MATCH"
    return "NOT FOUND"


# ------------------------------------------------------------------ fetchers
def fetch_arxiv(c):
    if c.get("arxiv"):
        return lt.arxiv_by_id(c["arxiv"])
    q = 'ti:"' + re.sub(r'["]', "", lt.normalize_title(c["title"])) + '"'
    return lt.arxiv_search(q, 5)[1]


def fetch_s2(c):
    # Unauthenticated Semantic Scholar is often rate-limited: few retries, and a
    # failure becomes UNCHECKED (never MATCH).
    recs = []
    if c.get("arxiv"):
        try:
            recs.append(lt.s2_paper(f"arXiv:{c['arxiv']}", retries=2))
        except lt.NetworkError as err:
            if "404" not in str(err):
                raise
    return recs + lt.s2_match(c["title"], retries=2)


def fetch_openalex(c):
    return lt.openalex_search(c["title"], 5)[1]


def fetch_crossref(c):
    return lt.crossref_search(c["title"], 5)[1]


def fetch_dblp(c):
    return lt.dblp_search(lt.normalize_title(c["title"]), 10)[1]


FETCHERS: dict[str, Callable] = {"arxiv": fetch_arxiv, "semantic_scholar": fetch_s2,
                                 "crossref": fetch_crossref, "dblp": fetch_dblp,
                                 "openalex": fetch_openalex}


def check_entry(claimed: dict[str, Any], offline: bool = False,
                fetchers: dict[str, Callable] | None = None,
                skip: dict[str, str] | None = None) -> dict[str, Any]:
    fetchers = fetchers or FETCHERS
    skip = skip or {}
    per_source = {}
    for src in SOURCES:
        if offline:
            per_source[src] = {"status": "UNCHECKED", "notes": ["offline"], "returned": None}
            continue
        if src in skip:
            per_source[src] = {"status": "UNCHECKED", "notes": [f"skipped: {skip[src]}"],
                               "returned": None}
            continue
        try:
            recs = fetchers[src](claimed)
        except lt.NetworkError as err:
            per_source[src] = {"status": "UNCHECKED", "notes": [f"network: {str(err)[:120]}"],
                               "returned": None}
            continue
        per_source[src] = judge_source(claimed, recs)
    return {"key": claimed["key"], "claimed": claimed, "sources": per_source,
            "overall": overall([v["status"] for v in per_source.values()]),
            **independence_and_venue(claimed, per_source)}


# ------------------------------------------------------------------ report
def _fmt_authors(a):
    if not a:
        return ""
    s = "; ".join(a[:3])
    return s + (f"; … (+{len(a) - 3})" if len(a) > 3 else "")


def _md(s: Any) -> str:
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ")


def write_report(results: list[dict[str, Any]], md_path: Path, run_ts: str) -> None:
    counts = {}
    for r in results:
        counts[r["overall"]] = counts.get(r["overall"], 0) + 1
    lines = [
        "# Atıf Doğrulama Raporu (refs_check)",
        "",
        f"Üretildi: `scripts/verify_refs.py`, {run_ts} (UTC). Bu dosya elle düzenlenmez.",
        "Kaynaklar: arXiv API, Semantic Scholar API, Crossref API, DBLP API, OpenAlex API.",
        f"Kurallar: başlık benzerliği MATCH için >= {TITLE_MATCH}, bulundu sayılması için "
        f">= {TITLE_FOUND}; ilk yazar soyadı eşit; yıl eşit (ön baskı (preprint) kaydında ±1).",
        "Durumlar: MATCH / MISMATCH / NOT FOUND / UNCHECKED. NOT FOUND = 'bu aramayla eşleşmedi'; "
        "'uydurma' anlamına GELMEZ (ör. Crossref arXiv ön baskılarını veya eski bildirileri "
        "çoğu zaman içermez). Başlık benzerliği < 0.95 VE ilk yazar farklıysa kayıt başka bir "
        "makale sayılır (NOT FOUND). MISMATCH olan girdiler "
        "otomatik düzeltilmez; kullanıcıya gösterilir.",
        "Döngüsellik notu: `note` alanında 'Metadata from API records: X' yazan girdilerde, "
        "meta verinin alındığı X kaynağındaki MATCH bağımsız kanıt değildir; bağımsız kanıt "
        "diğer kaynaklardaki MATCH'tir. `Bağımsız` sütunu bunu gösterir (Evet/Hayır).",
        "MATCH'in anlamı: bu başlık, ilk yazar ve yılla (ön baskıda ±1) bir kayıt var. "
        "Venue (yayın yeri) durum koduna dahil DEĞİLDİR; `Venue` sütunu ayrıca gösterir: "
        "agree = eşleşen yayın kaydında ortak venue kelimesi var; differs = yayın kaydı var ama "
        "venue uyuşmuyor; not available = yalnızca ön baskı kaydı veya venue yok.",
        "",
        "## Özet",
        "",
        "| Durum | Sayı |",
        "|---|---|",
    ]
    for k in ("MATCH", "MISMATCH", "NOT FOUND", "UNCHECKED"):
        lines.append(f"| {k} | {counts.get(k, 0)} |")
    lines += ["", "| Anahtar | Genel | Bağımsız | Venue | arXiv | S2 | Crossref | DBLP | OpenAlex |",
              "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        s = r["sources"]
        indep = "Evet" if r.get("independent_match") else "Hayır"
        lines.append(f"| `{r['key']}` | **{r['overall']}** | {indep} | {r.get('venue_check', '')} | " + " | ".join(
            s[x]["status"] for x in SOURCES) + " |")
    lines += ["", "## Ayrıntılar (iddia edilen vs dönen)", ""]
    for r in results:
        c = r["claimed"]
        lines += [f"### `{r['key']}` — {r['overall']}", "",
                  "| Alan | İddia edilen (bib) | " + " | ".join(SOURCES) + " |",
                  "|---|---|" + "---|" * len(SOURCES)]
        rows = {"title": c["title"], "authors": _fmt_authors(c["authors"]), "year": c["year"],
                "venue": c["venue"], "id": f"arXiv:{c['arxiv']}" if c["arxiv"] else c["doi"]}
        for field, val in rows.items():
            cells = []
            for src in SOURCES:
                ret = r["sources"][src].get("returned")
                if not ret:
                    cells.append("—")
                    continue
                if field == "authors":
                    cells.append(_fmt_authors(ret["authors"]))
                elif field == "id":
                    cells.append(", ".join(f"{k}:{v}" for k, v in (ret["ids"] or {}).items()))
                else:
                    cells.append(ret.get(field))
            lines.append(f"| {field} | {_md(val)} | " + " | ".join(_md(x) for x in cells) + " |")
        lines.append("| status | | " + " | ".join(r["sources"][x]["status"] for x in SOURCES) + " |")
        lines.append("| notes | | " + " | ".join(_md("; ".join(r["sources"][x].get("notes") or []))
                                                for x in SOURCES) + " |")
        lines.append("")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def merge_partial(out_json: Path, new: list[dict], bib_order: list[str], run_ts: str) -> list[dict]:
    """--only run: keep the earlier results of all other keys instead of overwriting the report with the
    checked subset. Earlier rows keep their own check time (the previous run time if they have none)."""
    old = []
    if out_json.exists():
        prev = json.loads(out_json.read_text(encoding="utf-8"))
        for r in prev.get("results", []):
            r.setdefault("checked_utc", prev.get("run_utc"))
            old.append(r)
    by_key = {r["key"]: r for r in old}
    by_key.update({r["key"]: r for r in new})
    pos = {k: i for i, k in enumerate(bib_order)}
    return sorted(by_key.values(), key=lambda r: pos.get(r["key"], len(pos)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bib", default=str(ROOT / "references.bib"))
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--only", nargs="*", help="check only these keys")
    ap.add_argument("--skip", nargs="*", default=[], metavar="SOURCE=REASON",
                    help="do not query SOURCE; it is reported UNCHECKED with REASON")
    args = ap.parse_args()
    skip = dict(s.split("=", 1) for s in args.skip)
    bad = set(skip) - set(SOURCES)
    if bad:
        raise SystemExit(f"unknown sources in --skip: {bad}")
    entries = parse_bib(Path(args.bib).read_text(encoding="utf-8"))
    run_ts = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    results = []
    for e in entries:
        if args.only and e["key"] not in args.only:
            continue
        c = claimed_from_entry(e)
        r = check_entry(c, offline=args.offline, skip=skip)
        results.append(r)
        print(f"{r['overall']:10s} {r['key']:28s} " + " ".join(
            f"{s}={r['sources'][s]['status']}" for s in SOURCES), flush=True)
    out_json = ROOT / "results" / "refs_check.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    for r in results:
        r["checked_utc"] = run_ts
    if args.only:
        results = merge_partial(out_json, results, [e["key"] for e in entries], run_ts)
    out_json.write_text(json.dumps({"run_utc": run_ts, "results": results},
                                   ensure_ascii=False, indent=1), encoding="utf-8")
    write_report(results, ROOT / "docs" / "refs_check.md", run_ts)
    counts = {}
    for r in results:
        counts[r["overall"]] = counts.get(r["overall"], 0) + 1
    print("summary:", json.dumps(counts))


if __name__ == "__main__":
    main()
