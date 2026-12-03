"""Training recipes A, B and B-mix (prereg 2.3, 2.4).

Details not fixed in the prereg table are frozen here (prereg 2.3, "Kodla
dondurulan ayrıntılar"):
- Augmentation order: random crop (32, zero padding 4) -> horizontal flip ->
  RandAugment (recipe B/B-mix only). RandAugment: torchvision op set,
  num_ops=2, num_magnitude_bins=11, magnitude per image ~ N(9, 0.5) clipped
  to [0, 10] and rounded; default fill (0).
- Weight decay: recipe A applies weight decay to all parameters; recipes B and
  B-mix exclude parameters with ndim <= 1 (biases, norm weights) and the ViT
  position embedding and class token (DeiT/timm convention).
- LR schedule: per optimizer step; linear warmup from 0 (B: 5 epochs; pilot:
  ceil(5/4) = 2 epochs) then cosine decay to 0.
- Mixing (B, B-mix): choice and lambda drawn once per effective batch from a
  dedicated generator (CutMix box centre too); partners are a permutation within the micro-batch;
  CutMix lambda is corrected to the exact box area. Label smoothing 0.1 is
  applied to both one-hot targets before mixing.
- Train loader: drop_last=True so every optimizer step uses the full batch.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict

import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision.transforms import RandAugment

from .models import NO_WEIGHT_DECAY_NAMES


@dataclass(frozen=True)
class Recipe:
    name: str
    optimizer: str
    base_lr: float
    batch: int
    weight_decay: float
    warmup_epochs: int
    randaugment: bool
    mix: str              # "none", "mixup_or_cutmix", "mixup"
    mixup_alpha: float
    cutmix_alpha: float
    mix_switch_prob: float  # probability of mixup (else CutMix) in recipe B
    label_smoothing: float

    def to_dict(self) -> dict:
        return asdict(self)


RECIPES = {
    "A": Recipe("A", "sgd", 0.1, 128, 5e-4, 0, False, "none", 0.0, 0.0, 0.0, 0.0),
    # DeiT LR scaling rule 0.0005 x batch / 512 [touvron2021deit], batch 512 -> 5e-4
    "B": Recipe("B", "adamw", 5e-4, 512, 0.05, 5, True, "mixup_or_cutmix", 0.8, 1.0, 0.5, 0.1),
    "Bm": Recipe("Bm", "adamw", 5e-4, 512, 0.05, 5, True, "mixup", 0.8, 0.0, 1.0, 0.1),
}


def pilot_warmup_epochs(recipe: Recipe) -> int:
    """Warmup for the floor(E/4) LR pilot: ceil(5/4) = 2 for B/B-mix, 0 for A (prereg 2.4)."""
    return math.ceil(recipe.warmup_epochs / 4) if recipe.warmup_epochs else 0


class TrainTransform:
    """Per-image CPU augmentation on uint8 (C, H, W) tensors. Uses the torch
    global RNG (single-process loading, num_workers=0, prereg 2.6)."""

    def __init__(self, randaugment: bool):
        self.ra = RandAugment(num_ops=2, magnitude=9, num_magnitude_bins=11) if randaugment else None

    def __call__(self, img: torch.Tensor) -> torch.Tensor:
        padded = F.pad(img, (4, 4, 4, 4))
        i, j = torch.randint(0, 9, (2,)).tolist()
        img = padded[:, i:i + 32, j:j + 32]
        if torch.rand(()) < 0.5:
            img = img.flip(-1)
        if self.ra is not None:
            m = float(torch.normal(9.0, 0.5, ()).clamp(0.0, 10.0).round())
            self.ra.magnitude = int(m)
            img = self.ra(img)
        return img.contiguous()


def param_groups(model: nn.Module, recipe: Recipe) -> list[dict]:
    if recipe.name == "A":
        return [{"params": [p for p in model.parameters() if p.requires_grad], "weight_decay": recipe.weight_decay}]
    decay, no_decay = [], []
    for name, p in model.named_parameters():
        if not p.requires_grad:
            continue
        if p.ndim <= 1 or name.split(".")[-1] in NO_WEIGHT_DECAY_NAMES:
            no_decay.append(p)
        else:
            decay.append(p)
    return [{"params": decay, "weight_decay": recipe.weight_decay},
            {"params": no_decay, "weight_decay": 0.0}]


def make_optimizer(model: nn.Module, recipe: Recipe, lr: float) -> torch.optim.Optimizer:
    groups = param_groups(model, recipe)
    if recipe.optimizer == "sgd":
        return torch.optim.SGD(groups, lr=lr, momentum=0.9)
    if recipe.optimizer == "adamw":
        return torch.optim.AdamW(groups, lr=lr, betas=(0.9, 0.999))
    raise ValueError(recipe.optimizer)


def lr_at(step: int, total_steps: int, warmup_steps: int, peak_lr: float) -> float:
    """Linear warmup from 0 to peak over warmup_steps, then cosine to 0."""
    if warmup_steps > 0 and step < warmup_steps:
        return peak_lr * (step + 1) / warmup_steps
    t = (step - warmup_steps) / max(1, total_steps - warmup_steps)
    return peak_lr * 0.5 * (1.0 + math.cos(math.pi * min(1.0, t)))


def smooth_one_hot(y: torch.Tensor, n: int, eps: float) -> torch.Tensor:
    oh = F.one_hot(y, n).float()
    return oh * (1.0 - eps) + eps / n


class Mixer:
    """Mixup/CutMix for one effective batch (recipe B or B-mix)."""

    def __init__(self, recipe: Recipe, generator: torch.Generator, n_classes: int = 10):
        self.r, self.g, self.n = recipe, generator, n_classes

    def draw(self) -> dict:
        """Called once per effective batch: which op and lambda."""
        if self.r.mix == "none":
            return {"op": "none"}
        use_mixup = self.r.mix == "mixup" or float(torch.rand((), generator=self.g)) < self.r.mix_switch_prob
        alpha = self.r.mixup_alpha if use_mixup else self.r.cutmix_alpha
        lam = _beta(alpha, self.g)
        d = {"op": "mixup" if use_mixup else "cutmix", "lam": lam}
        if not use_mixup:  # CutMix box centre: once per effective batch (fractions of H, W)
            d["cy"], d["cx"] = (float(v) for v in torch.rand(2, generator=self.g))
        return d

    def apply(self, x: torch.Tensor, y: torch.Tensor, d: dict) -> tuple[torch.Tensor, torch.Tensor]:
        """Return mixed inputs and soft targets for one micro-batch."""
        t = smooth_one_hot(y, self.n, self.r.label_smoothing)
        if d["op"] == "none":
            return x, t
        perm = torch.randperm(x.shape[0], generator=self.g).to(x.device)
        lam = d["lam"]
        if d["op"] == "mixup":
            return lam * x + (1 - lam) * x[perm], lam * t + (1 - lam) * t[perm]
        h, w = x.shape[-2:]
        cut = math.sqrt(1.0 - lam)
        ch, cw = int(h * cut), int(w * cut)
        cy, cx = int(d["cy"] * h), int(d["cx"] * w)
        y0, y1 = max(cy - ch // 2, 0), min(cy + ch // 2, h)
        x0, x1 = max(cx - cw // 2, 0), min(cx + cw // 2, w)
        x = x.clone()
        x[:, :, y0:y1, x0:x1] = x[perm, :, y0:y1, x0:x1]
        lam_adj = 1.0 - (y1 - y0) * (x1 - x0) / (h * w)
        return x, lam_adj * t + (1 - lam_adj) * t[perm]


def _beta(alpha: float, g: torch.Generator) -> float:
    """Beta(alpha, alpha) sample from two Gamma draws using the given generator."""
    a = torch._standard_gamma(torch.tensor([alpha, alpha], dtype=torch.float64), generator=g)
    return float(a[0] / (a[0] + a[1]))


def soft_cross_entropy(logits: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    return torch.sum(-target * F.log_softmax(logits.float(), dim=-1), dim=-1).mean()
