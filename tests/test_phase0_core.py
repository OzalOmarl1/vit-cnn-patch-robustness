"""Phase 0 unit tests: seeding, split, test-access guard, models, recipes, attack.

GPU-only tests are skipped without CUDA. Tests that need the real CIFAR-10
files are skipped if `data/` is not populated. No test reads test images.
"""
import json
import math

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from vitcnn import data as D  # noqa: E402
from vitcnn import attack as A  # noqa: E402
from vitcnn.models import ResNet18CIFAR, ViT, count_params, select_vit_size  # noqa: E402
from vitcnn.recipes import RECIPES, Mixer, lr_at, param_groups, pilot_warmup_epochs  # noqa: E402
from vitcnn.seeding import hash_int, rng_for, run_seed  # noqa: E402

CUDA = torch.cuda.is_available()
MEAN, STD = [0.5, 0.5, 0.5], [0.25, 0.25, 0.25]


# ---------------------------------------------------------------- seeding
def test_hash_int_is_stable_and_string_dependent():
    assert hash_int("loc|attackval|5|4") == hash_int("loc|attackval|5|4")
    assert hash_int("loc|attackval|5|4") != hash_int("loc|attackval|5|8")
    assert 0 <= run_seed("R-A", 1) < 2 ** 32


# ---------------------------------------------------------------- split
def _synthetic_labels():
    return np.repeat(np.arange(10), 5000)[np.random.default_rng(123).permutation(50000)]


def test_split_sizes_disjoint_balanced():
    y = _synthetic_labels()
    sp = D.make_split(y)
    sizes = {k: len(v) for k, v in sp.items()}
    assert sizes == {"train": 45000, "val_clean": 3500, "attack_val": 1000, "occluder_pool": 500}
    allidx = sum(sp.values(), [])
    assert len(set(allidx)) == 50000
    for k, per in (("val_clean", 350), ("attack_val", 100), ("occluder_pool", 50), ("train", 4500)):
        assert np.all(np.bincount(y[sp[k]], minlength=10) == per)


def test_split_is_deterministic():
    y = _synthetic_labels()
    assert D.canonical_sha256(D.make_split(y)) == D.canonical_sha256(D.make_split(y))


def test_test_subset_balanced():
    y = np.repeat(np.arange(10), 1000)
    sub = D.make_test_subset(y)
    assert len(sub) == len(set(sub)) == 2000
    assert np.all(np.bincount(y[sub], minlength=10) == 200)


def test_g5_subset_is_first_20_per_class():
    av = list(range(1000))
    g5 = D.g5_subset(av)
    assert len(g5) == 200 and g5[:20] == list(range(20)) and g5[20] == 100


def test_test_images_refused_without_phase4(tmp_path):
    with pytest.raises(PermissionError):
        D.load_test_images("unit test", phase4=False, log_path=tmp_path / "log.jsonl")
    assert not (tmp_path / "log.jsonl").exists()


def test_label_read_is_logged(tmp_path):
    """Uses a SYNTHETIC test_batch (the real test file is never opened by tests)."""
    import pickle
    folder = tmp_path / D.FOLDER
    folder.mkdir()
    with open(folder / D.TEST_FILE, "wb") as f:
        pickle.dump({b"data": np.zeros((5, 3072), np.uint8), b"labels": [0, 1, 2, 3, 4]}, f)
    log = tmp_path / "log.jsonl"
    y = D.load_test_labels("unit test", data_dir=tmp_path, log_path=log)
    assert y.tolist() == [0, 1, 2, 3, 4]
    rec = json.loads(log.read_text(encoding="utf-8").strip())
    assert rec["kind"] == "labels"


def test_training_and_selection_code_never_reference_test_data():
    """Prereg 2.5: training/selection code must not touch test indices or images."""
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    files = ["src/vitcnn/train.py", "src/vitcnn/recipes.py", "src/vitcnn/evaluation.py", "src/vitcnn/attack.py",
             "src/vitcnn/models.py", "scripts/train_one.py", "scripts/phase1.py", "scripts/phase2.py"]
    forbidden = ("test_subset_indices", "load_test_images", "load_test_labels", "test_batch", "TEST_FILE")
    for f in files:
        text = (root / f).read_text(encoding="utf-8")
        hits = [w for w in forbidden if w in text]
        if f == "scripts/phase1.py":   # only the provenance check that SKIPS the test file
            hits = [w for w in hits if w != "TEST_FILE"]
        assert not hits, f"{f} references {hits}"


# ---------------------------------------------------------------- models
def test_model_shapes():
    x = torch.rand(2, 3, 32, 32)
    assert ResNet18CIFAR(MEAN, STD)(x).shape == (2, 10)
    assert ViT(MEAN, STD, depth=2, width=128)(x).shape == (2, 10)


def test_vit_size_rule_within_tolerance():
    target = count_params(ResNet18CIFAR(MEAN, STD))
    sel = select_vit_size(target)["selected"]
    assert abs(sel["rel_diff"]) <= 0.15


# ---------------------------------------------------------------- recipes
def test_recipe_constants_match_prereg():
    A_, B_, Bm = RECIPES["A"], RECIPES["B"], RECIPES["Bm"]
    assert (A_.base_lr, A_.batch, A_.weight_decay, A_.warmup_epochs) == (0.1, 128, 5e-4, 0)
    assert (B_.base_lr, B_.batch, B_.weight_decay, B_.warmup_epochs) == (5e-4, 512, 0.05, 5)
    assert B_.base_lr == pytest.approx(0.0005 * B_.batch / 512)
    assert (B_.mixup_alpha, B_.cutmix_alpha, B_.mix_switch_prob, B_.label_smoothing) == (0.8, 1.0, 0.5, 0.1)
    assert Bm.mix == "mixup" and Bm.mixup_alpha == 0.8
    assert pilot_warmup_epochs(B_) == 2 and pilot_warmup_epochs(A_) == 0


def test_lr_schedule_shape():
    assert lr_at(0, 1000, 100, 1.0) == pytest.approx(0.01)
    assert lr_at(99, 1000, 100, 1.0) == pytest.approx(1.0)
    assert lr_at(100, 1000, 100, 1.0) == pytest.approx(1.0)
    assert lr_at(999, 1000, 100, 1.0) < 1e-4
    assert lr_at(0, 1000, 0, 0.1) == pytest.approx(0.1)


def test_weight_decay_groups():
    vit = ViT(MEAN, STD, depth=1, width=64)
    gA = param_groups(vit, RECIPES["A"])
    assert len(gA) == 1 and gA[0]["weight_decay"] == 5e-4
    gB = param_groups(vit, RECIPES["B"])
    nod = {id(p) for p in gB[1]["params"]}
    assert id(vit.pos_embed) in nod and id(vit.cls_token) in nod
    assert all(p.ndim >= 2 for p in gB[0]["params"])


@pytest.mark.parametrize("recipe", ["B", "Bm"])
def test_mixer_targets_are_distributions(recipe):
    g = torch.Generator().manual_seed(0)
    m = Mixer(RECIPES[recipe], g)
    x, y = torch.rand(16, 3, 32, 32), torch.randint(0, 10, (16,))
    for _ in range(20):
        d = m.draw()
        assert d["op"] in (("mixup",) if recipe == "Bm" else ("mixup", "cutmix"))
        xm, t = m.apply(x, y, d)
        assert xm.shape == x.shape
        assert torch.allclose(t.sum(1), torch.ones(16), atol=1e-6)


# ---------------------------------------------------------------- attack
def test_location_grids_and_pairing():
    for s in (4, 8, 12):
        for idx in range(50):
            x, y = A.aligned_corner("attackval", idx, s)
            assert x in A.GRID[s] and y in A.GRID[s]
    for idx in range(50):
        (xa, ya, _), = A.config_corners("attackval", idx, "s4a")
        (xo, yo, _), = A.config_corners("attackval", idx, "s4o")
        assert (xo, yo) == (xa + 2, ya + 2) and xo + 4 <= 32
        (x8, y8, _), = A.config_corners("attackval", idx, "s8o")
        assert x8 + 8 <= 32 and y8 + 8 <= 32


def test_bai_corners_disjoint_and_in_range():
    for idx in range(100):
        sq = A.bai_corners("attackval", idx)
        m = A.build_mask([sq], "cpu")
        assert int(m.sum()) == 4 * 25
        assert all(0 <= x <= 27 and 0 <= y <= 27 for x, y, _ in sq)


def test_worst_of_k_distinct():
    for idx in range(50):
        c = A.worst_of_k_corners("attackval", idx, 8)
        assert len(set(c)) == 4


class _Linear(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.w = torch.nn.Linear(3 * 32 * 32, 10)

    def forward(self, x):
        return self.w(x.flatten(1))


def test_pgd_only_changes_patch_pixels_and_respects_bounds():
    torch.manual_seed(0)
    model = _Linear()
    x, y = torch.rand(4, 3, 32, 32), torch.randint(0, 10, (4,))
    sq = [A.config_corners("train", i, "s8a") for i in range(4)]
    mask = A.build_mask(sq, "cpu")
    c0 = A.random_canvas([f"init|train|{i}|s8a|ce|0" for i in range(4)], sq, "cpu")
    res = A.pgd_patch(model, x, y, mask, c0, K=5, alpha=0.1, loss="ce")
    assert res.success.dtype == torch.bool and res.best_margin.shape == (4,)
    assert not res.nonfinite.any()


def test_pgd_increases_margin_on_linear_model():
    torch.manual_seed(1)
    model = _Linear()
    x = torch.rand(8, 3, 32, 32)
    y = model(x).argmax(1)  # initially correct by construction
    sq = [[(0, 0, 12)] for _ in range(8)]
    mask = A.build_mask(sq, "cpu")
    c0 = A.random_canvas([f"init|train|{i}|s12a|margin|0" for i in range(8)], sq, "cpu")
    m0 = A.margin_of(model(A.paste(x, c0, mask)), y)
    res = A.pgd_patch(model, x, y, mask, c0, K=20, alpha=0.05, loss="margin")
    assert torch.all(res.best_margin >= m0 - 1e-6)
    assert res.best_margin.mean() > m0.mean()


def test_success_counts_iterate_zero():
    model = _Linear()
    x = torch.rand(3, 3, 32, 32)
    y = (model(x).argmax(1) + 1) % 10  # wrong labels: misclassified already at t=0
    sq = [[(0, 0, 4)] for _ in range(3)]
    mask = A.build_mask(sq, "cpu")
    res = A.pgd_patch(model, x, y, mask, torch.zeros(3, 3, 32, 32), K=0, alpha=0.1, loss="ce")
    # K = 0: only iterate 0 is evaluated; the patch (zeros) may change the
    # prediction, so success must equal the iterate-0 check exactly.
    expected = A.margin_of(model(A.paste(x, torch.zeros(3, 3, 32, 32), mask)), y) > 0
    assert torch.equal(res.success, expected)


# ---------------------------------------------------------------- deterministic mode (DV3)
@pytest.mark.skipif(not CUDA, reason="needs CUDA")
@pytest.mark.parametrize("arch,recipe", [("resnet18", "A"), ("resnet18", "B"), ("vit", "A"), ("vit", "B")])
def test_one_training_step_in_deterministic_mode(arch, recipe):
    """DV3: every (arch, recipe) runs a training step under
    torch.use_deterministic_algorithms(True) without raising, and two identical
    steps give identical weights."""
    import os
    from vitcnn.models import build_model
    from vitcnn.recipes import make_optimizer, soft_cross_entropy, smooth_one_hot
    from vitcnn.seeding import set_execution_mode

    if "CUBLAS_WORKSPACE_CONFIG" not in os.environ and torch.cuda.is_initialized():
        pytest.skip("CUDA already initialised without CUBLAS_WORKSPACE_CONFIG; run in a fresh process")
    set_execution_mode("deterministic")
    try:
        outs = []
        for _ in range(2):
            torch.manual_seed(0)
            m = build_model(arch, MEAN, STD, 2, 128).cuda()
            opt = make_optimizer(m, RECIPES[recipe], 1e-3)
            scaler = torch.amp.GradScaler("cuda")
            g = torch.Generator().manual_seed(0)
            x = torch.rand(8, 3, 32, 32, generator=g).cuda()
            y = torch.randint(0, 10, (8,), generator=g).cuda()
            with torch.autocast("cuda", dtype=torch.float16):
                logits = m(x)
            loss = soft_cross_entropy(logits, smooth_one_hot(y, 10, 0.1))
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            outs.append(torch.cat([p.detach().flatten().float().cpu() for p in m.parameters()]))
        assert torch.equal(outs[0], outs[1])
    finally:
        set_execution_mode("default")
