"""Freeze manifest for the exploratory prereg addendum (prereg-addendum-v1).

Rule (docs/prereg_addendum_exploratory.tr.md, "Dondurma kuralı"): for every
npz under results/phase2/raw/, the POSIX path relative to results/phase2/raw/
and its SHA256; lines "<path>  <sha256>\n", sorted bytewise, UTF-8. Files are
read only as bytes (never decoded). The manifest is computed twice at least
60 s apart; only files identical in both passes are included, the others are
listed separately. Also checks the freeze preconditions and refuses (exit 2)
if any of them fails.

Usage: python scripts/addendum_freeze_manifest.py [--gap 60]
Writes results/logs/addendum_freeze_manifest.txt and prints a summary.
"""
import argparse
import hashlib
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "phase2" / "raw"
LOG = ROOT / "results" / "logs" / "phase2_2026-11-13.log"


def preconditions() -> list[str]:
    bad = []
    if (ROOT / "results" / "phase2" / "phase2_report.json").exists():
        bad.append("results/phase2/phase2_report.json exists")
    r_stage = [p for p in RAW.rglob("*.npz") if "_r" in p.stem and not p.stem.endswith("_r0")]
    if r_stage:
        bad.append(f"{len(r_stage)} R-stage npz files exist")
    gate = [p for p in RAW.rglob("*.npz") if p.stem.startswith(("noise_", "random_search"))]
    if gate:
        bad.append(f"{len(gate)} gate npz files (noise/random search) exist")
    prereg = (ROOT / "docs" / "preregistration.tr.md").read_text(encoding="utf-8")
    ek_b = prereg[prereg.index("## Ek B."):]
    if "(henüz boş)" not in ek_b.splitlines()[0]:
        bad.append("prereg Ek B is no longer empty")
    lines = LOG.read_text(encoding="utf-8", errors="replace").splitlines()
    last_resume = max(i for i, l in enumerate(lines) if "MODE: resume" in l)
    for l in lines[last_resume + 1:]:
        if '"alpha"' in l or "all_pass" in l or '"selection"' in l:
            bad.append("final phase2 summary line present in log")
            break
    return bad


def snapshot() -> dict[str, str]:
    out = {}
    for p in RAW.rglob("*.npz"):
        rel = p.relative_to(RAW).as_posix()
        out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gap", type=float, default=60.0)
    args = ap.parse_args()
    bad = preconditions()
    if bad:
        print("FREEZE PRECONDITION FAILED:", "; ".join(bad))
        sys.exit(2)
    a = snapshot()
    time.sleep(max(60.0, args.gap))
    b = snapshot()
    bad = preconditions()
    if bad:
        print("FREEZE PRECONDITION FAILED (second pass):", "; ".join(bad))
        sys.exit(2)
    stable = sorted((k for k in a if b.get(k) == a[k]), key=lambda s: s.encode("utf-8"))
    unstable = sorted(set(a) ^ set(b) | {k for k in a if k in b and a[k] != b[k]})
    text = "".join(f"{k}  {a[k]}\n" for k in stable)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    out = ROOT / "results" / "logs" / "addendum_freeze_manifest.txt"
    out.write_text(text, encoding="utf-8", newline="\n")
    print(f"files={len(stable)} manifest_sha256={digest}")
    print("excluded_unstable=" + (",".join(unstable) if unstable else "none"))


if __name__ == "__main__":
    main()
