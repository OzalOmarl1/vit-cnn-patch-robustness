"""Phase 2 audit finding 3: at EVERY iterate the attacked input keeps out-of-mask pixels
unchanged and all values in [0, 1] (prereg 4.2-4.3; STOP checklist items (b), (c)).
CPU only; tests the frozen attack code without changing it."""
import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from vitcnn import attack as A  # noqa: E402


class _Recorder(torch.nn.Module):
    """Linear classifier that stores every input it sees."""

    def __init__(self):
        super().__init__()
        self.w = torch.nn.Linear(3 * 32 * 32, 10)
        self.seen = []

    def forward(self, x):
        self.seen.append(x.detach().clone())
        return self.w(x.flatten(1))


def _check(config_squares, loss, early_stop):
    torch.manual_seed(3)
    model = _Recorder()
    n = len(config_squares)
    x = torch.rand(n, 3, 32, 32)
    y = torch.randint(0, 10, (n,))
    mask = A.build_mask(config_squares, "cpu")
    c0 = A.random_canvas([f"init|train|{i}|t|{loss}|0" for i in range(n)], config_squares, "cpu")
    A.pgd_patch(model, x, y, mask, c0, K=12, alpha=0.2, loss=loss, early_stop=early_stop)
    assert len(model.seen) >= 2
    for inp in model.seen:
        assert inp.min() >= 0.0 and inp.max() <= 1.0
        if inp.shape[0] == n:          # full batch: compare with the clean images directly
            out = (1 - mask).bool().expand_as(inp)
            assert torch.equal(inp[out], x[out])
    # the patch region does change during the attack
    first, last = model.seen[0], model.seen[-1]
    if last.shape[0] == n:
        inside = mask.bool().expand_as(first)
        assert not torch.equal(first[inside], last[inside])


def test_single_patch_bounds_and_mask_every_iterate():
    for cfg in ("s4a", "s4o", "s8a", "s12a"):
        sq = [A.config_corners("train", i, cfg) for i in range(5)]
        _check(sq, "ce", early_stop=False)
        _check(sq, "margin", early_stop=False)


def test_bai_patches_bounds_and_mask_every_iterate():
    sq = [A.bai_corners("train", i) for i in range(4)]
    _check(sq, "margin", early_stop=False)
