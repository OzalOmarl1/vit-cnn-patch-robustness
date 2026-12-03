import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import phase4_report_layer as L  # noqa: E402


def _a():
    pc = {f"{nm}|{c}|{k}": {"p_two_sided": 0.01} for nm in ("arch", "rec", "int")
          for c in ("s4a", "s4o") for k in ("best", "ce")}
    return {"c_star": 4, "secondary": {"H4": {"p_two_sided": 0.02}, "H5": {"p_two_sided": 0.03},
                                       "per_config": pc, "gu_style_FR": {"V-B vs R-B": {"p_two_sided": 0.5}},
                                       "noise_control_opt_minus_noise": {"R-A|s4a": {"p_two_sided": 1e-9}}}}


def test_split_families_drops_primary_and_noise():
    dv8, noise, primary = L.split_families(_a())
    assert primary == ["per_config|arch|s4a|best", "per_config|rec|s4a|best", "per_config|int|s4a|best"]
    assert not set(primary) & set(dv8)
    assert "per_config|arch|s4a|ce" in dv8 and "per_config|arch|s4o|best" in dv8
    assert len(dv8) == 2 + 12 - 3 + 1
    assert list(noise) == ["noise|R-A|s4a"] and not any(k.startswith("noise") for k in dv8)


def test_p_text():
    assert L.p_text(1.3e-8) == "< 1e-6"
    assert L.p_text(0.0199) == "0.02"
