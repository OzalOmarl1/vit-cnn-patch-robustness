"""Tests for scripts/phase1_report.py (Phase 1 audit finding 1)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("phase1_report", ROOT / "scripts" / "phase1_report.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)


def test_pctl_interpolates():
    assert P.pctl([1.0, 2.0, 3.0, 4.0, 5.0], 0.0) == 1.0
    assert P.pctl([5.0, 1.0, 3.0], 0.5) == 3.0
    assert abs(P.pctl([10.0, 20.0], 0.1) - 11.0) < 1e-12


def test_cell_of():
    assert P.cell_of("phase1/lr/default/V-A/x0.5") == "V-A"
    assert P.cell_of("phase1/train/R-Bm/s1") == "R-Bm"


def test_thermal_segments_sum_across_guard_restart(tmp_path):
    csv = tmp_path / "t.csv"
    csv.write_text(
        "timestamp,cpu_zone_c,gpu_c,state,event,n_procs,paused_seconds_total\n"
        "a,90,60,paused,PAUSE,4,0\n"
        "b,50,45,running,RESUME,4,30\n"
        "c,90,60,paused,PAUSE,4,0\n"      # guard restarted: counter reset
        "d,50,45,running,RESUME,4,40\n"
        "e,90,60,paused,PAUSE,4,40\n"
        "f,50,45,running,RESUME,4,75\n",
        encoding="utf-8")
    t = P.thermal_section(csv)
    assert t["segment_totals_seconds"] == [30.0, 75.0]
    assert t["logged_pause_seconds_total"] == 105.0
    assert t["pause_events"] == 3


def _run(n, t, wall, accs=None):
    hist = [{"epoch": e + 1, "epoch_train_seconds": t[e], "val_clean_acc": (accs or [0.5] * n)[e]}
            for e in range(n)]
    return {"history": hist, "wall_seconds": wall, "throttle": {"duty": 1.0}}


def test_compute_section_adds_overhead_and_uses_cell_p10():
    runs = {"phase1/lr/default/V-A/x1.0": _run(2, [10.0, 30.0], 50.0),
            "phase1/train/V-A/s1": _run(1, [10.0], 15.0)}
    c = P.compute_section(runs)
    ref = c["reference_epoch_seconds_p10"]["V-A"]          # p10 of [10, 30, 10] = 10
    assert ref == 10.0
    r = c["per_run"]["phase1/lr/default/V-A/x1.0"]
    assert r["overhead_seconds"] == 10.0                    # 50 - 40
    assert r["est_unthrottled_seconds"] == 2 * 10.0 + 10.0
    assert abs(c["total_hours"]["wall_clock"] - 65.0 / 3600) < 1e-12
    assert abs(c["total_hours"]["est_unthrottled"] - (30.0 + 15.0) / 3600) < 1e-12


def test_interruptions_section_parses_launch_resume_and_crash(tmp_path):
    log = tmp_path / "p.log"
    log.write_text(">> phase1/train/R-B/s1\n[phase1/train/R-B/s1] ep 1/200 loss 1 val 0.5 1s\n"
                   "Traceback (most recent call last):\nRuntimeError: frozen files changed\n"
                   ">> phase1/train/R-B/s1\n[phase1/train/R-B/s1] resumed at epoch 109\nexit -1\n",
                   encoding="utf-8")
    s = P.interruptions_section(log)
    v = s["per_run"]["phase1/train/R-B/s1"]
    assert v["launches"] == 2 and v["resumed_at"] == [109] and v["lines"] == [1, 5, 6]
    assert [o["line"] for o in s["other_lines"]] == [3, 4, 7]
    assert s["runs_with_restarts"] == ["phase1/train/R-B/s1"]


def test_checkpoint_section_only_final_runs():
    accs = [0.1 * (i % 10) for i in range(200)]
    runs = {"phase1/train/R-A/s1": _run(200, [1.0] * 200, 300.0, accs),
            "phase1/lr/default/R-A/x1.0": _run(50, [1.0] * 50, 60.0)}
    out = P.checkpoint_section(runs)
    assert list(out) == ["phase1/train/R-A/s1"]
    assert abs(out["phase1/train/R-A/s1"]["ep050"] - 100 * accs[49]) < 1e-9


def test_s1_preview_per_family_target_and_nearest():
    def run(final, ep50):
        accs = [ep50 if e == 49 else final for e in range(200)]
        return _run(200, [1.0] * 200, 300.0, accs)
    runs = {"phase1/train/A/s1": run(0.95, 0.80), "phase1/train/B/s1": run(0.70, 0.60),
            "phase1/train/B/s2": run(0.72, 0.60)}
    out = P.s1_preview_section(runs, {"F": ["A", "B"]})
    f = out["F"]
    assert f["target_cell"] == "B" and abs(f["target_pt"] - 71.0) < 1e-9
    n = f["nearest"]["phase1/train/A/s1"]
    assert n["checkpoint"] == "ep050" and abs(n["residual_pt"] - 9.0) < 1e-9


def test_interruptions_catches_prefixed_traceback_and_qualified_errors(tmp_path):
    log = tmp_path / "p.log"
    log.write_text(".venv\Scripts\python.exe : Traceback (most recent call last):\n"
                   "torch.cuda.OutOfMemoryError: CUDA out of memory\nKeyboardInterrupt:\n"
                   "[x/y/C/s1] ep 1/2 loss 1 val 0.5 1s\n", encoding="utf-8")
    assert [o["line"] for o in P.interruptions_section(log)["other_lines"]] == [1, 2, 3]


def test_s1_preview_global_reading_uses_lowest_cell_overall():
    def run(final, ep50):
        return _run(200, [1.0] * 200, 300.0, [ep50 if e == 49 else final for e in range(200)])
    runs = {"phase1/train/A/s1": run(0.95, 0.80), "phase1/train/B/s1": run(0.90, 0.85),
            "phase1/train/C/s1": run(0.70, 0.60)}
    fam = {"F1": ["A", "C"], "F2": ["A", "B"]}
    per_fam = P.s1_preview_section(runs, fam)
    glob = P.s1_preview_section(runs, fam, global_target=True)
    assert per_fam["F2"]["target_cell"] == "B"
    assert glob["F2"]["target_cell"] == "C" and set(glob["F2"]["nearest"]) == {"phase1/train/A/s1", "phase1/train/B/s1"}
