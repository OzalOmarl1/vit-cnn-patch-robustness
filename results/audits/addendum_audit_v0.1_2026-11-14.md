# Audit of docs/prereg_addendum_exploratory.tr.md v0.1 (commit a272353)

Independent read-only audit sub-agent, 2026-11-14. Report reproduced verbatim below.

---

**Verdict: FREEZABLE WITH FIXES.** Two HIGH findings must be fixed before tagging `prereg-addendum-v1`; the rest are wording and specification fixes.

**Question 1 summary.** The addendum makes no direct change to H1–H3, δ, the 3.3 decision rules, the confirmatory cells, S/E/T_max (`configs/budget_lock.json`) or the selection models. The ordering in X4 (X test evaluations only after the confirmatory analysis is committed) is a sound firewall. The remaining risks to integrity are about timing (F1, F2), one indirect interaction with V-A-long (F10), and missing rules carried over from the main prereg (F3).

---

**F1. HIGH. The timing statement is inaccurate** (`docs/prereg_addendum_exploratory.tr.md:14-20`, also `:187-189`)
- **Problem.** The statement says "Hücre bazlı hiçbir ASR görülmedi". But `results/phase2_smoke/phase2_report.json` (commit 298eb84, "Phase 2 smoke test on 64 training images") is in the repo. It holds per-cell and per-config ASRs from the trained Phase-1 seed-1 models (E=200, mode default), for α, K and R stages and "calibrated_asr".
  - Examples: V-A s4a 50.0, V-A s8a 93.3, R-A s8a 67.2, R-B s4a 1.6, V-B s8a 49.2.
  - These are training images, not attack-val. They still show the pattern clearly: V-A is the most fragile, and recipe B lowers ASR in both architectures. That pattern bears directly on X0, X1 and X2 (for example, the X2 wording "modern CNN behaves like ViT").
- The phrase "Test görüntülerine hiç dokunulmadı" is true for images. However, DV15 records at least 4 unlogged reads of test labels by a unit test, so "the only record is the Phase 0 label read" needs qualifying.
- **Fix.** Rewrite the statement to list everything that was available when it was written:
  - the smoke-test per-cell ASRs (file, commit, 64 training images, seed-1 models);
  - the Phase-1 val-clean accuracies and the LR outcomes (V-A at 0.25× with 2× NaN; R-B and R-Bm at 4×);
  - α = 0.05 (taken from a filename);
  - the pooled K=200 rate;
  - DV15.
- State that the X designs were written with this knowledge. Merge the timing sentence in X5 into this statement.

**F2. HIGH. The freeze window lets the addendum be finalized after the full Phase-2 results are seen** (`:3-5`)
- **Problem.** "Faz 3'ün ilk eğitim koşusundan önce" allows the freeze to happen after Phase 2 finishes. By then the per-cell attack-val ASRs, c*, σ and the gate outcomes are known. Rules such as the c*₁₀₀ rule, X0 (a)–(c), the X1 agreement criterion and the X2 equivalence wording could then be revised with that knowledge. This is a forking path.
- **Fix.** Bind the freeze to "before any Phase-2 K/R-stage or gate output (`attack_calibration.json`, `phase2_report.json`, Ek B) is read", or tag it immediately after this audit's fixes. Record in the tag message the SHA256 of the state of `results/phase2/` at freeze time. List every edit after v0.1 together with what was known when it was made.

**F3. MEDIUM. Rules inherited from the main prereg and its deviations are not stated, so X runs and evaluations leave open choices** (`:66-82`, `:120-126`)
- **Problem.** The addendum cites only the main prereg's section numbers. Several deviation entries and main-prereg sections apply in practice but are not named:
  - DV4 (TF32 off), DV9 / DV16c / DV17 (LR edge cases and ties, c* tie rule);
  - DV10 / DV16b: spare seeds, and continuing with fewer seeds instead of the prereg-7 DUR rule. The addendum's "Yedek seed kuralı ana ön kayıttaki gibi" is ambiguous between the two;
  - DV13(iii): stopping at first success is allowed "only in Phase 4". It is unclear whether this applies to X test evaluations;
  - DV19 / DV22: whether the budget is counted as wall clock or unthrottled time;
  - main 2.6: AMP and `num_workers=0`. The addendum cites only 2.3, which does not contain them;
  - 2.7: checkpoint epochs, SHA256 entries in `results/checkpoint_hashes.json`, never overwrite;
  - 6 / S1: the clean-accuracy flag will almost surely trigger on CIFAR-100 and for C cells. Is S1 run or not?
  - 5.2: the sensitivity analysis that drops the seed-1 selection models;
  - 2.3: implementation details frozen by code (for example whether layer-scale γ and LN parameters get weight decay).
- **Fix.** Add one "inheritance" paragraph. Say that X runs follow prereg 2.3 (with its code-freeze principle), 2.6, 2.7, 4.2, 7 and 5.1, as clarified by DV4, DV9, DV10, DV13 (state yes or no for (iii)), DV16, DV17 and DV22. Name each exception explicitly, and say whether S1 and the 5.2 selection-excluded sensitivity are run for X1 and X2.

**F4. MEDIUM. X0's interpretation rule does not cover every case, and the CI levels are ambiguous** (`:42-49`; same issue at `:94-98`)
- **Problem: missing case.** Suppose both CIs exclude 0 on the same side, but the clean-accuracy gap in L is not smaller than in the main contrast. No label applies. Also, if the main contrast is EŞDEĞER and L shows an effect, the result is "belirlenemedi", which throws away information.
- **Problem: CI levels.** "ana karşıtlığın GA'sı" does not say whether the 98.33% confirmatory CI or a 95% CI is meant. The L CIs are 95%. X1's agreement criterion compares a CIFAR-100 CI (95%) with a CIFAR-10 CI whose level is not stated. The CI level for the X1 "H3-logit eşdeğeri" is not stated either (the main study uses 98.33%).
- **Fix.**
  - Add the missing label: "same direction; clean-accuracy gap not reduced".
  - Better, drop the clean-accuracy condition from the label and report the gap next to it.
  - Fix the CIFAR-10 CI used in X0 and X1 comparisons to 95% (one level for all), and state this.
  - State the X1 logit CI level.

**F5. MEDIUM. Missing specifications in X1** (`:56-82`, `:90-93`)
- Normalization statistics are not specified. `configs/normalization.json` holds CIFAR-10 training-split values. State "CIFAR-100 45k training-split mean/std, computed like the main study", or "CIFAR-10 values reused".
- Label set: state the 100 *fine* labels.
- The derivation of `configs/seeds_x.json` is not given. Give an exact string, e.g. SHA256("seed|x1|{cell}|{i}"), the first 4 bytes, and the number of spares.
- The per-image seed strings (`loc|{bölüm}|{indeks}|…`) would reuse the CIFAR-10 namespace. State a dataset prefix, or state the reuse explicitly. Define {indeks} as the index in the CIFAR-100 `train` / `test` files.
- Drawing the class-balanced test subset requires reading CIFAR-100 test labels. This test access has no rule permitting it, and its timing is not stated. Add a permitted, logged label read like the one in main 2.5, done before X1 training.
- The configuration for the X1 analysis and for the agreement criterion is not stated: c*₁₀₀, or CIFAR-10's c*. Make c*₁₀₀ primary, and c* descriptive only.

**F6. MEDIUM. The attack-convergence checks are not fully defined** (`:83-89`, `:125-126`)
- Check (ii), "next K after the selected K", is undefined if K = 1,000 is selected.
- Its R value (1, or the selected R) is not stated.
- Its threshold does not match. "ana ön kayıttaki eşik" for a check "like G2" would mean G2's monotonicity tolerance, max(0.5; 2·SE) on an ASR *decrease*. But the check measures an *increase*, which matches the 0.5-point K-selection rule.
- **Fix.** Give a threshold table: (i) 2R restarts, increase < 1.0 pt; (ii) next K (if K = 1,000, compare with K = 800 or skip), R = selected R, increase < 0.5 pt; (iii) G4's two conditions; (iv) G5 > 1 pt. Also state that C-A and C-B attack-val ASR at c* is reported against the [10, 90] band (c* was not chosen with C cells).

**F7. MEDIUM. Validity of training the ConvNeXt with Recipe A, and of the size rule** (`:108-123`)
- **Layer scale.** Layer scale initialized at 1e-6 is designed for AdamW. Under SGD (Recipe A), the gradients reaching weights inside each block are scaled by about 1e-6 until γ grows. Recipe A could then underfit for an architecture-and-optimizer reason. That would confound Δ_rec^C.
- **LR grid.** The main study shows SGD at lr 0.1 is unstable for LN-based nets: V-A was NaN at 2× and best at 0.25×, with red team 19 judging it under-tuned. With one extension and DV16c, C-A may land on the grid edge again.
- **LayerNorm definition.** The form of LayerNorm in channels-first stages is not defined: over C only, or GroupNorm(1) over C×H×W.
- **Determinism.** No check is planned for the new architecture (depthwise-conv backward in default cuDNN mode). "kapı yeniden koşulmaz" applies to X1, and X2 does not mention determinism at all.
- **Size rule.** I computed this analytically (CPU arithmetic; bias on all convolutions, LN at the stem, before each downsample and in the head). Only one grid point falls within ±15%: [3,3,9,3] with base 64, about 12,455,690 parameters (+11.5% vs 11,173,962), about 0.65 GMAC. [2,2,6,2] with base 80 is +18.9%; base 64 is −23.6%. So the rule is feasible but effectively fixed in advance, and the parameter match is much looser than the ViT's (−0.3%).
- **Fix.**
  - Either remove layer scale (or init it at 1.0) for both recipes, or keep 1e-6 and list the SGD interaction as a limitation.
  - Pre-register a wider X2 LR grid for Recipe A, or name the edge risk explicitly.
  - Define LN as channels-last over C.
  - Run one cheap determinism rerun (a C-A and an X1 pilot at 1×), or state that the X reproducibility claim is unverified.
  - State the expected selection and its +11.5% mismatch.

**F8. MEDIUM. The X2 equivalence wording is weak and one-sided** (`:134-138`)
- **Problem.** "Δ_int^{V,C} CI contains 0" is absence of evidence, not equivalence. It also adds nothing once both V-x − C-x CIs lie within ±δ. Only the "behaves like ViT" generalization has a written condition. "Behaves like ResNet" or "the recipe effect generalizes to modern CNNs" have none. With one model at one size, "Modern CNN, ViT gibi davranıyor" overreaches even when equivalence holds.
- **Fix.** Use equivalence ([−δ, δ] by 95% CI) for every similarity claim, symmetrically: C vs V and C vs R in each recipe, and Δ_rec^C vs Δ_rec^R. Word conclusions as "in this setting, C-x and V-x ASR were within ±δ". Drop any family-level wording.

**F9. MEDIUM. Budget, priority and ordering rules conflict** (`:156-175`)
- "Tavan aşılırsa koşular tamamlanır; seed azaltılmaz" conflicts with "zaman yetmezse öncelik X0 > X3 > X1 > X2". The trigger and the timing of the decision are undefined. As written, X2 could be dropped after X1 results are seen, which is selective reporting.
- "300 saat duvar saati" conflicts with how the main T_max is counted: unthrottled time under DV19/DV22.
- "X1 LR ızgarası ≈ 9 saat" should be about 9.9 h. Using the budget formula's 4 points per cell: 177.86 s × 4 × 50 epochs ≈ 9.9 h. Three points give 7.4 h. The X1 training figure checks out: 177.86 s × 3 × 200 ≈ 29.6 h.
- The order puts X1/X2 training before Phase 4. This conflicts with `docs/publication_plan.tr.md:55-57` ("Ana çalışmayı eksiksiz bitirmek … bütün ek deneylerden önce").
- **Fix.** Decide any drop only from time estimates and before *any* X attack-val or test result, and record it with a date. State the time basis (unthrottled, to match DV22). Correct the LR grid figure to ≈10 h. Bring the plan and the addendum into line.

**F10. MEDIUM. X0 indirectly changes how V-A-long is handled under the main prereg** (`:33-34`, `:156-160`, `:166`)
- **Problem.** The main prereg places V-A-long evaluation in Phase 4 and in the main budget. DV14 step 2 ("V-A-long saldırıları yalnızca c*'ye indirilir") implies the default covered more configurations than c*. The addendum measures only c* aligned, moves the evaluation after the confirmatory commit, and also counts it under T_max,X. That double-counts the cost and in effect narrows a main-prereg item.
- **Fix.** State that V-A-long is evaluated as the main prereg and DV14 specify (configurations, Phase 4, main budget), and that X0 only adds the analysis. Alternatively, record the change as a dated entry in `deviations.md`.

**F11. MEDIUM. The addendum says nothing about multiple comparisons**
- **Problem.** There are about 16 or more uncorrected 95% CIs across X0–X3: X0 has 4, X1 has 3 plus logit, X2 has 6, plus X3. Applying the 3.3 labels ("ETKİ") to them will produce chance labels.
- **Fix.** State that there is no family-wise control. Add a descriptive Holm-adjusted table like main 4.10 / DV8. Forbid using the X results in the abstract unless they carry an "exploratory" qualifier.

**F12. LOW. X3 is under-specified** (`:142-152`)
- X3a: the within-cell reference is "Jaccard between seeds", while the between-cell values are Jaccard on majority-vote sets. Majority-vote sets are less noisy, so the two are not comparable. Which cells are included (V-A-long? C cells?) is not stated.
- X3b: the distance is not defined (patch centre to image centre?). The grid has few distinct distances, so ties make "4 eşit sayılı bin" impossible. Is binning over all 2,000 positions or per model? How are seeds aggregated?
- **Fix.** Use a reference built the same way (majority sets from a split of seeds, or single-seed sets on both sides). Use patch-centre Euclidean distance, with fixed bins defined on the full set of allowed corners. Use the mean across seeds of per-model ASR per bin.

**F13. LOW. X attack-val results could be seen before the Phase-4 analysis code is fixed** (`:156-160`)
- **Problem.** The c*₁₀₀ selection and the X1/X2 validation on attack-val would run before the confirmatory analysis.
- **Fix.** Freeze the Phase-4 analysis code (a code-freeze record) before any X attack-val run.

**F14. LOW. Citation integrity** (`:56`, `:104-114`, `:22-24`)
- CIFAR-100 is cited to `krizhevsky2009cifar`, which `docs/refs_check.md:28` lists as NOT FOUND. "aynı teknik rapor" is unverified and needs a VERIFY mark.
- Calling the design "ConvNeXt tarzı" asserts facts from memory: 7×7 depthwise, 4× inverted bottleneck, layer scale 1e-6. Layer scale originates in CaiT. Mark these VERIFY until `liu2022convnext` (and the CaiT source, if cited) is in `references.bib` with rows in `claim_support.tsv`. The existing VERIFY note is good but covers only claims written in the paper.
- The rationale cites red team 3/20 and red team 19 context, but no X item addresses the R-B clean-accuracy mismatch (red team 20: early-stopped ResNet-B). Nor does any X item address the lower-LR V-A experiment promised in red team 19; X0 changes training length, not LR. Narrow the rationale, or add these.

**F15. LOW. Ethics and licensing** (`:57`, `:176-177`)
- The CIFAR-100 licence status is the same VERIFY case as CIFAR-10. Say "VERIFY; no redistribution".
- Add model cards for the X1 and X2 models, as CLAUDE.md §5 requires.
- If any ConvNeXt code is adapted from the official repository, record its licence in `docs/licenses.md`.
- Position-wise success maps are acceptable as aggregate rates only. Keep the "no per-image patches/positions released" wording.

**Notes, no fix needed.**
- The 10% exclusion threshold for CIFAR-100 is reasonable and set before data.
- The split proportions (35/10/5/450 per class) mirror the main design.
- The X1 head adds 46,170 parameters to ResNet-18 and 28,890 to the ViT.
- The determinism mode "default" matches `results/determinism_gate.json`.
- E = 200 matches `budget_lock.json`.
- The red-team item numbers cited (3, 10, 11, 12, 20) match `docs/red_team.md`.
- The test-access log has exactly one entry (2026-11-10, labels), as the addendum states.
