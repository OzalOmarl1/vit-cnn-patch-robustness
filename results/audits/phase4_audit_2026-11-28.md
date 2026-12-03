# Phase 4 independent audit (read-only) — verbatim report, 2026-11-28

Auditor: independent read-only subagent (no access to the author's reasoning). Audited commit: 7749305
(Phase 4 analysis) + ca2c127 (X0/X3). Text below is the auditor's report, unedited.

---

# Phase 4 independent audit (read-only): findings

Helper scripts are in `C:\Users\SLCONV~1\AppData\Local\Temp\claude\60f2d9884e9fefa3\fbb860db-b3b5-49a3-99d2-74b3995ea213\scratchpad\audit4\` (a1_units.py … a7_repro.py). Each one was run with:
`.venv\Scripts\python.exe -X utf8 <script> "<project root>" [args]`
None of them writes inside the project. `git status` after the audit shows only the S-G3b job's own files (`M results/test_access_log.jsonl`, `?? results/phase4_sg3b/`, `?? results/logs/phase4_sg3b_*`).

## Verified clean (no finding)
- **Per-unit values reproduce exactly.** a1_units.py rebuilt all 113 units from the 937 raw npz files: the per-loss OR over restarts, then `& correct`, then the best-of-two-losses, plus noise, RA and clean accuracy. The maximum absolute difference against `per_model.json` is 0.0, with 0 problems.
  - For every restart, `ran == correct & ~(earlier successes of that loss)`. So the DV13 restart rule holds, and the three pause/resume points neither re-ran nor duplicated any restart.
  - There are no `*.corrupt` or `*.tmp.npz` files.
  - The Phase 4 log has 113 unit lines and 113 unique keys.
  - Attack errors: 0.
- **Image subset is the frozen one.** `canonical_sha256(full list)` = `3ddf21fb…` matches `results/phase0/data_provenance.json`. `configs/test_subset_indices.json` has a single commit (7407009, Phase 0). The sha of the DV25 subset (first 100 of each 200-block) matches `meta.test_subset_sha256` (`b1b7fbc1…`). The class blocks are in seeded random order, not sorted.
- **Test access is gated and logged.** Test images were opened only through `load_test_images(phase4=True)`. There are 4 Phase 4 log entries (launch plus 3 resumes, matching the PAUSE/RESUME lines) and 1 S-G3b entry. The S-G3b entry (05:54:14Z) is after the analysis commit 7749305 (05:53:58Z), as DV27(c) requires. The S-G3b script was committed 2026-11-23, before any test access.
- **Code freeze holds.** All 17 hashes in `code_freeze_phase4_eval.json` match the current files. `git diff 495b63c HEAD` on src/, configs/, phase4*.py, stats_utils.py and phase2.py is empty. The analysis script was committed before the freeze (b6140d2 < a29546f).
- **Checkpoints and seeds.** All 33 evaluated checkpoints (30 at ep200, V-A-long at ep400) hash-match `checkpoint_hashes.json`. The 7 hash lines "removed" in that file's history were re-added with identical values (comma changes only). Every cell has S=5 (V-A-long has 3). No seed was dropped or replaced.
- **Attack settings are identical for all models.** α=0.05, K=1000, R=3, c*=4, c_4=4, both losses, early stop, 2R noise draws: these match `phase2_report.json`. B-mix and V-A-long ran at c* only, as DV25 specifies.
- **Statistics reproduce.**
  - The frozen `analyse()` re-run in memory (a7_repro.py) gives 0 differences against `results/phase4_analysis.json` (B=10,000, seed 20261110).
  - My own implementation (a4_stats.py, written from the prereg text, explicit index bootstrap, B=4,000, different RNG):

| Hypothesis | θ | 98.33% CI (mine) | ν | Label |
|---|---|---|---|---|
| H1 | 22.154 | [17.88, 26.43] | 11.15 | EFFECT (+) |
| H2 | −26.885 | [−30.64, −23.13] | 11.15 | SUPPORTED |
| H3 | −6.989 | [−14.33, 0.35] | 11.15 | INCONCLUSIVE |

  - θ, V_seed and ν match exactly. V_img differs only by Monte Carlo error (H3: 2.79 vs 2.61). The secondary results also reproduce: H3-logit −0.135 [−0.46, 0.19]; H4 +9.32 [6.86, 11.78] SUPPORTED; H5 −7.60 [−10.19, −5.01] OPPOSITE EFFECT (refuted).
  - `t_ppf` checked against table values: t(0.975, 10) = 2.2281 and t(0.995, 5) = 4.0321.
- **Contrast definitions and decision rules match the prereg.** Weights for Δ_arch, Δ_rec, Δ_int, Δ_cm and Δ_align match prereg §3. The predicted signs match: H2 −1, H4 +1, H5 +1. H1 and H3 are non-directional. Labels follow the ordered rules of §3.3 with δ = 3. Confidence levels: confirmatory 98.33%; secondary 95%; H3-logit 98.33%.
- **No patch-size monotonicity violations.** No model breaks ASR4 ≤ ASR8+1 or ASR8 ≤ ASR12+1, for either placement.
- **Ethics.** The npz files hold only 1-D bool, int and float arrays (success, first_iter, best_margin, error, ran, idxs, correct, noise). No patch pixels were saved or committed.
- **Test clean accuracies are consistent with val-clean** (for example V-A 80.8 vs 79.7, V-B 90.0 vs 88.6). No sign of a label/image mismatch.

## Findings

**1. HIGH — The ViT attack is step-size-limited, and how strongly depends on cell and placement. This threatens the H3 direction and the H5 "refuted" label.**
- **Evidence (a5_firstiter.py):** share of successful r0 runs whose first success comes right after the step halves (iteration 500 to 599):

| Cell | s4a (aligned) | s4o (shifted) |
|---|---|---|
| V-A | 17.5% / 16.2% (CE / margin) | 5.6% / 4.9% |
| V-B | 17.2% / 17.1% | 14.5% / 14.2% |
| V-Bm | 10.7% / 11.0% | not run |
| V-A-long | 16.3% / 15.7% | not run |
| ResNets | 4–6% | 4–6% |

- No ViT success occurs after iteration about 590 (max first_iter: 585 for s4a and s4o; a1_units.py). Phase 2 G2 shows V-A ASR completely flat from K=100 to K=1000 (`phase2_report.json` gates.G2, drop 0.0 at every step).
- Combining the two losses adds 2.2–3.8 points for ViTs at s4a, against 1.1–2.0 for ResNets (a2_table.py).
- **Why it matters:** the aligned ViT patch is the least converged configuration.
  - H5 (−7.6) is the aligned-minus-shifted difference. Per cell: V-A −4.49, V-B −11.36, R-A −1.01, R-B +0.35.
  - The H3 sign depends on placement: s4a −6.99 [−12.64, −1.33], s4o +1.25 [−3.68, 6.18] (`per_config int|*|best`).
  - The planned X-α check (attack-val, s4a, r0, α = 0.025) cannot test the aligned/shifted asymmetry.
- **Action:**
  - Extend the exploratory X-α check (or add a third step level) to s4o as well, and report it next to H5 and H3.
  - In the paper, call H5 "refuted under this attack", state the step-size asymmetry, and do not interpret the H3 direction as substantive.
  - Labels do not change.

**2. MEDIUM — H3 is a borderline INCONCLUSIVE. Several secondary or sensitivity analyses exclude 0, so there is a cherry-picking risk.**
- **Evidence:**
  - Primary 98.33% CI [−14.23, +0.25], p = 0.0199 (Bonferroni α = 0.0167). In my recomputation the 97.5% CI already excludes 0 ([−13.74, −0.24]).
  - These exclude 0: the two-stage percentile at 98.33% ([−13.26, −1.01]), S2 common-correct at 95% ([−18.90, −6.19]), and S2 at 98.33% (mine: [−20.79, −4.31]). The `per_config int|s4a|best` row at 95% ([−12.64, −1.33]) also excludes 0.
  - Leave-out-seed-1 [−14.06, +2.50] and H3-logit [−0.46, 0.19] include 0.
  - S-G3b (2R) restart gains could move the bound. My rough per-model r2 gains are R-B ≈ 0.7, R-A ≈ 1.8, V-B ≈ 1.8, V-A ≈ 2.5 points per loss.
- **Action:** fix the wording now, before S-G3b reports. The confirmatory statement is "H3 INCONCLUSIVE". The secondary and sensitivity results are reported as descriptive only, as prereg 5.2 and 3.2 require. Do not let the S-G3b result relabel H3.

**3. MEDIUM — The clean-accuracy confounder flag fires in both families. S1 was not run, so S2 is the only control.**
- **Evidence:** `clean_accuracy.flags`: H1–H3 largest pairwise difference 15.16 points (V-A 80.82 vs R-B 95.98); H4 6.02 points.
  - S2 on 628 common-correct images: H1 19.65 [15.95, 23.35], H2 −30.76, H3 −12.55, H4 10.52, H5 −8.20.
  - H1 survives S2, but S2 does not remove the confounder: the V-A model is a much weaker classifier.
  - `phase4_analysis.json` does not attach the flag to the H1–H4 entries; it exists only in `clean_accuracy.flags`.
- **Action:** have the table generator mark H1–H4 as "clean-accuracy flagged" by reading the flags programmatically. State S2 next to every label and keep the limitation in red team v2.

**4. LOW — The Holm table deviates from DV8.**
- **Evidence:** `holm_adjusted_p` has 87 entries. It includes `per_config|{arch,rec,int}|s4a|best`, which are the c* primary contrasts and duplicate H1–H3; DV8 says to exclude them. It also includes 23 trivial noise-control tests (prereg 4.10 lists the noise control, but DV8's family list does not).
- **Action:** in the reporting layer, recompute the Holm table without the three c*-best rows, and document how noise is handled (in or out) in a DV note. The table is descriptive only.

**5. LOW — A preregistered item is missing and not listed as dropped.**
- **Evidence:** prereg 2.5 says "Tam test kümesi temiz doğruluğu da yalnızca Faz 4'te" (full test-set clean accuracy, Phase 4 only). Phase 4 computed clean accuracy only on the 1,000-image subset. DV25 does not list full-test clean accuracy among the items not run, and `not_run_DV25` in `phase4_analysis.json` omits it.
- **Action:** either compute full-test clean accuracy via the gated path (cheap, CPU or GPU, logged), or record it as not run in a DV.

**6. LOW — Compute reporting gap.**
- **Evidence:** `results/compute_log.csv` has no Phase 4 row. `phase4_gpu_log.csv` has 5,234 samples at 30 s, about 43.6 h, which matches the four run segments in the log. The cumulative-compute check against T_max (last value 143.2 h in `phase3_report.json`) has not been updated.
- **Action:** add Phase 4 (and later S-G3b) GPU hours and update the cumulative total against T_max = 700 h.

**7. LOW — The pytest claim has no raw evidence.**
- **Evidence:** PROGRESS.md line 20 says "pytest 229 geçti / 2 atlandı (CPU)" (229 passed, 2 skipped) for Phase 4. No Phase 4 pytest output exists in `results/logs/` (only `pytest_phase3_2026-11-26.txt`, with the same counts). This breaks CLAUDE.md rule 3.2 (raw output required).
- **Action:** re-run the suite, save the output as `results/logs/pytest_phase4_*.txt`, and reference it.

**8. INFO — Restart non-saturation remains (G3 failed, DV25/DV27).**
- **Evidence:** at r2, s4a still breaks images in every cell. Per-loss totals over 5 seeds: V-A 100/102, V-B 84/82, R-A 85/47, R-B 33/49 (a1_units.py).
- **Action:** the S-G3b sensitivity arm is running. Report its shifts verbatim; labels stay as they are.

**9. INFO — Housekeeping.**
- The `results/test_access_log.jsonl` line added by S-G3b is uncommitted. Commit it with the S-G3b results.
- The header of `docs/preregistration.tr.md` still reads "TASLAK. Dondurulmadı" (draft, not frozen). The file is byte-identical to tag `prereg-v1` (SHA256 F5C8619E…A46A3A, as DV log states), so this is only cosmetic. Mention it in the paper's prereg link.
- `results/logs/phase4_analysis_2026-11-28.log` prints `np.float64(...)` reprs. Cosmetic.
- Raw p-values are fine (H1 1.3e-8, H2 3.9e-10). Report them as < 1e-6, not 0.

## Overall verdict: **PASS WITH ISSUES**

I found no leakage, no seed misuse, no resume duplication, no code drift after the freeze, and no number mismatch. Every number in `per_model.json` and `phase4_analysis.json` reproduces exactly from the raw caches, and every label follows prereg 3.3.

The issues affect validity and interpretation, not the computation:
- The ViT attack is step-size-limited, unevenly across aligned and shifted placement (finding 1).
- H3 is borderline, and several non-confirmatory analyses point the other way (finding 2).
- A large clean-accuracy confounder applies to H1–H4 (finding 3).

These must be addressed in red team v2 and in the paper's wording before results are reported.
