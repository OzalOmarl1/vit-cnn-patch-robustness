"""CIFAR-100 data for the exploratory X1 replication (prereg addendum v1, X1; DV28).

New module (addendum X4): the frozen `data.py` is not modified. Same conventions as
the main study (prereg 2.5, 4.3):
- training indices 0..49,999 follow the order of the official `train` file; test
  indices 0..9,999 follow `test`; labels are the 100 FINE labels;
- fixed split (seed 0): per class c = 0..99 the class's training indices in ascending
  file order are permuted with ONE `numpy.random.default_rng(0)`; first 35 ->
  val_clean, next 10 -> attack_val, next 5 -> occluder_pool (unused), rest -> train
  (45,000). Lists keep the per-class permutation order, classes concatenated;
- test subset (seed 1): per class, `default_rng(1)` permutation of the class's test
  indices (ascending order), first 20 -> 2,000 images;
- X-T (iv) subset: first 2 attack-val images of each class (200).

Test access is guarded like `data.load_test_images(phase4=True)`: test LABELS only via
`load_test_labels` (subset draw, once, before X1 training); test IMAGES only via
`load_test_images(..., x1_test=True)`. Every call is appended to
`results/test_access_log.jsonl` with a `dataset` field (records without it are CIFAR-10).
A static unit test restricts which files may reference the test loaders.

Per-image seed strings use the split names `x1|attackval` and `x1|test` (addendum X1);
these contain "|" and are never used in file paths (`PATH_NAME`).
"""
from __future__ import annotations

import datetime as _dt
import json
import pickle
import tarfile
import urllib.request
from pathlib import Path

import numpy as np

from . import DATA_DIR, RESULTS_DIR
from .data import file_digest

DATASET = "cifar100"
URL = "https://www.cs.toronto.edu/~kriz/cifar-100-python.tar.gz"
ARCHIVE_NAME = "cifar-100-python.tar.gz"
FOLDER = "cifar-100-python"
TRAIN_FILE, TEST_FILE = "train", "test"
USER_AGENT = "research-client/0.1 (CIFAR-100 download)"
N_CLASSES = 100
SPLIT_SIZES = {"val_clean": 35, "attack_val": 10, "occluder_pool": 5}   # per class
TEST_PER_CLASS = 20
XT_IV_PER_CLASS = 2
SPLIT_SEED, TEST_SUBSET_SEED = 0, 1
SPLIT_ATTACKVAL, SPLIT_TEST = "x1|attackval", "x1|test"
PATH_NAME = {SPLIT_ATTACKVAL: "x1_attackval", SPLIT_TEST: "x1_test"}


def expected_md5() -> str:
    """MD5 of the official archive as recorded in torchvision's CIFAR100 class."""
    from torchvision.datasets import CIFAR100
    return CIFAR100.tgz_md5


def download(data_dir: Path = DATA_DIR) -> dict:
    """Download (if needed), verify MD5, extract. Returns provenance info.
    Extraction writes the test file to disk without decoding it."""
    data_dir.mkdir(parents=True, exist_ok=True)
    archive = data_dir / ARCHIVE_NAME
    if not archive.exists():
        req = urllib.request.Request(URL, headers={"User-Agent": USER_AGENT})
        tmp = archive.with_suffix(".part")
        with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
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
    return {"dataset": DATASET, "url": URL, "archive_md5": md5,
            "archive_sha256": file_digest(archive, "sha256"),
            "files_sha256": {n: file_digest(data_dir / FOLDER / n, "sha256") for n in (TRAIN_FILE, TEST_FILE)}}


def _decode(path: Path, labels_only: bool = False):
    with open(path, "rb") as f:
        d = pickle.load(f, encoding="bytes")
    y = np.asarray(d[b"fine_labels"], dtype=np.int64)
    if labels_only:
        return y
    x = np.asarray(d[b"data"], dtype=np.uint8).reshape(-1, 3, 32, 32).transpose(0, 2, 3, 1)
    return np.ascontiguousarray(x), y


def train_data_files(data_dir: Path = DATA_DIR) -> dict[str, Path]:
    """Training-data files checked against results/x1/data_provenance.json before training."""
    return {TRAIN_FILE: data_dir / FOLDER / TRAIN_FILE}


def load_train(data_dir: Path = DATA_DIR) -> tuple[np.ndarray, np.ndarray]:
    """All 50,000 training images (N, 32, 32, 3) uint8 and fine labels, in file order."""
    return _decode(data_dir / FOLDER / TRAIN_FILE)


def log_test_access(kind: str, purpose: str, note: str = "", log_path: Path | None = None) -> None:
    log_path = log_path or (RESULTS_DIR / "test_access_log.jsonl")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    rec = {"utc": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
           "dataset": DATASET, "kind": kind, "purpose": purpose, "note": note}
    with open(log_path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec) + "\n")


def load_test_labels(purpose: str, data_dir: Path = DATA_DIR, log_path: Path | None = None) -> np.ndarray:
    """Test LABELS only (X1 test-subset draw, once, before X1 training; addendum X1)."""
    log_test_access("labels", purpose, "fine labels only", log_path)
    return _decode(data_dir / FOLDER / TEST_FILE, labels_only=True)


def load_test_images(purpose: str, x1_test: bool = False, data_dir: Path = DATA_DIR,
                     log_path: Path | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Test images and labels; refuses unless x1_test=True (X1 test evaluation, addendum X4 step 7)."""
    if x1_test is not True:
        raise PermissionError("CIFAR-100 test images are only available in the X1 test evaluation")
    log_test_access("images", purpose, "", log_path)
    return _decode(data_dir / FOLDER / TEST_FILE)


def make_split(y_train: np.ndarray, n_classes: int = N_CLASSES, sizes: dict | None = None,
               seed: int = SPLIT_SEED) -> dict[str, list[int]]:
    """Same pattern as the frozen `data.make_split` (one generator, classes in order)."""
    sizes = sizes or SPLIT_SIZES
    rng = np.random.default_rng(seed)
    out = {"train": [], "val_clean": [], "attack_val": [], "occluder_pool": []}
    a = sizes["val_clean"]
    b = a + sizes["attack_val"]
    e = b + sizes["occluder_pool"]
    for c in range(n_classes):
        perm = rng.permutation(np.flatnonzero(y_train == c))
        out["val_clean"] += perm[:a].tolist()
        out["attack_val"] += perm[a:b].tolist()
        out["occluder_pool"] += perm[b:e].tolist()
        out["train"] += perm[e:].tolist()
    return out


def make_test_subset(y_test: np.ndarray, n_classes: int = N_CLASSES, per_class: int = TEST_PER_CLASS,
                     seed: int = TEST_SUBSET_SEED) -> list[int]:
    """Same pattern as the frozen `data.make_test_subset`."""
    rng = np.random.default_rng(seed)
    out: list[int] = []
    for c in range(n_classes):
        out += rng.permutation(np.flatnonzero(y_test == c))[:per_class].tolist()
    return out


def xt_iv_subset(attack_val: list[int], n_classes: int = N_CLASSES,
                 per: int | None = None, first: int = XT_IV_PER_CLASS) -> list[int]:
    """First `first` attack-val images of each class in permutation order (X-T iv; data.g5_subset pattern)."""
    per = per or SPLIT_SIZES["attack_val"]
    return [i for c in range(n_classes) for i in attack_val[c * per: c * per + first]]


def channel_stats(x_train_split: np.ndarray) -> tuple[list[float], list[float]]:
    """Per-channel mean and std of [0, 1] pixels (same method as scripts/phase0_data.py)."""
    xt = x_train_split.astype(np.float64) / 255.0
    return xt.mean(axis=(0, 1, 2)).tolist(), xt.std(axis=(0, 1, 2)).tolist()
