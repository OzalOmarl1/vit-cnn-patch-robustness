"""Tests for the X re-audit fixes of 2026-11-28 (N3 lineage, N4 X1 rec label, N6 budget binding, N7)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from vitcnn import x_common as XC  # noqa: E402


def test_freeze_lineage_and_artefact_commit():
    assert XC.freeze_lineage({"commit": "c3"}) == ["c3"]
    rec = {"commit": "c3", "compatible_commits": ["c1", "c2"]}
    assert XC.freeze_lineage(rec) == ["c1", "c2", "c3"]
    assert XC.artefact_commit(rec) == "c1"
    assert XC.artefact_commit({"commit": "c3", "compatible_commits": []}) == "c3"


def _budget(res, sha="h1", decision="run X8"):
    (res / "planning").mkdir(parents=True, exist_ok=True)
    (res / "planning" / "x_budget.json").write_text(json.dumps(
        {"step4_decision": decision, "x_budget_py_sha256": sha}), encoding="utf-8")


def test_point_of_no_return(tmp_path):
    (tmp_path / "x8").mkdir()
    (tmp_path / "x8" / "dropped.json").write_text("{}", encoding="utf-8")
    assert XC.is_dropped("x8", tmp_path) is True
    (tmp_path / "x8" / "attackval").mkdir()
    (tmp_path / "x8" / "attackval" / "f").write_text("x", encoding="utf-8")
    with pytest.raises(SystemExit):
        XC.is_dropped("x8", tmp_path)


def test_step_gate_budget_must_match_frozen_script(tmp_path, monkeypatch):
    _budget(tmp_path, sha="h1")
    (tmp_path / f"code_freeze_{XC.X_FREEZE_NAME}.json").write_text(
        json.dumps({"files": {"scripts/x_budget.py": "h2"}}), encoding="utf-8")
    import vitcnn.provenance as PV

    class _R:
        returncode = 0
    monkeypatch.setattr(PV, "_git", lambda *a: _R())
    with pytest.raises(SystemExit, match="frozen scripts/x_budget.py"):
        XC.step_gate("x1", 5, tmp_path, check_git=True)
    _budget(tmp_path, sha="h2")
    XC.step_gate("x1", 5, tmp_path, check_git=True)   # matches: no error


def test_x1_rec_label_is_directional():
    import inspect
    import x_analysis_lib as L
    assert "rec_sign" in inspect.signature(L.contrasts_at).parameters
    src = inspect.getsource(L.analyse)
    assert 'rec_sign = -1 if study == "x1" else None' in src


def test_x_alpha_out_of_x_freeze():
    import x_freeze as F
    assert "scripts/phase2_xalpha.py" not in F.X_FILES
