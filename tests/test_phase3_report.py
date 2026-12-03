"""Phase 3 report helpers (pure parts)."""
import phase3_report as P


def _r(acc):
    return {"final_val_clean_acc": acc}


def test_val_summary_and_flag():
    finals = {f"phase3/train/{c}/s{k}": _r(a + k * 0.001) for c, a in
              (("R-A", .95), ("R-B", .95), ("V-A", .79), ("V-B", .88)) for k in (1, 2, 3)}
    v = P.val_summary(finals, {"H1/H2/H3": ["R-A", "R-B", "V-A", "V-B"]})
    assert v["cells"]["V-A"]["S"] == 3 and abs(v["cells"]["V-A"]["mean"] - 79.2) < 1e-9
    assert v["preliminary_clean_flag"]["H1/H2/H3"]["warning"] is True


def test_s1_preview_picks_nearest_checkpoint():
    finals = {"p/R-A/s1": _r(.95), "p/V-A/s1": _r(.80)}
    ck = {"p/R-A/s1": {"ep050": 70.0, "ep100": 81.0, "ep150": 90.0, "ep200": 95.0},
          "p/V-A/s1": {"ep050": 60.0, "ep100": 70.0, "ep150": 78.0, "ep200": 80.0}}
    out = P.s1_preview(ck, finals, {"f": ["R-A", "V-A"]})
    assert out["f"]["target_cell"] == "V-A" and out["f"]["nearest"]["p/R-A/s1"]["checkpoint"] == "ep100"


def test_segments_gaps():
    r = {"segments": [{"start_epoch": 0, "end_epoch": 54, "utc_start": "2026-11-25T00:00:00+00:00",
                       "utc_end": "2026-11-25T05:44:00+00:00"},
                      {"start_epoch": 54, "end_epoch": 200, "utc_start": "2026-11-25T07:58:00+00:00",
                       "utc_end": "2026-11-25T09:20:00+00:00"}]}
    s = P.segments_section({"x": r})["x"]
    assert s["n_segments"] == 2 and s["gaps"][0]["after_epoch"] == 54
    assert abs(s["gaps"][0]["gap_hours"] - (2 + 14 / 60)) < 1e-9
