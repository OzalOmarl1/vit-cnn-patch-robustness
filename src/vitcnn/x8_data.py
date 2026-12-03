"""SVHN data for the exploratory X8 replication (prereg addendum v2, X8.1-X8.3; DV29).

New module; frozen files untouched. Data: the official cropped-digit files
`train_32x32.mat` and `test_32x32.mat` (never `extra`), converted once by
scripts/x8_convert_svhn.py (tools environment) into `data/svhn/x8_train.npz` and
`data/svhn/x8_test.npz` (keys x: uint8 NHWC, y: int64; label 10 -> 0; index i = column i
of the .mat file). Labels below are always the post-mapping classes 0..9.

Splits (X8.2), same pattern as the frozen `data.make_split`:
- one `default_rng(0)`; classes 0..9 in order; per class perm of the class's training
  indices (ascending): [:350] val_clean, [350:450] attack_val, [450:500] occluder_pool
  (unused), [500:] the class's training pool; lists in per-class permutation order;
- training subsample: pool = sorted union of the class pools;
  train = sorted(default_rng(2).permutation(pool)[:45000]);
- guard: any class with < 500 training images, or len(pool) < 45,000 -> STOP;
- test subset: one `default_rng(1)`; per class perm of the class's test indices, first 100
  (1,000 images); a test class with < 100 images -> STOP;
- X-T (iv) subset: first 20 attack-val images of each class (200).

Test access (X8.1): labels only via `load_svhn_test_labels` (y array of x8_test.npz);
images only via `load_svhn_test_images(purpose, phase_x8_test=True)`. Every call is logged
to results/test_access_log.jsonl with fields utc, dataset "svhn", kind, purpose, note.
A static unit test restricts which files may reference these loaders.

`TrainTransformNoFlip` (X8.3): identical to the frozen `recipes.TrainTransform` except that
with flip=False the flip decision `torch.rand(())` is drawn but never applied, so the random
stream is the same as in the frozen chain.
"""
from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torchvision.transforms import RandAugment

from . import DATA_DIR, RESULTS_DIR

DATASET = "svhn"
FOLDER = "svhn"
TRAIN_NPZ, TEST_NPZ = "x8_train.npz", "x8_test.npz"
N_CLASSES = 10
SPLIT_SIZES = {"val_clean": 350, "attack_val": 100, "occluder_pool": 50}   # per class
N_TRAIN = 45000
MIN_TRAIN_PER_CLASS = 500
TEST_PER_CLASS = 100
XT_IV_PER_CLASS = 20
SPLIT_SEED, SUBSAMPLE_SEED, TEST_SUBSET_SEED = 0, 2, 1
SPLIT_ATTACKVAL, SPLIT_TEST = "x8|attackval", "x8|test"
PATH_NAME = {SPLIT_ATTACKVAL: "x8_attackval", SPLIT_TEST: "x8_test"}


class TrainTransformNoFlip:
    """Frozen TrainTransform with a `flip` switch; the flip draw is always consumed."""

    def __init__(self, randaugment: bool, flip: bool = False):
        self.ra = RandAugment(num_ops=2, magnitude=9, num_magnitude_bins=11) if randaugment else None
        self.flip = flip

    def __call__(self, img: torch.Tensor) -> torch.Tensor:
        padded = F.pad(img, (4, 4, 4, 4))
        i, j = torch.randint(0, 9, (2,)).tolist()
        img = padded[:, i:i + 32, j:j + 32]
        if torch.rand(()) < 0.5 and self.flip:
            img = img.flip(-1)
        if self.ra is not None:
            m = float(torch.normal(9.0, 0.5, ()).clamp(0.0, 10.0).round())
            self.ra.magnitude = int(m)
            img = self.ra(img)
        return img.contiguous()


def train_data_files(data_dir: Path = DATA_DIR) -> dict[str, Path]:
    """Training-data files checked against results/x8/data_provenance.json before training."""
    return {TRAIN_NPZ: data_dir / FOLDER / TRAIN_NPZ}


def load_train(data_dir: Path = DATA_DIR) -> tuple[np.ndarray, np.ndarray]:
    with np.load(data_dir / FOLDER / TRAIN_NPZ) as z:
        return np.ascontiguousarray(z["x"]), z["y"].astype(np.int64)


def log_test_access(kind: str, purpose: str, note: str = "", log_path: Path | None = None) -> None:
    log_path = log_path or (RESULTS_DIR / "test_access_log.jsonl")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    rec = {"utc": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
           "dataset": DATASET, "kind": kind, "purpose": purpose, "note": note}
    with open(log_path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec) + "\n")


def load_svhn_test_labels(purpose: str, data_dir: Path = DATA_DIR, log_path: Path | None = None) -> np.ndarray:
    """Test LABELS only (the y array of x8_test.npz; X8.2 test-subset draw)."""
    log_test_access("labels", purpose, "y array only", log_path)
    with np.load(data_dir / FOLDER / TEST_NPZ) as z:
        return z["y"].astype(np.int64)


def load_svhn_test_images(purpose: str, phase_x8_test: bool = False, data_dir: Path = DATA_DIR,
                          log_path: Path | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Test images and labels; refuses unless phase_x8_test=True (X8 test evaluation)."""
    if phase_x8_test is not True:
        raise PermissionError("SVHN test images are only available in the X8 test evaluation")
    log_test_access("images", purpose, "", log_path)
    with np.load(data_dir / FOLDER / TEST_NPZ) as z:
        return np.ascontiguousarray(z["x"]), z["y"].astype(np.int64)


def make_split(y_train: np.ndarray) -> dict[str, list[int]]:
    rng = np.random.default_rng(SPLIT_SEED)
    out = {"train": [], "val_clean": [], "attack_val": [], "occluder_pool": []}
    a = SPLIT_SIZES["val_clean"]
    b = a + SPLIT_SIZES["attack_val"]
    e = b + SPLIT_SIZES["occluder_pool"]
    pools = []
    for c in range(N_CLASSES):
        perm = rng.permutation(np.flatnonzero(y_train == c))
        if len(perm) < e:
            raise RuntimeError(f"class {c}: only {len(perm)} training images; the split needs {e}")
        out["val_clean"] += perm[:a].tolist()
        out["attack_val"] += perm[a:b].tolist()
        out["occluder_pool"] += perm[b:e].tolist()
        pools.append(perm[e:])
    pool = np.sort(np.concatenate(pools))
    if len(pool) < N_TRAIN:
        raise RuntimeError(f"training pool has {len(pool)} < {N_TRAIN} images (X8.2 guard)")
    train = np.sort(np.random.default_rng(SUBSAMPLE_SEED).permutation(pool)[:N_TRAIN])
    counts = np.bincount(y_train[train], minlength=N_CLASSES)
    if counts.min() < MIN_TRAIN_PER_CLASS:
        raise RuntimeError(f"a class has {counts.min()} < {MIN_TRAIN_PER_CLASS} training images (X8.2 guard)")
    out["train"] = train.tolist()
    return out


def make_test_subset(y_test: np.ndarray) -> list[int]:
    rng = np.random.default_rng(TEST_SUBSET_SEED)
    out: list[int] = []
    for c in range(N_CLASSES):
        perm = rng.permutation(np.flatnonzero(y_test == c))
        if len(perm) < TEST_PER_CLASS:
            raise RuntimeError(f"test class {c} has {len(perm)} < {TEST_PER_CLASS} images (X8.2)")
        out += perm[:TEST_PER_CLASS].tolist()
    return out


def xt_iv_subset(attack_val: list[int]) -> list[int]:
    per = SPLIT_SIZES["attack_val"]
    return [i for c in range(N_CLASSES) for i in attack_val[c * per: c * per + XT_IV_PER_CLASS]]


def channel_stats(x_train_split: np.ndarray) -> tuple[list[float], list[float]]:
    xt = x_train_split.astype(np.float64) / 255.0
    return xt.mean(axis=(0, 1, 2)).tolist(), xt.std(axis=(0, 1, 2)).tolist()
