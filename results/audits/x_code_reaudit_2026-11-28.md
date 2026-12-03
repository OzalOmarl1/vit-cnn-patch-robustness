# X code re-audit before the X freeze — verbatim report, 2026-11-28

Auditor: independent read-only subagent. Audited HEAD: 8e0a02a. Text below is unedited.

---

**Re-audit of the X code (X1 = CIFAR-100, X8 = SVHN) before the X freeze, 2026-11-28 (read-only)**

Scope: HEAD 8e0a02a. No X freeze exists yet: `results/code_freeze_x.json` and `results/planning/x_budget.json` are absent, and there are no X runs or X8 data.

**Process disclosure**
- I ran the CPU tests with `$env:CUDA_VISIBLE_DEVICES='-1'`. I did not use `''`, because PowerShell 5.1 deletes a variable set to an empty string and the GPU stays visible.
- Command: `pytest -q -p no:cacheprovider tests/test_x_common.py tests/test_x1.py tests/test_x8.py tests/test_x_step4.py tests/test_x0_x3.py tests/test_phase2_xalpha.py -rs`
- Result: **42 passed, 4 skipped**. The skipped tests are all "needs CUDA": test_x_common.py:132 and :150, test_x8.py:87 and :114.
- `git status` afterwards was unchanged: only S-G3b's own files (`test_access_log.jsonl`, `phase4_sg3b*`).
- Two helper scripts in the scratchpad `xaudit2/` folder, both read-only:
  - `freeze_check.py` compares every `code_freeze_*.json` with the working tree.
  - `budget_dry.py` runs the cost model of `x_budget.py` without writing anything.

**A. Verification of the 2026-11-25 findings**
- #1 Δ_int^logit sign label against CIFAR-10: **FIXED.** `x_analysis_lib.py:116-122` uses `cifar10_logit95` (frozen `load_data` and `contrast`, the same seed 20261110 and B = 10,000, α = 0.05). It is passed into `cifar10_reference`, so `concordance_pairs` now emits `int_logit` for CIFAR-10 vs X1, CIFAR-10 vs X8 and X1 vs X8.
- #2 Spare seeds: **FIXED.**
  - `x_orchestrate.py:143-168` allows at most 2 replacements per cell (i = 4, 5). A third failure drops the slot.
  - Extra spares 6, 7, … are used only while the cell has fewer than 2 valid runs, with no fixed cap below the 20 pre-computed seeds (STOP above that).
  - The tests at `test_x1.py:15-38` encode this rule.
- #3 X8-Y bypass: **FIXED.** `x_analysis_lib.py:204-207` fails closed when `x1/state.json` exists, X1 is not dropped, and `x1/analysis.json` is missing.
- #4 Budget method and enforcement: **FIXED.**
  - Test rows use the measured Phase 4 speed. There is no overhead factor (B13).
  - `step_gate` needs `x_budget.json` to be committed. `is_dropped` reads `step4_decision`.
  - `x8_convert_svhn.check_step_order` requires the decision "run X8".
- #5 X8 data configs not anchored: **FIXED.**
  - `x8_make_test_subset.py:45-47` calls `verify_freeze` and `step_gate`, and line 68 writes `freeze_commit`.
  - `x_common.verify_data_configs:105-109` requires that commit to equal the X freeze commit.
- #6 Global step order: **FIXED.** `x_common.step_gate:140-161` is called in the orchestrator (step 5), `x8_make_test_subset` (5), attack-val (6) and test (7). The tests at `test_x_step4.py:49-83` pass.
- #7 Opaque crash on a missing `state.json`: **FIXED.** `step_done` checks `p.exists()`.
- #8 Noise at the descriptive c*: **FIXED.** Noise runs only at the primary configuration (`x_eval_lib.py:148-154`).
- #9 X3b coordinates: **FIXED.** `x0_x3_analysis.py:142-160` uses x + s/2 against (16, 16).
- #10 Static test-access check: **FIXED.** The pattern includes `TEST_NPZ`, and each study has its own allow-list (`test_x_common.py:94-112`).
- #11 X8.3 test (i): **FIXED in code, not re-verified.** `test_x8.py:87` now uses a CIFAR-10 training subset, but it is a CUDA test and was skipped in my run.
- #12 Docstrings: **PARTLY FIXED.** One stale line remains (finding N9 below).
- #13 `test_class_counts_full`: **FIXED.** It was removed; only training counts and `pool_size` are stored.

**B. Checks that pass**
- **Test-set gating:**
  - Test images are opened only by `x1_eval_test.py` and `x8_eval_test.py`, behind the guards `x1_test=True` and `phase_x8_test=True`. Every access is logged.
  - Labels are read only before training (`x1_setup_data.py`, `x8_make_test_subset.py`).
  - The X1 label read is in the log (2026-11-25T12:15:17Z). No SVHN access has happened yet.
  - X8 training cannot start without the committed test subset, because `verify_data_configs` requires it.
- **Splits and leakage:**
  - The splits are disjoint by construction and follow the frozen `make_split` pattern.
  - Normalization is computed from the training split only. SVHN `extra` is never used.
  - LR is selected on the study's own val-clean, and c*_X on the study's own attack-val.
  - α, K and R come from `phase2_report.json` (CIFAR-10 attack-val), as the addenda require.
- **No tuning from Phase 4:** No X selection reads Phase 4 test results. `phase4_analysis.json` is used only for the CIFAR-10 reference intervals and the c* value of the X3b cut points. Phase 4 npz files feed only the duration estimate (N11).
- **Frozen main files:**
  - The phase2_attack, phase3_training, phase4_eval and phase4_sg3b records all match the working tree. Their recorded environments are identical to the current one.
  - `code_freeze_phase1_training.json` no longer matches `train.py`. That record was superseded by the Phase 3 freeze (DV19–21); this is not related to X.
- **Rebinding cannot leak into main runs:**
  - Only X files import `x_common`.
  - `bound_training` runs in a fresh subprocess and is restored in `finally`.
  - `train_run` looks up `build_model`, `Mixer`, `BROKEN_ACC` and `TrainTransform` at call time.
  - `TrainTransformNoFlip` still draws `torch.rand(())` before the `and self.flip` test.
- **Seeds:** I recomputed all 160 X seeds independently: 0 mismatches with SHA256("seed|{study}|{cell}|{i}")[:4], and all 160 are unique.
- **c* rule, X-T thresholds and subsets:** c* reproduces the Phase 2 selection (test). The X-T thresholds 1.0 / 0.5 / 5 / 1 points match the addendum. The (iv) subsets are 2 per class (X1) and 20 per class (X8).
- **Test loop:** identical to `phase4.py`: early stop, errors counted as success, quarantine of corrupt files, atomic `unit.npz`, `check_meta`, TF32 off via `set_execution_mode`.
- **Analysis:**
  - Everything is at 95 %; the frozen `contrast` is used.
  - Non-directional labels plus "[exploratory]".
  - Logit rules (i) and (ii); S2; clean-accuracy flag; S = 2 sensitivity.
  - The CIFAR-10 reference uses `per_config|*|s4a|best`, which is at level 0.95 (checked).
  - Holm members: X0 L1–L4, X3c, X1 ×4, X8 ×4.
- **Budget decision (dry run, read-only):** X1 82.47 h + X8 64.07 h + X-α 2.58 h = **149.12 h**, below 300 h, so the decision is "run X8".
- **Resumability:**
  - The orchestrator checks each cached run against the current freeze commit.
  - An interrupted run resumes from `last.pt`.
  - A crash between the result JSON and the `runs.json` append is safe.
- **Cross-platform paths:** pathlib throughout; run ids contain "/" but no "|".

**C. New findings**
1. **LOW — The X-α s4o arm (DV32 a) is not in the budget.**
   - Evidence: `x_budget.py:154` sets `x_alpha = sum(2*tf[c]/60 for c in tf)`, which covers 6 cells × 2 losses × one configuration (s4a) = 2.58 h. X8-S says T_max,X counts "X-α". The DV32 (a) s4o run (`phase2_xalpha.py --config s4o`, about 2.6 h) is missing.
   - Impact: none on the decision (about 151.7 h vs 300 h).
   - Fix: add a second X-α term for s4o, or state in the DV that it is charged to the main budget.
2. **LOW — Freeze coverage and enforcement for X-α.**
   - `phase2_xalpha.py` is in `X_FILES` (`x_freeze.py:33`), but it verifies only `phase2_attack` (`phase2_xalpha.py:80-81`), never the X freeze.
   - It imports `contrasts` from `scripts/phase2_g3_sensitivity.py`, which is in no freeze record (I grepped `results/code_freeze_*.json`).
   - Fix: add `scripts/phase2_g3_sensitivity.py` to `X_FILES`, and either verify `"x"` in `phase2_xalpha.py` or take X-α out of the X freeze (it is not an X1/X8 step).
3. **LOW — One fix to an auxiliary script invalidates all X artefacts.**
   - Every X artefact is tied to the exact X freeze commit: `x_orchestrate.py:72-75` (cached runs), `x_attackval_lib.py:118`, `x_eval_lib.py:89-90,99`, `x_common.py:107-109`.
   - `compatible_commits` is ignored. `phase4.py:238-239` does honour it.
   - The X freeze also hashes scripts that are already run or auxiliary: `phase2_xalpha.py`, `x_budget.py`, `x_holm.py`, `x0_x3_analysis.py`, `dv25_estimate.py`.
   - Consequence: any later fix to one of them forces a DV re-freeze. That invalidates all X training runs and caches (about 150 GPU h) or blocks step 7.
   - Fix: honour the compatible chain as phase4 does, or keep the auxiliary scripts out of the files that the X1/X8 steps verify.
4. **LOW — The X1 Δ_rec label set is an unrecorded reading.**
   - Addendum v1 X1 says "Ana 3.3 etiketleri", and main H2 uses the directional set (sign −1).
   - The code uses the non-directional set for all three contrasts (`x_analysis_lib.py:57`, `label(..., delta, None)`). Only X8.5 states non-directional explicitly, and it does so for X8.
   - This reading is not in DV30.
   - Fix: record the reading as a clarification ("netleştirme") before the freeze, or also emit the H2-style directional label for X1 rec.
5. **LOW — Some non-code inputs are read without a committed/clean check.**
   - `results/phase2/phase2_report.json` (α, K, R, c*_10): `x_attackval_lib.py:113`, `x_budget.py:142`.
   - `results/phase1_state.json` (mode): `x_attackval_lib.py:116`, `x_orchestrate.py:196`.
   - `results/phase4/per_model.json` and its `unit.npz` files: `x_analysis_lib.py:119`.
   - All are currently tracked; I checked with `git ls-files`.
   - Fix: call `PV.require_clean` on them, or record their SHA256 in `code_freeze_x.json`.
6. **LOW — `x_budget.json` is not bound to the frozen code.**
   - `x_budget.py:157-162` writes no commit, and `step_gate` (`x_common.py:144-152`) checks only that the file is committed.
   - A budget produced by a pre-freeze version would be accepted.
   - Fix: store the X freeze commit in the file and compare it in `step_gate`.
7. **LOW — The X8-S point of no return is not enforced.**
   - `is_dropped` (`x_common.py:125-126`) honours `results/x8/dropped.json` at any time.
   - X8-S forbids a cut once X8 step 6 has started.
   - Fix: refuse when `dropped.json` exists and `results/x8/attackval/` is non-empty.
8. **LOW — Attack-val caches have no protection against truncated files.**
   - `x_attackval_lib.py:88,139,143` call the frozen `pgd_run`, `noise_run` and `random_search_run`, which write npz files non-atomically.
   - Unlike `x_eval_lib`, there is no `quarantine_if_corrupt`. A kill during a write makes the resume fail with BadZipFile; it fails loudly and needs manual cleanup.
   - Fix: call `P4.quarantine_if_corrupt(path)` before each cache use.
9. **LOW — Stale docstring in a file that will be frozen.** `x_study.py:17` still says "S = 3 with spares 4..7", which contradicts DV30 (c) and `x_orchestrate.py:13-17`. Fix before the freeze.
10. **INFO — Attack-val cache key.** The cache path uses `{cell}_s1` instead of the run_id (`x_attackval_lib.py:87`). This is safe only while the slot-1 model and the freeze stay fixed.
11. **INFO — Test-derived numbers in the budget.**
    - The step-4 duration estimate uses the per-restart fractions of attacked images from Phase 4 (`x_budget.py:73-75, 114`). These depend on Phase 4 test results.
    - This is allowed by B13: the decision depends on duration only, and the margin is 149 vs 300 h.
    - Mention it in the information-state note.
12. **INFO — The Phase 4 speed estimate leans high.** The time gap between consecutive PGD files also includes noise runs, and some segments may have been throttled.
13. **INFO — GPU tests not re-run.** The 4 CUDA tests (binding bit-identity; X8.3 (i)–(iii)) were skipped because the GPU was off-limits. Run them on the GPU, and put the raw output in the freeze commit, before freezing.
14. **INFO — Smaller gaps.**
    - `x0_x3_analysis.json` does not record the code commit; it is reproducible from git (script unchanged since 8a0dff1, JSON committed in ca2c127).
    - `x_train_one.py` itself is not step-gated; only the orchestrator is.
    - `x8_power_note.py` is not frozen; it is planning only.
    - X8.6's same-size (c* vs c*) side-by-side comparison exists only as `at_cifar10_c_star_descriptive`; there is no explicit pairing.

**Verdict: READY TO FREEZE WITH FIXES.**
- Fix N2, N4 (record a DV reading) and N9 before freezing, because they touch frozen files or pre-registered outputs.
- Decide N3 (compatible chain, or narrowing what the X steps verify) before freezing; a post-freeze fix would be very costly.
- Add N1 to the budget, or note it in the DV.
- Run the 4 CUDA tests on the GPU once S-G3b has finished.
- N5–N8 are recommended hardening.
- I found no leakage, test-gating, seed, statistics or main-file integrity problem.
