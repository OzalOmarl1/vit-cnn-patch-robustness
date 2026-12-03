"""X1 data setup (prereg addendum v1, X1; DV28): CIFAR-100 download, fixed split,
test subset (labels-only read, logged), normalization and X1 run seeds.

Outputs (committed; data/ is not):
- configs/split_indices_x1.json        train / val_clean / attack_val / occluder_pool
- configs/test_subset_indices_x1.json  2,000 test indices (20 per class)
- configs/normalization_x1.json        per-channel mean/std of the 45,000 X1 training images
- results/x1/data_provenance.json      URL, MD5/SHA256, split hashes and counts
Test IMAGES are never decoded here. Idempotent: existing outputs must match a recomputation.

Usage: python scripts/x1_setup_data.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

from vitcnn import CONFIGS_DIR, RESULTS_DIR  # noqa: E402
from vitcnn import x_common as XC  # noqa: E402
from vitcnn import x_data as XD  # noqa: E402
from vitcnn.data import canonical_sha256  # noqa: E402
from vitcnn.provenance import atomic_write_json  # noqa: E402


def put(path: Path, obj) -> None:
    """Write, or confirm that an existing file holds exactly `obj` (no silent change)."""
    if path.exists():
        old = json.loads(path.read_text(encoding="utf-8"))
        if old != json.loads(json.dumps(obj)):
            raise SystemExit(f"{path} exists with different content; refusing to overwrite")
        return
    atomic_write_json(path, obj)


def main() -> None:
    prov = XD.download()
    x, y = XD.load_train()
    if x.shape != (50000, 32, 32, 3) or not np.all(np.bincount(y, minlength=100) == 500):
        raise SystemExit("unexpected CIFAR-100 training data")
    split = XD.make_split(y)
    put(CONFIGS_DIR / "split_indices_x1.json", split)

    sub_path = CONFIGS_DIR / "test_subset_indices_x1.json"
    if sub_path.exists():   # drawn once; no second label read
        subset = json.loads(sub_path.read_text(encoding="utf-8"))["test_subset"]
        sub_counts = None
    else:
        y_test = XD.load_test_labels("X1: draw the 2,000-image CIFAR-100 test subset (addendum v1 X1, DV28)")
        if len(y_test) != 10000 or not np.all(np.bincount(y_test, minlength=100) == 100):
            raise SystemExit("unexpected CIFAR-100 test labels")
        subset = XD.make_test_subset(y_test)
        sub_counts = np.bincount(y_test[subset], minlength=100).tolist()
        put(sub_path, {"test_subset": subset})

    mean, std = XD.channel_stats(x[split["train"]])
    put(CONFIGS_DIR / "normalization_x1.json",
        {"source": "45,000 X1 training-split images (configs/split_indices_x1.json)", "mean": mean, "std": std})

    seeds = json.loads((CONFIGS_DIR / "seeds_x.json").read_text(encoding="utf-8"))   # scripts/x_make_seeds.py
    if seeds.get("x1", {}).get("seeds") != json.loads(json.dumps(XC.make_seeds("x1"))):
        raise SystemExit("configs/seeds_x.json lacks the x1 seeds (run scripts/x_make_seeds.py first)")

    out = {**prov,
           "split_sha256": canonical_sha256(split), "test_subset_sha256": canonical_sha256(subset),
           "split_sizes": {k: len(v) for k, v in split.items()},
           "split_class_counts_min_max": {k: [int(np.bincount(y[v], minlength=100).min()),
                                              int(np.bincount(y[v], minlength=100).max())]
                                          for k, v in split.items()},
           "xt_iv_subset_sha256": canonical_sha256(XD.xt_iv_subset(split["attack_val"])),
           "normalization": {"mean": mean, "std": std},
           "split_seed": XD.SPLIT_SEED, "test_subset_seed": XD.TEST_SUBSET_SEED}
    if sub_counts is not None:
        out["test_subset_class_counts_min_max"] = [min(sub_counts), max(sub_counts)]
    prov_path = RESULTS_DIR / "x1" / "data_provenance.json"
    if prov_path.exists():
        old = json.loads(prov_path.read_text(encoding="utf-8"))
        out.setdefault("test_subset_class_counts_min_max", old.get("test_subset_class_counts_min_max"))
        if {k: v for k, v in old.items()} != json.loads(json.dumps(out)):
            raise SystemExit("results/x1/data_provenance.json differs from a recomputation")
    else:
        atomic_write_json(prov_path, out)
    print(json.dumps({k: out[k] for k in ("archive_md5", "split_sha256", "test_subset_sha256", "split_sizes",
                                          "normalization")}, indent=1))


if __name__ == "__main__":
    main()
