"""Seed derivation (prereg 4.3 and deviations DV10).

All per-image and per-run seeds come from SHA256 of a UTF-8 string, so they
do not depend on Python's salted `hash()` or on iteration order.
"""
from __future__ import annotations

import hashlib
import os
import random

import numpy as np


def hash_int(text: str, nbytes: int = 8) -> int:
    """First `nbytes` bytes of SHA256(text) as a big-endian integer."""
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:nbytes], "big")


def rng_for(text: str) -> np.random.Generator:
    """numpy Generator seeded from the first 8 bytes of SHA256(text) (prereg 4.3)."""
    return np.random.default_rng(hash_int(text, 8))


def run_seed(cell: str, index: int) -> int:
    """Training-run seed: first 4 bytes of SHA256("seed|{cell}|{index}") (DV10)."""
    return hash_int(f"seed|{cell}|{index}", 4)


def seed_everything(seed: int) -> None:
    """Seed Python, numpy and torch global generators (CPU and CUDA)."""
    import torch

    random.seed(seed)
    np.random.seed(seed % (2 ** 32))
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def set_execution_mode(mode: str) -> None:
    """Set the numeric execution mode (prereg 2.6, DV3, DV4).

    Both modes: TF32 off for matmul and cuDNN, cuDNN benchmark off.
    'deterministic' additionally forces deterministic algorithms (errors, not
    warnings, on non-deterministic ops). CUBLAS_WORKSPACE_CONFIG must be set
    before CUDA is initialised; it is set here and checked.
    """
    import torch

    if mode not in ("default", "deterministic"):
        raise ValueError(f"unknown mode {mode!r}")
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.benchmark = False
    if mode == "deterministic":
        if "CUBLAS_WORKSPACE_CONFIG" not in os.environ:
            if torch.cuda.is_initialized():
                raise RuntimeError("set CUBLAS_WORKSPACE_CONFIG before CUDA is initialised")
            os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
        torch.backends.cudnn.deterministic = True
        torch.use_deterministic_algorithms(True)
    else:
        torch.backends.cudnn.deterministic = False
        torch.use_deterministic_algorithms(False)
