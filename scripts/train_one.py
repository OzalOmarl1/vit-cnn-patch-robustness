"""Train one run in a fresh process (execution mode must be set before CUDA init).

  python scripts/train_one.py --cell V-B --seed-index 1 --epochs 150 --lr-mult 1.0 \
      --kind train --mode default --run-id phase1/V-B/s1 [--warmup 2] [--no-checkpoints]

Prints the result JSON path. Training images and val-clean only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

CELL_SPEC = {"R-A": ("resnet18", "A"), "R-B": ("resnet18", "B"), "V-A": ("vit", "A"), "V-B": ("vit", "B"),
             "R-Bm": ("resnet18", "Bm"), "V-Bm": ("vit", "Bm"), "V-A-long": ("vit", "A")}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell", required=True, choices=sorted(CELL_SPEC))
    ap.add_argument("--seed-index", type=int, required=True)
    ap.add_argument("--epochs", type=int, required=True)
    ap.add_argument("--lr-mult", type=float, default=1.0)
    ap.add_argument("--warmup", type=int, default=None)
    ap.add_argument("--mode", default="default", choices=["default", "deterministic"])
    ap.add_argument("--kind", default="train")
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--seed-cell", default=None, help="cell name used for the seed (default: --cell)")
    ap.add_argument("--no-checkpoints", action="store_true")
    ap.add_argument("--freeze-name", default="phase1_training",
                    help="code-freeze record verified before training (prereg 2.3)")
    args = ap.parse_args()
    if args.mode == "deterministic":
        os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"

    from vitcnn import CONFIGS_DIR, RESULTS_DIR
    from vitcnn import data as D
    from vitcnn.provenance import TRAINING_FILES, verify_freeze
    from vitcnn.train import RunConfig, train_run

    freeze = verify_freeze(args.freeze_name, expected_files=TRAINING_FILES)   # fails closed (prereg 2.3)

    seeds = json.loads((CONFIGS_DIR / "seeds.json").read_text(encoding="utf-8"))["seeds"]
    seed = seeds[args.seed_cell or args.cell][str(args.seed_index)]
    norm = json.loads((CONFIGS_DIR / "normalization.json").read_text(encoding="utf-8"))
    vit = json.loads((CONFIGS_DIR / "models.json").read_text(encoding="utf-8"))["vit"]
    lock_path = CONFIGS_DIR / "budget_lock.json"
    micro = None
    arch, recipe = CELL_SPEC[args.cell]
    if lock_path.exists() and recipe in ("B", "Bm"):
        micro = json.loads(lock_path.read_text(encoding="utf-8"))["micro_batch_recipe_B"].get(arch)
    split = json.loads((CONFIGS_DIR / "split_indices.json").read_text(encoding="utf-8"))
    x, y = D.load_train()
    cfg = RunConfig(run_id=args.run_id, arch=arch, recipe=recipe, seed=seed, epochs=args.epochs,
                    lr_mult=args.lr_mult, warmup_epochs=args.warmup, mode=args.mode, micro_batch=micro,
                    vit_depth=vit["depth"], vit_width=vit["width"], mean=norm["mean"], std=norm["std"],
                    save_checkpoints=not args.no_checkpoints, kind=args.kind)
    try:
        res = train_run(cfg, x[split["train"]], y[split["train"]], x[split["val_clean"]], y[split["val_clean"]],
                        log=lambda m: print(m, flush=True), provenance=freeze)
    except RuntimeError as e:
        # DV3: an op without a deterministic implementation in deterministic mode -> exit code 4
        if args.mode == "deterministic" and "deterministic" in str(e).lower():
            print("DETERMINISM_ERROR", e, flush=True)
            sys.exit(4)
        raise
    print("RESULT", res["status"], res["final_val_clean_acc"], flush=True)
    sys.exit(0 if res["status"] in ("done", "broken") else 1)


if __name__ == "__main__":
    main()
