"""Training loop (prereg 2.3-2.7, 7; DV3-DV6).

- AMP (float16 autocast + GradScaler) for training in every cell; TF32 off.
- num_workers=0, seeded data order and augmentation (prereg 2.6).
- Gradient accumulation: the loader yields full effective batches, which are
  split into equal micro-batches on the GPU (BatchNorm statistics are per
  micro-batch, prereg 2.3 note).
- A run is BROKEN if any optimizer step has a non-finite fp32 loss, or if the
  final val-clean accuracy is below 40 % (prereg 7). Steps skipped by the
  GradScaler are counted and reported, not treated as broken.
- Resumable: `last.pt` holds model, optimizer, scaler and all RNG states.
- Frozen checkpoints at floor(E/4), floor(E/2), floor(3E/4), E are never
  overwritten; their SHA256 go to results/checkpoint_hashes.json.
- Segment record (Phase 1 audit LOW 6, DV26): every process that trains a run
  appends one segment (start/end epoch, UTC times, PID, freeze commit, duty
  cycle and CPU-thread environment) to `last.pt` and to the result JSON.
  Logging only; it does not change any computation.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset, RandomSampler

from . import CHECKPOINT_DIR, RESULTS_DIR, ROOT
from .data import file_digest
from .provenance import atomic_write_json
from .throttle import cuda_throttle
from .models import build_model
from .recipes import RECIPES, Mixer, TrainTransform, lr_at, make_optimizer, soft_cross_entropy
from .seeding import hash_int, seed_everything, set_execution_mode

BROKEN_ACC = 0.40


class ArrayDataset(Dataset):
    def __init__(self, x: np.ndarray, y: np.ndarray, transform=None):
        self.x, self.y, self.t = x, y, transform

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        img = torch.from_numpy(self.x[i]).permute(2, 0, 1)
        if self.t is not None:
            img = self.t(img)
        return img.float().div_(255.0), int(self.y[i])


@torch.no_grad()
def evaluate(model, x: np.ndarray, y: np.ndarray, device, batch: int = 500) -> np.ndarray:
    """Per-image correctness, eval mode, float32, no autocast (prereg 4.2)."""
    model.eval()
    out = []
    for s in range(0, len(y), batch):
        xb = torch.from_numpy(x[s:s + batch]).permute(0, 3, 1, 2).float().div_(255.0).to(device)
        pred = model(xb).argmax(1).cpu().numpy()
        out.append(pred == y[s:s + batch])
    return np.concatenate(out)


def checkpoint_epochs(E: int) -> list[int]:
    return sorted({E // 4, E // 2, (3 * E) // 4, E} - {0})


def git_head() -> str:
    head = (ROOT / ".git" / "HEAD").read_text(encoding="utf-8").strip()
    if head.startswith("ref: "):
        ref = ROOT / ".git" / head[5:]
        if ref.exists():
            return ref.read_text(encoding="utf-8").strip()
        packed = ROOT / ".git" / "packed-refs"
        for line in packed.read_text(encoding="utf-8").splitlines():
            if line.endswith(head[5:]):
                return line.split()[0]
    return head


def atomic_torch_save(obj, path: Path) -> None:
    """Write to a temporary file, fsync, then rename (no truncated files on exFAT crashes)."""
    import os
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "wb") as f:
        torch.save(obj, f)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


def _hashes_path(hashes_path: Path | None) -> Path:
    return hashes_path or (RESULTS_DIR / "checkpoint_hashes.json")


def is_registered(key: str, hashes_path: Path | None = None) -> bool:
    hp = _hashes_path(hashes_path)
    return hp.exists() and key in json.loads(hp.read_text(encoding="utf-8"))


def register_checkpoint(path: Path, key: str, hashes_path: Path | None = None) -> str:
    hashes_path = _hashes_path(hashes_path)
    digest = file_digest(path, "sha256")
    table = json.loads(hashes_path.read_text(encoding="utf-8")) if hashes_path.exists() else {}
    if key in table and table[key] != digest:
        raise RuntimeError(f"checkpoint {key} already registered with a different hash")
    table[key] = digest
    hashes_path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_json(hashes_path, dict(sorted(table.items())))

    return digest


def save_frozen_checkpoint(model, cfg, epoch: int, run_dir: Path) -> None:
    """Frozen epoch checkpoint: written (atomically) only if not yet registered;
    a registered checkpoint is never overwritten (CLAUDE.md rule 5)."""
    key = f"{cfg.run_id}/ep{epoch:03d}"
    if is_registered(key):  # never overwritten; but the file must still match its hash
        p = run_dir / f"ep{epoch:03d}.pt"
        reg = json.loads(_hashes_path(None).read_text(encoding="utf-8"))[key]
        if not p.exists() or file_digest(p, "sha256") != reg:
            raise RuntimeError(f"registered checkpoint {key} is missing or does not match its hash")
        return
    p = run_dir / f"ep{epoch:03d}.pt"
    atomic_torch_save({"model": model.state_dict(), "config": asdict(cfg), "epoch": epoch}, p)
    register_checkpoint(p, key)


@dataclass
class RunConfig:
    run_id: str
    arch: str                 # "resnet18" | "vit"
    recipe: str               # "A" | "B" | "Bm"
    seed: int
    epochs: int               # length of the LR schedule (E, floor(E/4) for pilots, 2E for V-A-long)
    lr_mult: float = 1.0
    warmup_epochs: int | None = None   # None -> recipe default
    mode: str = "default"     # "default" | "deterministic"
    micro_batch: int | None = None     # None -> full batch
    vit_depth: int | None = None
    vit_width: int | None = None
    mean: list = field(default_factory=list)
    std: list = field(default_factory=list)
    save_checkpoints: bool = True
    stop_after_epochs: int | None = None   # timing runs only
    kind: str = "train"       # "train" | "pilot" | "timing" | "determinism"


SEGMENT_ENV_KEYS = ("VITCNN_DUTY", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "CUBLAS_WORKSPACE_CONFIG")


def _utc() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def new_segment(start_epoch: int, provenance: dict | None, duty) -> dict:
    """One training process = one segment (LOW 6). end_epoch/utc_end are updated per epoch."""
    return {"start_epoch": start_epoch, "end_epoch": start_epoch, "utc_start": _utc(), "utc_end": None,
            "pid": os.getpid(), "freeze_commit": (provenance or {}).get("commit"),
            "freeze_name": (provenance or {}).get("name"), "duty": duty,
            "env": {k: os.environ.get(k) for k in SEGMENT_ENV_KEYS}}


def _rng_state(sampler_gen, mix_gen) -> dict:
    return {"torch": torch.get_rng_state(), "cuda": torch.cuda.get_rng_state_all(),
            "numpy": np.random.get_state(), "sampler": sampler_gen.get_state(), "mix": mix_gen.get_state()}


def _set_rng_state(st: dict, sampler_gen, mix_gen) -> None:
    torch.set_rng_state(st["torch"])
    torch.cuda.set_rng_state_all(st["cuda"])
    np.random.set_state(st["numpy"])
    sampler_gen.set_state(st["sampler"])
    mix_gen.set_state(st["mix"])


def train_run(cfg: RunConfig, x_train, y_train, x_val, y_val, device="cuda",
              results_dir: Path | None = None, ckpt_root: Path | None = None, log=print,
              provenance: dict | None = None) -> dict:
    results_dir = results_dir or (RESULTS_DIR / "runs")
    ckpt_root = ckpt_root or CHECKPOINT_DIR
    results_dir.mkdir(parents=True, exist_ok=True)
    run_dir = ckpt_root / cfg.run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    result_path = results_dir / f"{cfg.run_id}.json"
    result_path.parent.mkdir(parents=True, exist_ok=True)
    if result_path.exists():
        res = json.loads(result_path.read_text(encoding="utf-8"))
        if res.get("status") in ("done", "broken"):
            _check_same_config(res["config"], asdict(cfg), cfg.run_id)
            log(f"[{cfg.run_id}] already finished ({res['status']}); skipping")
            return res

    set_execution_mode(cfg.mode)
    seed_everything(cfg.seed)
    recipe = RECIPES[cfg.recipe]
    model = build_model(cfg.arch, cfg.mean, cfg.std, cfg.vit_depth, cfg.vit_width).to(device)
    peak_lr = recipe.base_lr * cfg.lr_mult
    opt = make_optimizer(model, recipe, peak_lr)
    scaler = torch.amp.GradScaler("cuda")
    batch = recipe.batch
    micro = cfg.micro_batch or batch
    if batch % micro:
        raise ValueError("micro_batch must divide the effective batch")
    n_micro = batch // micro

    sampler_gen = torch.Generator().manual_seed(hash_int(f"order|{cfg.seed}", 8))
    mix_gen = torch.Generator().manual_seed(hash_int(f"mix|{cfg.seed}", 8))
    ds = ArrayDataset(x_train, y_train, TrainTransform(recipe.randaugment))
    loader = DataLoader(ds, batch_size=batch, sampler=RandomSampler(ds, generator=sampler_gen),
                        drop_last=True, num_workers=0, pin_memory=True)
    steps_per_epoch = len(loader)
    total_steps = steps_per_epoch * cfg.epochs
    warm = recipe.warmup_epochs if cfg.warmup_epochs is None else cfg.warmup_epochs
    warmup_steps = steps_per_epoch * warm
    mixer = Mixer(recipe, mix_gen)

    history, start_epoch, step, wall_prev = [], 0, 0, 0.0
    t_run = time.perf_counter()
    nonfinite_steps = skipped_steps = 0
    segments: list = []
    last = run_dir / "last.pt"
    if not last.exists() and cfg.save_checkpoints and any(
            is_registered(f"{cfg.run_id}/ep{e:03d}") for e in checkpoint_epochs(cfg.epochs)):
        raise RuntimeError(f"{cfg.run_id}: frozen checkpoints exist but last.pt is missing; "
                           "restarting from scratch would mix runs (record a deviation and use a new run_id)")
    if last.exists():
        st = torch.load(last, map_location="cpu", weights_only=False)  # RNG states must stay on CPU
        if "config" in st:
            _check_same_config(st["config"], asdict(cfg), cfg.run_id)
        model.load_state_dict(st["model"])
        opt.load_state_dict(st["opt"])
        scaler.load_state_dict(st["scaler"])
        _set_rng_state(st["rng"], sampler_gen, mix_gen)
        history, start_epoch, step = st["history"], st["epoch"], st["step"]
        nonfinite_steps, skipped_steps = st["nonfinite_steps"], st["skipped_steps"]
        wall_prev = st.get("wall_seconds", 0.0)
        segments = list(st.get("segments", []))   # absent in Phase 1 last.pt files
        log(f"[{cfg.run_id}] resumed at epoch {start_epoch}")
        # a crash between last.pt and the frozen copy: write the frozen copy now
        if cfg.save_checkpoints and start_epoch in checkpoint_epochs(cfg.epochs):
            save_frozen_checkpoint(model, cfg, start_epoch, run_dir)

    ckpt_eps = checkpoint_epochs(cfg.epochs) if cfg.save_checkpoints else []
    end_epoch = cfg.epochs if cfg.stop_after_epochs is None else min(cfg.epochs, cfg.stop_after_epochs)
    status = "running"
    throttle = cuda_throttle()   # duty-cycle limit (DV19); does not change computations
    seg = new_segment(start_epoch, provenance, throttle.duty)
    if nonfinite_steps:   # resumed after a crash of a run that was already broken
        status = "broken"
        end_epoch = start_epoch
    for epoch in range(start_epoch, end_epoch):
        model.train()
        t0 = time.perf_counter()
        nonfinite = torch.zeros((), device=device)
        loss_sum = torch.zeros((), device=device)
        for xb, yb in loader:
            # DV20: the pause comes AFTER the next batch was prepared on the CPU (overlapping
            # the previous GPU step) and BEFORE it is launched, so the GPU is idle while paused.
            throttle.tick()
            for g in opt.param_groups:
                g["lr"] = lr_at(step, total_steps, warmup_steps, peak_lr)
            xb = xb.to(device, non_blocking=True)
            yb = yb.to(device, non_blocking=True)
            d = mixer.draw()
            opt.zero_grad(set_to_none=True)
            for k in range(n_micro):
                xm, tm = mixer.apply(xb[k * micro:(k + 1) * micro], yb[k * micro:(k + 1) * micro], d)
                with torch.autocast("cuda", dtype=torch.float16):
                    logits = model(xm)
                loss = soft_cross_entropy(logits, tm)
                nonfinite += (~torch.isfinite(loss)).float()
                loss_sum += loss.detach()
                scaler.scale(loss / n_micro).backward()
            scale_before = scaler.get_scale()
            scaler.step(opt)
            scaler.update()
            if scaler.get_scale() < scale_before:
                skipped_steps += 1
            step += 1
        torch.cuda.synchronize()
        train_time = time.perf_counter() - t0
        nonfinite_steps += int(nonfinite.item())
        val_acc = float(evaluate(model, x_val, y_val, device).mean())
        rec = {"epoch": epoch + 1, "train_loss": float(loss_sum.item()) / (steps_per_epoch * n_micro),
               "val_clean_acc": val_acc, "epoch_train_seconds": train_time,
               "lr_end": opt.param_groups[0]["lr"], "skipped_steps_total": skipped_steps}
        history.append(rec)
        seg.update(end_epoch=epoch + 1, utc_end=_utc())
        log(f"[{cfg.run_id}] ep {epoch + 1}/{cfg.epochs} loss {rec['train_loss']:.4f} "
            f"val {val_acc:.4f} {train_time:.1f}s")
        # last.pt first (atomic), then the frozen copy of the same state
        atomic_torch_save({"config": asdict(cfg), "model": model.state_dict(), "opt": opt.state_dict(),
                           "scaler": scaler.state_dict(),
                           "rng": _rng_state(sampler_gen, mix_gen), "history": history, "epoch": epoch + 1,
                           "step": step, "nonfinite_steps": nonfinite_steps, "skipped_steps": skipped_steps,
                           "wall_seconds": wall_prev + time.perf_counter() - t_run,
                           "segments": segments + [seg],
           "throttle": {"duty": throttle.duty, "paused_seconds_this_process": throttle.paused}}, last)
        if (epoch + 1) in ckpt_eps:
            save_frozen_checkpoint(model, cfg, epoch + 1, run_dir)
        if nonfinite_steps:
            status = "broken"
            break
    final_acc = history[-1]["val_clean_acc"] if history else float("nan")
    seg["utc_end"] = _utc()
    if status != "broken":
        if cfg.stop_after_epochs is not None and end_epoch < cfg.epochs:
            status = "partial"
        else:
            status = "broken" if final_acc < BROKEN_ACC else "done"
    res = {"config": asdict(cfg), "recipe": recipe.to_dict(), "status": status,
           "broken_reason": ("nonfinite_loss" if nonfinite_steps else
                             "val_clean_below_40" if status == "broken" else None),
           "final_val_clean_acc": final_acc, "nonfinite_steps": nonfinite_steps,
           "skipped_steps": skipped_steps, "steps_per_epoch": steps_per_epoch,
           "history": history, "git_head": git_head(),
           "torch": torch.__version__, "cuda": torch.version.cuda,
           "peak_mem_bytes": torch.cuda.max_memory_allocated(),
           "wall_seconds": wall_prev + time.perf_counter() - t_run,
           "segments": segments + [seg],
           "throttle": {"duty": throttle.duty, "paused_seconds_this_process": throttle.paused}}
    if provenance is not None:
        res["code_freeze"] = provenance
    atomic_write_json(result_path, res)
    return res


_CONFIG_KEYS_THAT_MUST_MATCH = ("arch", "recipe", "seed", "epochs", "lr_mult", "warmup_epochs", "mode",
                                "micro_batch", "vit_depth", "vit_width", "mean", "std", "save_checkpoints")


def _check_same_config(old: dict, new: dict, run_id: str) -> None:
    diff = [k for k in _CONFIG_KEYS_THAT_MUST_MATCH if old.get(k) != new.get(k)]
    if diff:
        raise RuntimeError(f"{run_id}: cached run has a different config for {diff}; use a new run_id")
