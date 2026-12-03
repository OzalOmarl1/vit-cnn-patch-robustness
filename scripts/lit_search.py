"""Phase A systematic literature search (arXiv, Semantic Scholar, DBLP).

Usage:
  python scripts/lit_search.py --run-id 2026-11-10

Reads configs/lit_search_queries.json. For every (query, source) pair it saves
the parsed records to results/lit_search/<run-id>/raw/<source>_<qid>.json and
logs counts to results/lit_search/<run-id>/summary.csv. Finished calls are
skipped (resumable). Then it merges and de-duplicates all records into
candidates.json / candidates.tsv and applies the documented stage-1 keyword
rule (see stage1_rule). Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import littools as lt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

RE_TRANSFORMER = re.compile(r"\b(vision transformers?|vits?|deit|swin|transformers?)\b")
RE_CNN = re.compile(r"\b(cnns?|convolutional|resnets?|convnets?|convnext)\b")
RE_PATCH = re.compile(r"(adversarial patch|patch attack|patch-wise attack|patch perturbation"
                      r"|patch-fool|occlusion|occluded|universal patch|patch-based attack"
                      r"|localized attack|localized adversarial|adversarial sticker)")
RE_ROBUST = re.compile(r"(robust|adversarial)")

STAGE1_RULE_TEXT = (
    "KEEP if text(title+abstract, lowercased) matches "
    "(TRANSFORMER and PATCH) or (TRANSFORMER and CNN and ROBUST). "
    f"TRANSFORMER={RE_TRANSFORMER.pattern}; CNN={RE_CNN.pattern}; "
    f"PATCH={RE_PATCH.pattern}; ROBUST={RE_ROBUST.pattern}")


def stage1_rule(title: str, abstract: str) -> tuple[bool, str]:
    text = f"{title} {abstract}".lower()
    t, c = bool(RE_TRANSFORMER.search(text)), bool(RE_CNN.search(text))
    p, r = bool(RE_PATCH.search(text)), bool(RE_ROBUST.search(text))
    flags = "".join(k for k, v in (("T", t), ("C", c), ("P", p), ("R", r)) if v)
    keep = (t and p) or (t and c and r)
    return keep, flags


# Stage-1 rule v2 (2026-11-10, after the Phase A audit): v1 missed relevant
# titles such as "Patched-based ...", "patch robustness", "WideResNets".
# v1 is kept unchanged above for the record; build_screening.py uses v2 and
# additionally sends every record WITHOUT an abstract to manual review.
RE_CNN_V2 = re.compile(r"\b(cnns?|convolutional|resnets?|wideresnets?|wrn|convnets?|convnext"
                       r"|vgg\d*|efficientnets?|mobilenets?)\b")
RE_PATCH_V2 = re.compile(RE_PATCH.pattern[:-1] + r"|patch robust|patch defen|patch corruption"
                         r"|patched-based|patch-based adversarial|patch occlusion|masked patch)")
STAGE1_RULE_V2_TEXT = (
    "v2: KEEP if (TRANSFORMER and PATCH_V2) or (TRANSFORMER and CNN_V2 and ROBUST); "
    "records without an abstract always go to manual review. "
    f"CNN_V2={RE_CNN_V2.pattern}; PATCH_V2={RE_PATCH_V2.pattern}")


def stage1_rule_v2(title: str, abstract: str) -> tuple[bool, str]:
    text = f"{title} {abstract}".lower()
    t, c = bool(RE_TRANSFORMER.search(text)), bool(RE_CNN_V2.search(text))
    p, r = bool(RE_PATCH_V2.search(text)), bool(RE_ROBUST.search(text))
    flags = "".join(k for k, v in (("T", t), ("C", c), ("P", p), ("R", r)) if v)
    keep = (t and p) or (t and c and r)
    return keep, flags


def dedup_key(rec: dict) -> str:
    arx = rec["ids"].get("arxiv")
    if arx:
        return "arxiv:" + re.sub(r"v\d+$", "", arx)
    return "title:" + lt.normalize_title(rec["title"])


def run_source(source: str, query: str, limit: int):
    if source == "arxiv":
        return lt.arxiv_search(query, limit)
    if source == "semantic_scholar":
        return lt.s2_search(query, limit)
    if source == "openalex":
        return lt.openalex_search(query, limit)
    if source == "dblp":
        return lt.dblp_search(query, limit)
    raise ValueError(source)


def merge(records: list[dict]) -> list[dict]:
    merged: dict[str, dict] = {}
    title_index: dict[str, str] = {}
    for rec in records:
        key = dedup_key(rec)
        tkey = lt.normalize_title(rec["title"])
        if key not in merged and tkey in title_index:
            key = title_index[tkey]  # same title, one record lacks arXiv id
        if key not in merged:
            merged[key] = {"key": key, "title": rec["title"], "year": rec["year"],
                           "venue": rec["venue"], "authors": rec["authors"],
                           "ids": dict(rec["ids"]), "abstract": rec["abstract"],
                           "sources": set(), "queries": set()}
        m = merged[key]
        for k, v in rec["ids"].items():
            m["ids"].setdefault(k, v)
        if not m["abstract"] and rec["abstract"]:
            m["abstract"] = rec["abstract"]
        if rec["source"] != "arxiv" and rec["venue"] and m["venue"] in ("", "arXiv"):
            m["venue"] = rec["venue"]
        m["sources"].add(rec["source"])
        m["queries"].add(rec["_qid"])
        title_index.setdefault(tkey, key)
    out = []
    for m in merged.values():
        keep, flags = stage1_rule(m["title"], m["abstract"])
        m.update(sources=sorted(m["sources"]), queries=sorted(m["queries"]),
                 stage1_keep=keep, stage1_flags=flags)
        out.append(m)
    out.sort(key=lambda m: (not m["stage1_keep"], -(m["year"] or 0), m["title"].lower()))
    for i, m in enumerate(out, 1):
        m["cand_id"] = f"C{i:04d}"
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", default=dt.date.today().isoformat())
    ap.add_argument("--config", default=str(ROOT / "configs" / "lit_search_queries.json"))
    ap.add_argument("--sources", nargs="*", default=None,
                    help="only (re)try these sources; earlier rows of other sources are kept")
    args = ap.parse_args()
    # provenance header for the run log (audit finding: runs were not traceable)
    code_hash = hashlib.sha256(b"".join(
        (Path(__file__).parent / n).read_bytes() for n in ("lit_search.py", "littools.py"))
    ).hexdigest()[:16]
    print(f"# argv={sys.argv[1:]} start_utc="
          f"{dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')} "
          f"code_sha256_16={code_hash}", flush=True)

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    out_dir = ROOT / "results" / "lit_search" / args.run_id
    raw_dir = out_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    summary_path = out_dir / "summary.csv"
    rows = []
    if summary_path.exists():
        with summary_path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
    done = {(r["qid"], r["source"]) for r in rows if r["status"] == "ok"}

    for q in cfg["queries"]:
        for source, limit in cfg["limits"].items():
            if (q["id"], source) in done:
                continue
            if args.sources is not None and source not in args.sources:
                continue  # keep any earlier (error) row for this pair as the log
            rows = [r for r in rows if (r["qid"], r["source"]) != (q["id"], source)]
            ts = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
            try:
                total, recs = run_source(source, q[source], limit)
                status, err = "ok", ""
            except lt.NetworkError as e:
                total, recs, status, err = None, [], "error", str(e)[:200]
            if status == "ok":
                (raw_dir / f"{source}_{q['id']}.json").write_text(
                    json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8")
            rows.append({"qid": q["id"], "source": source, "query": q[source],
                         "timestamp_utc": ts, "n_total": "" if total is None else total,
                         "n_returned": len(recs), "limit": limit, "status": status,
                         "error": err})
            print(f"{q['id']} {source:17s} status={status} total={total} returned={len(recs)}",
                  flush=True)
            with summary_path.open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(rows)

    all_recs = []
    for p in sorted(raw_dir.glob("*.json")):
        qid = p.stem.split("_")[-1]
        for rec in json.loads(p.read_text(encoding="utf-8")):
            rec["_qid"] = qid
            all_recs.append(rec)
    cands = merge(all_recs)
    (out_dir / "candidates.json").write_text(
        json.dumps({"stage1_rule": STAGE1_RULE_TEXT, "candidates": cands},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    cols = ["cand_id", "stage1_keep", "stage1_flags", "year", "title", "venue",
            "sources", "queries", "arxiv", "doi", "s2", "dblp"]
    with (out_dir / "candidates.tsv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(cols)
        for m in cands:
            w.writerow([m["cand_id"], int(m["stage1_keep"]), m["stage1_flags"], m["year"],
                        m["title"], m["venue"], ";".join(m["sources"]),
                        ";".join(m["queries"]), m["ids"].get("arxiv", ""),
                        m["ids"].get("doi", ""), m["ids"].get("s2", ""),
                        m["ids"].get("dblp", "")])
    n_keep = sum(m["stage1_keep"] for m in cands)
    n_err = sum(r["status"] != "ok" for r in rows)
    print(f"records={len(all_recs)} unique={len(cands)} stage1_keep={n_keep} "
          f"failed_calls={n_err}")


if __name__ == "__main__":
    main()
