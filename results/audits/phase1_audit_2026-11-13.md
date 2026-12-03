# Phase 1 audit (independent, read-only subagent) — 2026-11-13

Audited tree: commit a98ffad (Phase 1 finished). The report below is the subagent's
hand-back text, reproduced verbatim.

---

VERDICT: PASS WITH ISSUES

I found no leakage, no seed misuse, no LR-rule violation and no checkpoint tampering. The core Phase 1 outputs check out (details under VERIFIED OK). The issues are in compute reporting, in documentation consistency, and in scientific weaknesses that reviewers will raise.

FINDINGS

1. [MEDIUM] `compute_log.csv` reports wall-clock time as "gpu_hours", and the PROGRESS claim that pauses are subtracted is false.
   - Evidence: `scripts/phase1.py:84-101` (`reconcile_compute`) writes raw `wall_seconds`. The Phase 1 total is 31.243 h. The sum of run `wall_seconds` is 31.242 h, so nothing is subtracted.
   - `wall_seconds` includes three kinds of time that are not GPU work:
     - DV19–21 throttle pauses and gaming-mode slowdowns. `lr/default/V-A/x0.5` = 0.848 h vs `x1.0` = 0.430 h, same config. Its epochs 11–46 took 42–122 s vs ~29 s unthrottled.
     - Thermal-guard suspensions. R-B/s1 epochs 114 and 115 took 72.7 and 92.7 s vs ~32 s.
     - It also drops interrupted partial epochs, such as R-B/s1 epoch 112.
   - `PROGRESS.md:50` says "Hesaplama raporunda duraklama süresi düşülür". That is not implemented.
   - `thermal_log.csv` `paused_seconds_total` resets to 0 when the guard restarts (14:19:32). The true logged pause is 30 + 330 = 360 s, not 330 s. The ~4 min suspend-count freeze is not in the log at all.
   - Why it matters: CLAUDE.md requires actual GPU hours. DV19 says T_max applies to unthrottled compute, which the log cannot show.
   - Fix: relabel the column as wall-clock. Add separate columns for throttle pause, thermal pause and estimated unthrottled time, summing guard segments. Correct `PROGRESS.md:50`.

2. [MEDIUM] PROGRESS.md is stale and has Phase 1 statements that conflict with the logs.
   - Evidence of staleness:
     - The phase table still says "1 | Pilot eğitim | Başlamadı".
     - "Mevcut durum" says the next step is Phase 1, and "Son güncelleme" is 2026-11-12. HEAD a98ffad (2026-11-13) finished Phase 1 but did not touch PROGRESS.
     - There are no LR selections, val accuracies, flag values, compute totals or Phase 1 Savunma Notu.
   - Evidence of conflicts:
     - Line 68 says "duraklama yok" after the OMP=1 restart. `thermal_log.csv` shows 6 PAUSE events after it (14:24:26, 14:25:36, 14:26:32, 14:28:13, 14:29:44, 14:31:10).
     - Lines 76-77 say "14:24–14:27"; the log runs to 14:31:41.
     - Line 67 says "ep 111 yarıda kesilen kısmı". The log says "resumed at epoch 111", so the interrupted epoch was 112.
   - Unlisted restarts:
     - `lr/default/V-B/x2.0` restarted 4 times at epoch 15 without finishing an epoch (log lines 652-659).
     - `V-A/x0.5` resumed at epochs 10, 14, 16 and 46. DV20/21 cite only epochs 11–15.
   - Fix: update PROGRESS from the results files, and give a complete per-run interruption table with log line references.

3. [MEDIUM] The LR selection follows the rule exactly, but 3 of 6 cells ended on the extension edge, and V-A is still improving at that edge.
   - Evidence from `lr_selection.json`:
     - V-A: 2.0× NaN, then 1.0× 63.40, 0.5× 70.66, 0.25× 74.71. Accuracy rises steadily as the LR falls, and selection stopped at the one allowed extension.
     - R-B: 4.0× 91.20 vs 2.0× 90.97.
     - R-Bm: 4.0× 91.743 vs 2.0× 91.686, a 0.057 pt gap, which is 2 of 3,500 images.
   - Why it matters: V-A's best LR probably lies below the grid. The 15.4-pt clean gap, and so Δ_arch and Δ_int, may partly come from tuning. This is a predictable "under-tuned ViT-A" objection.
   - Fix: do not change the pre-registered selection. Add it to red_team and limitations. Any lower-LR V-A probe must be labelled exploratory and kept out of the confirmatory analysis.

4. [MEDIUM] The clean-accuracy confound is large, and the pre-registered S1 checkpoint matching cannot close it for recipe-B ResNets.
   - The flag is computed correctly: 15.45 pt for H1–H3 and 7.40 pt for H4.
   - The S1 target is the V-A mean, 79.81. Val-clean at the frozen checkpoints (epochs 50/100/150/200) is:
     - R-A: 81.17 / 89.26 / 92.63 / 95.14
     - R-B: 89.46 / 92.94 / 95.06 / 95.26
     - R-Bm: 89.89 / 93.06 / 95.20 / 95.43
     - V-B: 68.94 / 82.14 / 86.03 / 88.03
   - So R-B and R-Bm keep a residual gap of about 10 pt at their closest checkpoint.
   - Fix: state this now in red_team and the Phase 1 report as a known limit of S1. No change to the prereg.

5. [LOW] Runtime-environment changes are claimed "result-neutral, sapma kaydı yok" without a consolidated record.
   - The changes: OMP/MKL threads 12→4→1, VITCNN_DUTY 0.75/0.5/1, process priority and E-cores, thermal suspension, and the psutil install/uninstall.
   - Evidence for neutrality is decent but partial:
     - The determinism gate was bitwise identical across code versions and runtime modes.
     - `thread_invariance_2026-11-12.log` shows the same hash at 12, 4 and 1 threads, but for only the first 10 batches of one seed.
   - Untested mechanism (UNVERIFIED): VRAM pressure from a game could make cuDNN fall back to a different algorithm when workspace allocation fails, which would change numerics in default mode.
   - Fix: add a DV "clarification" entry listing the mode(s) each run used and the evidence.

6. [LOW] Per-run provenance records only the last process segment.
   - `V-A/x0.5` ran under freezes 05c2e4e → b2e144a → 03bba90 → 718fd5d. Its JSON records only 718fd5d, and `throttle.paused_seconds_this_process` covers only the final process.
   - Fix: append a per-segment record (freeze commit, duty, thread env, start/end epoch) on every resume before Phase 3.

7. [LOW] Some process stops have no recorded cause.
   - Stops on 2026-11-12 at ~14:07 and ~15:00 left no error line. There were also the four aborted V-B/x2.0 launches and an "exit -1" (log line 1032).
   - Integrity is intact (atomic writes, hashes OK), but the cause is unknown.
   - Fix: for Phase 3, log the start and exit code with a timestamp for every launch.

8. [LOW] Resume equivalence is tested only in deterministic mode on synthetic data (`tests/test_train_resume.py:39-62`).
   - All 8 final models and several pilots were resumed in default mode. Bitwise equality is inferred from the gate, not shown.
   - Fix: a cheap default-mode check on real data (a short straight run vs an interrupted run) before Phase 3.

9. [LOW] No model cards yet for the 8 trained models, which CLAUDE.md §5 requires.

VERIFIED OK
- **Test-set isolation:** `results/test_access_log.jsonl` has only the Phase 0 labels entry (2026-11-10T20:22:50Z). `verify_data` skips `test_batch` (`phase1.py:208`). Grep finds no test loaders in the Phase 1 paths. The static test passes.
- **Split:** I recomputed `make_split` from the training labels; it equals `configs/split_indices.json` (45,000 / 3,500 / 1,000 / 500, pairwise disjoint, union 50,000, val 350 per class). All runs use the same `train_one.py` slicing.
- **Seeds:** all 66 entries in `seeds.json` re-derive from `SHA256("seed|c|i")[:4]`. Run seeds match: R-A 4215465689, R-B 2987721347, V-A s1/s2/s3 2758408019 / 3778974006 / 1177194908, V-B 531804792, R-Bm 3430887818, V-Bm 831050429. No broken training runs, `replacements = {}`. V-A seeds 2–3 trained for 200 epochs at 0.25×.
- **LR rule:** recomputed by hand for all 6 cells, including the tie tolerance, the edge extension and DV9/DV17. Selections match: R-A 1, R-B 4, V-A 0.25, V-B 1, R-Bm 4, V-Bm 1. V-A 2× was correctly treated as a failed point (305 non-finite steps).
- **Pilot settings:** 50 = ⌊200/4⌋ epochs, warmup 2 for B/Bm and 0 for A, selection on final-epoch val-clean.
- **Determinism gate:** follows prereg 2.6 step 1 (R-A and V-B 1× pilots rerun, tolerance 0.1 pt). I recomputed it independently from the `last.pt` files: histories identical, `torch.equal` on every tensor, L∞ = 0.0 for both cells. This holds across freeze 05c2e4e → 718fd5d and across runtime modes.
- **Recipes and fairness:** `recipes.py:52-57` matches the prereg 2.3 table for A, B and Bm. All final runs use E=200, the recipe-default warmup, full batch (micro_batch null) and default mode. Parameters: ResNet-18 11,173,962 vs ViT 11,137,290 (−0.33%).
- **Final accuracies:** I re-evaluated the val-clean accuracy of all 8 `ep200.pt` files on CPU in fp32. All match the JSONs exactly (e.g. V-A s1 79.5429, V-B 88.0286). `ep200.pt` equals `last.pt` for all 8.
- **Clean-accuracy flag:** recomputed. Cell means are over the available seeds, with max pairwise differences of 15.448 (H1–H3) and 7.400 (H4), threshold > 3. It is labelled preliminary and val-clean only, as prereg §6 requires.
- **Checkpoint integrity:** all 32 entries in `checkpoint_hashes.json` re-hashed: 32 OK, 0 missing, 0 unregistered `ep*.pt`, no `.tmp` files. The mtimes are in sequence, so nothing was overwritten.
- **Code and environment freeze:** `verify_freeze('phase1_training')` passes now. All 31 run JSONs carry an environment equal to the record (`installed_sha256` 3a6b22b9…). The R-A/R-B pilots ran under 05c2e4e; everything else under 718fd5d. The DV19–21 chain is marked compatible. `git diff 05c2e4e 718fd5d` touches only the throttle and freeze plumbing, nothing that changes results. The psutil incident was caught fail-closed (log lines 1480-1498).
- **Compute log:** the Phase 1 rows equal the run `wall_seconds` (31 rows, 31.243 h). The PROGRESS figure of 10.9 h at 16:10 matches `compute_log` at b629503 (10.917).
- **Tests:** `pytest` with CUDA hidden, cache off and bytecode off: 119 passed, 1 skipped (the GPU resume module). The working tree is clean.

UNVERIFIED
- That the resumed default-mode runs are bitwise identical to uninterrupted ones. No reference runs exist, and I was not allowed to train. The GPU resume tests were skipped because I could not use the GPU.
- Which runs overlapped gaming or VRAM pressure, and whether cuDNN changed algorithms. There is no per-run record of modes.
- The causes of the unexplained process stops. The log has no error lines.
- The exact length of the "~4 min freeze". It is not in `thermal_log.csv`.

---
Note (main session, not part of the audit): in the main session's own pytest run
(GPU visible) the single skipped test is `tests/test_thermal_guard.py` (psutil is
absent from `.venv` by design). The audit ran with CUDA hidden and names a different
skipped module; this difference was not reconciled.
