"""CIFAR-10 download, fixed split and guarded test access (prereg 2.5, DV7).

Index convention (prereg 4.3): training indices 0..49,999 follow the order of
`data_batch_1` ... `data_batch_5` concatenated; test indices 0..9,999 follow
`test_batch`.

Test images are only returned by `load_test_images(phase4=True)`. The only
other test access is `load_test_labels` (Phase 0 test-subset draw). Both log
every call to `results/test_access_log.jsonl`.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import pickle
import tarfile
import urllib.request
from pathlib import Path

import numpy as np

from . import DATA_DIR, RESULTS_DIR

CIFAR_URL = "https://www.cs.toronto.edu/~kriz/cifar-10-python.tar.gz"
ARCHIVE_NAME = "cifar-10-python.tar.gz"
FOLDER = "cifar-10-batches-py"
USER_AGENT = "research-client/0.1 (CIFAR-10 download)"
TRAIN_FILES = [f"data_batch_{i}" for i in range(1, 6)]
TEST_FILE = "test_batch"
N_CLASSES = 10
SPLIT_SIZES = {"val_clean": 350, "attack_val": 100, "occluder_pool": 50}  # per class
TEST_SUBSET_PER_CLASS = 200
SPLIT_SEED = 0
TEST_SUBSET_SEED = 1


def file_digest(path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def expected_md5() -> str:
    """MD5 of the official archive as recorded in torchvision's CIFAR10 class."""
    from torchvision.datasets import CIFAR10

    return CIFAR10.tgz_md5


def download_cifar10(data_dir: Path = DATA_DIR) -> dict:
    """Download (if needed), verify MD5 and extract. Returns provenance info."""
    data_dir.mkdir(parents=True, exist_ok=True)
    archive = data_dir / ARCHIVE_NAME
    if not archive.exists():
        req = urllib.request.Request(CIFAR_URL, headers={"User-Agent": USER_AGENT})
        tmp = archive.with_suffix(".part")
        with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
        tmp.replace(archive)
    md5 = file_digest(archive, "md5")
    if md5 != expected_md5():
        raise RuntimeError(f"MD5 mismatch for {archive}: {md5}")
    if not (data_dir / FOLDER / TEST_FILE).exists():
        with tarfile.open(archive, "r:gz") as tar:
            tar.extractall(data_dir, filter="data")
    return {"url": CIFAR_URL, "archive_md5": md5, "archive_sha256": file_digest(archive, "sha256"),
            "files_sha256": {name: file_digest(data_dir / FOLDER / name, "sha256")
                             for name in TRAIN_FILES + [TEST_FILE]}}


def _load_batch(path: Path) -> tuple[np.ndarray, np.ndarray]:
    with open(path, "rb") as f:
        d = pickle.load(f, encoding="bytes")
    x = np.asarray(d[b"data"], dtype=np.uint8).reshape(-1, 3, 32, 32).transpose(0, 2, 3, 1)
    y = np.asarray(d[b"labels"], dtype=np.int64)
    return np.ascontiguousarray(x), y


def load_train(data_dir: Path = DATA_DIR) -> tuple[np.ndarray, np.ndarray]:
    """All 50,000 training images (N, 32, 32, 3) uint8 and labels, in file order."""
    xs, ys = zip(*(_load_batch(data_dir / FOLDER / n) for n in TRAIN_FILES))
    return np.concatenate(xs), np.concatenate(ys)


def _log_test_access(kind: str, purpose: str, log_path: Path | None = None) -> None:
    log_path = log_path or (RESULTS_DIR / "test_access_log.jsonl")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    rec = {"utc": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
           "kind": kind, "purpose": purpose}
    with open(log_path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec) + "\n")


def load_test_labels(purpose: str, data_dir: Path = DATA_DIR, log_path: Path | None = None) -> np.ndarray:
    """Test LABELS only (no images). Allowed in Phase 0 for the subset draw (prereg 2.5)."""
    _log_test_access("labels", purpose, log_path)
    with open(data_dir / FOLDER / TEST_FILE, "rb") as f:
        d = pickle.load(f, encoding="bytes")
    return np.asarray(d[b"labels"], dtype=np.int64)


def load_test_images(purpose: str, phase4: bool = False, data_dir: Path = DATA_DIR,
                     log_path: Path | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Test images and labels. Refuses unless phase4=True (prereg 2.5)."""
    if phase4 is not True:
        raise PermissionError("test images are only available in Phase 4 (--phase4)")
    _log_test_access("images", purpose, log_path)
    return _load_batch(data_dir / FOLDER / TEST_FILE)


def make_split(y_train: np.ndarray) -> dict[str, list[int]]:
    """Fixed split (prereg 2.5): per class (0..9), the class's training indices in
    ascending file order are permuted with one default_rng(0); the first 350 go to
    val_clean, the next 100 to attack_val, the next 50 to occluder_pool, the rest
    to train. Lists keep the per-class permutation order (classes concatenated)."""
    rng = np.random.default_rng(SPLIT_SEED)
    out = {"train": [], "val_clean": [], "attack_val": [], "occluder_pool": []}
    for c in range(N_CLASSES):
        perm = rng.permutation(np.flatnonzero(y_train == c))
        a = SPLIT_SIZES["val_clean"]
        b = a + SPLIT_SIZES["attack_val"]
        e = b + SPLIT_SIZES["occluder_pool"]
        out["val_clean"] += perm[:a].tolist()
        out["attack_val"] += perm[a:b].tolist()
        out["occluder_pool"] += perm[b:e].tolist()
        out["train"] += perm[e:].tolist()
    return out


def make_test_subset(y_test: np.ndarray) -> list[int]:
    """2,000-image test evaluation subset: per class (0..9), default_rng(1)
    permutation of the class's test indices (ascending order), first 200."""
    rng = np.random.default_rng(TEST_SUBSET_SEED)
    out: list[int] = []
    for c in range(N_CLASSES):
        out += rng.permutation(np.flatnonzero(y_test == c))[:TEST_SUBSET_PER_CLASS].tolist()
    return out


def canonical_sha256(obj) -> str:
    """SHA256 of the canonical JSON encoding (sorted keys, no spaces)."""
    s = json.dumps(obj, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def g5_subset(attack_val: list[int]) -> list[int]:
    """First 20 attack-val images of each class in permutation order (prereg 9, G5)."""
    per = SPLIT_SIZES["attack_val"]
    return [i for c in range(N_CLASSES) for i in attack_val[c * per: c * per + 20]]
