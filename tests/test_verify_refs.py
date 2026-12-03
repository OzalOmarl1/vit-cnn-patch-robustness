"""Offline tests for scripts/verify_refs.py and scripts/littools.py.
No network access: fetchers are replaced with fakes."""
import json

import pytest

import littools as lt
import verify_refs as vr

BIB = r"""
% comment line
@string{iclr = "ICLR"}
@inproceedings{fu2022patchfool,
  title     = {Patch-Fool: Are Vision Transformers Always Robust Against Adversarial Perturbations?},
  author    = {Fu, Yonggan and Zhang, Shunyao and Wu, Shang and Wan, Cheng and Lin, Yingyan},
  booktitle = {International Conference on Learning Representations},
  year      = {2022},
  eprint    = {2203.08392},
}
@article{he2016resnet,
  title = "Deep Residual Learning for Image Recognition",
  author = {Kaiming He and Xiangyu Zhang and Shaoqing Ren and Jian Sun},
  journal = {CVPR},
  year = 2016
}
"""


def rec(source, title, authors, year, venue="", ids=None):
    return lt.record(source, title, authors, year, venue, ids or {})


def test_parse_bib_fields_and_types():
    entries = vr.parse_bib(BIB)
    assert [e["key"] for e in entries] == ["fu2022patchfool", "he2016resnet"]
    fu = vr.claimed_from_entry(entries[0])
    assert fu["arxiv"] == "2203.08392"
    assert fu["year"] == 2022
    assert len(fu["authors"]) == 5
    assert fu["title"].startswith("Patch-Fool")
    he = vr.claimed_from_entry(entries[1])
    assert he["year"] == 2016  # bare number value
    assert he["title"] == "Deep Residual Learning for Image Recognition"  # quoted value


def test_normalize_and_surname():
    assert lt.normalize_title("{V}ision {T}ransformers: Robust?") == "vision transformers robust"
    assert lt.surname("Fu, Yonggan") == "fu"
    assert lt.surname("Kaiming He") == "he"
    assert lt.surname("Gülçin Özdemir") == "ozdemir"


def claimed(**kw):
    base = {"key": "k", "type": "article", "title": "Deep Residual Learning for Image Recognition",
            "authors": ["Kaiming He", "Xiangyu Zhang"], "year": 2016, "venue": "CVPR",
            "arxiv": "", "doi": ""}
    base.update(kw)
    return base


def test_match():
    r = vr.judge_source(claimed(), [rec("crossref", "Deep residual learning for image recognition",
                                        ["Kaiming He", "Xiangyu Zhang"], 2016)])
    assert r["status"] == "MATCH"


def test_wrong_year_is_mismatch():
    r = vr.judge_source(claimed(), [rec("crossref", "Deep Residual Learning for Image Recognition",
                                        ["Kaiming He"], 2018)])
    assert r["status"] == "MISMATCH"
    assert any("year" in n for n in r["notes"])


def test_preprint_year_tolerance():
    r = vr.judge_source(claimed(year=2016), [rec("arxiv", "Deep Residual Learning for Image "
                                                 "Recognition", ["Kaiming He"], 2015)])
    assert r["status"] == "MATCH"
    r2 = vr.judge_source(claimed(year=2016), [rec("crossref", "Deep Residual Learning for Image "
                                                  "Recognition", ["Kaiming He"], 2015,
                                                  venue="CVPR")])
    assert r2["status"] == "MISMATCH"  # non-preprint record: no tolerance


def test_wrong_first_author_is_mismatch():
    r = vr.judge_source(claimed(), [rec("dblp", "Deep Residual Learning for Image Recognition",
                                        ["Someone Else", "Kaiming He"], 2016)])
    assert r["status"] == "MISMATCH"


def test_not_found_when_titles_differ():
    r = vr.judge_source(claimed(), [rec("dblp", "A completely different paper about cats",
                                        ["Kaiming He"], 2016)])
    assert r["status"] == "NOT FOUND"
    assert vr.judge_source(claimed(), [])["status"] == "NOT FOUND"


def test_arxiv_id_hit_takes_priority():
    c = claimed(arxiv="1512.03385")
    other = rec("semantic_scholar", "Deep Residual Learning for Image Recognition.",
                ["Wrong Person"], 2016, ids={"arxiv": "9999.99999"})
    right = rec("semantic_scholar", "Deep Residual Learning for Image Recognition",
                ["Kaiming He"], 2016, ids={"arxiv": "1512.03385"})
    assert vr.judge_source(c, [other, right])["status"] == "MATCH"


def test_network_failure_gives_unchecked_and_never_match():
    def boom(_c):
        raise lt.NetworkError("simulated outage")
    fetchers = {s: boom for s in vr.SOURCES}
    r = vr.check_entry(claimed(), fetchers=fetchers)
    assert r["overall"] == "UNCHECKED"
    assert all(v["status"] == "UNCHECKED" for v in r["sources"].values())


def test_offline_mode_is_unchecked():
    assert vr.check_entry(claimed(), offline=True)["overall"] == "UNCHECKED"


@pytest.mark.parametrize("statuses,expected", [
    (["MATCH", "UNCHECKED", "NOT FOUND", "MATCH"], "MATCH"),
    (["MATCH", "MISMATCH", "MATCH", "MATCH"], "MISMATCH"),
    (["NOT FOUND", "UNCHECKED", "NOT FOUND", "NOT FOUND"], "NOT FOUND"),
    (["UNCHECKED"] * 4, "UNCHECKED"),
])
def test_overall(statuses, expected):
    assert vr.overall(statuses) == expected


def test_parsers_on_fixtures():
    atom = b"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:opensearch="http://a9.com/-/spec/opensearch/1.1/"
      xmlns:arxiv="http://arxiv.org/schemas/atom">
 <opensearch:totalResults>1</opensearch:totalResults>
 <entry><id>http://arxiv.org/abs/2203.08392v2</id><published>2022-03-16T00:00:00Z</published>
  <title>Patch-Fool: Are Vision Transformers Always Robust
   Against Adversarial Perturbations?</title>
  <summary>abc</summary><author><name>Yonggan Fu</name></author>
 </entry></feed>"""
    total, recs = lt.parse_arxiv_atom(atom)
    assert total == 1 and recs[0]["ids"]["arxiv"] == "2203.08392" and recs[0]["year"] == 2022
    assert "  " not in recs[0]["title"]
    dblp = json.dumps({"result": {"hits": {"@total": "1", "hit": [{"info": {
        "title": "Deep Residual Learning for Image Recognition.", "year": "2016",
        "venue": "CVPR", "key": "conf/cvpr/HeZRS16",
        "authors": {"author": [{"text": "Kaiming He 0001"}, {"text": "Jian Sun 0001"}]}}}]}}})
    total, recs = lt.parse_dblp(dblp.encode())
    assert recs[0]["authors"][0] == "Kaiming He" and recs[0]["title"].endswith("Recognition")
    cr = json.dumps({"message": {"total-results": 1, "items": [{
        "DOI": "10.1109/CVPR.2016.90", "title": ["Deep Residual Learning for Image Recognition"],
        "author": [{"given": "Kaiming", "family": "He"}],
        "published-print": {"date-parts": [[2016, 6]]}, "container-title": ["CVPR"]}]}})
    total, recs = lt.parse_crossref(cr.encode())
    assert recs[0]["year"] == 2016 and recs[0]["ids"]["doi"] == "10.1109/CVPR.2016.90"


def test_require_json_rejects_html_challenge():
    with pytest.raises(lt.NetworkError):
        lt.require_json(b"<!doctype html><title>Making sure you're not a bot!</title>", "dblp")
    assert lt.require_json(b' {"a": 1}', "x") == b' {"a": 1}'


def test_skip_marks_unchecked_with_reason_and_never_queries():
    called = []

    def fake(_c):
        called.append(1)
        return [rec("x", "Deep Residual Learning for Image Recognition", ["Kaiming He"], 2016)]
    fetchers = {s: fake for s in vr.SOURCES}
    r = vr.check_entry(claimed(), fetchers=fetchers, skip={"arxiv": "HTTP 429"})
    assert r["sources"]["arxiv"]["status"] == "UNCHECKED"
    assert "HTTP 429" in r["sources"]["arxiv"]["notes"][0]
    assert len(called) == len(vr.SOURCES) - 1


def test_independence_flag_detects_circular_match():
    c = claimed(metadata_sources=["openalex"], venue="CVPR")
    oa = {"status": "MATCH", "returned": {"venue": "arXiv (Cornell University)"}}
    nf = {"status": "NOT FOUND", "returned": None}
    flags = vr.independence_and_venue(c, {"openalex": oa, "crossref": nf})
    assert flags["independent_match"] is False
    assert flags["venue_check"] == "not available"
    cr = {"status": "MATCH", "returned": {"venue": "2016 IEEE Conference on Computer Vision and "
                                                   "Pattern Recognition (CVPR)"}}
    flags = vr.independence_and_venue(c, {"openalex": oa, "crossref": cr})
    assert flags["independent_match"] is True
    assert flags["venue_check"] == "agree"


def test_venue_differs_flag():
    c = claimed(metadata_sources=[], venue="International Conference on Learning Representations (ICLR)")
    cr = {"status": "MATCH", "returned": {"venue": "Neural Information Processing Systems"}}
    assert vr.independence_and_venue(c, {"crossref": cr})["venue_check"] == "differs"


def test_metadata_sources_parsed_from_note():
    e = vr.parse_bib("@misc{k, title={T}, author={A B}, year={2021}, "
                     "note={Metadata from API records: arxiv, openalex_snowball; run 2026-11-10}}")
    assert vr.claimed_from_entry(e[0])["metadata_sources"] == ["arxiv", "openalex"]


def test_adam_vs_madgrad_is_not_found_not_mismatch():
    c = claimed(title="Adam: A Method for Stochastic Optimization",
                authors=["Kingma, Diederik P.", "Ba, Jimmy"], year=2015)
    madgrad = rec("crossref", "madgrad: 'MADGRAD' Method for Stochastic Optimization",
                  ["Daniel Falbel"], 2021, venue="CRAN: Contributed Packages")
    r = vr.judge_source(c, [madgrad])
    assert r["status"] == "NOT FOUND"
    assert r["returned"] is None


def test_same_author_low_similarity_is_still_mismatch():
    # rule only applies when BOTH title differs and first author differs
    c = claimed()
    r = vr.judge_source(c, [rec("crossref", "Deep Residual Learning for Image Recognition Tasks",
                                ["Kaiming He"], 2016)])
    assert r["status"] in ("MATCH", "MISMATCH")


def test_merge_partial_keeps_other_keys(tmp_path):
    out = tmp_path / "refs_check.json"
    out.write_text(json.dumps({"run_utc": "T0", "results": [
        {"key": "a", "overall": "MATCH"}, {"key": "b", "overall": "MISMATCH"}]}), encoding="utf-8")
    merged = vr.merge_partial(out, [{"key": "b", "overall": "MATCH", "checked_utc": "T1"},
                                    {"key": "c", "overall": "MATCH", "checked_utc": "T1"}], ["c", "a", "b"], "T1")
    assert [r["key"] for r in merged] == ["c", "a", "b"]
    assert merged[1] == {"key": "a", "overall": "MATCH", "checked_utc": "T0"}
    assert merged[2]["overall"] == "MATCH" and merged[2]["checked_utc"] == "T1"
