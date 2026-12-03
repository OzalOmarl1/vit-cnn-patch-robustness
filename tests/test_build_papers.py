"""Tests for scripts/build_papers.py (TMLR manuscripts; CPU only, no LaTeX run)."""
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_papers as BP  # noqa: E402


def _keys(d, prefix=""):
    out = set()
    for k, v in d.items():
        out.add(prefix + k)
        if isinstance(v, dict):
            out |= _keys(v, prefix + k + ".")
    return out


def test_paper_labels_have_same_keys_in_both_languages():
    lab = yaml.safe_load((ROOT / "i18n" / "paper_labels.yaml").read_text(encoding="utf-8"))
    assert _keys(lab["en"]) == _keys(lab["tr"])


def test_paper_bib_drops_only_note_fields():
    src = ("@article{a,\n  title = {T},\n  note      = {verified {nested} x_1},\n  year = {2020},\n}\n"
           "@misc{b,\n  note = {multi\n line},\n  title = {U},\n}\n")
    out = BP.paper_bib(src)
    assert "note" not in out and "verified" not in out
    assert "title = {T}" in out and "year = {2020}" in out and "title = {U}" in out


def test_tex_helpers():
    assert BP.tex_escape("50% a_b") == "50\\% a\\_b"
    assert BP.tx("H1 Δ_arch (%) & x") == "H1 $\\Delta_{\\mathrm{arch}}$ (\\%) & x"
    assert BP.mt("H1: Δ_rec") == "H1: $\\Delta_{\\rm rec}$"


def test_number_format_follows_language():
    en, tr = BP.Ctx(ROOT, "en"), BP.Ctx(ROOT, "tr")
    assert en.f(-6.98873) == "\\textminus{}7.0" and tr.f(-6.98873) == "\\textminus{}7,0"
    assert en.ci(1.25, 2.5) == "[1.2, 2.5]" or en.ci(1.25, 2.5) == "[1.3, 2.5]"
    assert tr.ci(1.0, 2.0) == "[1,0; 2,0]"
    assert en.lab("INCONCLUSIVE [exploratory]") == "INCONCLUSIVE [exploratory]"
    assert tr.lab("SUPPORTED") == "DESTEKLENDİ"


@pytest.mark.parametrize("lang", ["en", "tr", "handbook", "slides_en", "slides_tr"])
def test_sources_use_only_known_keys(lang):
    src = BP.DOCS[lang][0]
    if not src.exists():
        pytest.skip(f"{src} not written yet")
    keys = {m.group(1).strip() for m in BP.PLACEHOLDER.finditer(src.read_text(encoding="utf-8"))}
    unknown = sorted(k for k in keys if k not in BP.REG and k not in BP.FM.REGISTRY)
    assert not unknown


def test_unresolved_key_becomes_pending_box():
    c = BP.Ctx(ROOT, "en")
    text, rep = BP.fill("a {{no.such.key}} b", c)
    assert "\\pending{" in text and rep[0]["status"] == "UNKNOWN_KEY"


def test_en_and_tr_sources_have_identical_placeholders():
    en = ROOT / "sonuçlarım" / "makale" / "en" / "main.tex"
    tr = ROOT / "sonuçlarım" / "makale" / "tr" / "main.tex"
    if not tr.exists():
        pytest.skip("Turkish source not written yet")
    get = lambda p: sorted(m.group(1).strip() for m in BP.PLACEHOLDER.finditer(p.read_text(encoding="utf-8")))  # noqa: E731
    assert get(en) == get(tr)


def test_en_and_tr_slides_have_identical_placeholders():
    en = BP.DOCS["slides_en"][0]
    tr = BP.DOCS["slides_tr"][0]
    if not (en.exists() and tr.exists()):
        pytest.skip("slide sources not written yet")
    get = lambda p: sorted(m.group(1).strip() for m in BP.PLACEHOLDER.finditer(p.read_text(encoding="utf-8")))  # noqa: E731
    assert get(en) == get(tr)
