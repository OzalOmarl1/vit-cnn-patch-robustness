"""Backward + forward snowballing for seed papers via the OpenAlex API.

Usage:
  python scripts/lit_snowball.py --run-id 2026-11-10 --seeds 2111.10659 2203.08392 2111.05464 2209.06953

For each seed (arXiv id) the script resolves the OpenAlex work (by arXiv DOI
10.48550/arXiv.<id>, then by title search from the arXiv API as fallback),
downloads all works that cite it (forward) and all works it references
(backward), and applies the same stage-1 keyword rule as lit_search.py.
Outputs results/lit_search/<run-id>/snowball.json and snowball.tsv.
No e-mail or personal data is sent to OpenAlex.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import littools as lt  # noqa: E402
from lit_search import stage1_rule  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OA = "https://api.openalex.org"
SELECT = "id,doi,display_name,publication_year,authorships,primary_location,ids,abstract_inverted_index,referenced_works,cited_by_count"


def oa_get(path: str, params: dict) -> dict:
    data = lt.require_json(lt.http_get(f"{OA}/{path}", params), "openalex")
    time.sleep(0.3)
    return json.loads(data)


def abstract_from_index(idx: dict | None) -> str:
    if not idx:
        return ""
    pos = {}
    for word, places in idx.items():
        for p in places:
            pos[p] = word
    return " ".join(pos[k] for k in sorted(pos))


def to_record(w: dict) -> dict:
    ids = w.get("ids") or {}
    doi = (w.get("doi") or "").replace("https://doi.org/", "")
    arxiv = ""
    if doi.lower().startswith("10.48550/arxiv."):
        arxiv = doi.split("arxiv.", 1)[-1] if "arxiv." in doi else doi.split("arXiv.", 1)[-1]
    venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    authors = [(a.get("author") or {}).get("display_name", "") for a in w.get("authorships") or []]
    return {"openalex": w["id"].rsplit("/", 1)[-1], "title": w.get("display_name") or "",
            "year": w.get("publication_year"), "venue": venue, "doi": doi, "arxiv": arxiv,
            "authors": authors, "abstract": abstract_from_index(w.get("abstract_inverted_index")),
            "cited_by_count": w.get("cited_by_count"), "pmid": ids.get("pmid", "")}


def resolve_seed(arxiv_id: str) -> dict:
    try:
        return oa_get(f"works/doi:10.48550/arXiv.{arxiv_id}", {"select": SELECT})
    except lt.NetworkError:
        pass
    title = lt.arxiv_by_id(arxiv_id)[0]["title"]
    res = oa_get("works", {"search": title, "per-page": 5, "select": SELECT})["results"]
    best = max(res, key=lambda w: lt.title_similarity(title, w.get("display_name")))
    if lt.title_similarity(title, best.get("display_name")) < 0.9:
        raise lt.NetworkError(f"could not resolve {arxiv_id} in OpenAlex")
    return best


def all_citing(work_ids: list[str]) -> list[dict]:
    out, cursor = [], "*"
    filt = "cites:" + "|".join(work_ids)
    while cursor:
        page = oa_get("works", {"filter": filt, "per-page": 200, "cursor": cursor,
                                "select": SELECT})
        out += page["results"]
        cursor = page["meta"].get("next_cursor")
        if not page["results"]:
            break
    return out


def fetch_works(ids: list[str]) -> list[dict]:
    out = []
    for i in range(0, len(ids), 50):
        chunk = [x.rsplit("/", 1)[-1] for x in ids[i:i + 50]]
        page = oa_get("works", {"filter": "openalex_id:" + "|".join(chunk), "per-page": 50,
                                "select": SELECT})
        out += page["results"]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--seeds", nargs="+", required=True)
    args = ap.parse_args()
    out_dir = ROOT / "results" / "lit_search" / args.run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    merged: dict[str, dict] = {}
    seed_info = []
    for sid in args.seeds:
        seed = resolve_seed(sid)
        # arXiv preprint and published version can be separate OpenAlex works
        seed_ids = [seed["id"].rsplit("/", 1)[-1]]
        title = seed.get("display_name") or ""
        res = oa_get("works", {"search": title, "per-page": 10, "select": SELECT})["results"]
        for w in res:
            wid = w["id"].rsplit("/", 1)[-1]
            if wid not in seed_ids and lt.title_similarity(title, w.get("display_name")) >= 0.95:
                seed_ids.append(wid)
        citing = all_citing(seed_ids)
        refs = sorted({r for w in [seed] + [x for x in res if x["id"].rsplit("/", 1)[-1] in seed_ids]
                       for r in (w.get("referenced_works") or [])})
        referenced = fetch_works(refs) if refs else []
        seed_info.append({"arxiv": sid, "title": title, "openalex_ids": seed_ids,
                          "n_citing": len(citing), "n_referenced": len(referenced)})
        print(f"seed {sid}: openalex={seed_ids} citing={len(citing)} referenced={len(referenced)}",
              flush=True)
        for direction, works in (("forward", citing), ("backward", referenced)):
            for w in works:
                rec = to_record(w)
                key = rec["arxiv"] or lt.normalize_title(rec["title"])
                m = merged.setdefault(key, {**rec, "via": set()})
                m["via"].add(f"{direction}:{sid}")
                if not m["abstract"] and rec["abstract"]:
                    m["abstract"] = rec["abstract"]
    rows = []
    for m in merged.values():
        keep, flags = stage1_rule(m["title"], m["abstract"])
        m.update(via=sorted(m["via"]), stage1_keep=keep, stage1_flags=flags)
        rows.append(m)
    rows.sort(key=lambda m: (not m["stage1_keep"], -(m["year"] or 0), m["title"].lower()))
    for i, m in enumerate(rows, 1):
        m["snow_id"] = f"S{i:04d}"
    (out_dir / "snowball.json").write_text(json.dumps({"seeds": seed_info, "works": rows},
                                                      ensure_ascii=False, indent=1),
                                           encoding="utf-8")
    cols = ["snow_id", "stage1_keep", "stage1_flags", "year", "title", "venue", "via", "arxiv",
            "doi", "openalex", "cited_by_count"]
    with (out_dir / "snowball.tsv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(cols)
        for m in rows:
            w.writerow([m["snow_id"], int(m["stage1_keep"]), m["stage1_flags"], m["year"],
                        m["title"], m["venue"], ";".join(m["via"]), m["arxiv"], m["doi"],
                        m["openalex"], m["cited_by_count"]])
    print(f"unique={len(rows)} stage1_keep={sum(m['stage1_keep'] for m in rows)}")


if __name__ == "__main__":
    main()
