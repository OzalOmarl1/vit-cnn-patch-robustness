import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import phase4_fulltest_clean as F  # noqa: E402


def test_max_pairwise():
    m = {"R-A": 95.0, "R-B": 96.0, "V-A": 80.5, "V-B": 90.0}
    assert abs(F.max_pairwise(m, ["R-A", "R-B", "V-A", "V-B"]) - 15.5) < 1e-12
    assert abs(F.max_pairwise(m, ["R-A", "R-B"]) - 1.0) < 1e-12


def test_families_cover_main_and_mix_cells():
    assert F.FAMILIES["H1/H2/H3"] == ["R-A", "R-B", "V-A", "V-B"]
    assert set(F.FAMILIES["H4"]) == {"R-B", "R-Bm", "V-B", "V-Bm"}
