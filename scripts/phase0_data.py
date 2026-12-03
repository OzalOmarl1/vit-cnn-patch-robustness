"""Phase 0: download CIFAR-10, build the fixed split and the test subset.

Outputs (all committed except data/):
- configs/split_indices.json        train / val_clean / attack_val / occluder_pool
- configs/test_subset_indices.json  2,000 test indices (labels-only read, logged)
- configs/normalization.json        per-channel mean/std of the 45,000 training images
- results/phase0/data_provenance.json  URL, archive MD5/SHA256, file SHA256, index hashes
Test IMAGES are never loaded here.

Usage: python scripts/phase0_data.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

from vitcnn import CONFIGS_DIR, RESULTS_DIR  # noqa: E402
from vitcnn import data as D  # noqa: E402


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    prov = D.download_cifar10()
    x, y = D.load_train()
    assert x.shape == (50000, 32, 32, 3) and np.all(np.bincount(y) == 5000)
    split = D.make_split(y)
    dump(CONFIGS_DIR / "split_indices.json", split)

    y_test = D.load_test_labels("Phase 0: draw the class-balanced 2,000-image test subset (prereg 2.5)")
    subset = D.make_test_subset(y_test)
    dump(CONFIGS_DIR / "test_subset_indices.json", {"test_subset": subset})

    xt = x[split["train"]].astype(np.float64) / 255.0
    mean = xt.mean(axis=(0, 1, 2)).tolist()
    std = xt.std(axis=(0, 1, 2)).tolist()
    dump(CONFIGS_DIR / "normalization.json",
         {"source": "45,000 training-split images (configs/split_indices.json)", "mean": mean, "std": std})

    prov.update({
        "split_sha256": D.canonical_sha256(split),
        "test_subset_sha256": D.canonical_sha256(subset),
        "split_sizes": {k: len(v) for k, v in split.items()},
        "split_class_counts": {k: np.bincount(y[v], minlength=10).tolist() for k, v in split.items()},
        "test_subset_class_counts": np.bincount(y_test[subset], minlength=10).tolist(),
        "normalization": {"mean": mean, "std": std},
        "split_seed": D.SPLIT_SEED, "test_subset_seed": D.TEST_SUBSET_SEED,
    })
    dump(RESULTS_DIR / "phase0" / "data_provenance.json", prov)
    print(json.dumps({k: prov[k] for k in ("archive_md5", "split_sha256", "test_subset_sha256",
                                           "split_sizes", "normalization")}, indent=1))


if __name__ == "__main__":
    main()
