"""Render the machine-generated part of docs/search_log.md from
results/lit_search/<run-id>/summary.csv and candidates.json, and the
screening counts from docs/lit_screening.tsv (if present).

Only the block between '<!-- AUTO:BEGIN run=<run-id> -->' and
'<!-- AUTO:END run=<run-id> -->' is replaced. Prose outside it is untouched.

Usage:  python scripts/render_search_log.py --run-id 2026-11-10
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build_block(run_id: str) -> str:
    run_dir = ROOT / "results" / "lit_search" / run_id
    with (run_dir / "summary.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    cands = json.loads((run_dir / "candidates.json").read_text(encoding="utf-8"))
    lines = [f"Kaynak dosya: `results/lit_search/{run_id}/summary.csv` (otomatik).", "",
             "| Sorgu | Kaynak | Zaman (UTC) | Toplam isabet | Alınan | Durum | Sorgu metni |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        q = r["query"].replace("|", "\\|")
        err = f" ({r['error'][:60]})" if r["status"] != "ok" and r.get("error") else ""
        lines.append(f"| {r['qid']} | {r['source']} | {r['timestamp_utc']} | {r['n_total']} | "
                     f"{r['n_returned']} | {r['status']}{err} | `{q}` |")
    c = cands["candidates"]
    n_keep = sum(1 for m in c if m["stage1_keep"])
    by_src = Counter(s for m in c for s in m["sources"])
    lines += ["", "| Ölçü | Değer |", "|---|---|",
              f"| Başarılı çağrı | {sum(r['status'] == 'ok' for r in rows)} |",
              f"| Başarısız çağrı | {sum(r['status'] != 'ok' for r in rows)} |",
              f"| Tekil aday (de-duplicated) | {len(c)} |",
              f"| Aşama-1 kuralını geçen | {n_keep} |"]
    for s, n in sorted(by_src.items()):
        lines.append(f"| Kaynak: {s} (tekil aday) | {n} |")
    lines += ["", f"Aşama-1 kuralı: `{cands['stage1_rule']}`"]
    snow_path = run_dir / "snowball.json"
    if snow_path.exists():
        snow = json.loads(snow_path.read_text(encoding="utf-8"))
        lines += ["", f"Kartopu taraması (OpenAlex; `results/lit_search/{run_id}/snowball.json`):",
                  "", "| Tohum (arXiv) | OpenAlex ID | Atıf yapan (ileri) | Kaynakça (geri) |",
                  "|---|---|---|---|"]
        for s in snow["seeds"]:
            lines.append(f"| {s['arxiv']} | {', '.join(s['openalex_ids'])} | {s['n_citing']} | "
                         f"{s['n_referenced']} |")
        works = snow["works"]
        lines += ["", f"Kartopu tekil çalışma: {len(works)}; aşama-1'i geçen: "
                      f"{sum(1 for w in works if w['stage1_keep'])}."]
    scr = ROOT / "docs" / "lit_screening.tsv"
    if scr.exists():
        with scr.open(encoding="utf-8", newline="") as f:
            srows = list(csv.DictReader(f, delimiter="\t"))
        dec = Counter(r["decision"] for r in srows)
        lines += ["", "Aşama-2 eleme kararları (`docs/lit_screening.tsv`):", "",
                  "| Karar | Sayı |", "|---|---|"]
        for k, v in sorted(dec.items()):
            lines.append(f"| {k} | {v} |")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args()
    path = ROOT / "docs" / "search_log.md"
    text = path.read_text(encoding="utf-8")
    begin, end = f"<!-- AUTO:BEGIN run={args.run_id} -->", f"<!-- AUTO:END run={args.run_id} -->"
    if begin not in text or end not in text:
        raise SystemExit(f"markers for run {args.run_id} not found in {path}")
    head, rest = text.split(begin, 1)
    _, tail = rest.split(end, 1)
    path.write_text(head + begin + "\n" + build_block(args.run_id) + "\n" + end + tail,
                    encoding="utf-8")
    print(f"rendered run {args.run_id} into {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
