"""X8 splits, test subset (labels-only read, logged), normalization and run seeds
(prereg addendum v2, X8.2, X8.3; DV29). Runs in .venv after scripts/x8_convert_svhn.py.

Outputs (committed; data/ is not):
- configs/split_indices_x8.json        train / val_clean / attack_val / occluder_pool
- configs/test_subset_indices_x8.json  1,000 test indices (100 per class)
- configs/normalization_x8.json        per-channel mean/std of the 45,000 X8 training images
- results/x8/data_provenance.json      .npz SHA256 (from results/x8_data_manifest.json), split
                                       hashes, sizes and per-class training counts
Test IMAGES are not loaded here. Idempotent: existing outputs must match a recomputation.

Note (addendum order X8-S): this is X8 step 5, after the X code freeze.
Usage: python scripts/x8_make_test_subset.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

from vitcnn import CONFIGS_DIR, RESULTS_DIR  # noqa: E402
from vitcnn import x8_data as XD  # noqa: E402
from vitcnn import x_common as XC  # noqa: E402
from vitcnn.data import canonical_sha256, file_digest  # noqa: E402
from vitcnn.provenance import atomic_write_json  # noqa: E402


def put(path: Path, obj) -> None:
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != json.loads(json.dumps(obj)):
            raise SystemExit(f"{path} exists with different content; refusing to overwrite")
        return
    atomic_write_json(path, obj)


def main() -> None:
    from vitcnn.provenance import verify_freeze
    from vitcnn.x_study import STUDIES
    st = STUDIES["x8"]
    freeze = verify_freeze(XC.X_FREEZE_NAME, expected_files=st.train_files() + st.eval_files()
                           + ["scripts/x8_make_test_subset.py", "scripts/x8_convert_svhn.py"])
    XC.step_gate("x8", 5)          # X8 step 5 (data preparation) runs after X1 step 5 (X8-S)
    man = json.loads((RESULTS_DIR / "x8_data_manifest.json").read_text(encoding="utf-8"))
    for split, npz in (("train", XD.TRAIN_NPZ), ("test", XD.TEST_NPZ)):
        if file_digest(XD.DATA_DIR / XD.FOLDER / npz, "sha256") != man["files"][split]["npz_sha256"]:
            raise SystemExit(f"{npz} does not match results/x8_data_manifest.json")
    x, y = XD.load_train()
    split = XD.make_split(y)
    put(CONFIGS_DIR / "split_indices_x8.json", split)
    sub_path = CONFIGS_DIR / "test_subset_indices_x8.json"
    if sub_path.exists():
        subset = json.loads(sub_path.read_text(encoding="utf-8"))["test_subset"]
    else:
        y_test = XD.load_svhn_test_labels("X8: draw the 1,000-image SVHN test subset (addendum v2 X8.2)")
        subset = XD.make_test_subset(y_test)
        put(sub_path, {"test_subset": subset})
    mean, std = XD.channel_stats(x[split["train"]])
    put(CONFIGS_DIR / "normalization_x8.json",
        {"source": "45,000 X8 training images (configs/split_indices_x8.json)", "mean": mean, "std": std})
    seeds = json.loads((CONFIGS_DIR / "seeds_x.json").read_text(encoding="utf-8"))   # scripts/x_make_seeds.py
    if seeds.get("x8", {}).get("seeds") != json.loads(json.dumps(XC.make_seeds("x8"))):
        raise SystemExit("configs/seeds_x.json lacks the x8 seeds (run scripts/x_make_seeds.py first)")
    out = {"dataset": XD.DATASET, "freeze_commit": freeze["commit"], "files_sha256": {XD.TRAIN_NPZ: man["files"]["train"]["npz_sha256"],
                                                   XD.TEST_NPZ: man["files"]["test"]["npz_sha256"]},
           "split_sha256": canonical_sha256(split), "test_subset_sha256": canonical_sha256(subset),
           "split_sizes": {k: len(v) for k, v in split.items()},
           "train_class_counts": np.bincount(y[split["train"]], minlength=10).tolist(),
           "pool_size": int(len(y) - 10 * 500),
           "xt_iv_subset_sha256": canonical_sha256(XD.xt_iv_subset(split["attack_val"])),
           "normalization": {"mean": mean, "std": std}}
    p = RESULTS_DIR / "x8" / "data_provenance.json"
    if p.exists():
        old = json.loads(p.read_text(encoding="utf-8"))
        if old != json.loads(json.dumps(out)):
            raise SystemExit("results/x8/data_provenance.json differs from a recomputation")
    else:
        atomic_write_json(p, out)
    print(json.dumps({k: out[k] for k in ("split_sha256", "test_subset_sha256", "split_sizes",
                                          "train_class_counts")}, indent=1))


if __name__ == "__main__":
    main()
