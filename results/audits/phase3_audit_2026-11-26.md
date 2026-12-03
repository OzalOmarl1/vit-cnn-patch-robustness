# Phase 3 audit (independent, read-only subagent) — 2026-11-26

Audited tree: commit dc3f26e (Phase 3 finished, 25/25 done). The report below is the subagent's
hand-back text, reproduced verbatim.

---

VERDICT: PASS WITH ISSUES

Scope: an independent read-only audit of Phase 3 (25 runs: seeds 2–5 of R-A, R-B, V-B, R-Bm and V-Bm; seeds 4–5 of V-A; V-A-long seeds 1–3), plus the 8 Phase 1 final models that complete S = 5. Audit date: 2026-11-26. I did not modify any file. I ran no training, attack or test-image code. Evidence comes from Python scripts I wrote in the scratchpad (they load JSON files and hash or load checkpoints on the CPU), from read-only git commands, from `nvidia-smi --query-gpu` and from read-only Windows Update and System-event queries.

FINDINGS

1. [MEDIUM] Clean accuracy is a large confounder for H1–H3 and H4, and the mitigation in the pre-registration is mostly gone.
   - Evidence (`results/phase3_report.json` → `val_clean`; I recomputed it from the raw run JSONs and it matches exactly). Final val-clean mean (SD), S = 5:
     - R-A 95.13 (0.10), R-B 95.49 (0.22), V-A 79.71 (0.74), V-B 88.55 (0.39), R-Bm 95.46 (0.14), V-Bm 89.31 (0.30).
     - Largest pairwise gap: 15.78 pt in the H1–H3 family and 6.94 pt in H4. Both are far above the 3-pt flag in prereg §6.
   - V-A is limited by generalisation, not by training budget:
     - V-A final train loss is 0.20–0.26; R-A reaches 0.002.
     - V-A-long (2E) brings train loss down to 0.066–0.085, but val-clean rises only to 80.10 (S = 3, different seeds). That is +0.39 pt over V-A.
   - S1 (checkpoint matching) is not run in Phase 4 (DV25 (c)). Even the val-only preview shows it could not match well:
     - Nearest-checkpoint residuals reach about 10 pt. Example: R-B/s3 ep050 = 90.14 against a target of 79.71 (`s1_preview_val_only`).
     - The reason is that recipe-B ResNets already exceed V-A's final accuracy at E/4.
   - Three of six cells had their LR selected at the edge of the extended grid: V-A 0.25×, R-B 4×, R-Bm 4× (`results/lr_selection.json`). X5, the low-LR V-A follow-up, was also cancelled by DV25.
   - `docs/red_team.md` still lists S1 (§3) and X5 (§19, "tek geçerli tanım … X5") as mitigations, but DV25 cancelled both.
   - Why it matters: this is the first objection a reviewer will raise. S2 (images all models classify correctly) is the only remaining pre-registered control.
   - Fix (before Phase 4, without changing the pre-registration):
     - In red team v2 and the limitations section, state that S1 and X5 are not run (DV25) and that S2 is the only clean-accuracy control.
     - Report the V-A vs V-A-long numbers above as evidence that the gap is not a training-length artefact.
     - Make sure every H1–H4 label carries the "clean-accuracy flagged" marker if the test-subset flag fires.
     - Add a note that `s1_preview_val_only` previews an analysis DV25 cancelled.

2. [LOW] The launch log has no exit record for any of the 4 interrupted launches, so the claim in DV26 (e) is inaccurate.
   - Evidence (`results/logs/phase3_launches.jsonl`): these "start" entries have no matching "exit":
     - V-B/s2: start 2026-11-17T16:23:49Z, PID 33064
     - V-Bm/s2: start 2026-11-23T15:48:07Z, PID 13152
     - R-B/s5: start 2026-11-25T05:12:16Z, PID 15276
     - V-A-long/s1: start 2026-11-25T18:18:12Z, PID 17704
   - DV26 (e) says "Orkestratör kesilse bile başlatma log'una çıkış kaydı düşer". The `finally` block in `scripts/phase3.py:160-161` only runs when Python shuts down normally. It does not run on a hard kill, sleep or reboot.
   - Why it matters: the launch log on its own cannot reconstruct interruptions. Today the per-run segments and the text log make up for it.
   - Fix: note in `docs/deviations.md` or the Phase 3 report that exit records are missing after hard terminations, and that segments plus the `# STOPPED` log lines are the authoritative interruption record. No code change to frozen files is needed.

3. [LOW] Resume equivalence is shown by experiment; the code does not guarantee it, and part of the platform was not recorded.
   - What the code guarantees (`src/vitcnn/train.py:171-181, 234-246, 300-306`):
     - Resume restores model, optimizer, GradScaler, the step counter and every RNG stream used in training: torch CPU, all CUDA devices, numpy global, the sampler generator and the mix generator. All are saved at epoch boundaries.
     - Python `random` is not restored, but nothing in the training path uses it (only `seeding.py:34` seeds it). RandAugment, crop/flip and the DataLoader base seed use the torch global RNG.
     - My recomputation confirms continuity: `lr_at(step)` matches `lr_end` for all 6,800 recorded epochs (0 mismatches), and `skipped_steps_total` is monotone in every run.
   - What it does not guarantee:
     - The mode is "default" (`cudnn.deterministic=False`). Bitwise equality rests only on the determinism gate (R-A and V-B pilots) and the precheck. The precheck covered R-A and V-B, stopping after 1 epoch and resuming to 2 (`results/phase3_precheck.json`: weights L∞ = 0).
     - Three of the actually resumed runs are in cells the precheck did not cover: R-B/s5 at ep 54, V-Bm/s2 at ep 77 and V-A-long/s1 at ep 31. V-B/s2 at ep 125 was covered.
   - Platform changes not captured by the environment fingerprint:
     - Windows cumulative update KB5132057 (build 26300.10075) was installed 2026-11-24 18:24 UTC. It took effect at the 2026-11-25 05:44 UTC reboot (Windows Update history), so R-B/s5 segment 2 and every later run ran on a different OS build.
     - The NVIDIA driver version is not recorded anywhere in the repository. Today it is 621.24 (PnP version 32.0.16.2124, driver date 2026-07-11). No NVIDIA driver appears in Windows Update history since 2026-11-19, so a driver change is unlikely but cannot be proven.
   - Epoch-time spikes suggest occasional concurrent load:
     - V-B/s2 ep 100–125: max 65.8 s against a median of about 46 s.
     - V-B/s3 max 66.6 s, V-B/s5 max 67.6 s, V-Bm/s2 max 60.8 s.
     - DV22 already lists the effect of such load on default-mode results as unverified.
   - Fix: disclose this as a reproducibility limitation, citing DV22 (c) and DV26 (d). From now on, record the driver version and OS build in non-frozen reports (for example the Phase 4 environment). Optional: a ~10-minute precheck-style resume test for R-B and V-Bm.

4. [LOW] PROGRESS.md is out of date and does not match the artefacts.
   - Evidence:
     - The header reads "Son güncelleme: 2026-11-23" and "ŞU AN (2026-11-17 21:04)".
     - Line 13 says "Faz 3 DEVAM EDİYOR". There is no "Faz 3 bitti" entry. In fact `results/phase3_state.json` = done at 2026-11-26T05:55:44Z, and commit 9bba383 reads "Phase 3 finished (25/25 done)".
     - Line 429 still shows the LOW 8 precheck as `[ ]`, although `phase3_precheck.json` has pass = true.
     - Line 431 shows the Phase 3 compute report as pending, although `phase3_report.json` now exists.
     - PROGRESS gives local times (UTC+3) with no label, while the logs, segments and launch log use UTC. Example: the "08:44" reboot is 05:44Z.
     - PROGRESS line 21 cites freeze `cee3b99`, but the freeze record's `commit` field is 33b017a. Both are consistent (the code was frozen at 33b017a and the record was committed in cee3b99, which is what tag `train-freeze-phase3-DV27` points to), but the text should say so.
   - Fix: write a Phase 3 completion entry with numbers taken from `phase3_report.json`, tick the done items, and label the time zones.

5. [LOW] `compute_log.csv` has no Phase 2 rows, so cumulative T_max use cannot be traced from the log the pre-registration names (prereg §8: "Gerçekleşen GPU saatleri compute_log.csv").
   - Evidence: summed by phase, the log has phase0 0.912 h, phase1 31.243 h and phase3 54.563 h. Phase 2 is absent.
   - Upper bound from `results/logs/phase2_gpu_log.csv`: 6,778 samples × 30 s ≈ 56.5 h of monitored time, so the cumulative total is about 143 h, far below T_max = 700 h. Compliance is not in doubt.
   - Phase 3 compute leaves out about 4.2 min of process start-up (launch-log durations total 54.632 h against 54.562 h recorded). It also leaves out at most 4 partial epochs lost at the interruptions (each ≤ ~1 min). DV22 already says this; the effect is immaterial.
   - Fix: add a Phase 2 compute row (or an explicit bound) derived by script, and state the cumulative total against T_max in the Phase 3 report.

6. [LOW] The model cards that were due at the end of Phase 3 are missing.
   - Evidence: PROGRESS.md:430 still lists LOW 9 ("Faz 3 sonunda … model kartları") as open. No model-card file exists under `docs/` or `results/`. CLAUDE.md §5 requires one per trained model.
   - Fix: generate the cards from the run JSONs before the paper phase. Verify the template citation first.

VERIFIED OK

- Data separation:
  - `configs/split_indices.json`: train 45,000, val_clean 3,500, attack_val 1,000, occluder_pool 500. The sets are pairwise disjoint and their union is 0..49,999.
  - `scripts/train_one.py:58-65` loads `D.load_train()` only and passes `split["train"]` and `split["val_clean"]`.
  - `scripts/phase3.py::verify_data` skips `test_batch`, and `load_test_images` refuses unless `phase4=True` (`data.py:109-115`).
  - `results/test_access_log.jsonl` has no Phase 3 entry and no CIFAR-10 image access. Its only entries are the Phase 0 CIFAR-10 label draw (2026-11-10) and an X1 CIFAR-100 label draw (2026-11-25T12:15Z). The X1 draw is not Phase 3 code, but it happened while Phase 3 was running.
  - Steps per epoch match 45,000 training images: 351 at batch 128 and 87 at batch 512.
- Seeds:
  - Every run's `config.seed` equals `configs/seeds.json[cell][index]` (rule: SHA256 "seed|cell|i"). V-A-long uses its own seed list (cell "V-A-long").
  - Indices used are exactly 2–5 (V-A 4–5) and V-A-long 1–3. No spare index was used.
  - There were 0 broken runs: nonfinite_steps = 0 everywhere, and the minimum final val is 0.786, well above 0.40. The replacement rule (prereg §7 / DV16 (b)) was therefore never triggered.
  - The executed order matches `plan()` (seed index first, then cell; V-A-long last).
  - The 8 Phase 1 runs (all seed-1 models, plus V-A s2 and s3) have the correct seeds, E = 200 and the selected LR.
- Hyperparameters and code:
  - All 25 Phase 3 runs have epochs = 200 (V-A-long 400), `lr_mult` equal to `lr_selection.json` (V-A-long uses V-A's 0.25), the arch/recipe of their cell, mode "default" (matching `determinism_gate.json`), warmup None, micro_batch None (`budget_lock` null), and normalisation and ViT dimensions from configs.
  - The stored `recipe` dicts equal `RECIPES`.
  - `code_freeze.commit` = 33b017a in every run, and every segment has `freeze_name` = phase3_training. The files digest and environment equal the freeze record in all 25 runs.
  - Current frozen-file hashes and the environment still equal the record. `git diff 33b017a HEAD` on all 16 frozen paths is empty, and the tag points at cee3b99. The precheck's files and environment equal the freeze record, and the environment equals the Phase 1 freeze.
  - Every segment ran with VITCNN_DUTY = 1 and OMP/MKL threads = 1, so Phase 3 conditions were uniform.
- Resumes: four runs had two segments:
  - V-B/s2 resumed at ep 125 after a user stop (138.8 h gap).
  - V-Bm/s2 resumed at ep 77. The System event log shows the machine went to sleep at 2026-11-23 16:50:17Z and woke at 02:23Z.
  - R-B/s5 resumed at ep 54 after the Windows Update reboot.
  - V-A-long/s1 resumed at ep 31 after a user pause.
  - In each case segments are contiguous (end_epoch = next start_epoch), with no time overlap between processes.
  - History epochs run exactly 1..E with no gaps or duplicates.
  - The log has 5,600 epoch lines (22 × 200 + 3 × 400) with no duplicates, and one "resumed at epoch" line per interruption.
  - `last.pt` history equals the JSON history. Segments are identical apart from the final `utc_end` stamp.
  - No interruption fell on a frozen-checkpoint epoch.
- Checkpoints:
  - 100 Phase 3 registry keys, exactly the expected {E/4, E/2, 3E/4, E} set; for V-A-long that is {100, 200, 300, 400}.
  - All 100 files hash-match the registry. 125 files are on disk, with no .tmp files.
  - The 32 Phase 1 final-model checkpoints also hash-match.
  - The stored `epoch` field matches the file name, and `last.pt` weights equal the ep{E} weights in every run.
  - File mtimes match the epoch times. For example, V-B/s2 ep050 and ep100 are dated 11-17 and ep150 and ep200 are dated 11-23, so nothing was rewritten.
  - In the git history of `checkpoint_hashes.json`, every removed line was re-added with an identical hash (these are JSON trailing-comma edits), so no hash ever changed.
- GradScaler: skipped steps are 27–30 of 70,200 for R-A and V-A, 5–7 of 17,400 for recipe B/Bm and 61–64 of 140,400 for V-A-long. All are below 0.05 %, reported and not counted as broken, per prereg §7.
- `results/phase3_report.json`:
  - Per-run wall time and epoch sums equal the raw JSONs. Totals: wall 54.562 h, epoch-sum 52.381 h, unthrottled estimate 53.270 h, labelled as estimates per DV22.
  - Val-clean means and SDs for all 6 cells, the V-A-long summary, all 33 per-checkpoint val values and the family flags recompute exactly.
  - `compute_log.csv` Phase 3 rows equal `wall_seconds`/3600.
- The final model is the last epoch; val is not used for early stopping or selection in Phase 3.
- pytest: `results/logs/pytest_phase3_2026-11-26.txt` → 229 passed, 2 skipped.
- Already disclosed and not re-raised: Phase 3 started before the Phase 2 audit was delivered (DV27 g(iv)), and Appendix B was written after Phase 3 started (Phase 2 audit LOW 5).
