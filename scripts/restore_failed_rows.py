"""One-off repair (2026-11-10): an interrupted lit_search.py run (older code)
dropped earlier 'error' rows from summary.csv. This script re-adds every
(query, source) pair that has no row, using the status lines in the run log.
Restored rows are labelled; their original timestamps were not kept.

Usage: python scripts/restore_failed_rows.py --run-id 2026-11-10
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args()
    cfg = json.loads((ROOT / "configs" / "lit_search_queries.json").read_text(encoding="utf-8"))
    summary = ROOT / "results" / "lit_search" / args.run_id / "summary.csv"
    log = ROOT / "results" / "logs" / f"lit_search_{args.run_id}.log"
    with summary.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    have = {(r["qid"], r["source"]) for r in rows}
    logged = {}
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"^(Q\d\d)\s+(\S+)\s+status=(\S+)", line)
        if m:
            logged[(m.group(1), m.group(2))] = m.group(3)
    added = 0
    for q in cfg["queries"]:
        for source, limit in cfg["limits"].items():
            if (q["id"], source) in have or (q["id"], source) not in logged:
                continue
            rows.append({"qid": q["id"], "source": source, "query": q[source],
                         "timestamp_utc": "", "n_total": "", "n_returned": 0, "limit": limit,
                         "status": logged[(q["id"], source)],
                         "error": f"restored from results/logs/lit_search_{args.run_id}.log; "
                                  "original timestamp not kept"})
            added += 1
    order = {q["id"]: i for i, q in enumerate(cfg["queries"])}
    src_order = {s: i for i, s in enumerate(cfg["limits"])}
    rows.sort(key=lambda r: (order[r["qid"]], src_order[r["source"]]))
    with summary.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"restored rows: {added}; total rows: {len(rows)}")


if __name__ == "__main__":
    main()
