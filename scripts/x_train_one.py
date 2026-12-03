"""Train one run of an exploratory dataset replication in a fresh process (X1 or X8).

The frozen `vitcnn.train.train_run` is called unchanged inside
`x_common.bound_training(...)` (addendum v1 X-K, X1; addendum v2 X8.3):
- X1 (CIFAR-100): 100-class model and mixing targets; broken run if final val-clean < 10 %.
- X8 (SVHN): 10 classes; broken threshold 40 % (main); `TrainTransform` rebound to
  `x8_data.TrainTransformNoFlip` with flip=False (flip draw consumed, never applied).
Everything else (recipes, data-order and mixing seeds, AMP, checkpoints, hash registry)
is the frozen main code. Run ids live under `<study>/...`; checkpoints under
`checkpoints/<study>/...`.

Entry points: scripts/x1_train_one.py, scripts/x8_train_one.py (they call main(study)).
  python scripts/x1_train_one.py --cell R-B --seed-index 1 --epochs 50 --lr-mult 1.0 \
      --kind pilot --run-id x1/lr/R-B/x1.0 --warmup 2 --no-checkpoints
Prints "RESULT <status> <final val-clean>".
"""
from __future__ import annotations

import argparse
import functools
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def binding_kwargs(study) -> dict:
    """Arguments of x_common.bound_training for a study (pure; tested)."""
    kw = {"num_classes": study.n_classes, "broken_acc": study.broken_acc}
    if study.no_flip:
        kw["transform_cls"] = functools.partial(study.data().TrainTransformNoFlip, flip=False)
    return kw


def main(study_name: str, argv=None) -> None:
    from vitcnn import x_common as XC
    from vitcnn.x_study import STUDIES
    study = STUDIES[study_name]
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell", required=True, choices=XC.X_CELLS)
    ap.add_argument("--seed-index", type=int, required=True)
    ap.add_argument("--epochs", type=int, required=True)
    ap.add_argument("--lr-mult", type=float, default=1.0)
    ap.add_argument("--warmup", type=int, default=None)
    ap.add_argument("--mode", default="default", choices=["default", "deterministic"])
    ap.add_argument("--kind", default="train")
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--no-checkpoints", action="store_true")
    ap.add_argument("--freeze-name", default=XC.X_FREEZE_NAME)
    args = ap.parse_args(argv)
    if not args.run_id.startswith(f"{study.name}/"):
        raise SystemExit(f"{study.name} run ids must start with '{study.name}/'")
    if args.mode == "deterministic":
        os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"

    from vitcnn import CONFIGS_DIR
    from vitcnn import models as M
    from vitcnn.provenance import TRAINING_FILES, file_hashes, verify_freeze
    from vitcnn.train import RunConfig

    freeze = verify_freeze(args.freeze_name, expected_files=TRAINING_FILES + study.train_files())
    data_cfg = XC.verify_data_configs(study)
    D = study.data()
    seeds = json.loads((CONFIGS_DIR / "seeds_x.json").read_text(encoding="utf-8"))[study.name]["seeds"]
    seed = seeds[args.cell][str(args.seed_index)]
    norm = json.loads((ROOT / study.norm_file).read_text(encoding="utf-8"))
    vit = json.loads((CONFIGS_DIR / "models.json").read_text(encoding="utf-8"))["vit"]
    arch, recipe = XC.X_CELL_SPEC[args.cell]
    micro = None
    lock = CONFIGS_DIR / "budget_lock.json"
    if lock.exists() and recipe in ("B", "Bm"):
        micro = json.loads(lock.read_text(encoding="utf-8"))["micro_batch_recipe_B"].get(arch)
    split = json.loads((ROOT / study.split_file).read_text(encoding="utf-8"))
    x, y = D.load_train()
    cfg = RunConfig(run_id=args.run_id, arch=arch, recipe=recipe, seed=seed, epochs=args.epochs,
                    lr_mult=args.lr_mult, warmup_epochs=args.warmup, mode=args.mode, micro_batch=micro,
                    vit_depth=vit["depth"], vit_width=vit["width"], mean=norm["mean"], std=norm["std"],
                    save_checkpoints=not args.no_checkpoints, kind=args.kind)
    data_file = f"src/vitcnn/{study.data_module.split('.')[-1]}.py"
    prov = {**freeze, "study": study.name, "dataset": D.DATASET, "num_classes": study.n_classes,
            "broken_val_clean_threshold": study.broken_acc,
            "augmentation": "no_flip" if study.no_flip else "main recipes",
            "data_module_sha256": file_hashes([data_file])[data_file],
            "binding": "vitcnn.x_common.bound_training", "data_configs": data_cfg}
    kw = binding_kwargs(study)
    try:
        with XC.bound_training(**kw) as T:
            assert T.build_model is not M.build_model and T.BROKEN_ACC == study.broken_acc
            if study.no_flip:
                assert T.TrainTransform.func is D.TrainTransformNoFlip and T.TrainTransform.keywords == {"flip": False}
            res = T.train_run(cfg, x[split["train"]], y[split["train"]], x[split["val_clean"]],
                              y[split["val_clean"]], log=lambda m: print(m, flush=True), provenance=prov)
    except RuntimeError as e:
        if args.mode == "deterministic" and "deterministic" in str(e).lower():
            print("DETERMINISM_ERROR", e, flush=True)
            sys.exit(4)
        raise
    print("RESULT", res["status"], res["final_val_clean_acc"], flush=True)
    sys.exit(0 if res["status"] in ("done", "broken") else 1)
