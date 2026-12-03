"""Tests for scripts/make_model_cards.py (CPU only; reads recorded result files)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import make_model_cards as MC  # noqa: E402


def test_number_format():
    assert MC.num(11173962, 0, "tr") == "11.173.962"
    assert MC.num(11173962, 0, "en") == "11,173,962"
    assert MC.num(95.143, 2, "tr") == "95,14"
    assert MC.g(0.0005, "tr") == "0,0005" and MC.g(0.0005, "en") == "0.0005"


def test_label_sets_match():
    assert set(MC.T["tr"]) == set(MC.T["en"])
    assert len(MC.T["tr"]["cols"]) == len(MC.T["en"]["cols"])


def test_cards_cover_every_cifar10_model():
    runs = MC.runs_of("cifar10")
    if not runs:
        return
    text = MC.card("en")
    for rs in runs.values():
        for d in rs:
            assert f"`{d['config']['run_id']}`" in text
    assert "{" not in text.split("## CIFAR-10")[1].split("## ")[0].replace("{c}", "")
