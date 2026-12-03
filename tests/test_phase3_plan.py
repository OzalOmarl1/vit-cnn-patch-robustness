"""Phase 3 orchestrator rules (DV26): plan order, Phase 1 slots skipped, spares."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("phase3", ROOT / "scripts" / "phase3.py")
P3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P3)

S = {"R-A": 5, "R-B": 5, "V-A": 5, "V-B": 5, "R-Bm": 5, "V-Bm": 5, "V-A-long": 3}
LR = {"R-A": 1.0, "R-B": 4.0, "V-A": 0.25, "V-B": 1.0, "R-Bm": 4.0, "V-Bm": 1.0}


def test_plan_skips_phase1_slots_and_is_seed_major():
    pl = P3.plan(S, 200, LR)
    slots = [(p["cell"], p["slot"]) for p in pl]
    assert len(pl) == 5 * 4 + 2 + 3                      # 25 runs
    assert not set(slots) & P3.PHASE1_SLOTS
    assert slots[:5] == [("R-A", 2), ("R-B", 2), ("V-B", 2), ("R-Bm", 2), ("V-Bm", 2)]
    main = [k for c, k in slots if c != "V-A-long"]
    assert main == sorted(main)                            # all seed 2 before any seed 3
    assert slots[-3:] == [("V-A-long", 1), ("V-A-long", 2), ("V-A-long", 3)]


def test_plan_epochs_and_lr():
    pl = P3.plan(S, 200, LR)
    for p in pl:
        if p["cell"] == "V-A-long":
            assert p["epochs"] == 400 and p["lr_mult"] == LR["V-A"]
        else:
            assert p["epochs"] == 200 and p["lr_mult"] == LR[p["cell"]]


MAX = {"R-A": 5, "R-B": 5, "V-A-long": 3}
P1 = {"runs": [{"cell": "R-A", "slot": 1, "run_id": "phase1/train/R-A/s1", "status": "done"}]}


def _e(cell, slot, idx, status):
    return {"cell": cell, "slot": slot, "seed_index": idx, "run_id": f"phase3/train/{cell}/s{idx}", "status": status}


def test_spare_index():
    assert P3.spare_index(MAX, "R-A", 0) == 6 and P3.spare_index(MAX, "V-A-long", 0) == 4


def test_next_index_fresh_done_and_first_spare():
    assert P3.next_index("R-A", 2, P1, {"runs": []}, MAX, 6, False) == 2
    assert P3.next_index("R-A", 2, P1, {"runs": [_e("R-A", 2, 2, "done")]}, MAX, 6, False) == "done"
    p3 = {"runs": [_e("R-A", 2, 2, "broken")]}
    assert P3.next_index("R-A", 2, P1, p3, MAX, 6, False) == 6


def test_crash_during_replacement_resumes_same_spare():
    """Audit finding 1: s2 broken, s6 started and interrupted (no entry) -> restart gives s6 again."""
    p3 = {"runs": [_e("R-A", 2, 2, "broken")]}
    for _ in range(3):   # repeated restarts never advance the spare index
        assert P3.next_index("R-A", 2, P1, p3, MAX, 6, False) == 6


def test_spares_are_shared_across_slots_and_third_broken_stops():
    p3 = {"runs": [_e("R-A", 2, 2, "broken"), _e("R-A", 2, 6, "done"), _e("R-A", 3, 3, "broken")]}
    assert P3.next_index("R-A", 3, P1, p3, MAX, 6, False) == 7
    p3["runs"].append(_e("R-A", 3, 7, "broken"))
    assert P3.next_index("R-A", 3, P1, p3, MAX, 6, False) == "STOP"          # third broken run
    assert P3.next_index("R-A", 3, P1, p3, MAX, 6, True) == 8                # DV continuation
    assert P3.next_index("R-B", 2, P1, p3, MAX, 6, False) == 2               # other cells unaffected


def test_phase1_broken_runs_count():
    p1 = {"runs": P1["runs"] + [{"cell": "R-A", "slot": 1, "run_id": "phase1/train/R-A/s6", "status": "broken"}]}
    p3 = {"runs": [_e("R-A", 2, 2, "broken")]}
    assert P3.next_index("R-A", 2, p1, p3, MAX, 6, False) == 7


def test_spares_used_up_stops_even_with_dv():
    p3 = {"runs": [_e("V-A-long", 1, i, "broken") for i in (1, 4, 5, 6, 7, 8, 9)]}
    assert P3.next_index("V-A-long", 1, P1, p3, MAX, 6, True) == "STOP"


def test_freeze_covers_training_files_and_orchestrator():
    from vitcnn.provenance import TRAINING_FILES
    ff = P3.freeze_files()
    assert set(TRAINING_FILES) < set(ff) and "scripts/phase3.py" in ff
