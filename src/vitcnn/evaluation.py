"""Attack evaluation helpers shared by Phase 2 and Phase 4 (prereg 3-5; DV2, DV4, DV7).

Results are cached per (model, split, configuration, loss, alpha, K, restart)
as compressed .npz files so nested sequences reuse runs (DV4) and runs are
resumable. Every array is indexed like the image index list passed in.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch

from . import CHECKPOINT_DIR, RESULTS_DIR
from . import attack as A
from .models import build_model

RETRY_OFFSET = 1000  # prereg 4.2: one retry with seed + 1000


def load_model(run_id: str, epoch: int, device="cuda"):
    """Load a frozen checkpoint after verifying its SHA256 against
    results/checkpoint_hashes.json; the architecture comes from the checkpoint."""
    from .data import file_digest
    path = CHECKPOINT_DIR / run_id / f"ep{epoch:03d}.pt"
    reg = json.loads((RESULTS_DIR / "checkpoint_hashes.json").read_text(encoding="utf-8"))
    key = f"{run_id}/ep{epoch:03d}"
    if reg.get(key) != file_digest(path, "sha256"):
        raise RuntimeError(f"checkpoint {key} is not registered or its hash does not match")
    ck = torch.load(path, map_location=device, weights_only=False)
    c = ck["config"]
    model = build_model(c["arch"], c["mean"], c["std"], c.get("vit_depth"), c.get("vit_width")).to(device)
    model.load_state_dict(ck["model"])
    return model.eval()


def to_tensor(x_uint8: np.ndarray, device="cuda") -> torch.Tensor:
    return torch.from_numpy(x_uint8).permute(0, 3, 1, 2).float().div_(255.0).to(device)


@torch.no_grad()
def clean_correct(model, x_uint8: np.ndarray, y: np.ndarray, device="cuda", batch=500) -> np.ndarray:
    out = []
    for s in range(0, len(y), batch):
        pred = model(to_tensor(x_uint8[s:s + batch], device)).argmax(1).cpu().numpy()
        out.append(pred == y[s:s + batch])
    return np.concatenate(out)


def squares_for(split: str, idx: int, config: str, cstar: int | None = None):
    """Square list for a configuration name (prereg 4.3, 4.7, 4.9)."""
    if config in A.CONFIGS:
        return A.config_corners(split, idx, config)
    if config == "bai4x5":
        return A.bai_corners(split, idx)
    if config.startswith("wok"):
        j = int(config[3:])
        x, y = A.worst_of_k_corners(split, idx, cstar)[j]
        return [(x, y, cstar)]
    raise ValueError(config)


def _pgd_once(model, xt, yt, split, idxs, config, loss, K, alpha, r, cstar, device, early_stop):
    sq = [squares_for(split, int(i), config, cstar) for i in idxs]
    mask = A.build_mask(sq, device)
    seeds = [f"init|{split}|{int(i)}|{config}|{loss}|{r}" for i in idxs]
    c0 = A.random_canvas(seeds, sq, device)
    return A.pgd_patch(model, xt, yt, mask, c0, K, alpha, loss, early_stop=early_stop), sq, mask


def pgd_run(model, x_uint8, y, idxs, split, config, loss, K, alpha, r, cache: Path | None,
            cstar=None, device="cuda", batch=250, active=None, early_stop=False) -> dict:
    """One (config, loss, restart) PGD run, with the single seed+1000 retry for
    images whose gradient was non-finite (prereg 4.2).

    active: optional bool mask; only these images are attacked (DV13). Others
    get success=False, first_iter=-1, best_margin=NaN, error=False, ran=False.
    """
    if cache is not None and cache.exists():
        z = np.load(cache)
        return {k: z[k] for k in z.files}
    idxs = np.asarray(idxs)
    n = len(idxs)
    ran = np.ones(n, dtype=bool) if active is None else np.asarray(active, dtype=bool).copy()
    out = {"success": np.zeros(n, dtype=bool), "first_iter": np.full(n, -1, dtype=np.int64),
           "best_margin": np.full(n, np.nan, dtype=np.float32), "error": np.zeros(n, dtype=bool), "ran": ran}
    pos_all = np.flatnonzero(ran)
    for s in range(0, len(pos_all), batch):
        pos = pos_all[s:s + batch]
        xi, yi, ii = x_uint8[pos], y[pos], idxs[pos]
        xt, yt = to_tensor(xi, device), torch.from_numpy(yi).to(device)
        res, _, _ = _pgd_once(model, xt, yt, split, ii, config, loss, K, alpha, r, cstar, device, early_stop)
        bad = res.nonfinite.cpu().numpy()
        if bad.any():  # retry those images once with seed + 1000
            sel = np.flatnonzero(bad)
            r2, _, _ = _pgd_once(model, xt[sel], yt[sel], split, ii[sel], config, loss, K, alpha,
                                 r + RETRY_OFFSET, cstar, device, early_stop)
            for name in ("success", "first_success_iter", "best_margin", "nonfinite"):
                getattr(res, name)[torch.from_numpy(sel).to(device)] = getattr(r2, name)
        out["success"][pos] = res.success.cpu().numpy()
        out["first_iter"][pos] = res.first_success_iter.cpu().numpy()
        out["best_margin"][pos] = res.best_margin.cpu().numpy()
        out["error"][pos] = res.nonfinite.cpu().numpy()
    if cache is not None:
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache, **out)
    return out


def noise_run(model, x_uint8, y, idxs, split, config, n_draws, cache: Path | None, cstar=None,
              device="cuda", batch=250) -> np.ndarray:
    if cache is not None and cache.exists():
        return np.load(cache)["success"]
    out = []
    for s in range(0, len(idxs), batch):
        xt = to_tensor(x_uint8[s:s + batch], device)
        yt = torch.from_numpy(y[s:s + batch]).to(device)
        ii = idxs[s:s + batch]
        sq = [squares_for(split, int(i), config, cstar) for i in ii]
        mask = A.build_mask(sq, device)
        draws = [[f"noise|{split}|{int(i)}|{config}|{j}" for i in ii] for j in range(n_draws)]
        out.append(A.noise_control(model, xt, yt, mask, draws, sq).cpu().numpy())
    res = np.concatenate(out)
    if cache is not None:
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache, success=res)
    return res


def random_search_run(model, x_uint8, y, idxs, split, config, cache: Path | None, device="cuda",
                      batch=200) -> np.ndarray:
    if cache is not None and cache.exists():
        return np.load(cache)["success"]
    out = []
    for s in range(0, len(idxs), batch):
        xt = to_tensor(x_uint8[s:s + batch], device)
        yt = torch.from_numpy(y[s:s + batch]).to(device)
        ii = idxs[s:s + batch]
        sq = [squares_for(split, int(i), config) for i in ii]
        mask = A.build_mask(sq, device)
        out.append(A.random_search(model, xt, yt, mask, [f"rs|{split}|{int(i)}" for i in ii], sq).cpu().numpy())
    res = np.concatenate(out)
    if cache is not None:
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(cache, success=res)
    return res


def asr(success: np.ndarray, correct: np.ndarray) -> float:
    """Attack success rate in percentage points among initially correct images."""
    n = int(correct.sum())
    return float("nan") if n == 0 else 100.0 * float((success & correct).sum()) / n


def paired_bootstrap_se(succ_a, succ_b, correct, B=2000, seed=20261110) -> float:
    """SE of ASR(b) - ASR(a) by resampling images (same indices for both runs; G2)."""
    rng = np.random.default_rng(seed)
    n = len(correct)
    diffs = np.empty(B)
    for b in range(B):
        i = rng.integers(0, n, n)
        c = correct[i]
        k = c.sum()
        diffs[b] = np.nan if k == 0 else 100.0 * ((succ_b[i] & c).sum() - (succ_a[i] & c).sum()) / k
    return float(np.nanstd(diffs, ddof=1))
