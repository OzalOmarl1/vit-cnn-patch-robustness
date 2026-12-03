# Phase 1 fixes re-audit (independent, read-only subagent) — 2026-11-13

Audited: commit d62b98f (fixes for `phase1_audit_2026-11-13.md`). Verbatim hand-back below.

---

VERDICT: RESOLVED WITH ISSUES

All 9 original findings are either addressed or deferred with an explicit plan. The prereg and the frozen code are untouched, and the committed `results/phase1_report.json` matches an in-memory recompute exactly. The fix did add one new factual error to the compute estimate, and one overclaim. There are also several smaller problems.

FINDINGS

1. [MEDIUM] The "unthrottled" estimate leaves out the validation pass and per-run overhead, and the JSON note says the opposite.
   - Evidence: `src/vitcnn/train.py:264-267` takes `train_time` right after `torch.cuda.synchronize()`, before `evaluate(...)`. So `epoch_train_seconds` has no eval time.
   - `scripts/phase1_report.py:79-82` (note copied into `phase1_report.json`) says "evaluation passes inside epochs are included in both". That is false for `sum_epoch` and `est_unthrottled`.
   - Recomputed: total `wall_seconds − sum(epoch_train_seconds)` = **1.146 h**.
   - DV22(a) says T_max "bu tahminle izlenir", so the budget tracker runs low by about 1.1 h per 30 h. The PROGRESS todo also uses this as the Phase 3 template.
   - Secondary point: p10 per cell also drops slowdowns that are not throttling. Example: the R-B pilots ran with no throttle code (duty None) but took 2562 s against an estimate of 1796 s. So the estimate means "fastest observed conditions", not "duty = 1".
   - Fix: add each run's non-epoch overhead (`wall − sum_epoch`) or measure eval time. Correct the note. In DV22, say the estimate is biased low and what p10 actually removes.

2. [MEDIUM] Overclaim about resumed runs and runtime modes.
   - `PROGRESS.md:490-492` (Savunma Notu) says the determinism gate is "kesilip devam eden koşuların ... sonucu değiştirmediğine dair ilk kanıtımız". The gate pairs (`lr/R-A/x1.0`, `lr/V-B/x1.0` and their `detgate` reruns) were never interrupted. `phase1_report.json` → `runs_with_restarts` lists only V-A/x0.5, V-B/x2.0, V-Bm/x2.0, R-A/s1 and R-B/s1.
   - This contradicts DV22(c) ("Doğrulanmamış: ... kesintili koşuların ... bit düzeyinde aynı olup olmadığı") and audit LOW 8.
   - `docs/faq.tr.md` S15, first sentence, states as fact that mode changes, including gaming, change only duration. DV22 lists the cuDNN/VRAM mechanism as unverified.
   - Fix: drop "kesilip devam eden" from the Savunma Notu, and hedge S15's first sentence ("kanıtlarımız ... gösteriyor; oyun/VRAM etkisi doğrulanmadı").

3. [LOW] Red team 20 (and the PROGRESS flag bullet) leave the S1 target and scope unclear.
   - R-Bm is not in the H1–H3 family. Prereg §6 defines the flag per contrast ("bir karşıtlığa giren hücreler").
   - Read per contrast, H4's lowest cell is V-B (88.03). S1 then matches it well: nearest frozen checkpoints are R-B ep50 at 1.43 pt, R-Bm ep50 at 1.86 pt and V-Bm ep150 at 0.43 pt.
   - Read globally (target V-A 79.81, my recompute): R-B 9.65 pt, R-Bm 10.08 pt.
   - The limitation is also scoped to "H1/H3", but H2 contrasts in the same family also involve R-B.
   - Fix: state which reading of §6 is used, and scope the limit to H1–H3 (and to H4 only under the global reading).

4. [LOW] Audit finding 5 is only partly fixed.
   - The audit asked for "the mode(s) each run used". DV22(b) gives only a global sequence and says "koşu başına mod kaydı yok".
   - DV22's claim "2026-11-12 öğleden sonra ... oyun (CS2)" has no source in the repo. Grep finds CS2 only in DV22.
   - The user memory `runtime-modes.md` says every mode switch restarts the orchestrator. So the 4 V-B/x2.0 relaunches (log 652-659, labelled "neden kayıtsız") may have been mode switches.
   - DV22(c)'s "farklı ... çalışma modları altında da tuttu" does not show that the gate pairs spanned gaming mode or OMP=1.
   - Fix: map each run to its mode from `gpu_log.csv` timestamps, or say explicitly "per-run mode unknown" and narrow the (c) claim.

5. [LOW] The interruption parser misses launches that crash before printing `>>`.
   - The psutil fail-closed launch (log 1480-1498, `RuntimeError: frozen files ... changed`) is missing from `other_lines`.
   - The PROGRESS table counts R-B/s1 "Başlatma 4" against 5 process starts. The prose mentions the crash.
   - Fix: also capture `Traceback`/`RuntimeError` lines.

6. [LOW] `phase1_report.py` crashes when given a relative `--log`, which is the form its own docstring shows.
   - Raw: `relative --log FAILS: ValueError 'results\\logs\\phase1_2026-11-11.log' is not in the subpath of 'F:\\<anon>\\...'`
   - Cause: `log.relative_to(ROOT)` at line 122.
   - Fix: `Path(a.log).resolve()`.

7. [LOW] Wording and housekeeping:
   - Phase table row 1 says "MEDIUM bulgular düzeltildi". MEDIUM 3–4 were documented as limitations, not fixed.
   - `PROGRESS.md:86` says "son kayıt 14:31:41". The last `thermal_log.csv` row is 14:32:11; 14:31:41 is the last event. This error came from the audit.
   - The 2026-11-13 decision-log row sits above the 2026-11-11 row.
   - The new tests cover only `pctl`, `cell_of` and `thermal_section`. `compute_section`, `interruptions_section` and `checkpoint_section` have no tests.
   - Not introduced by this commit: `PROGRESS.md:59` has `\t` corruption ("scripts<TAB>hermal_guard.py"), already present in a98ffad.

VERIFIED OK
- Report reproducibility: imported the module, rebuilt every section in memory, compared with the committed JSON → `EQUAL: True`.
- Totals: 31 runs; wall 31.242 h, sum_epoch 30.096 h, est 25.325 h. The phase1 rows of `compute_log.csv` sum to 31.243 h.
- Thermal:
  - Segments `[30.0, 330.0]`, total 360 s, 11 PAUSE events.
  - The only counter reset is at 14:19:32, so the segment split is correct for this CSV.
  - Six PAUSE events follow the OMP=1 restart (14:24:26, 14:25:36, 14:26:32, 14:28:13, 14:29:44, 14:31:10), matching `PROGRESS.md:78`.
- Interruptions match the raw log:
  - V-A/x0.5: 5 launches, resumed at 10/14/16/46 (lines 365-419).
  - V-B/x2.0: 5 launches, resumed at 15 ×4 (636-659).
  - V-Bm/x2.0: 2 launches, resumed at 23 (1008-1034), with `exit -1` at 1032.
  - R-A/s1: lines 1167/1168.
  - R-B/s1: resumed at 109/111/162 (1370-1559).
- "resumed at epoch N" semantics: `train.py:220-223` sets `start_epoch = st["epoch"]`, the number of completed epochs. So the interrupted epoch was 112, and the PROGRESS correction is right.
- Checkpoint and final accuracies:
  - ep50/100/150/200 values match the audit (e.g. R-B 89.46/92.94/95.06/95.26).
  - Final values: R-A 95.14, R-B 95.26, V-A 79.54/80.29/79.60 (mean 79.81), V-B 88.03, R-Bm 95.43, V-Bm 89.40.
  - Flag 15.45 / 7.40, matching `phase1_summary.json`.
- LR: selections R-A 1, R-B 4, V-A 0.25, V-B 1, R-Bm 4, V-Bm 1. V-A rises monotonically over the finite points. R-Bm 4× vs 2× = 0.057 pt = 2.0 of 3,500 images. The gate passed in default mode with diff 0.0 and L∞ 0.0.
- Prereg frozen: `git diff --name-only prereg-v1 HEAD -- docs/preregistration.tr.md` is empty. SHA256 F5C8619E…A46A3A matches PROGRESS.
- Frozen code untouched: the commit changes 8 files, none in `TRAINING_FILES`/`ATTACK_FILES`. `verify_freeze('phase1_training')` → "OK commit 718fd5d". No packages were installed.
- Tests: pytest with CUDA hidden → `122 passed, 1 skipped` (119 + 3 new). The working tree is clean.
- Audit log:
  - Every PROGRESS line it cites matches a98ffad exactly: line 3 "2026-11-12", line 50 "duraklama süresi düşülür", lines 67-68 "duraklama yok", lines 76-77 "14:24–14:27".
  - It has 4 MEDIUM and 5 LOW.
  - Its numbers match my recomputation.
  - So the verbatim claim is internally consistent.
- LOW 6–9 are deferred with concrete pre-Phase-3 / end-of-Phase-3 items in "Yapılacaklar".
- The `PROGRESS.md:50` false statement is struck through and corrected. "duraklama yok" and "ep 111" are corrected.

UNVERIFIED
- That the audit log matches the original hand-back word for word (I have no copy of the original).
- When CS2 ran, and the cause of the V-B/x2.0 relaunches and of the ~14:07 and ~15:00 stops.
- The ~4-minute freeze, and the claim that some pauses came from "kontrol betiğimin yükü".
- Which runtime modes the gate-pair runs used.
- Bitwise resume equivalence in default mode (needs GPU training).
