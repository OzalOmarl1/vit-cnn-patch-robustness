"""One Phase 0 timing measurement in a fresh process (prereg 8; DV5).

  python scripts/phase0_timing_worker.py train  --arch vit --recipe B --mode default [--micro 256] [--epochs 4]
  python scripts/phase0_timing_worker.py attack --arch vit --mode default
  python scripts/phase0_timing_worker.py thermal --minutes 30

Training timing: 1 warm-up + 3 measured epochs on the 45,000-image training
split, AMP on, num_workers=0; the median of the measured epochs is reported.
Attack timing: forward + backward w.r.t. the input on a batch of 256 training
images, eval mode, float32, TF32 off; median over 50 steps after 10 warm-up.
Writes one JSON file to results/phase0/timing/. Training images only.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["train", "attack", "thermal"])
    ap.add_argument("--arch", default="vit")
    ap.add_argument("--recipe", default="B")
    ap.add_argument("--mode", default="default", choices=["default", "deterministic"])
    ap.add_argument("--micro", type=int, default=None)
    ap.add_argument("--epochs", type=int, default=4)
    ap.add_argument("--minutes", type=float, default=30.0)
    args = ap.parse_args()
    if args.mode == "deterministic":
        os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"

    import numpy as np
    import torch
    import torch.nn.functional as F

    from vitcnn import CHECKPOINT_DIR, CONFIGS_DIR, RESULTS_DIR
    from vitcnn import data as D
    from vitcnn.models import build_model
    from vitcnn.seeding import seed_everything, set_execution_mode
    from vitcnn.train import RunConfig, train_run

    out_dir = RESULTS_DIR / "phase0" / "timing"
    out_dir.mkdir(parents=True, exist_ok=True)
    norm = json.loads((CONFIGS_DIR / "normalization.json").read_text(encoding="utf-8"))
    vit = json.loads((CONFIGS_DIR / "models.json").read_text(encoding="utf-8"))["vit"]
    split = json.loads((CONFIGS_DIR / "split_indices.json").read_text(encoding="utf-8"))
    x, y = D.load_train()
    xtr, ytr = x[split["train"]], y[split["train"]]
    xva, yva = x[split["val_clean"]], y[split["val_clean"]]

    if args.what in ("train", "thermal"):
        arch, recipe = (args.arch, args.recipe) if args.what == "train" else ("vit", "B")
        epochs = args.epochs if args.what == "train" else 1000
        tag = f"{args.what}_{arch}_{recipe}_{args.mode}_mb{args.micro or 'full'}"
        cfg = RunConfig(run_id=f"timing/{tag}", arch=arch, recipe=recipe, seed=12345, epochs=100,
                        mode=args.mode, micro_batch=args.micro, vit_depth=vit["depth"], vit_width=vit["width"],
                        mean=norm["mean"], std=norm["std"], save_checkpoints=False,
                        stop_after_epochs=epochs, kind="timing")
        tmp_results = RESULTS_DIR / "phase0" / "timing" / "runs"
        ckpt_root = CHECKPOINT_DIR / "_timing"
        for p in (tmp_results / f"{cfg.run_id}.json", ckpt_root / cfg.run_id / "last.pt"):
            if p.exists():
                p.unlink()
        t_start = time.time()
        if args.what == "thermal":
            # run epochs until the time budget is used up (stop_after_epochs large)
            import vitcnn.train as T
            orig_log = print
            deadline = t_start + args.minutes * 60

            def log(msg):
                orig_log(msg, flush=True)
                if time.time() > deadline:
                    raise KeyboardInterrupt

            try:
                train_run(cfg, xtr, ytr, xva, yva, results_dir=tmp_results, ckpt_root=ckpt_root, log=log)
            except KeyboardInterrupt:
                pass
            st = torch.load(ckpt_root / cfg.run_id / "last.pt", map_location="cpu", weights_only=False)
            hist = st["history"]
        else:
            res = train_run(cfg, xtr, ytr, xva, yva, results_dir=tmp_results, ckpt_root=ckpt_root,
                            log=lambda m: print(m, flush=True))
            hist = res["history"]
        times = [h["epoch_train_seconds"] for h in hist]
        out = {"what": args.what, "arch": arch, "recipe": recipe, "mode": args.mode,
               "micro_batch": args.micro, "epoch_seconds": times,
               "median_measured_epoch_seconds": statistics.median(times[1:]) if len(times) > 1 else None,
               "peak_mem_bytes": torch.cuda.max_memory_allocated(),
               "wall_seconds": time.time() - t_start, "torch": torch.__version__}
    else:
        set_execution_mode(args.mode)
        seed_everything(0)
        model = build_model(args.arch, norm["mean"], norm["std"], vit["depth"], vit["width"]).cuda().eval()
        xb = torch.from_numpy(xtr[:256]).permute(0, 3, 1, 2).float().div(255).cuda()
        yb = torch.from_numpy(ytr[:256]).cuda()
        ts = []
        for i in range(60):
            torch.cuda.synchronize()
            t0 = time.perf_counter()
            xa = xb.clone().requires_grad_(True)
            loss = F.cross_entropy(model(xa), yb, reduction="sum")
            (g,) = torch.autograd.grad(loss, xa)
            torch.cuda.synchronize()
            if i >= 10:
                ts.append(time.perf_counter() - t0)
        out = {"what": "attack", "arch": args.arch, "mode": args.mode, "batch": 256,
               "median_step_seconds": statistics.median(ts), "steps_measured": len(ts),
               "peak_mem_bytes": torch.cuda.max_memory_allocated(), "torch": torch.__version__}
        tag = f"attack_{args.arch}_{args.mode}"
    (out_dir / f"{tag}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
