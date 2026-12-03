"""Tests for scripts/fill_manuscript.py (placeholder filling from recorded results)."""
import importlib.util
import json
import shutil
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fill_manuscript", ROOT / "scripts" / "fill_manuscript.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)


def make_root(tmp_path, budget_S=None, phase2=None):
    (tmp_path / "configs").mkdir()
    (tmp_path / "results" / "phase2").mkdir(parents=True)
    (tmp_path / "i18n").mkdir()
    (tmp_path / "paper").mkdir()
    shutil.copy(ROOT / "i18n" / "labels.yaml", tmp_path / "i18n" / "labels.yaml")
    S = budget_S or {k: 5 for k in F.ALL_CELLS} | {"V-A-long": 3}
    (tmp_path / "configs" / "budget_lock.json").write_text(json.dumps(
        {"E": 200, "S": S, "T_max_hours": 700.0, "micro_batch_recipe_B": {"resnet18": None, "vit": None}}))
    if phase2 is not None:
        (tmp_path / "results" / "phase2" / "phase2_report.json").write_text(json.dumps(phase2))
    return tmp_path


def test_labels_have_same_keys_in_both_languages():
    lab = yaml.safe_load((ROOT / "i18n" / "labels.yaml").read_text(encoding="utf-8"))
    assert set(lab["en"]) == set(lab["tr"])


def test_locale_number_and_percent_format(tmp_path):
    root = make_root(tmp_path)
    en, tr = F.Ctx(root, "en"), F.Ctx(root, "tr")
    assert en.num(11173962) == "11,173,962" and tr.num(11173962) == "11.173.962"
    assert en.num(4336.6, 0) == "4,337" and tr.num(15.447) == "15,4"
    assert en.pct(79.81) == "79.8%" and tr.pct(79.81) == "%79,8"
    assert en.plain(0.25) == "0.25" and tr.plain(0.25) == "0,25" and en.plain(4.0) == "4"


def test_fill_text_fills_known_keeps_legend_and_flags_missing(tmp_path):
    root = make_root(tmp_path)
    text = "{{file.key}} S={{budget_lock.S}} E={{budget_lock.E}} a={{attack_calibration.alpha}} {{nope.x}} {{budget_lock.S}}"
    out, rep = F.fill_text(text, F.Ctx(root, "en"))
    assert out == "{{file.key}} S=5 E=200 a={{attack_calibration.alpha}} {{nope.x}} 5"
    st = {e["key"]: e for e in rep}
    assert st["budget_lock.S"]["status"] == "FILLED" and st["budget_lock.S"]["occurrences"] == 2
    assert st["budget_lock.S"]["sources"] == ["configs/budget_lock.json:S"]
    assert st["attack_calibration.alpha"]["status"] == "MISSING"
    assert st["nope.x"]["status"] == "UNKNOWN_KEY"
    assert "file.key" not in st


def test_unequal_S_is_inconsistent(tmp_path):
    S = {k: 5 for k in F.ALL_CELLS} | {"V-A-long": 3, "V-B": 4}
    root = make_root(tmp_path, budget_S=S)
    _, rep = F.fill_text("{{budget_lock.S}}", F.Ctx(root, "en"))
    assert rep[0]["status"] == "INCONSISTENT"


def test_smoke_phase2_report_is_refused(tmp_path):
    root = make_root(tmp_path, phase2={"split": "train", "alpha": {"selected": 0.2}})
    _, rep = F.fill_text("{{attack_calibration.alpha}}", F.Ctx(root, "tr"))
    assert rep[0]["status"] == "INCONSISTENT"


def test_phase2_values_and_sigma(tmp_path):
    p2 = {"split": "attack_val", "alpha": {"selected": 0.05}, "K": {"selected": 800},
          "R": {"selected": 5}, "selection": {"c_star": 8, "c_4": 4},
          "sigma": {"va_asr_seeds_1_3": [1.0, 2.0, 3.0], "sd": 1.0, "df": 2}}
    root = make_root(tmp_path, phase2=p2)
    out, rep = F.fill_text("{{attack_calibration.alpha}} {{attack_calibration.K}} {{attack_calibration.c_star}} "
                           "{{phase2_report.sigma.sd}}", F.Ctx(root, "tr"))
    assert out == "0,05 800 8 1,00 puan (df = 2)"
    assert all(e["status"] == "FILLED" for e in rep)


def test_registry_covers_every_placeholder_in_both_manuscripts():
    for lang in ("en", "tr"):
        text = (ROOT / "paper" / f"manuscript.{lang}.md").read_text(encoding="utf-8")
        keys = {m.strip() for m in F.PLACEHOLDER.findall(text)} - F.LEGEND
        assert keys <= set(F.REGISTRY), keys - set(F.REGISTRY)


def test_run_does_not_touch_source(tmp_path):
    root = make_root(tmp_path)
    src = root / "paper" / "manuscript.en.md"
    src.write_text("E = {{budget_lock.E}}\n", encoding="utf-8")
    F.run("en", root=root)
    assert src.read_text(encoding="utf-8") == "E = {{budget_lock.E}}\n"
    assert (root / "paper" / "build" / "manuscript.en.md").read_text(encoding="utf-8") == "E = 200\n"
