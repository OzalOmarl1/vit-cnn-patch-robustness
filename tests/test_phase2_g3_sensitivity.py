import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

import phase2_g3_sensitivity as G  # noqa: E402


def test_contrasts_match_prereg_definitions():
    a = {"R-A": 40.0, "R-B": 20.0, "V-A": 70.0, "V-B": 40.0, "R-Bm": 22.0, "V-Bm": 50.0}
    c = G.contrasts(a)
    assert c["d_arch"] == 0.5 * ((70 - 40) + (40 - 20)) == 25.0
    assert c["d_rec"] == 0.5 * ((20 - 40) + (40 - 70)) == -25.0
    assert c["d_int"] == (40 - 20) - (70 - 40) == -10.0
    assert c["d_cm"] == 0.5 * ((22 - 20) + (50 - 40)) == 6.0


def test_d_align():
    al = {"V-A": 70.0, "V-B": 40.0, "R-A": 42.0, "R-B": 18.0}
    sh = {"V-A": 74.0, "V-B": 50.0, "R-A": 44.0, "R-B": 17.0}
    assert G.d_align(al, sh) == 0.5 * (((70 - 74) - (42 - 44)) + ((40 - 50) - (18 - 17)))
