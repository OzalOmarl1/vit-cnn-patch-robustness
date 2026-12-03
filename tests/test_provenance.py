"""Code-freeze record and verification (prereg 2.3, DV7)."""
import pytest

from vitcnn import provenance as P


def test_freeze_record_refuses_changes_without_deviation(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "RESULTS_DIR", tmp_path)
    files = ["configs/models.json"]
    rec = P.record_freeze("t", files)
    assert P.record_freeze("t", files) == rec          # idempotent
    assert P.verify_freeze("t")["commit"] == rec["commit"]
    monkeypatch.setattr(P, "file_hashes", lambda paths: {p: "0" * 64 for p in paths})
    with pytest.raises(RuntimeError):
        P.record_freeze("t", files)
    with pytest.raises(RuntimeError):
        P.verify_freeze("t")
    with pytest.raises(RuntimeError):   # unknown deviation id
        P.record_freeze("t", files, deviation="DV-test")
    monkeypatch.setattr(P, "deviation_exists", lambda dv: True)
    rec2 = P.record_freeze("t", files, deviation="DV-test")
    assert rec2["deviation"] == "DV-test" and rec2["previous"]["files"] == rec["files"]


def test_verify_without_record_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "RESULTS_DIR", tmp_path)
    with pytest.raises(RuntimeError):
        P.verify_freeze("missing")


def test_file_hash_is_line_ending_independent(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "ROOT", tmp_path)
    (tmp_path / "a.txt").write_bytes(b"x\r\ny\r\n")
    (tmp_path / "b.txt").write_bytes(b"x\ny\n")
    h = P.file_hashes(["a.txt", "b.txt"])
    assert h["a.txt"] == h["b.txt"]


def test_new_record_refused_when_artefacts_exist(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "RESULTS_DIR", tmp_path)
    art = tmp_path / "runs"
    art.mkdir()
    (art / "x.json").write_text("{}")
    with pytest.raises(RuntimeError):
        P.record_freeze("u", ["configs/models.json"], artefact_dirs=(art,))


def test_verify_requires_expected_files(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "RESULTS_DIR", tmp_path)
    P.record_freeze("v", ["configs/models.json"])
    with pytest.raises(RuntimeError):
        P.verify_freeze("v", expected_files=["configs/models.json", "configs/seeds.json"])


def test_environment_fingerprint_is_stable():
    assert P.environment() == P.environment()