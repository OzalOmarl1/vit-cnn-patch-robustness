"""X8 (SVHN) unit tests required by addendum v2 (X8.1-X8.3, X8.6, X8-Y)."""
import functools
import sys
from pathlib import Path

import numpy as np
import pytest

torch = pytest.importorskip("torch")
CUDA = torch.cuda.is_available()

from vitcnn import recipes as RC  # noqa: E402
from vitcnn import x8_data as XD  # noqa: E402
from vitcnn import x_common as XC  # noqa: E402
from vitcnn.x_study import STUDIES  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def test_download_constants_equal_torchvision():
    import x8_convert_svhn as CV
    from torchvision.datasets import SVHN
    for split in ("train", "test"):
        assert list(CV.FILES[split]) == SVHN.split_list[split]
    assert "extra" not in CV.FILES


def _img(seed):
    g = np.random.default_rng(seed)
    return torch.from_numpy(g.integers(0, 256, (3, 32, 32), dtype=np.uint8))


@pytest.mark.parametrize("ra", [False, True])
def test_noflip_with_flip_true_equals_frozen_transform(ra):
    frozen, ours = RC.TrainTransform(ra), XD.TrainTransformNoFlip(ra, flip=True)
    for s in range(40):
        img = _img(s)
        torch.manual_seed(s)
        a = frozen(img)
        st_a = torch.get_rng_state()
        torch.manual_seed(s)
        b = ours(img)
        assert torch.equal(a, b) and torch.equal(st_a, torch.get_rng_state())


@pytest.mark.parametrize("ra", [False, True])
def test_noflip_keeps_the_random_stream_and_never_flips(ra):
    frozen, ours = RC.TrainTransform(ra), XD.TrainTransformNoFlip(ra, flip=False)
    n_noflip = 0
    for s in range(60):
        img = _img(s)
        torch.manual_seed(s)
        torch.randint(0, 9, (2,))
        drew_flip = bool(torch.rand(()) < 0.5)          # the frozen chain's flip decision for this seed
        torch.manual_seed(s)
        a = frozen(img)
        st_a = torch.get_rng_state()
        torch.manual_seed(s)
        b = ours(img)
        assert torch.equal(st_a, torch.get_rng_state())   # same random stream after every call
        if not drew_flip:
            n_noflip += 1
            assert torch.equal(a, b)                      # identical where the frozen chain did not flip
    assert 10 < n_noflip < 50


def test_binding_kwargs_for_x8():
    import x_train_one as TO
    kw = TO.binding_kwargs(STUDIES["x8"])
    assert kw["num_classes"] == 10 and kw["broken_acc"] == 0.40
    assert kw["transform_cls"].func is XD.TrainTransformNoFlip and kw["transform_cls"].keywords == {"flip": False}
    assert "transform_cls" not in TO.binding_kwargs(STUDIES["x1"])


def _data(n=1024, seed=0):
    rng = np.random.default_rng(seed)
    return rng.integers(0, 256, (n, 32, 32, 3), dtype=np.uint8), rng.integers(0, 10, n)


def _run(T, tmp_path, run_id, x, y):
    cfg = dict(run_id=run_id, arch="vit", recipe="B", seed=13, epochs=1, mode="deterministic", vit_depth=2,
               vit_width=128, mean=[0.5] * 3, std=[0.25] * 3, save_checkpoints=False)
    kw = dict(results_dir=tmp_path / "runs", ckpt_root=tmp_path / "ckpt", log=lambda m: None)
    return T.train_run(T.RunConfig(**cfg), x, y, x[:64], y[:64], **kw)


@pytest.mark.skipif(not CUDA, reason="needs CUDA")
def test_rebinding_mechanism_itself_is_neutral(tmp_path, monkeypatch):
    """X8.3 test (i): on a small CIFAR-10 training subset, flip=True rebinding is bit-identical
    to the unbound call after 1 epoch (loss and weights)."""
    import json
    import vitcnn.train as T
    from vitcnn import data as D
    from vitcnn.seeding import set_execution_mode
    monkeypatch.setattr(T, "RESULTS_DIR", tmp_path / "results")
    if not (D.DATA_DIR / D.FOLDER / "data_batch_1").exists():
        pytest.skip("CIFAR-10 training data not present")
    split = json.loads((ROOT / "configs" / "split_indices.json").read_text(encoding="utf-8"))
    xa, ya = D.load_train()
    sel = split["train"][:1024]
    x, y = xa[sel], ya[sel]
    try:
        a = _run(T, tmp_path, "plain", x, y)
        with XC.bound_training(10, 0.40, functools.partial(XD.TrainTransformNoFlip, flip=True)):
            b = _run(T, tmp_path, "bound", x, y)
    finally:
        set_execution_mode("default")
    assert a["history"][0]["train_loss"] == b["history"][0]["train_loss"]
    wa = torch.load(tmp_path / "ckpt" / "plain" / "last.pt", map_location="cpu", weights_only=False)["model"]
    wb = torch.load(tmp_path / "ckpt" / "bound" / "last.pt", map_location="cpu", weights_only=False)["model"]
    assert all(torch.equal(wa[k], wb[k]) for k in wa)


@pytest.mark.skipif(not CUDA, reason="needs CUDA")
def test_spy_no_image_is_flipped_and_binding_is_restored(tmp_path, monkeypatch):
    """X8.3 tests (ii) and (iii)."""
    import vitcnn.train as T
    monkeypatch.setattr(T, "RESULTS_DIR", tmp_path / "results")
    calls = {"n": 0}

    class Spy(XD.TrainTransformNoFlip):
        def __call__(self, img):
            calls["n"] += 1
            return super().__call__(img)

    orig_flip = torch.Tensor.flip

    def no_flip(self, *a, **k):
        raise AssertionError("an image was flipped")
    monkeypatch.setattr(torch.Tensor, "flip", no_flip)
    try:
        with XC.bound_training(10, 0.40, functools.partial(Spy, flip=False)) as TT:
            assert TT.TrainTransform.func is Spy
            x, y = _data(seed=1)
            cfg = dict(run_id="spy", arch="resnet18", recipe="B", seed=5, epochs=1, mean=[0.5] * 3,
                       std=[0.25] * 3, save_checkpoints=False)
            TT.train_run(TT.RunConfig(**cfg), x, y, x[:64], y[:64], results_dir=tmp_path / "runs",
                         ckpt_root=tmp_path / "ckpt", log=lambda m: None)
    finally:
        monkeypatch.setattr(torch.Tensor, "flip", orig_flip)
    assert calls["n"] == 1024                  # every training image went through the no-flip transform
    assert T.TrainTransform is RC.TrainTransform


def _svhn_like_labels(seed=0):
    counts = [4948, 13861, 10585, 8497, 7458, 6882, 5727, 5595, 5045, 4659]   # roughly SVHN-shaped, synthetic
    y = np.concatenate([np.full(n, c) for c, n in enumerate(counts)])
    np.random.default_rng(seed).shuffle(y)
    return y


def test_x8_split_rules():
    y = _svhn_like_labels()
    s = XD.make_split(y)
    assert {k: len(v) for k, v in s.items()} == {"train": 45000, "val_clean": 3500, "attack_val": 1000,
                                                 "occluder_pool": 500}
    assert s["train"] == sorted(s["train"])
    assert len(set(sum(s.values(), []))) == 50000
    assert (np.bincount(y[s["val_clean"]], minlength=10) == 350).all()
    assert np.bincount(y[s["train"]], minlength=10).min() >= 500
    assert XD.make_split(y) == s
    sub = XD.xt_iv_subset(s["attack_val"])
    assert len(sub) == 200 and sub[:20] == s["attack_val"][:20] and sub[20:40] == s["attack_val"][100:120]
    yt = _svhn_like_labels(1)[:26032]
    t = XD.make_test_subset(yt)
    assert len(t) == 1000 and (np.bincount(yt[t], minlength=10) == 100).all()


def test_x8_split_guards():
    y = np.repeat(np.arange(10), 4900)          # pool 44,000 < 45,000
    with pytest.raises(RuntimeError):
        XD.make_split(y)
    with pytest.raises(RuntimeError):
        XD.make_test_subset(np.repeat(np.arange(10), 99))


def test_svhn_test_images_are_guarded(tmp_path):
    with pytest.raises(PermissionError):
        XD.load_svhn_test_images("unit test", data_dir=tmp_path, log_path=tmp_path / "log.jsonl")
    assert not (tmp_path / "log.jsonl").exists()


def test_sign_pair_and_sentence_rules():
    import x_analysis_lib as XA
    assert XA.sign_pair([0.1, 1], [0.5, 2]) == "same sign"
    assert XA.sign_pair([0.1, 1], [-2, -0.5]) == "opposite sign"
    assert XA.sign_pair([-0.1, 1], [0.5, 2]) == "undetermined"
    same = {nm: {"pair_label": "same direction"} for nm in ("arch", "rec", "int")}
    other = {**same, "int": {"pair_label": "undetermined"}}
    e3 = XA.sentence_eligibility(same, other)
    assert e3 == {"arch": "three datasets", "rec": "three datasets", "int": None}
    e2 = XA.sentence_eligibility(other, None)
    assert e2 == {"arch": "two datasets (CIFAR-10, SVHN)", "rec": "two datasets (CIFAR-10, SVHN)", "int": None}


def test_x8_files_and_freeze_lists():
    st = STUDIES["x8"]
    assert st.split_file not in st.train_files() and st.test_subset_file not in st.eval_files()
    assert "configs/seeds_x.json" in st.train_files()
    for f in st.train_files() + st.eval_files() + ["scripts/x8_convert_svhn.py", "scripts/x8_make_test_subset.py"]:
        assert (ROOT / f).exists(), f
