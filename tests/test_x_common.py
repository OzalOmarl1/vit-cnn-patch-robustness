"""Exploratory X1/X8 shared helpers: training-loop binding, model loader, c* rule,
seeds, pair labels and the CIFAR-100 split functions (addendum v1 X1/X4, v2 X8.3)."""
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pytest

from vitcnn import x_common as XC
from vitcnn import x_data as XD

ROOT = Path(__file__).resolve().parents[1]


# ------------------------------------------------------------------ pure parts
def test_seeds_match_the_addendum_formula():
    s = XC.make_seeds("x1")
    d = hashlib.sha256("seed|x1|V-B|2".encode("utf-8")).digest()[:4]
    assert s["V-B"]["2"] == int.from_bytes(d, "big")
    assert sorted(s) == XC.X_CELLS and sorted(s["R-A"], key=int) == [str(i) for i in range(1, 21)]
    assert XC.make_seeds("x8")["R-A"]["1"] != s["R-A"]["1"]


def test_select_cstar_reproduces_the_phase2_selection():
    p = ROOT / "results" / "phase2" / "phase2_report.json"
    if not p.exists():
        pytest.skip("phase 2 report not present")
    rep = json.loads(p.read_text(encoding="utf-8"))
    cal = {tuple(k.split("|")): v for k, v in rep["calibrated_asr"].items()}
    cells = sorted({c for c, _ in cal})
    got = XC.select_cstar(cal, cells)
    assert got["c_star"] == rep["selection"]["c_star"]
    for k, v in rep["selection"]["sizes"].items():
        assert got["sizes"][int(k)]["n_out"] == v["n_out"]
        assert got["sizes"][int(k)]["mean"] == pytest.approx(v["mean"], abs=1e-9)


def test_select_cstar_rule_cases():
    cells = ["a", "b"]
    mk = lambda v4, v8, v12: {(c, cfg): v for c in cells for cfg, v in (("s4a", v4), ("s8a", v8), ("s12a", v12))}
    assert XC.select_cstar(mk(20, 50, 80), cells)["c_star"] == 12          # all in band -> largest
    assert XC.select_cstar(mk(20, 50, 95), cells)["c_star"] == 8
    assert XC.select_cstar(mk(8, 95, 99), cells)["c_star"] == 4             # tie on n_out -> mean closest to 50
    assert XC.select_cstar(mk(0, 100, 100), cells)["c_star"] == 12          # full tie (n_out, |mean-50|) -> largest size


def test_pair_labels():
    d = 3.0
    assert XC.pair_label([-1, 1], [-2, 2.5], d) == "both equivalent"
    assert XC.pair_label([1, 5], [0.5, 9], d) == "same direction"
    assert XC.pair_label([1, 5], [-9, -0.5], d) == "opposite direction"
    assert XC.pair_label([-1, 1], [4, 9], d) == "discordant"
    assert XC.pair_label([-5, 5], [4, 9], d) == "undetermined"


def test_split_pattern_on_synthetic_cifar100_labels():
    y = np.repeat(np.arange(100), 500)
    np.random.default_rng(5).shuffle(y)
    s = XD.make_split(y)
    assert {k: len(v) for k, v in s.items()} == {"train": 45000, "val_clean": 3500, "attack_val": 1000,
                                                 "occluder_pool": 500}
    allidx = sum(s.values(), [])
    assert len(set(allidx)) == 50000
    assert all((np.bincount(y[v], minlength=100) == n).all()
               for v, n in ((s["val_clean"], 35), (s["attack_val"], 10), (s["train"], 450)))
    assert XD.make_split(y) == s                                             # deterministic
    av = s["attack_val"]
    sub = XD.xt_iv_subset(av)
    assert len(sub) == 200 and sub[:2] == av[:2] and sub[2:4] == av[10:12]
    yt = np.repeat(np.arange(100), 100)
    t = XD.make_test_subset(yt)
    assert len(t) == 2000 and (np.bincount(yt[t], minlength=100) == 20).all()


def test_generic_split_equals_the_frozen_cifar10_split():
    from vitcnn import data as D
    y = np.repeat(np.arange(10), 5000)
    np.random.default_rng(9).shuffle(y)
    assert XD.make_split(y, 10, D.SPLIT_SIZES) == D.make_split(y)
    yt = np.repeat(np.arange(10), 1000)
    assert XD.make_test_subset(yt, 10, D.TEST_SUBSET_PER_CLASS) == D.make_test_subset(yt)
    av = list(range(1000))
    assert XD.xt_iv_subset(av, 10, 100, 20) == D.g5_subset(av)


def test_test_images_are_guarded(tmp_path):
    with pytest.raises(PermissionError):
        XD.load_test_images("unit test", data_dir=tmp_path, log_path=tmp_path / "log.jsonl")
    assert not (tmp_path / "log.jsonl").exists()


RULES = {   # pattern of test-data access -> the only files allowed to contain it
    "cifar100": (r"load_test_images|load_test_labels|\bTEST_FILE\b",
                 {"src/vitcnn/x_data.py", "scripts/x1_setup_data.py", "scripts/x1_eval_test.py"}),
    "svhn": (r"load_svhn_test|test_32x32|x8_test\.npz|\bTEST_NPZ\b",
             {"src/vitcnn/x8_data.py", "scripts/x8_convert_svhn.py", "scripts/x8_make_test_subset.py",
              "scripts/x8_eval_test.py"}),
}


@pytest.mark.parametrize("name", sorted(RULES))
def test_only_allowed_files_reference_the_test_loaders(name):
    """Addendum v1 X1 / v2 X8.1 (B5): per-study allow-lists for test images and labels."""
    pat, allowed = re.compile(RULES[name][0]), RULES[name][1]
    files = [p for g in ("x1_*.py", "x8_*.py", "x_*.py", "x0_*.py") for p in (ROOT / "scripts").glob(g)]
    files += [p for g in ("x_*.py", "x8_*.py") for p in (ROOT / "src" / "vitcnn").glob(g)]
    bad = sorted(p.relative_to(ROOT).as_posix() for p in files
                 if p.relative_to(ROOT).as_posix() not in allowed and pat.search(p.read_text(encoding="utf-8")))
    assert not bad, bad


# ------------------------------------------------------------------ training binding (GPU)
torch = pytest.importorskip("torch")
CUDA = torch.cuda.is_available()


def _data(n_classes, n=1024, seed=0):
    rng = np.random.default_rng(seed)
    return rng.integers(0, 256, (n, 32, 32, 3), dtype=np.uint8), rng.integers(0, n_classes, n)


def _run(T, tmp_path, run_id, x, y, **over):
    cfg = dict(run_id=run_id, arch="vit", recipe="B", seed=11, epochs=1, mode="deterministic", vit_depth=2,
               vit_width=128, mean=[0.5] * 3, std=[0.25] * 3, save_checkpoints=False)
    cfg.update(over)
    kw = dict(results_dir=tmp_path / "runs", ckpt_root=tmp_path / "ckpt", log=lambda m: None)
    return T.train_run(T.RunConfig(**cfg), x, y, x[:64], y[:64], **kw)


@pytest.mark.skipif(not CUDA, reason="needs CUDA")
def test_binding_with_main_settings_is_bit_identical(tmp_path, monkeypatch):
    import vitcnn.train as T
    from vitcnn.seeding import set_execution_mode
    monkeypatch.setattr(T, "RESULTS_DIR", tmp_path / "results")
    x, y = _data(10)
    try:
        a = _run(T, tmp_path, "plain", x, y)
        with XC.bound_training(num_classes=10, broken_acc=0.40):
            b = _run(T, tmp_path, "bound", x, y)
    finally:
        set_execution_mode("default")
    assert a["history"][0]["train_loss"] == b["history"][0]["train_loss"]
    wa = torch.load(tmp_path / "ckpt" / "plain" / "last.pt", map_location="cpu", weights_only=False)["model"]
    wb = torch.load(tmp_path / "ckpt" / "bound" / "last.pt", map_location="cpu", weights_only=False)["model"]
    assert all(torch.equal(wa[k], wb[k]) for k in wa)


@pytest.mark.skipif(not CUDA, reason="needs CUDA")
def test_binding_100_classes_and_restore(tmp_path, monkeypatch):
    import vitcnn.models as M
    import vitcnn.recipes as RC
    import vitcnn.train as T
    monkeypatch.setattr(T, "RESULTS_DIR", tmp_path / "results")
    x, y = _data(100)
    y[:2] = [0, 99]
    gen = torch.Generator().manual_seed(0)
    with pytest.raises(RuntimeError):     # frozen Mixer default (10 classes) cannot take label 99 (CPU check)
        RC.Mixer(RC.RECIPES["B"], gen).apply(torch.zeros(2, 3, 32, 32), torch.tensor([0, 99]), {"op": "none"})
    with XC.bound_training(num_classes=100, broken_acc=1.01):
        res = _run(T, tmp_path, "b100", x, y, mode="default", arch="resnet18", recipe="B", vit_depth=None,
                   vit_width=None)
    assert res["status"] == "broken"      # threshold rebinding is effective (acc < 101 %)
    w = torch.load(tmp_path / "ckpt" / "b100" / "last.pt", map_location="cpu", weights_only=False)["model"]
    assert w["fc.weight"].shape == (100, 512)
    assert T.build_model is M.build_model and T.Mixer is RC.Mixer and T.BROKEN_ACC == 0.40
    assert T.TrainTransform is RC.TrainTransform
    with pytest.raises(ValueError):
        with XC.bound_training(num_classes=100, broken_acc=0.1):
            raise ValueError("boom")
    assert T.build_model is M.build_model and T.Mixer is RC.Mixer and T.BROKEN_ACC == 0.40


def test_extra_parameters_of_the_100_class_heads():
    from vitcnn.models import count_params
    vit = json.loads((ROOT / "configs" / "models.json").read_text(encoding="utf-8"))["vit"]
    for arch, extra in (("resnet18", 46170), ("vit", 28890)):
        kw = dict(vit_depth=vit["depth"], vit_width=vit["width"]) if arch == "vit" else {}
        n10 = count_params(XC.build_model_n(arch, [0.] * 3, [1.] * 3, num_classes=10, **kw))
        n100 = count_params(XC.build_model_n(arch, [0.] * 3, [1.] * 3, num_classes=100, **kw))
        assert n100 - n10 == extra


def test_load_model_x_checks_hash_and_head(tmp_path, monkeypatch):
    from vitcnn.data import file_digest
    monkeypatch.setattr(XC, "RESULTS_DIR", tmp_path)
    monkeypatch.setattr(XC, "CHECKPOINT_DIR", tmp_path / "ckpt")
    m = XC.build_model_n("resnet18", [0.] * 3, [1.] * 3, num_classes=100)
    p = tmp_path / "ckpt" / "x1" / "r" / "ep001.pt"
    p.parent.mkdir(parents=True)
    torch.save({"model": m.state_dict(), "config": {"arch": "resnet18", "mean": [0.] * 3, "std": [1.] * 3}}, p)
    with pytest.raises(RuntimeError):
        XC.load_model_x("x1/r", 1, 100, device="cpu")                     # not registered
    (tmp_path / "checkpoint_hashes.json").write_text(json.dumps({"x1/r/ep001": file_digest(p, "sha256")}))
    assert XC.load_model_x("x1/r", 1, 100, device="cpu").fc.out_features == 100
    with pytest.raises(RuntimeError):
        XC.load_model_x("x1/r", 1, 10, device="cpu")                      # wrong class count
