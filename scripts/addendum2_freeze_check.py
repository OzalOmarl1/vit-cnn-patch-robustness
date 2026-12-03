"""Freeze-condition check for addendum v2 (X8, SVHN; docs/prereg_addendum_x8_svhn.tr.md).

Conditions (addendum "Dondurma kuralı"):
  (a) results/test_access_log.jsonl holds only the Phase 0 label-read record;
  (b) no results/phase4* and no results/logs/phase4*;
  (c) no *.mat file inside the project, and no data file (suffix in DATA_SUFFIXES)
      with "svhn" in any path component or a file name starting with "x8_"
      (directories starting with ".venv" and ".git" are skipped);
  (d) the addendum and this script are committed with no uncommitted changes.
Prints the evidence (HEAD, log line count + SHA256, finished Phase 3 runs, raw and
line-ending-normalised SHA256 of the addendum) and exits 1 if any condition fails.
Reads only; writes nothing. Git runs with a process-scoped safe.directory.

Usage: python scripts/addendum2_freeze_check.py
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDENDUM = ROOT / "docs" / "prereg_addendum_x8_svhn.tr.md"
DATA_SUFFIXES = {".mat", ".npz", ".npy", ".gz", ".tar", ".zip", ".h5", ".pt", ".bin"}


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sha256_lf(p: Path) -> str:
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def git(*args: str) -> subprocess.CompletedProcess:
    safe = ROOT.resolve().as_posix()
    return subprocess.run(["git", "-c", f"safe.directory={safe}", *args], cwd=ROOT,
                          capture_output=True, text=True, encoding="utf-8")


def check_test_log(path: Path) -> tuple[bool, dict]:
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    recs = [json.loads(ln) for ln in lines]
    ok = (len(recs) == 1 and recs[0].get("kind") == "labels"
          and str(recs[0].get("purpose", "")).startswith("Phase 0"))
    return ok, {"lines": len(recs), "sha256": sha256(path)}


def find_phase4(root: Path) -> list[str]:
    hits = [p for p in (root / "results").glob("phase4*")]
    hits += [p for p in (root / "results" / "logs").glob("phase4*")]
    return sorted(str(p.relative_to(root)) for p in hits)


def find_svhn_files(root: Path) -> list[str]:
    hits = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not (d.startswith(".venv") or d == ".git")]
        for f in filenames:
            p = Path(dirpath) / f
            rel = p.relative_to(root)
            parts = [s.lower() for s in rel.parts]
            suf = p.suffix.lower()
            named = any("svhn" in s for s in parts) or f.lower().startswith("x8_")
            if suf == ".mat" or (named and suf in DATA_SUFFIXES):
                hits.append(str(rel))
    return sorted(hits)


def main() -> int:
    ok_a, log_info = check_test_log(ROOT / "results" / "test_access_log.jsonl")
    p4 = find_phase4(ROOT)
    sv = find_svhn_files(ROOT)
    script = Path(__file__).resolve()
    tracked = [str(ADDENDUM.relative_to(ROOT)), str(script.relative_to(ROOT))]
    st = git("status", "--porcelain", "--", *tracked)
    hd = git("rev-parse", "HEAD")
    ok_d = st.returncode == 0 and hd.returncode == 0 and st.stdout.strip() == ""
    runs = json.loads((ROOT / "results" / "phase3_runs.json").read_text(encoding="utf-8"))["runs"]
    done = sum(1 for r in runs if r.get("status") == "done")
    out = {
        "head": hd.stdout.strip(),
        "d_committed_clean": ok_d, "git_status": st.stdout.strip() or st.stderr.strip(),
        "a_test_log_only_phase0": ok_a, "test_log": log_info,
        "b_no_phase4_outputs": not p4, "phase4_hits": p4,
        "c_no_svhn_or_mat_files": not sv, "svhn_hits": sv,
        "phase3_runs_done": done,
        "addendum": str(ADDENDUM.relative_to(ROOT)).replace("\\", "/"),
        "addendum_sha256": sha256(ADDENDUM),
        "addendum_sha256_lf": sha256_lf(ADDENDUM),
    }
    out["all_ok"] = bool(ok_a and not p4 and not sv and ok_d)
    print(json.dumps(out, indent=1))
    return 0 if out["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
