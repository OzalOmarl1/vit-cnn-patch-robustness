r"""X8.1 conversion test (addendum v2 B6): run in the TOOLS environment, separately:

  .venv-tools\Scripts\python.exe -m pytest -q tests/tools/test_x8_convert.py

A synthetic .mat file converted by scripts/x8_convert_svhn.convert_arrays must equal the
NHWC form of torchvision's `np.transpose(X, (3, 2, 0, 1))` + label 10 -> 0 mapping.
"""
import sys
from pathlib import Path

import numpy as np
import pytest

scipy_io = pytest.importorskip("scipy.io")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import x8_convert_svhn as CV  # noqa: E402


def test_conversion_matches_torchvision_layout(tmp_path):
    rng = np.random.default_rng(0)
    X = rng.integers(0, 256, (32, 32, 3, 7), dtype=np.uint8)           # .mat layout H, W, C, N
    y = np.array([[10], [1], [2], [10], [9], [5], [3]], dtype=np.uint8)
    p = tmp_path / "s.mat"
    scipy_io.savemat(p, {"X": X, "y": y})
    x_ours, y_ours = CV.convert_arrays(scipy_io.loadmat(p))
    tv = np.transpose(X, (3, 2, 0, 1))                                  # torchvision: N, C, H, W
    assert np.array_equal(x_ours, np.transpose(tv, (0, 2, 3, 1)))
    assert x_ours.dtype == np.uint8 and x_ours.flags["C_CONTIGUOUS"]
    assert y_ours.tolist() == [0, 1, 2, 0, 9, 5, 3] and y_ours.dtype == np.int64
