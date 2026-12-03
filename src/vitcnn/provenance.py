"""Code-freeze checks (prereg 2.3, DV7). Cross-platform: calls git directly
with a process-scoped safe.directory (no global git config is touched).

A freeze record (results/code_freeze_<name>.json) stores the commit and the
SHA256 of every frozen file. `verify_freeze` is called by EVERY training run
(scripts/train_one.py) and by the Phase 2 orchestrator; it fails closed if git
fails, if a frozen file has uncommitted changes, or if any frozen file differs
from the record. A different commit can only be recorded with a deviation
reference (docs/deviations.md).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import subprocess

from . import RESULTS_DIR, ROOT

TRAINING_FILES = [
    "src/vitcnn/__init__.py", "src/vitcnn/train.py", "src/vitcnn/recipes.py", "src/vitcnn/models.py",
    "src/vitcnn/data.py", "src/vitcnn/seeding.py", "src/vitcnn/provenance.py", "src/vitcnn/throttle.py",
    "scripts/train_one.py", "scripts/phase1.py",
    "configs/normalization.json", "configs/models.json", "configs/seeds.json",
    "configs/split_indices.json", "configs/budget_lock.json",
]
ATTACK_FILES = [
    "src/vitcnn/__init__.py", "src/vitcnn/attack.py", "src/vitcnn/evaluation.py", "src/vitcnn/models.py",
    "src/vitcnn/data.py", "src/vitcnn/seeding.py", "src/vitcnn/provenance.py", "src/vitcnn/throttle.py",
    "scripts/phase2.py",
    "configs/normalization.json", "configs/models.json", "configs/split_indices.json",
]
# backwards-compatible names
FROZEN_TRAINING, FROZEN_ATTACK = TRAINING_FILES, ATTACK_FILES


def _git(*args: str) -> subprocess.CompletedProcess:
    safe = ROOT.resolve().as_posix()
    return subprocess.run(["git", "-c", f"safe.directory={safe}", *args], cwd=ROOT,
                          capture_output=True, text=True, encoding="utf-8")


def head() -> str:
    r = _git("rev-parse", "HEAD")
    if r.returncode != 0:
        raise RuntimeError(f"git rev-parse failed: {r.stderr.strip()}")
    return r.stdout.strip()


def require_clean(paths: list[str]) -> None:
    """Raise unless git succeeds and none of `paths` has uncommitted changes."""
    r = _git("status", "--porcelain", "--", *paths)
    if r.returncode != 0:
        raise RuntimeError(f"git status failed (code freeze cannot be verified): {r.stderr.strip()}")
    if r.stdout.strip():
        raise RuntimeError(f"uncommitted changes in frozen code/config:\n{r.stdout}")


def file_hashes(paths: list[str]) -> dict[str, str]:
    out = {}
    for p in paths:
        data = (ROOT / p).read_bytes().replace(b"\r\n", b"\n")  # line-ending independent
        out[p] = hashlib.sha256(data).hexdigest()
    return out


def atomic_write_json(path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, indent=1, default=float) + "\n")
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


def _record_path(name: str):
    return RESULTS_DIR / f"code_freeze_{name}.json"


def environment() -> dict:
    """Software environment fingerprint: Python, key package versions, CUDA/cuDNN,
    and a SHA256 over all installed distributions (name==version, sorted)."""
    import importlib.metadata as md
    import platform
    dists = sorted(f"{d.metadata['Name'].lower()}=={d.version}" for d in md.distributions())
    env = {"python": platform.python_version(),
           "packages": {k: md.version(k) for k in ("torch", "torchvision", "numpy")},
           "installed_sha256": hashlib.sha256("\n".join(dists).encode("utf-8")).hexdigest()}
    try:
        import torch
        env["cuda"] = torch.version.cuda
        env["cudnn"] = torch.backends.cudnn.version()
    except Exception:  # noqa: BLE001
        pass
    return env


def deviation_exists(dv: str) -> bool:
    text = (ROOT / "docs" / "deviations.md").read_text(encoding="utf-8")
    return f"| {dv} |" in text


def commit_record(path, message: str, tag: str | None = None) -> None:
    """Commit (and optionally tag) a freeze record so it cannot be silently replaced."""
    rel = path.resolve().relative_to(ROOT.resolve()).as_posix()
    for args in (("add", rel), ("commit", "-q", "-m", message, "--", rel)):
        r = _git(*args)
        if r.returncode != 0:
            raise RuntimeError(f"git {args[0]} failed: {r.stderr.strip()}")
    if tag:
        r = _git("tag", "-a", tag, "-m", message)
        if r.returncode != 0:
            raise RuntimeError(f"git tag failed: {r.stderr.strip()}")


def record_freeze(name: str, paths: list[str], deviation: str | None = None,
                  artefact_dirs: tuple = (), compatible: bool = False) -> dict:
    """Create the freeze record, or confirm it. A changed file set, commit or
    environment is refused unless a deviation id that exists in
    docs/deviations.md is given. A NEW record is refused if artefacts of the
    phase already exist (the record must have been deleted)."""
    require_clean(paths)
    rec = {"name": name, "commit": head(), "files": file_hashes(paths), "environment": environment(),
           "utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
    out = _record_path(name)
    if deviation and not deviation_exists(deviation):
        raise RuntimeError(f"deviation {deviation} is not recorded in docs/deviations.md")
    if out.exists():
        old = json.loads(out.read_text(encoding="utf-8"))
        if old.get("files") == rec["files"] and old.get("environment") == rec["environment"]:
            return old
        if not deviation:
            raise RuntimeError(f"frozen files or environment for '{name}' changed since {old.get('commit')}; "
                               "re-freezing needs a deviation id")
        rec["previous"] = old
        rec["deviation"] = deviation
        # compatible=True: the DV states the change cannot alter results, so
        # artefacts produced under the previous freeze remain valid.
        rec["compatible_commits"] = (old.get("compatible_commits", []) + [old["commit"]]) if compatible else []
    elif any(d.exists() and any(d.iterdir()) for d in artefact_dirs) and not deviation:
        raise RuntimeError(f"artefacts of '{name}' exist but its freeze record is missing")
    atomic_write_json(out, rec)
    return rec


def verify_freeze(name: str, expected_files: list[str] | None = None) -> dict:
    """Fail closed unless the frozen files are committed, identical to the record,
    the record covers `expected_files`, and the environment is unchanged."""
    out = _record_path(name)
    if not out.exists():
        raise RuntimeError(f"no freeze record {out.name}; run the phase orchestrator first")
    rec = json.loads(out.read_text(encoding="utf-8"))
    paths = list(rec["files"])
    missing = [p for p in (expected_files or []) if p not in rec["files"]]
    if missing:
        raise RuntimeError(f"freeze record {out.name} does not cover {missing}")
    require_clean(paths)
    now = file_hashes(paths)
    diff = [p for p in paths if now[p] != rec["files"][p]]
    if diff:
        raise RuntimeError(f"frozen files differ from {out.name}: {diff}")
    env = environment()
    if env != rec.get("environment"):
        raise RuntimeError(f"software environment differs from {out.name}: {env} vs {rec.get('environment')}")
    files_digest = hashlib.sha256(json.dumps(rec["files"], sort_keys=True).encode()).hexdigest()
    return {"name": name, "commit": rec["commit"], "head": head(), "files_sha256": files_digest,
            "environment": env}
