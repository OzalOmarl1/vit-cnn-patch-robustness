"""Offline tests for scripts/apply_year_rule.py OpenReview/DBLP parsing."""
import json

import apply_year_rule as ayr
import littools as lt

TITLE = "Towards Deep Learning Models Resistant to Adversarial Attacks"


def fake_get_factory(notes_by_base):
    def fake_get(url, params=None, **kw):
        for base, notes in notes_by_base.items():
            if url.startswith(base):
                return json.dumps({"notes": notes}).encode()
        raise lt.NetworkError("unexpected url")
    return fake_get


def test_dblp_mirrored_iclr_record_is_accepted(monkeypatch):
    notes = {"https://api2.openreview.net": [
                 {"id": "a", "content": {"title": {"value": TITLE},
                                         "venueid": {"value": "dblp.org/journals/CORR/2017"},
                                         "venue": {"value": "CoRR 2017"}}}],
             "https://api.openreview.net": [
                 {"id": "b", "content": {"title": TITLE, "venueid": "dblp.org/conf/ICLR/2018",
                                         "venue": "ICLR (Poster) 2018"}}]}
    monkeypatch.setattr(lt, "http_get", fake_get_factory(notes))
    rec = ayr.openreview_lookup(TITLE)
    assert rec["year"] == 2018
    assert rec["venue"].startswith("International Conference on Learning Representations")
    assert rec["type"] == "inproceedings"


def test_corr_and_rejected_records_are_not_venues(monkeypatch):
    notes = {"https://api2.openreview.net": [
                 {"id": "a", "content": {"title": {"value": TITLE},
                                         "venueid": {"value": "dblp.org/journals/CORR/2017"},
                                         "venue": {"value": "CoRR 2017"}}},
                 {"id": "c", "content": {"title": {"value": TITLE},
                                         "venueid": {"value": "ICLR.cc/2024/Conference/Rejected_Submission"},
                                         "venue": {"value": "Submitted to ICLR 2024"}}}],
             "https://api.openreview.net": []}
    monkeypatch.setattr(lt, "http_get", fake_get_factory(notes))
    assert ayr.openreview_lookup(TITLE) is None


def test_different_title_is_ignored(monkeypatch):
    notes = {"https://api2.openreview.net": [
                 {"id": "d", "content": {"title": {"value": "A totally different paper"},
                                         "venueid": {"value": "dblp.org/conf/ICLR/2018"},
                                         "venue": {"value": "ICLR 2018"}}}],
             "https://api.openreview.net": []}
    monkeypatch.setattr(lt, "http_get", fake_get_factory(notes))
    assert ayr.openreview_lookup(TITLE) is None


def test_pick_container_prefers_proceedings_over_series():
    assert ayr.pick_container(["Lecture Notes in Computer Science", "Computer Vision – ECCV 2022"]) \
        == "Computer Vision – ECCV 2022"
    assert ayr.pick_container(["The Annals of Statistics"]) == "The Annals of Statistics"


def test_old_nips_name(monkeypatch):
    t = "A Simple Weight Decay Can Improve Generalization"
    notes = {"https://api2.openreview.net": [],
             "https://api.openreview.net": [
                 {"id": "k", "content": {"title": t, "venueid": "dblp.org/conf/NIPS/1991",
                                         "venue": "NIPS 1991"}}]}
    monkeypatch.setattr(lt, "http_get", fake_get_factory(notes))
    rec = ayr.openreview_lookup(t)
    assert rec["year"] == 1991 and rec["venue"].endswith("(NIPS)")
