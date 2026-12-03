# Phase 2 audit (2026-11-17)
Verdict: PASS WITH ISSUES

## Findings
1. **MEDIUM: α sits at the edge of the grid, and ViT ASR is limited by step size, so the attack is weaker on ViTs than on ResNets.**
   - Evidence, α sweep: `results/phase2_xr/alpha_table.json` gives `n_pairs_best_at_alpha` = {0.05: 20, 0.1: 10, 0.2: 0}. All 15 ViT pairs are best at α = 0.05: 13 strictly and 2 tied at 100. ViT ASR falls steeply as α grows: V-A s4a 69.33 / 64.96 / 57.61, V-B s4a 35.51 / 33.63 / 26.88, V-Bm s4a 46.49 / 43.09 / 39.36. The R-B and R-Bm pairs prefer α = 0.1.
   - Evidence, npz cache: in `V-A_s1/s4a/ce/a0.05_K{K}_r0.npz`, the cumulative successes by iterate K/2 are 450 for every K in {100, 200, 400, 800, 1000}. The final count is 515/516. So at K = 1000, 450 of the 500 full-α steps add nothing. All later gains appear only after the step is halved. This is why V-A s4a ASR is 69.33 at every K (`K.asr`).
   - Evidence, G3: the 2R gain at s4a is 2.74 (V-A) and 2.43 (V-B), against 0.73 (R-A) and 0.93 (R-B) (`gates.G3.increase_at_2R`).
   - Why it matters: the K stage being flat for ViTs is a product of the two-level step schedule, not convergence. G2 therefore gives no evidence that ViT attacks converged. Under-attack differs by architecture, so Δ_arch, and to a lesser degree Δ_int, partly depend on attack hyperparameters. At seed 1, 2R already moves Δ_arch by +1.76 pts.
   - Fix: keep the primary analysis (it complies with the prereg). Disclose these numbers in red team v2 and in the paper's limitations, and state that ViT ASR is the looser lower bound. Optionally, after the Phase 4 confirmatory commit, run an exploratory attack-val check, clearly labelled, at s4a on seed-1 models with α = 0.025 or a third step halving, to bound the effect.

2. **MEDIUM: DV27's claim that the rule was written before its result is formally true, but it was not outcome-blind.**
   - Evidence: `results/phase2_xr/g3_sensitivity.json` gives s4a shifts d_arch +1.7568, d_rec −0.0546, d_int −0.5097. These equal, to 1e-15, the linear combinations of the four reported `gates.G3.increase_at_2R` values (R-A 0.7315, R-B 0.9317, V-A 2.7431, V-B 2.4336). DV27 (d) says those values had been seen.
   - Timing itself is fine: the file was created 16:21:32, after DV27 was committed in 9e40670 at 16:18:22. The text of rule (c) is unchanged in 33b017a, which only appends (e) and (f).
   - Why it matters: "written before the result was seen" reads as blinding, but m ≥ 1.0, and so S-G3b, followed directly from numbers already visible. The harm is limited because S-G3b is the stricter and more expensive arm.
   - Fix: add a dated note to DV27, without rewriting it. It should say the seed-1 shift is a deterministic function of the already-reported G3 values, so the threshold choice was not outcome-blind, and that the stricter arm was the one selected.

3. **LOW: The STOP checklist cites a test for (b) and (c) that does not check what its name says.**
   - Evidence: `tests/test_phase0_core.py:192-201` (`test_pgd_only_changes_patch_pixels_and_respects_bounds`) asserts only dtype, shape and `not nonfinite`. It never checks that pixels outside the mask are unchanged or that values stay in [0, 1]. It is cited in `docs/phase2_stop_checklist.tr.md` rows (b) and (c).
   - Why it matters: the checklist's evidence for (b) and (c) is overstated. The code is correct by inspection (`paste`, `clamp_(0, 1)`, `* ma`).
   - Fix: add a CPU test that asserts out-of-mask pixels are identical and the canvas stays in [0, 1] at every iterate. This does not touch frozen code. Alternatively, correct the citation.

4. **LOW: The Appendix B and σ disclosure falls short of what DV11 requires.**
   - Evidence: `results/planning/detectable_effects.md` gives df = 2 and says σ is "itself uncertain". It does not state that σ comes from one cell (V-A) under an equal-σ-across-cells assumption, and it gives no range.
   - With σ̂ = 2.85 and df = 2, the 95% χ² interval for σ is about [1.48, 17.9] pts. The detectable effects could therefore be about 0.5× to 6× the tabulated values.
   - The same table shows equivalence at δ = 3 is unreachable even in the best case for both main effects and H3 ("hayır"). That means the EŞDEĞER (equivalent) label is practically unattainable for H1–H3, which should be stated prominently.
   - Minor: in-σ values are rounded to 2 dp before being multiplied by σ, a double rounding of a few hundredths of a point.
   - Fix: add the σ interval, the V-A-only and equal-σ assumption, and the unreachable-equivalence statement. Compute from unrounded values.

5. **LOW: Appendix B was not written into the preregistration before Phase 3 started.**
   - Evidence: `docs/preregistration.tr.md:788` still reads "Ek B … (henüz boş)" ("not yet filled"). `PROGRESS.md:20-21` lists "Ek B belgesi" (the Appendix B document) as pending. Phase 3 started at 16:22:30 (`results/logs/phase3_2026-11-17.log`).
   - Prereg 4.4 says Appendix B is added before Phase 3. The substance is safe: the values were committed in `results/attack_calibration.json` and `detectable_effects.*` in 9e40670, before Phase 3.
   - Fix: write the Appendix B document, citing 9e40670, and note the ordering.

6. **LOW: Process and ordering problems.**
   - Phase 3 training started at 16:22:30 local (13:22:32 UTC in `results/logs/phase3_launches.jsonl`), before this independent audit was delivered. CLAUDE.md §6 and §3.8 require the audit first. The risk is low because training does not consume Phase 2 outputs.
   - PROGRESS.md:5 and :13 give "~17:00" and "~16:55" as the Phase 3 start time; the log and commit f3e1940 show 16:22–16:23.
   - DV27 (f) states that `--deviation DV27` also switches off phase3.py's "stop at third broken run" rule. This ties an unrelated safety stop to a DV flag. It is disclosed, but it is a design smell.
   - Fix: correct the timestamps, record that the audit post-dated the Phase 3 start, and keep DV27 (f) visible in red team v2.

7. **LOW: The raw Phase 2 evidence is not version-controlled.**
   - Evidence: `git status` shows `?? results/phase2/raw/` (781 npz files, 3.0 MB). The directory is neither committed nor in `.gitignore`. The addendum manifest covers only 257 of these files.
   - Why it matters: every reported Phase 2 number comes from this cache. The drive is exFAT with no journaling, and regenerating the cache would take days of GPU time.
   - The files contain no patch content (keys: best_margin, error, first_iter, ran, success), so committing them carries no dual-use risk.
   - Fix: commit the cache, or commit a full SHA256 manifest and keep a backup.

8. **LOW: The Bai part of G6 is uninformative, not a non-replication.**
   - Evidence: `gates.G6.bai_RA` = V-B 0.0 (0/1000) vs R-A 0.1 (1/1000). One image decides the gate.
   - DV27 says "G6 Bai yönü … tekrarlanmadı" ("the Bai direction was not replicated"), and the checklist says the direction "was not repeated". With both models at the floor, the comparison cannot test the direction.
   - Fix: describe it as "not testable (floor saturation)" rather than as evidence against Bai et al.'s direction.

9. **LOW: An unused file from the old R grid is left in the cache.**
   - Evidence: `R-A_s1/s4a/ce/a0.05_K1000_r6.npz` comes from the interrupted pre-DV25 R = 10 run (log line 35). No rule uses it.
   - R-A s4a r3–r4 were computed under the old grid and reused for G3. This is valid: same code, and the active masks were verified.
   - Fix: list the file as unused in the cache manifest.

## Independently verified
- **Report numbers recomputed from the npz cache (numpy only).** Covered: α means, all 150 K-stage ASRs, 60 R-stage ASRs, calibrated ASRs, 30 G3 increases, 30 G4 noise ASRs, G5 (all 6 cells), G6 Gu FR and Bai RA, σ values and SD (2.8514, ddof = 1), and `G2_margin_descriptive`. Max |recomputed − report| = 0.0.
- **Rule outputs follow from the reported numbers.**
  - α = 0.05 (means 72.39 / 71.78 / 69.18).
  - K: the largest increases are 3.83, 4.56, 2.38 and 0.62 (R-B s8a, R-B s8o, R-B s8a, R-B s8a). None is below 0.5, so the fallback K = 1000 applies.
  - R: the largest R1→R3 increase is 6.42, so the DV25 fallback R = 3 applies.
  - c* = 4, since n_out is 0 / 6 / 6 for sizes 4 / 8 / 12. c_4 = 4.
  - Gate verdicts: G1, G2, G4 and G5 pass. G3 fails (R-B s8a 1.55 and others ≥ 1). G6 fails on Bai. Attack errors = 0.
- **Correct set:** the r0 `ran` arrays are identical across all configs, losses and K for each cell, so the set was stable across 8 resumes. n_correct = 957 / 966 / 802 / 904 / 965 / 912, and 808 / 794 for V-A seeds 2 and 3. Attack-val clean accuracy is within 0.6–2.4 pts of Phase 1 val-clean in every cell.
- **DV13 skipping:** in every r ≥ 1 file, `ran == corr & ~OR(previous restarts, same loss)`, with 0 mismatches.
- **Per-file consistency:** success ⊆ ran; success ⇔ first_iter ≥ 0 ⇔ best_margin > 0; first_iter ≤ K; all error flags are 0.
- **Restart nesting:** union ASR never decreases from R = 1 to 6 in any of the 30 pairs.
- **No gradient-masking signal in G5:** in all 6 cells, 0 images are broken by random search but not by PGD. PGD exceeds random search by 9–20 pts. G4 opt − noise at c* is ≥ 11.8 pts in every cell. K-stage non-monotonicities number 3, with a maximum drop of 0.11 pt; these are expected because the step schedule depends on K, so K runs are not nested.
- **Attack code against prereg 4.2–4.3 and 4.7–4.8:**
  - The CE and margin objectives are maximised with sign-gradient ascent; updates are masked and clamped to [0, 1]; α is used for ceil(K/2) updates.
  - Success is evaluated at t = 0..K, including t = 0. The retry seed is r + 1000.
  - The seed strings match 4.3. Init seeds do not depend on the cell, so all cells share images, locations and starts.
  - Noise uses 2R = 6 draws. Random search is 500 uniform plus 500 local queries with σ = 0.1. Bai placement is 4 disjoint 5×5 patches. Gu FR is measured on images both models classify correctly.
- **Code freeze:** between 70505bc and 4ebc532 only `R_SEQ` changed (in `scripts/phase2.py`). The attack.py and evaluation.py hashes match in the freeze record, so reusing the cache is valid.
- **DV25 disclosure:** the R-A s4a counts 379 / 406 / 413 (R = 1 / 3 / 5) are reproduced.
- **No leakage:** attack_val has zero overlap with train, val_clean and occluder_pool. `test_access_log.jsonl` has a single entry (Phase 0 labels, 2026-11-10). Phase 2 loads only the training batches. The G5 subset is the first 20 images of each class.
- **Appendix B script:** it copies the report values exactly, and detectable = power_table rows (S = 5) × σ.
- **Ethics:** the cache stores no optimised patches.

## Not checked
- No model forward passes were run (GPU and checkpoint loading were out of bounds). The correct set was inferred from the r0 `ran` arrays rather than recomputed, and attack numerics and GPU nondeterminism were not re-executed.
- I did not verify checkpoint SHA256s, or that the V-A slot 2 and 3 entries map to the intended Phase 1 runs.
- I did not spot-check per-image attack-val locations or Bai corners beyond the unit tests.
- I did not recompute the G2 paired-bootstrap SEs. They cannot change the verdict, because every drop is ≤ 0.11 < 0.5.
- The Phase 3 freeze and precheck, references and claim support are out of scope.

## Test suite
171 passed, 1 skipped in 20.75s
