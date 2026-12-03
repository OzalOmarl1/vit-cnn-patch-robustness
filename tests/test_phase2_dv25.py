"""DV25: Phase 2 R grid {1, 3} and npz cache reuse after a compatible re-freeze."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("phase2", ROOT / "scripts" / "phase2.py")
P2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P2)


def test_r_grid_is_dv25():
    assert P2.R_SEQ == [1, 3]           # fallback (no plateau) = last element = 3
    assert P2.K_SEQ == [100, 200, 400, 800, 1000] and P2.STEP_PT == 0.5   # unchanged


def test_cache_commit_reuses_first_compatible_commit():
    first = "70505bc8d635" + "0" * 28
    assert P2.cache_commit({"commit": first}) == first
    rec = {"commit": "b" * 40, "compatible_commits": [first]}
    assert P2.cache_commit(rec) == first
    rec2 = {"commit": "c" * 40, "compatible_commits": [first, "b" * 40]}
    assert P2.cache_commit(rec2) == first


def test_non_compatible_refreeze_starts_new_cache():
    assert P2.cache_commit({"commit": "d" * 40, "compatible_commits": []}) == "d" * 40
