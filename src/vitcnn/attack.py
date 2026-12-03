"""White-box digital patch attack (prereg 4.1-4.9, 9; DV2, DV4, DV7).

Development and debugging use TRAINING images only; attack-val is first used
with the committed (frozen) version of this file (DV7).

Conventions
- A location is a top-left corner (x, y): x = column, y = row; the patch covers
  rows y..y+s-1 and columns x..x+s-1.
- Patch values live on a full-size canvas (N, 3, 32, 32) with a binary mask, so
  single patches and the 4-patch Bai-style protocol share one optimiser.
- Success: the model misclassifies at ANY iterate t = 0..K (t = 0 is the random
  start); optimisation always runs all K steps (prereg 4.2, v0.4).
- Step size: alpha for the first ceil(K/2) updates, alpha/2 afterwards.
- Losses (maximised): CE = -log softmax_y(z); margin = max_{j!=y} z_j - z_y.
- Numerics: eval mode, float32, no autocast, TF32 off (DV4).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import torch
import torch.nn.functional as F

from .seeding import rng_for
from .throttle import global_tick

IMG = 32
# Corner grids actually used (prereg 4.3, v0.5)
GRID = {4: list(range(0, 25, 4)), 8: list(range(0, 21, 4)), 12: list(range(0, 21, 4))}
CONFIGS = {"s4a": (4, 0), "s4o": (4, 2), "s8a": (8, 0), "s8o": (8, 2), "s12a": (12, 0)}
BAI_PATCHES, BAI_SIZE, BAI_MAX_CORNER, BAI_MAX_TRIES = 4, 5, 27, 1000


# ---------------------------------------------------------------- locations
def aligned_corner(split: str, idx: int, s: int) -> tuple[int, int]:
    """Paired aligned corner for size s (shifted placement adds +2, prereg 4.3)."""
    g = GRID[s]
    i, j = rng_for(f"loc|{split}|{idx}|{s}").integers(0, len(g), size=2)
    return g[int(i)], g[int(j)]


def config_corners(split: str, idx: int, config: str) -> list[tuple[int, int, int]]:
    """List of (x, y, size) squares for a single-patch configuration."""
    s, off = CONFIGS[config]
    x, y = aligned_corner(split, idx, s)
    return [(x + off, y + off, s)]


def bai_corners(split: str, idx: int) -> list[tuple[int, int, int]]:
    """Four non-overlapping 5x5 patches, corners uniform in {0..27}^2, drawn in
    sequence with rejection of pixel-sharing candidates (prereg 4.7)."""
    rng = rng_for(f"bai|{split}|{idx}")
    out: list[tuple[int, int, int]] = []
    tries = 0
    while len(out) < BAI_PATCHES:
        tries += 1
        if tries > BAI_MAX_TRIES:
            raise RuntimeError(f"Bai-style placement failed for {split}/{idx}")
        x, y = (int(v) for v in rng.integers(0, BAI_MAX_CORNER + 1, size=2))
        if all(x + BAI_SIZE <= px or px + BAI_SIZE <= x or y + BAI_SIZE <= py or py + BAI_SIZE <= y
               for px, py, _ in out):
            out.append((x, y, BAI_SIZE))
    return out


def worst_of_k_corners(split: str, idx: int, s: int, k: int = 4) -> list[tuple[int, int]]:
    """k distinct aligned corners, uniform without replacement (prereg 4.9)."""
    g = GRID[s]
    pairs = [(x, y) for x in g for y in g]
    pick = rng_for(f"wok|{split}|{idx}").choice(len(pairs), size=k, replace=False)
    return [pairs[int(p)] for p in pick]


# ---------------------------------------------------------------- canvas
def build_mask(squares_per_image: list[list[tuple[int, int, int]]], device) -> torch.Tensor:
    m = torch.zeros(len(squares_per_image), 1, IMG, IMG, device=device)
    for n, squares in enumerate(squares_per_image):
        for x, y, s in squares:
            m[n, :, y:y + s, x:x + s] = 1.0
    return m


def random_canvas(seed_strings: list[str], squares_per_image, device) -> torch.Tensor:
    """U[0,1] patch content per image from the given seed strings."""
    c = torch.zeros(len(seed_strings), 3, IMG, IMG)
    for n, (sstr, squares) in enumerate(zip(seed_strings, squares_per_image)):
        rng = rng_for(sstr)
        for x, y, s in squares:
            c[n, :, y:y + s, x:x + s] = torch.from_numpy(rng.random((3, s, s), dtype=np.float32))
    return c.to(device)


def paste(x: torch.Tensor, canvas: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    return x * (1.0 - mask) + canvas * mask


def margin_of(logits: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    """max_{j != y} z_j - z_y (positive = misclassified)."""
    zy = logits.gather(1, y[:, None]).squeeze(1)
    other = logits.clone()
    other.scatter_(1, y[:, None], float("-inf"))
    return other.max(1).values - zy


# ---------------------------------------------------------------- PGD
@dataclass
class PGDResult:
    success: torch.Tensor          # (N,) bool, any iterate
    first_success_iter: torch.Tensor  # (N,) int, -1 if never
    best_margin: torch.Tensor      # (N,) float, max over iterates
    nonfinite: torch.Tensor        # (N,) bool, non-finite gradient seen


def pgd_patch(model, x, y, mask, canvas0, K: int, alpha: float, loss: str,
              early_stop: bool = False) -> PGDResult:
    """Sign-gradient ascent on patch pixels (prereg 4.2).

    early_stop=True (Phase 4 only, DV13): an image is dropped from the batch
    after its first successful iterate. Its success flag is unchanged (success
    counts at any iterate); its best_margin then covers iterates up to that
    point only.
    """
    if loss not in ("ce", "margin"):
        raise ValueError(loss)
    model.eval()
    n = x.shape[0]
    canvas = canvas0.detach().clone()
    success = torch.zeros(n, dtype=torch.bool, device=x.device)
    first = torch.full((n,), -1, dtype=torch.long, device=x.device)
    best = torch.full((n,), float("-inf"), device=x.device)
    bad = torch.zeros(n, dtype=torch.bool, device=x.device)
    half = math.ceil(K / 2)
    active = torch.arange(n, device=x.device)
    for t in range(K + 1):
        if active.numel() == 0:
            break
        full = active.numel() == n
        xa, ya, ma = (x, y, mask) if full else (x[active], y[active], mask[active])
        ca = (canvas if full else canvas[active]).detach().requires_grad_(t < K)
        logits = model(paste(xa, ca, ma))
        mg = margin_of(logits.detach(), ya)
        hit = mg > 0
        first[active] = torch.where(hit & ~success[active], torch.full_like(first[active], t), first[active])
        success[active] |= hit
        best[active] = torch.maximum(best[active], mg)
        if t == K:
            break
        obj = F.cross_entropy(logits, ya, reduction="sum") if loss == "ce" else margin_of(logits, ya).sum()
        (grad,) = torch.autograd.grad(obj, ca)
        bad[active] |= ~torch.isfinite(grad).flatten(1).all(1)
        step = alpha if t < half else alpha / 2.0
        canvas[active] = (ca.detach() + step * torch.nan_to_num(grad).sign() * ma).clamp_(0.0, 1.0)
        if early_stop:
            active = active[~hit]
        global_tick()   # duty-cycle limit (DV19)
    return PGDResult(success, first, best, bad)


# ---------------------------------------------------------------- controls
@torch.no_grad()
def noise_control(model, x, y, mask, seed_strings_per_draw: list[list[str]], squares_per_image) -> torch.Tensor:
    """Random U[0,1] patches; success if ANY draw misclassifies (prereg 4.8)."""
    model.eval()
    success = torch.zeros(x.shape[0], dtype=torch.bool, device=x.device)
    for strings in seed_strings_per_draw:
        canvas = random_canvas(strings, squares_per_image, x.device)
        success |= margin_of(model(paste(x, canvas, mask)), y) > 0
        global_tick()
    return success


@torch.no_grad()
def random_search(model, x, y, mask, seed_strings: list[str], squares_per_image,
                  n_uniform: int = 500, n_local: int = 500, sigma: float = 0.1) -> torch.Tensor:
    """G5 gradient-free check (prereg 9): 500 uniform patches, then 500 local
    perturbations of the best patch (N(0, 0.1^2) per pixel, clipped), keeping a
    perturbation if the margin increases. Success at any query."""
    model.eval()
    n = x.shape[0]
    gens = [torch.Generator().manual_seed(int(rng_for(s).integers(0, 2 ** 62))) for s in seed_strings]

    def sample_uniform():
        c = torch.zeros(n, 3, IMG, IMG)
        for i, g in enumerate(gens):
            c[i] = torch.rand(3, IMG, IMG, generator=g)
        return c.to(x.device) * mask

    success = torch.zeros(n, dtype=torch.bool, device=x.device)
    best_c, best_m = None, torch.full((n,), float("-inf"), device=x.device)
    for _ in range(n_uniform):
        c = sample_uniform()
        m = margin_of(model(paste(x, c, mask)), y)
        success |= m > 0
        better = m > best_m
        best_c = c if best_c is None else torch.where(better[:, None, None, None], c, best_c)
        best_m = torch.maximum(best_m, m)
        global_tick()
    for _ in range(n_local):
        noise = torch.zeros(n, 3, IMG, IMG)
        for i, g in enumerate(gens):
            noise[i] = torch.randn(3, IMG, IMG, generator=g) * sigma
        c = (best_c + noise.to(x.device) * mask).clamp(0.0, 1.0)
        m = margin_of(model(paste(x, c, mask)), y)
        success |= m > 0
        better = m > best_m
        best_c = torch.where(better[:, None, None, None], c, best_c)
        best_m = torch.maximum(best_m, m)
        global_tick()
    return success
