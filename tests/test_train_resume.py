"""GPU smoke test of the training loop: interruption, resume, frozen checkpoints
and the hash registry, on 512 synthetic images in temporary directories."""
import json

import numpy as np
import pytest

torch = pytest.importorskip("torch")
if not torch.cuda.is_available():
    pytest.skip("needs CUDA", allow_module_level=True)

import vitcnn.train as T  # noqa: E402
from vitcnn.data import file_digest  # noqa: E402


def test_interrupt_resume_and_registry(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "RESULTS_DIR", tmp_path / "results")
    rng = np.random.default_rng(0)
    x = rng.integers(0, 256, (512, 32, 32, 3), dtype=np.uint8)
    y = rng.integers(0, 10, 512)
    cfg = dict(run_id="smoke/R-A", arch="resnet18", recipe="A", seed=1, epochs=4,
               mean=[0.5] * 3, std=[0.25] * 3)
    kw = dict(results_dir=tmp_path / "runs", ckpt_root=tmp_path / "ckpt", log=lambda m: None)
    part = T.train_run(T.RunConfig(**cfg, stop_after_epochs=2), x, y, x[:64], y[:64], **kw)
    assert part["status"] == "partial" and len(part["history"]) == 2
    (tmp_path / "runs" / "smoke" / "R-A.json").unlink()   # allow the resumed run to continue
    done = T.train_run(T.RunConfig(**cfg), x, y, x[:64], y[:64], **kw)
    assert len(done["history"]) == 4 and done["status"] in ("done", "broken")
    reg = json.loads((tmp_path / "results" / "checkpoint_hashes.json").read_text(encoding="utf-8"))
    assert sorted(reg) == [f"smoke/R-A/ep00{e}" for e in (1, 2, 3, 4)]
    for e in (1, 2, 3, 4):
        assert reg[f"smoke/R-A/ep00{e}"] == file_digest(tmp_path / "ckpt" / "smoke" / "R-A" / f"ep00{e}.pt", "sha256")
    assert not list((tmp_path / "ckpt").rglob("*.tmp"))
    assert done["wall_seconds"] > 0
    # LOW 6 / DV26: one segment per process, with freeze and environment fields
    segs = done["segments"]
    assert [(g["start_epoch"], g["end_epoch"]) for g in segs] == [(0, 2), (2, 4)]
    assert all(set(g["env"]) >= {"VITCNN_DUTY", "OMP_NUM_THREADS", "MKL_NUM_THREADS"} and g["utc_end"] for g in segs)


def test_resume_reproduces_uninterrupted_run_in_deterministic_mode(tmp_path, monkeypatch):
    from vitcnn.seeding import set_execution_mode
    monkeypatch.setattr(T, "RESULTS_DIR", tmp_path / "results")
    rng = np.random.default_rng(1)
    x = rng.integers(0, 256, (512, 32, 32, 3), dtype=np.uint8)
    y = rng.integers(0, 10, 512)
    base = dict(arch="vit", recipe="B", seed=7, epochs=3, mode="deterministic", vit_depth=2, vit_width=128,
                mean=[0.5] * 3, std=[0.25] * 3, save_checkpoints=False)
    kw = dict(results_dir=tmp_path / "runs", ckpt_root=tmp_path / "ckpt", log=lambda m: None)
    try:
        straight = T.train_run(T.RunConfig(run_id="a", **base), x, y, x[:64], y[:64], **kw)
        T.train_run(T.RunConfig(run_id="b", stop_after_epochs=1, **base), x, y, x[:64], y[:64], **kw)
        (tmp_path / "runs" / "b.json").unlink()
        resumed = T.train_run(T.RunConfig(run_id="b", **base), x, y, x[:64], y[:64], **kw)
    finally:
        set_execution_mode("default")
    assert [h["train_loss"] for h in straight["history"]] == [h["train_loss"] for h in resumed["history"]]
    wa = torch.load(tmp_path / "ckpt" / "a" / "last.pt", map_location="cpu", weights_only=False)["model"]
    wb = torch.load(tmp_path / "ckpt" / "b" / "last.pt", map_location="cpu", weights_only=False)["model"]
    assert all(torch.equal(wa[k], wb[k]) for k in wa)

def test_cached_run_with_different_config_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "RESULTS_DIR", tmp_path / "results")
    rng = np.random.default_rng(2)
    x = rng.integers(0, 256, (256, 32, 32, 3), dtype=np.uint8)
    y = rng.integers(0, 10, 256)
    base = dict(run_id="c", arch="resnet18", recipe="A", seed=3, epochs=1, mean=[0.5] * 3, std=[0.25] * 3,
                save_checkpoints=False)
    kw = dict(results_dir=tmp_path / "runs", ckpt_root=tmp_path / "ckpt", log=lambda m: None)
    T.train_run(T.RunConfig(**base), x, y, x[:32], y[:32], **kw)
    with pytest.raises(RuntimeError):
        T.train_run(T.RunConfig(**{**base, "lr_mult": 2.0}), x, y, x[:32], y[:32], **kw)


def test_missing_last_with_registered_checkpoints_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "RESULTS_DIR", tmp_path / "results")
    rng = np.random.default_rng(3)
    x = rng.integers(0, 256, (256, 32, 32, 3), dtype=np.uint8)
    y = rng.integers(0, 10, 256)
    base = dict(run_id="m", arch="resnet18", recipe="A", seed=4, epochs=2, mean=[0.5] * 3, std=[0.25] * 3)
    kw = dict(results_dir=tmp_path / "runs", ckpt_root=tmp_path / "ckpt", log=lambda m: None)
    T.train_run(T.RunConfig(**base, stop_after_epochs=1), x, y, x[:32], y[:32], **kw)
    (tmp_path / "ckpt" / "m" / "last.pt").unlink()
    (tmp_path / "runs" / "m.json").unlink()
    with pytest.raises(RuntimeError):
        T.train_run(T.RunConfig(**base), x, y, x[:32], y[:32], **kw)