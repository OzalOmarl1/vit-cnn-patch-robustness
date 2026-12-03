# Phase 1 second re-audit (independent, read-only subagent) — 2026-11-13

Audited: commit cf197e5 (fixes for `phase1_reaudit_2026-11-13.md`). Verbatim hand-back below.

---

VERDICT: RESOLVED WITH ISSUES

All 7 re-audit findings are addressed. The numbers are correct and reproducible, the prereg and frozen code are untouched, and tests pass. One overclaim from old finding 2 is still there in `docs/faq.tr.md` S15. There are also a few small new wording and robustness problems.

FINDINGS

1. [MEDIUM] Old finding 2 is only partly fixed: FAQ S15 still claims evidence it does not have.
   - Evidence: `docs/faq.tr.md` S15 now opens "Kanıtlarımız, kesinti ve mod değişikliklerinin (kısma, CPU iş parçacığı sayısı) hesaplamayı değil süreyi değiştirdiğini gösteriyor". The same answer then says resume equivalence ("kesilip devam eden bir koşunun … aynı olup olmadığı") is not verified. So "kesinti" is claimed as shown and as unshown in the same paragraph.
   - "kısma" is also not tested. All four gate runs ran at duty 1.0: both detgate reruns, `lr/V-B/x1.0`, and `lr/R-A/x1.0` (on 05c2e4e, before the throttle existed). No run at duty < 1 was ever compared bitwise. The only support is the design argument in DV19 (the throttle only sleeps).
   - The Savunma Notu itself is now correct.
   - Fix: drop "kesinti" from the first sentence. Change "kısma" to "kısma tasarım gereği yalnızca bekleme ekler (ampirik test yok)", or similar.

2. [LOW] DV22(c) overstates which gate pairs span the two freeze commits.
   - "belirlenimcilik kapısı (R-A ve V-B) … iki farklı dondurma commit'i (05c2e4e, 718fd5d) arasında tuttu."
   - The `code_freeze.commit` fields show only the R-A pair spans both commits: `lr/default/R-A/x1.0` is on 05c2e4e and its rerun on 718fd5d. Both V-B runs are on 718fd5d.
   - The same sentence says the gate runs' mode is unknown. In fact their duty is recorded (1.0, or no throttle), so the gate also says nothing about duty < 1.
   - Fix: "R-A çifti iki commit arasında, V-B çifti 718fd5d altında; dört kapı koşusunun görev oranı 1".

3. [LOW] DV23 and red team 20 do not say the S1 reading was fixed after Phase 1 val numbers were seen, and they leave out the alternative reading's result.
   - The per-family reading is faithful (see VERIFIED). But it was put in writing after the val accuracies were known, and it is the reading that makes H4 look well-matched.
   - Under the global reading (target V-A 79.81), H4's nearest checkpoints leave R-B +9.65, R-Bm +10.08 and V-Bm +5.31. None of the changed documents states this.
   - The re-audit fix asked to scope the limit "to H4 only under the global reading". That was not done.
   - Fix: in DV23, add one clause saying the reading was set after Phase 1 val was seen (test data untouched), and give the global-reading H4 residuals as a sensitivity note.

4. [LOW] The "start-up" wording and the upper-bound label for overhead are not quite right.
   - In `src/vitcnn/train.py`, `t_run` starts at line 205, after model build, optimizer setup and DataLoader construction. Interpreter start-up, data loading and the freeze check in `phase1.py` happen before that.
   - So `wall_seconds` and the overhead term include only the post-`t_run` part of start-up (mostly `last.pt` loading). The script docstring, the JSON note and DV22(a) say overhead includes "start-up / başlatma".
   - Fix: write "resume-time loading (process start-up and data loading are not recorded)".

5. [LOW] Parser coverage and docstring.
   - On the real log, `other_lines` captures the crash only through the `RuntimeError` line (1497). Line 1480 is ".venv\Scripts\python.exe : Traceback …", which the `startswith("Traceback")` branch never matches; only the synthetic test exercises that branch.
   - `^\w*(Error|Exception)\b` misses qualified names such as `torch.cuda.OutOfMemoryError`, and also `KeyboardInterrupt`.
   - The module docstring "Outputs" list was not updated: it still says interruptions record "'exit' lines" and does not list `s1_preview_val_only`.
   - Fix: use `re.search(r"\bTraceback\b|(Error|Exception|KeyboardInterrupt)\b:?", line)` or similar, and update the docstring.

6. [LOW] The CS2 epoch range is cut short.
   - DV22(b) cites "epoch 190–196, 79–111 sn".
   - The slowdown actually covers ep 189–199 (57.2 to 118.4 s; ep 197–199 = 118.4/114.9/106.4 s), and ep 200 is back to 35.7 s.
   - The current statement is not false, but it leaves out the peak.
   - Fix: "ep 189–199, 57–118 sn".

VERIFIED OK
- Compute totals:
  - I recomputed these independently from `results/runs/phase1/**.json` (31 runs; my p10 via numpy, the script's own `pctl` not used).
  - wall 31.2421 h, sum_epoch 30.0961 h, overhead 1.1460 h, est 26.4707 h (epoch part 25.3247 h). No run has negative overhead.
  - These match the committed JSON and PROGRESS ("31,24 / 30,10 / 1,15 / 26,47").
  - The note now says correctly that `epoch_train_seconds` excludes validation (`train.py:264-267`), that `evaluate` is not throttled, and that the epoch part is biased low.
- Reproducibility: rebuilding every section in memory by importing the module gives EQUAL True for compute, thermal, interruptions, val_clean_at_frozen_checkpoints_pt and s1_preview_val_only.
- Relative `--log`: `interruptions_section(Path("results/logs/phase1_2026-11-11.log"))` now works and returns `results/logs/phase1_2026-11-11.log`.
- S1 recompute, independent of the module:
  - Cell means: R-A 95.143, R-B 95.257, R-Bm 95.429, V-A 79.810, V-B 88.029, V-Bm 89.400.
  - H1–H3 family (target V-A): R-A ep50 +1.362, R-B ep50 +9.648, V-B ep100 +2.333.
  - H4 family (target V-B): R-B ep50 +1.429, R-Bm ep50 +1.857, V-Bm ep150 +0.429.
  - All match the JSON, PROGRESS "Faz 1 sonuçları" and red team 20 ("≈10", "birkaç puan", "<2 puan").
- DV23 is a faithful reading of the prereg, not a change:
  - Prereg §6 defines the flag over "bir karşıtlığa giren hücreler".
  - In §3, Δ_arch, Δ_rec and Δ_int each use all four of R-A, R-B, V-A and V-B. So the per-contrast and per-family readings are the same for H1–H3, and the statement "R-B üç karşıtlığın hepsine girdiği" is correct. Δ_cm uses R-B, V-B, R-Bm and V-Bm.
  - The same grouping exists in `scripts/phase1.py` at 718fd5d (2026-11-11) and at 05c2e4e, i.e. before the results.
  - Red team 20 is now scoped to H1–H3 / R-B.
- Savunma Notu Faz 1: "kesilip devam eden" was removed, and the note now says resume equivalence is not yet shown.
- DV22(b) now says "Koşu başına çalışma modu bilinmiyor" and gives the source. It is true that run JSONs keep only the last process's duty (`train.py:280,301`).
- CS2 evidence:
  - The epoch times are in the log (lines 1587–1593: 96.3, 79.1, 88.2, 102.7, 93.5, 95.9, 110.5 s).
  - R-B/s1 ended at 15:47:24 (mtimes of `ep200.pt` and the JSON), which is consistent with a 15:42 observation during the slowdown.
- Interruptions:
  - `other_lines` now includes line 1497 (`RuntimeError: frozen files …`). R-B/s1 has 4 launches, resumed at [109, 111, 162].
  - The PROGRESS table entry "4 (+1)", lines 1480–1498 and 1497 matches the log.
  - The V-B/x2.0 note is hedged.
- Housekeeping:
  - The `\t` corruption in `scripts\thermal_guard.py` is fixed.
  - "son olay 14:31:41, son satır 14:32:11" is corrected.
  - The 2026-11-13 decision row now sits after the 2026-11-11 rows.
  - The phase-table wording now says MEDIUM 1–2 were fixed and 3–4 were recorded as limitations.
- New tests: there are 4, covering `compute_section` (overhead + p10), `interruptions_section` (launch/resume/crash), `checkpoint_section` and `s1_preview_section`.
- Pytest (CUDA hidden): `126 passed, 1 skipped in 15.88s`. The working tree is clean.
- Frozen files:
  - `git diff --name-only prereg-v1 HEAD -- docs/preregistration*.md` is empty.
  - cf197e5 changes 8 files, none in `TRAINING_FILES` or `ATTACK_FILES`.

UNVERIFIED
- The `cs2.exe` process-list observation at 15:42, and that CS2 caused the slowdown. The log has no timestamps; there is only the session claim.
- That `results/logs/phase1_reaudit_2026-11-13.md` is word-for-word the original hand-back. Its content does match the re-audit findings as I read them.
- Bitwise resume equivalence, and whether duty < 1 or game VRAM pressure changes computation. Both need GPU runs.
