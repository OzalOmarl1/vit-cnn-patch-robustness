"""Unit tests for the Phase 1 LR selection rule (prereg 2.4, DV9)."""
from phase1 import choose_lr


def _never(m):
    raise AssertionError("extension should not be evaluated")


def test_tie_tolerance_prefers_1x():
    assert choose_lr({0.5: 80.0, 1.0: 79.6, 2.0: 70.0}, _never)[0] == 1.0


def test_interior_best_is_1x():
    assert choose_lr({0.5: 70.0, 1.0: 80.0, 2.0: 75.0}, _never)[0] == 1.0


def test_edge_extension_kept_if_not_better():
    sel, _ = choose_lr({0.5: 82.0, 1.0: 80.0, 2.0: 70.0}, lambda m: 81.0)
    assert sel == 0.5


def test_edge_extension_selected_if_better():
    calls = []
    sel, _ = choose_lr({0.5: 70.0, 1.0: 75.0, 2.0: 80.0}, lambda m: calls.append(m) or 81.0)
    assert sel == 4.0 and calls == [4.0]


def test_nan_1x_uses_best_valid_without_extension():
    sel, _ = choose_lr({0.5: 70.0, 1.0: None, 2.0: 72.0}, _never)
    assert sel == 2.0


def test_all_nan_tries_quarter_then_stop():
    assert choose_lr({0.5: None, 1.0: None, 2.0: None}, lambda m: None)[0] is None
    assert choose_lr({0.5: None, 1.0: None, 2.0: None}, lambda m: 60.0)[0] == 0.25
