"""Phase 0: run seeds (DV10) and ViT size selection (prereg 2.2).

Outputs:
- configs/seeds.json  seed = first 4 bytes of SHA256("seed|{cell}|{i}"); i = 1..S_max
  plus spares (replacement runs, prereg 7; DV16). S_max = 5 (V-A-long: 3).
- results/phase0/arch_selection.json  parameter counts of the ViT grid, the
  selected size, and forward FLOPs (torch.utils.flop_counter) of both models.
- configs/models.json  selected architecture settings.

Usage: python scripts/phase0_seeds_arch.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import torch  # noqa: E402
from torch.utils.flop_counter import FlopCounterMode  # noqa: E402

from vitcnn import CONFIGS_DIR, RESULTS_DIR  # noqa: E402
from vitcnn.models import ResNet18CIFAR, ViT, count_params, select_vit_size  # noqa: E402
from vitcnn.seeding import run_seed  # noqa: E402

CELLS = {"R-A": 5, "R-B": 5, "V-A": 5, "V-B": 5, "R-Bm": 5, "V-Bm": 5, "V-A-long": 3}
SPARES = 6   # DV10: i = S+1, S+2 for replacements; DV16(b): further spares S+3..S+6


def flops(model) -> int:
    model.eval()
    with FlopCounterMode(display=False) as fc, torch.no_grad():
        model(torch.rand(1, 3, 32, 32))
    return int(fc.get_total_flops())


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    seeds = {c: {str(i): run_seed(c, i) for i in range(1, s + SPARES + 1)} for c, s in CELLS.items()}
    dump(CONFIGS_DIR / "seeds.json", {"rule": "first 4 bytes of SHA256('seed|{cell}|{i}'), big-endian (DV10)",
                                      "max_seeds": CELLS, "spares": SPARES, "seeds": seeds})
    norm = json.loads((CONFIGS_DIR / "normalization.json").read_text(encoding="utf-8"))
    mean, std = norm["mean"], norm["std"]
    resnet = ResNet18CIFAR(mean, std)
    target = count_params(resnet)
    sel = select_vit_size(target)
    best = sel["selected"]
    vit = ViT(mean, std, depth=best["depth"], width=best["width"])
    out = {"resnet18_params": target, "vit_grid": sel["grid"], "selected": best,
           "flops_forward_per_image": {"resnet18": flops(resnet), "vit": flops(vit)},
           "rule": "closest parameter count to ResNet-18 within +-15 %, ties -> shallower (prereg 2.2)"}
    dump(RESULTS_DIR / "phase0" / "arch_selection.json", out)
    dump(CONFIGS_DIR / "models.json", {"resnet18": {}, "vit": {"depth": best["depth"], "width": best["width"],
                                                                "patch": 4, "head_dim": 64, "mlp_ratio": 4}})
    print(json.dumps({k: out[k] for k in ("resnet18_params", "selected", "flops_forward_per_image")}, indent=1))


if __name__ == "__main__":
    main()
