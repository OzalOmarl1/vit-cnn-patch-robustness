"""SHA256 manifest of the Phase 2 npz cache (Phase 2 audit findings 7 and 9).

Writes results/phase2_cache_manifest.tsv: path (relative to the cache dir), bytes, sha256,
and a note for files no rule uses. Read-only on the cache.
Usage: python scripts/phase2_cache_manifest.py
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "results" / "phase2" / "raw" / "70505bc8d635"
OUT = ROOT / "results" / "phase2_cache_manifest.tsv"
UNUSED = {"R-A_s1/s4a/ce/a0.05_K1000_r6.npz": "unused: interrupted pre-DV25 R=10 run (audit finding 9)"}


def main() -> None:
    rows = ["path\tbytes\tsha256\tnote"]
    for p in sorted(CACHE.rglob("*.npz")):
        rel = p.relative_to(CACHE).as_posix()
        rows.append(f"{rel}\t{p.stat().st_size}\t{hashlib.sha256(p.read_bytes()).hexdigest()}\t{UNUSED.get(rel, '')}")
    OUT.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(rows) - 1} files -> {OUT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
