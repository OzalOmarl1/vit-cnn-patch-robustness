# Independent audit of the X1/X8 implementation (2026-11-25, read-only sub-agent; verbatim)

Audited commit range: up to 0e24a0b. Verdict: READY TO FREEZE WITH FIXES.

**Independent audit of the X1/X8 implementation (read-only)**

Process disclosure: I ran the requested pytest command (39 passed, 0 skipped). I tried to hide the GPU with `$env:CUDA_VISIBLE_DEVICES=''`, but PowerShell 5.1 deletes a variable set to an empty string. So the 4 CUDA tests did run on the GPU. They are tiny 1-epoch runs and write only to `tmp_path`. Phase 3 was training at the same time. `git status` afterwards shows only Phase 3's own live files changed: two `phase3/train/V-B/s5` hash entries, logs and the state file. No project file was touched by me.

The frozen-code pieces check out:
- The `train_run` rebinding is complete. `train_run` looks up `build_model`, `Mixer`, `TrainTransform` and `BROKEN_ACC` at call time, and nothing else in it assumes 10 classes. `evaluate` and `margin_of` work for any class count.
- `load_model_x` checks the head size.
- The seed strings, per-image split names, cache paths without "|", the c* rule (identical to `phase2.py`) and the pair labels are correct.
- DV13 (i)–(iii) is placed correctly: early stop only on test, and errors count as success on test (`effective_success`).
- The X-T (i)–(iv) thresholds and subsets are right, the test loop is identical to `phase4.py`, and the 95 % levels are right.
- The X0 L1–L4 weights, identities and caution rule are correct, and X3a uses B = 10,000 with seed 20261110.

Findings:

1. **MEDIUM — `scripts/x_analysis_lib.py:104-109, 97`. The Δ_int^logit sign label against CIFAR-10 (required by X8.6) is never produced.**
   - `cifar10_reference` leaves out `int_logit` because the main H3-logit is at 98.33 %. `concordance_pairs` then silently skips the sign label for CIFAR-10 vs X8 and for CIFAR-10 vs X1.
   - The module docstring says Δ_int^logit "gets sign labels"; that is true only for the X1-vs-X8 pair.
   - Why it matters: this is a pre-registered output, and changing analysis code after the freeze needs a DV.
   - Fix: recompute the CIFAR-10 Δ_int^logit at 95 % from `results/phase4/per_model.json`. Use the frozen `load_data`, `contrast(W_INT, m_logit, ALPHA=0.05)` and the same bootstrap seed, then pass it in as `ref["int_logit"]`.

2. **MEDIUM — `scripts/x_orchestrate.py:45, 141-154` (and docstring line 13). The spare-seed rule does not match prereg 7 + DV16b as inherited by X-K.**
   - The rule is: at most 2 replacements (i = 4, 5). On a third failure the cell continues with a reduced S_c. Extra spares (6, 7, …) are used only while fewer than 2 valid runs remain.
   - The code instead uses spares 4–7 for any broken slot, which can restore S_c = 3 where the rule gives 2. It also stops at 7 even if fewer than 2 valid runs exist.
   - `tests/test_x1.py:15-25` encodes the wrong rule.
   - Fix: count broken runs per cell. Allow at most 2 replacements; after that, add spares only while valid runs < 2, with no fixed cap. Update the test.

3. **MEDIUM — `scripts/x_analysis_lib.py:186-188`. The X8-Y sentence rule can be bypassed.**
   - If X1 was run but `results/x1/analysis.json` does not exist yet, `x1=None` and the "two datasets" sentence becomes eligible. X8-Y forbids this whenever X1 was run.
   - Fix: when `results/x1/` contains training or test outputs, require `x1/analysis.json` (fail closed). Use `None` only when X1 was formally dropped.

4. **MEDIUM — `scripts/x_budget.py:39, 78` and `x_orchestrate.check_preconditions`. The budget does not follow the X8-S B13 method, and its decision is not enforced.**
   - B13 says attack rows use the **Phase 4** measured speed (Phase 2 only as a fallback). The code always uses Phase 2 `t_full` and adds a 1.05 overhead factor that is not in the method.
   - No step checks that `results/planning/x_budget.json` exists, is committed, and says "run X8" before X1/X8 training (orchestrator), X8 data prep, attack-val or test.
   - Practical impact on the decision is probably small (estimate ≈ 120 h vs 300 h), but the step-4 rule is mechanical and pre-registered.
   - Fix: derive the per-image speed from the Phase 4 per-unit timings and drop the overhead factor (or record it as a DV). Add a precondition that reads `step4_decision` and refuses X8 steps when it says "drop X8".

5. **MEDIUM — `scripts/x8_make_test_subset.py:41`. The X8 data configs are not anchored to the freeze.**
   - This script writes `split_indices_x8.json`, `normalization_x8.json`, `test_subset_indices_x8.json` and `data_provenance.json` without `verify_freeze("x")`. `x8_convert_svhn.py` does check the freeze.
   - `verify_data_configs` (`x_common.py:77`) only checks that the configs agree with a provenance file that is itself unfrozen. Nothing proves they came from the frozen code.
   - Fix: call `verify_freeze("x", expected_files=[...x8 scripts...])` at the start and write `freeze_commit` into `data_provenance.json`. Have `verify_data_configs` require that commit to equal the current X freeze commit.

6. **MEDIUM — step order across studies is not enforced.**
   - X8-S places X8 inside the global X4 steps. X1 attack-val (step 6) and X1 test (step 7) can currently run before X8 training (step 5) or X8 attack-val (step 6). `x_attackval_lib.py` only enforces "X8 after X1".
   - Why it matters: if X1 attack-val or test results exist while X8 is still in step 5, a later cut of X8 can be influenced by results. X8-S forbids that, but the code does not prevent the situation.
   - Fix: unless X8 was dropped at step 4, X1 step n should wait until X8 step n−1 is done. Or record the chosen reading in PROGRESS/DV.

7. **LOW — `x_orchestrate.py:162`.** `results/x1/` already exists (it holds `data_provenance.json`), so a missing `state.json` makes the X8 check crash with FileNotFoundError instead of giving a clear message. It fails closed, but the message is opaque. Fix: test for `state.json` explicitly.

8. **LOW — `scripts/x_eval_lib.py:151-153`.** The noise control also runs at the descriptive CIFAR-10 c*. X8.4 (4) lists noise only at c*_svhn and says "Başka yapılandırma koşulmaz". Fix: run noise only for the primary configuration, or record the extra run as harmless.

9. **LOW — `scripts/x0_x3_analysis.py:143, 157`.** X3b mixes two coordinate conventions: the patch centre uses pixel indices (x + (s−1)/2), while the image centre is (16, 16), which belongs to continuous coordinates. In index coordinates the image centre is 15.5. The distances are asymmetric as a result. Fix: use x + s/2 against 16 (or x + (s−1)/2 against 15.5) before the cut points are frozen.

10. **LOW — `tests/test_x_common.py:99`.** The static test-access regex does not catch the constant `TEST_NPZ`, so any `x8_*` or `x_*` file could open the SVHN test file through `XD.TEST_NPZ` without being flagged. The allow-list is also shared across studies, but B5 wants a per-study X8 list. Fix: add `TEST_NPZ` to the pattern and split the allow-lists.

11. **LOW — `tests/test_x8.py:88-103`.** X8.3 test (i) should run on "küçük bir CIFAR-10 alt kümesinde" (a small CIFAR-10 subset). The test uses random uint8 data with ViT/recipe B only. Fix: use a CIFAR-10 training subset, or note the difference.

12. **LOW — docstrings.**
    - `x_study.py:21` says "verified at every step", but `x_analysis_lib.main` does not call `verify_data_configs` and does not check the per_model freeze commit.
    - The `x_orchestrate.py` docstring attributes "spares 4–7 in turn" to DV16b (see #2).
    - `x_common.py:15`: the bit-identity claim holds only for ViT, recipe B, deterministic mode, and only when CUDA is present.

13. **LOW — `x8_make_test_subset.py`.** It stores `test_class_counts_full`, a statistic of the full test labels. That goes beyond what the subset draw needs. It is harmless, but it should be declared in the info-state note.

On design choices (a)–(c):
- **(a) Rebinding:** sound and complete. It runs in a fresh subprocess and is restored in `finally`. One cosmetic issue: the frozen `broken_reason` string says "val_clean_below_40" even under X1's 10 % threshold. The provenance records the actual threshold, so this is acceptable.
- **(b) X8 data configs after the freeze:** a defensible reading. X8-S puts data preparation at step 5, after the step-4 freeze, and X8.2 only asks for committed SHA256s. But the main 2.3 practice froze the split configs, so record it as a clarification ("netleştirme") in DV29 or PROGRESS. Also apply #5; without it the reading is weak.
- **(c) X1 setup before the freeze:** allowed. The label read happened before X1 training, as required, and is logged on 2026-11-25. Record the information state. After the freeze, re-run `x1_setup_data.py`: its idempotent checks will show that the frozen code reproduces the configs, and no new label read happens because the subset already exists.

Overall verdict: READY TO FREEZE WITH FIXES (fix #1–#5 before freezing, because changing analysis or data code after the freeze needs a DV).
