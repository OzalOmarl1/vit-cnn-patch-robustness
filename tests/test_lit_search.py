"""Offline tests for the stage-1 screening rule and de-duplication."""
import littools as lt
import lit_search as ls


def test_stage1_rule():
    keep, flags = ls.stage1_rule("Patch-Fool: Are Vision Transformers Always Robust?",
                                 "We study adversarial patch attacks.")
    assert keep and "T" in flags and "P" in flags
    keep, _ = ls.stage1_rule("Vision transformers vs CNNs under adversarial attack", "")
    assert keep
    keep, _ = ls.stage1_rule("Language transformers for translation", "BLEU scores")
    assert not keep
    keep, _ = ls.stage1_rule("A ResNet for medical images", "segmentation")
    assert not keep


def test_merge_dedups_by_arxiv_and_title():
    a = lt.record("arxiv", "Patch-Fool: Are Vision Transformers Always Robust?", ["Y Fu"], 2022,
                  "arXiv", {"arxiv": "2203.08392"})
    b = lt.record("semantic_scholar", "Patch-Fool: Are vision transformers always robust?",
                  ["Yonggan Fu"], 2022, "ICLR", {"arxiv": "2203.08392", "s2": "abc"})
    c = lt.record("dblp", "Patch-Fool: Are Vision Transformers Always Robust", ["Yonggan Fu"],
                  2022, "ICLR", {"dblp": "conf/iclr/FuZWWL22"})
    for r, q in ((a, "Q01"), (b, "Q02"), (c, "Q01")):
        r["_qid"] = q
    out = ls.merge([a, b, c])
    assert len(out) == 1
    m = out[0]
    assert m["sources"] == ["arxiv", "dblp", "semantic_scholar"]
    assert m["queries"] == ["Q01", "Q02"]
    assert m["ids"]["s2"] == "abc" and m["ids"]["dblp"] == "conf/iclr/FuZWWL22"
    assert m["venue"] == "ICLR"


def test_parse_openalex_arxiv_doi_and_abstract():
    import json
    payload = {"meta": {"count": 1}, "results": [{
        "id": "https://openalex.org/W1", "doi": "https://doi.org/10.48550/arxiv.2111.10659",
        "display_name": "Are Vision Transformers Robust to Patch Perturbations?",
        "publication_year": 2021, "authorships": [{"author": {"display_name": "Jindong Gu"}}],
        "primary_location": {"source": None},
        "abstract_inverted_index": {"Vision": [0], "transformers": [1], "patches": [2]}}]}
    total, recs = lt.parse_openalex(json.dumps(payload).encode())
    assert total == 1
    assert recs[0]["ids"]["arxiv"] == "2111.10659"
    assert recs[0]["abstract"] == "Vision transformers patches"
    assert recs[0]["authors"] == ["Jindong Gu"]
