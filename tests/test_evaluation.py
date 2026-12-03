"""Tests for vitcnn.evaluation on CPU with a tiny model and synthetic images."""
import numpy as np
import pytest

torch = pytest.importorskip("torch")

from vitcnn import evaluation as EV  # noqa: E402


class _Tiny(torch.nn.Module):
    def __init__(self):
        super().__init__()
        torch.manual_seed(0)
        self.f = torch.nn.Linear(3 * 32 * 32, 10)

    def forward(self, x):
        return self.f(x.flatten(1))


def _data(n=12):
    rng = np.random.default_rng(0)
    return rng.integers(0, 256, (n, 32, 32, 3), dtype=np.uint8), rng.integers(0, 10, n), np.arange(100, 100 + n)


def test_pgd_run_cache_roundtrip(tmp_path):
    m = _Tiny().eval()
    x, y, idx = _data()
    c = tmp_path / "r.npz"
    a = EV.pgd_run(m, x, y, idx, "train", "s4a", "ce", 3, 0.1, 0, c, device="cpu", batch=5)
    b = EV.pgd_run(m, x, y, idx, "train", "s4a", "ce", 3, 0.1, 0, c, device="cpu", batch=5)
    for k in ("success", "first_iter", "best_margin", "error"):
        assert np.array_equal(a[k], b[k])
    assert a["success"].shape == (12,)


def test_pgd_run_is_batch_size_invariant(tmp_path):
    m = _Tiny().eval()
    x, y, idx = _data()
    a = EV.pgd_run(m, x, y, idx, "train", "s8o", "margin", 3, 0.1, 1, None, device="cpu", batch=4)
    b = EV.pgd_run(m, x, y, idx, "train", "s8o", "margin", 3, 0.1, 1, None, device="cpu", batch=12)
    assert np.array_equal(a["success"], b["success"])
    assert np.allclose(a["best_margin"], b["best_margin"], atol=1e-5)


def test_bai_and_wok_configs_run():
    m = _Tiny().eval()
    x, y, idx = _data(4)
    EV.pgd_run(m, x, y, idx, "train", "bai4x5", "ce", 2, 0.1, 0, None, device="cpu")
    EV.pgd_run(m, x, y, idx, "train", "wok2", "ce", 2, 0.1, 0, None, cstar=8, device="cpu")
    s = EV.noise_run(m, x, y, idx, "train", "s4a", 2, None, device="cpu")
    assert s.dtype == bool


def test_asr_and_bootstrap_se():
    corr = np.array([True, True, False, True])
    assert EV.asr(np.array([True, False, True, False]), corr) == pytest.approx(100 / 3)
    a = np.zeros(200, dtype=bool)
    assert EV.paired_bootstrap_se(a, a, np.ones(200, dtype=bool), B=100) == 0.0


def test_early_stop_preserves_success():
    """DV13 (iii): dropping images after their first success leaves success flags unchanged."""
    m = _Tiny().eval()
    x, y, idx = _data(40)
    full = EV.pgd_run(m, x, y, idx, "train", "s8a", "margin", 10, 0.1, 0, None, device="cpu", batch=40)
    es = EV.pgd_run(m, x, y, idx, "train", "s8a", "margin", 10, 0.1, 0, None, device="cpu", batch=40,
                    early_stop=True)
    assert np.array_equal(full["success"], es["success"])
    assert np.array_equal(full["first_iter"], es["first_iter"])


def test_active_mask_and_restart_skipping_preserve_or():
    """DV13 (i)-(ii): attacking only active images and skipping already-successful
    images in later restarts gives the same OR-over-restarts success."""
    m = _Tiny().eval()
    x, y, idx = _data(30)
    corr = np.zeros(30, dtype=bool)
    corr[::2] = True
    plain = np.zeros(30, dtype=bool)
    for r in range(3):
        plain |= EV.pgd_run(m, x, y, idx, "train", "s4a", "ce", 4, 0.1, r, None, device="cpu")["success"]
    skip = np.zeros(30, dtype=bool)
    for r in range(3):
        res = EV.pgd_run(m, x, y, idx, "train", "s4a", "ce", 4, 0.1, r, None, device="cpu", active=corr & ~skip)
        assert not res["success"][~(corr & ~skip)].any()
        skip |= res["success"]
    assert np.array_equal(skip, plain & corr)