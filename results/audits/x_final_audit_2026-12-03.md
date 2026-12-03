# AUDIT REPORT: X1 (CIFAR-100) and X8 (SVHN) exploratory replications, X-Holm, manuscript prose

> Verbatim report of the independent read-only audit sub-agent, 2026-12-03 (after all GPU work).
> Saved unchanged by the main session; fixes are recorded in docs/deviations.md (DV34) and PROGRESS.md.

**VERDICT: PASS WITH ISSUES**. 2 HIGH, 7 MEDIUM, 6 LOW, 4 INFO.

The data, analysis and attack pipeline are sound:
- I found no test leakage. Every test access came after the required step.
- No hyperparameter was chosen using test data.
- Every X1, X8 and Holm number reproduces exactly from the raw caches.

The problems are in the manuscript text and in pre-registration reporting duties:
- One table mixes two CI levels.
- The CIFAR-10 attack-strength comparison and the "addenda frozen before Phase 3" sentence are factually wrong.
- Some cross-dataset prose is selective.
- Several items the addenda require are missing: X8 X-T notes, the attack-artefact sentence, the no-flip qualifier in the abstract, licence/ethics docs, and the SVHN citation.
- The compute total in the paper is stale.

---

## What I verified (no finding)

**V1. Test-access order is correct.** Data: `results/test_access_log.jsonl` and `results/logs/gpu_queue_x.log`. Queue times are local (UTC+3).
- CIFAR-100 labels were read once (2026-11-25 12:15 UTC), before X1 training.
- SVHN conversion and labels were logged on 2026-11-30 06:13 UTC, after `x1_train` ended (09:12 local).
- X1 test images were read once (2026-12-02 13:06 UTC). This was after the `x1_attackval` commit 12f2094 (c* = 4) and after the `x8_attackval` commit f2ca4f4 (16:05 local).
- X8 test images were read once (23:35 UTC). This was after the `x1_analysis` commit aafa083.
- This satisfies X8-S and the DV30(g) global order. X1 step 6 first exited 1 ("X1 step 6 waits for X8 step 5"), which is the correct behaviour.
- LR selection (11-29 and 11-30) and c* selection both came before any X test.

**V2. Test-subset hashes are consistent.**
- Recomputed `canonical_sha256` of `configs/test_subset_indices_x{1,8}.json`: x1 = dde9e208…, x8 = 42e7d920….
- These equal `per_model.json` meta and `data_provenance.json`.
- The raw `idxs` order equals the subset order.

**V3. The X code freeze is intact.** All 55 files in `results/code_freeze_x.json` match their hashes today ("differ: []"). Since `x-freeze-v1`, only paper, model-card and compute scripts changed in `src/scripts/tests`.

**V4. The design is followed.**
- S = 3 in every cell; no replacement seeds were needed.
- E = 200 for all 24 runs; 0 non-finite steps.
- All seeds equal SHA256("seed|{x1,x8}|{cell}|{i}")[:4].
- X8 runs record `augmentation: no_flip`.
- Exclusion rules: X1 uses the <10% threshold and X8 the <40% threshold. None was triggered (lowest: X1 V-A 50.3%, X8 V-A 61.5%).
- The determinism gate passed for both (diff 0.0).
- LR rule:
  - X1 V-A: the 0.5× edge triggered the 0.25× extension, which was selected.
  - X8 V-A: 0.5× = 10.0%, 1× = 44.5%, 2× = NaN, so 1× was selected.
- c* selection: both datasets fall back to size 4 (n_out = 1). This is correct under rule 4.5.
- Attack errors: 0.
- Labels: X1 Δ_rec uses the directional label ("SUPPORTED") per DV33 N4. X8 uses non-directional labels only.

**V5. All estimates were recomputed from `unit.npz`** (seed 20261110, B = 10,000, a shared index vector, Welch ν). Outputs match `analysis.json` to 3 decimals:
```
x1 arch 27.512 [24.774, 30.251] nu 6.698 | rec -24.355 [-26.899,-21.811] | int -15.316 [-20.230,-10.403]
x1 VA-RA 35.171 [30.431,39.911] | VB-RB 19.854 [16.053,23.655]
x8 arch 41.189 [28.993,53.385] nu 2.423 | rec -41.127 [-53.202,-29.052] | int -73.493 [-97.572,-49.414]
x8 VA-RA 77.936 [51.324,104.547] | VB-RB 4.443 [-4.324,13.210] | RB-RA -4.380 [-7.451,-1.309]
x8 clean {R-A 96.8, R-B 98.0, V-A 69.167, V-B 97.633} maxdiff 28.833 ; x1 maxdiff 25.133
logit int: x1 -1.304, x8 -6.5174
Holm (13 p-values) recomputed == x_holm_table.json: True (x1 arch 1.25e-06, rec 1.59e-06, int 0.0018, int_logit 0.0237; x8 arch/rec/int 0.0237, int_logit 0.289)
```
Every EN/TR filled value in `fill_report_{en,tr}.json` for the x1.*, x8.* and xholm.* keys matches the JSON. The X8-Y eligibility ("three datasets" for arch, rec and int) is correct.

**V6. No gradient-masking signs.**
- X-T (ii) steps: increase ≤ 0.13.
- X-T (iii) noise is far below the optimized ASR.
- X-T (iv) random search is below PGD in every cell.
- X8 V-A reaches 100% ASR with each loss separately (first success after 4–9 iterations), which is the opposite of masking.
- The X8 V-A ceiling is a model-quality problem: its LR pilots collapsed or diverged, and its test clean accuracy is 61.5 / 88.3 / 57.7%.

**V7. No patch artefacts.** The 472 X npz files contain only bool flags, `first_iter`, `best_margin` and image indices. There are no patch or location arrays.

---

## Findings

### 1. HIGH: Table `tab:xrep` mixes CI levels, so its concordance labels cannot be reproduced
- **Evidence:** In `scripts/build_papers.py:279`, `t_xrep` takes the CIFAR-10 column from `confirmatory` (98.33%). The built table (`sonuçlarım/build/en/main.tex:593-595`) therefore shows CIFAR-10 interaction −7.0 [−14.2, 0.3]. That CI includes 0.
- The caption says "95% CIs". The "same direction" labels are computed from the CIFAR-10 **95%** CI: `phase4_analysis.json:secondary.per_config.int|s4a|best.ci` = [−12.64, −1.33].
- A reader of the table would derive "undetermined" for the interaction, not "same direction".
- **Fix:** Use the `secondary.per_config.{arch,rec,int}|s4a|best` 95% CIs in the CIFAR-10 column, or add a separate 95% column and label the 98.33% one.

### 2. HIGH: SVHN's undetected recipe-B gap is used selectively in the abstract and Discussion
- **Evidence (EN):** `makale/en/main.tex:57-59` (abstract) and `:592-595` (Discussion: "The SVHN replication points the same way…"). **Evidence (TR):** `tr/main.tex:62-63` and `:600-601`.
- **Recipe-B gaps:**
  - CIFAR-10: V-B − R-B = 18.7 [15.2, 22.2] (`phase4_analysis.json:secondary.simple_effects_c_star`).
  - CIFAR-100: 19.9 [16.1, 23.7].
  - SVHN: 4.4 [−4.3, 13.2], with ν ≈ 2.1.
- So SVHN is the outlier, not confirmation. It is also absence of evidence, not equivalence; the upper bound is 13.2 points.
- **Recipe vs architecture size:** the Discussion's premise is "the recipe effect is larger than the architecture effect". That does not replicate:
  - CIFAR-100: |Δ_arch| 27.5 > |Δ_rec| 24.4.
  - SVHN: 41.2 vs 41.1.
- Neither fact is mentioned.
- **Fix:**
  - Delete "points the same way".
  - Report the recipe-B simple effect on all three datasets side by side.
  - State that the |rec| > |arch| ordering held only on CIFAR-10.
  - In the abstract, either drop the SVHN recipe-B clause or add the CIFAR-100 recipe-B gap.

### 3. MEDIUM: "Unlike on CIFAR-10, the interval of the interaction excludes zero" compares different CI levels
- **Evidence:** `en/main.tex:544` and `tr/main.tex:551`. CIFAR-10's 95% interaction CI [−12.6, −1.3] also excludes 0; that is why the label is "same direction". Only the confirmatory 98.33% CI includes 0.
- The abstract has the same problem: it says "all three contrasts had the same direction", and the reader will read that against "The interaction was INCONCLUSIVE".
- **Fix:** "Unlike the confirmatory 98.33% interval on CIFAR-10 (its 95% interval also excludes zero)…". In the abstract, add "at the 95% level, on the ASR scale".

### 4. MEDIUM: "On CIFAR-100 the attack is less saturated than on CIFAR-10" is not supported
- **Evidence:** `en/main.tex:551` and `:633` (Limitations); `tr/main.tex:558`, `:639-640`.
- Restart (2R) increases at s4a:
  - CIFAR-10 G3 (`results/phase2/phase2_report.json:gates.G3.increase_at_2R`): R-A 0.73, R-B 0.93, V-A 2.74, V-B 2.43 (2 of 4 cells ≥ 1; maximum 2.74).
  - CIFAR-100 (`results/x1/attackval_report.json`): 0.65, 1.42, 1.50, 2.34 (3 of 4 cells; maximum 2.34).
- The two datasets are comparable, and CIFAR-10 has the larger maximum.
- **Fix:** "As on CIFAR-10 (where G3 failed), doubling the restarts raised…". Remove "less saturated" from the Limitations too.

### 5. MEDIUM: X8 X-T notes and the X8-Z attack-artefact sentence are missing (pre-registration duty)
- **Evidence:**
  - `results/x8/attackval_report.json` has V-B `i_restart.increase` = 1.44 with `note: true` and `any_note: true`. No `x8.xt.*` key exists, and SVHN X-T is not mentioned anywhere.
  - Addendum v1 X-T says triggered notes must be reported with the results.
  - Addendum v2 X8-Z (`prereg_addendum_x8_svhn.tr.md:495-504`) has two requirements whenever "same direction" is written for Δ_arch:
    - (a) a sentence in the same paragraph saying the cross-dataset agreement may partly reflect a shared attack artefact;
    - (b) the SVHN X-T (i)/(ii) results placed next to the concordance labels.
- The "Across datasets" paragraph (`en:574-582`, `tr:582-589`) has neither.
- **Fix:** Add both, mirroring the X1 restart note, in EN and TR.

### 6. MEDIUM: The abstract's cross-dataset sentence lacks the qualifiers X8-Y requires
- **Evidence:** `en/main.tex:56-57` reads "…all three contrasts had the same direction on CIFAR-100 and SVHN". The TR text at `tr:61-62` matches.
- X8-Y requires every such generalisation sentence to carry "SVHN without horizontal flips". The body sentence (`en:579-581`) does carry it, and it also restricts the interaction to the ASR scale. The abstract has neither.
- **Fix:** Add "(on SVHN without horizontal flips)" and "on the ASR scale".

### 7. MEDIUM: The SVHN caveat is limited to "the architecture effect and the interaction", but the recipe effect has the same dependence
- **Evidence:** `en:581-582` and `tr:588-589`.
- Recipe simple effects on SVHN: R-B − R-A = −4.4 [−7.5, −1.3]; V-B − V-A = −77.9.
- So Δ_rec = −41.1 also rests mainly on V-A, and its label is also INCONCLUSIVE without seed 1 (`sensitivity_without_seed1.rec`).
- **Fix:** Apply the caveat to all three contrasts. State that the ResNet-only recipe effect is small (−4.4).

### 8. MEDIUM: The manuscript says both addenda were frozen before Phase 3; addendum v2 was not
- **Evidence:** `en/main.tex:357` and `tr/main.tex:363`.
- `prereg-addendum-v2` is dated 2026-11-24 22:42. Phase 3 started 2026-11-17 13:22 UTC (first segment in `results/runs/phase3`). DV29 itself says "Faz 3 sürerken (12/25)".
- X1 was also dropped (DV25 d) and then reinstated during Phase 3 (DV28).
- **Fix:** "…the first frozen before Phase 3, the second (and the reinstatement of X1) during Phase 3, before any test image was read; the CIFAR-10 attack-val direction was known (addendum v2 disclosure)."

### 9. MEDIUM: The compute total in the built paper is stale
- **Evidence:** The built `en/main.tex:372` and `tr:378` say "at most 206 hours" (`fill_report_en.json` 13:23:12). `results/compute_cumulative.json` (13:24:58, commit 0d15779) says `cumulative_upper_h` = 305.7.
- **Fix:** Rebuild both papers, the slides and the handbook after the compute update.

### 10. MEDIUM: Licence, ethics and citation duties for SVHN and CIFAR-100 are not done
- **Evidence:**
  - `grep -c` for svhn or cifar-100 returns 0 in `docs/licenses.md`, `docs/ethics_statement.md`, `docs/data_note.md` and `docs/ai_use_statement.md`.
  - The scipy and numpy versions of `.venv-tools` are not in `docs/licenses.md` either.
  - Addendum v2 X8.1 and X8-E, and addendum v1 X1, require these updates.
  - `docs/model_cards.en.md:11` points to `licenses.md` for CIFAR-100 and SVHN terms that are not there.
  - The manuscript never cites `netzer2011svhn` (MATCH in `docs/refs_check.md:29`), although CLAUDE.md §4 requires original dataset sources. CIFAR-100 is not cited either (`krizhevsky2009cifar` is cited for CIFAR-10 only, at `en:100`).
- **Fix:**
  - Add the licence and terms rows (mark VERIFY where unchecked) and the ethics paragraph.
  - Cite `\citep{netzer2011svhn}` and `\citep{krizhevsky2009cifar}` at the first mention of SVHN and CIFAR-100, with `claim_support.tsv` rows.

### 11. LOW: Three SVHN test-image file reads were not logged
- **Evidence:** `x8_convert_svhn` ran 4 times (`gpu_queue_x.log`: 09:13, 11:56, 21:41, 01:58), but the access log has one conversion entry. On reruns, `scripts/x8_convert_svhn.py` (the else-branch of `if not out.exists()`) calls `np.load(out)` and reads `z["x"].shape`. That decodes the full `x8_test.npz` image array, unlogged.
- Only shapes and hashes were printed, so there is no leakage. Still, X8.1 requires every SVHN test access to be logged.
- **Fix:** Add a dated note to `docs/deviations.md`. Future code should read the shape via `np.lib.format` headers.

### 12. LOW: SVHN was downloaded before X8 step 5 without a deviations.md entry
- **Evidence:** Commit 1423b85 (2026-11-29 06:45) records the SVHN `.mat` download (download and MD5 check only) while X1 training was still running. X8-S puts the download inside step 5, after X1 step 5. It is recorded only in `PROGRESS.md:41` as "lojistik".
- **Fix:** Add a one-line clarification to deviations.md.

### 13. LOW: The H3-logit rule (i) wording is not used for SVHN
- **Evidence:** `results/x8/analysis.json:primary.int_logit.interpretation` = "interaction scale-dependent (rule i)". X8.5 requires this characterisation. The text says "may partly reflect the ceiling" (`en:565-566`, `tr:574-575`, Discussion `en:600-601`).
- The logit CI is also driven by the seed-to-seed instability of V-A (cell logits 7.12 / 1.48 / 7.05).
- **Fix:** Say "scale-dependent (pre-registered rule)". Optionally note that V-A seed instability is part of the reason.

### 14. LOW: Logit sign concordance is not reported
- **Evidence:** `concordance.cifar10.int_logit.sign_label` = "undetermined" for both X1 and X8. X8.6 defines these labels. Neither the text nor `tab:xrep` reports them.
- **Fix:** Add a Δ_int^logit row to `tab:xrep`. Word "undetermined" per X8-Y, e.g. "could not be determined with S = 3", noting that CIFAR-10's own logit CI includes 0.

### 15. LOW: The pre-registered X1 under-tuning limitation is missing
- **Evidence:** X1 V-A was selected at the extension point 0.25× (`results/x1/lr_selection.json`). Addendum v1 X7 lists "ViT-A may be under-tuned on CIFAR-100" as a known limitation. The Replications item (`en:632-635`) omits it, and also omits the X8 V-A pilot instability (0.5× collapsed to 10%, 2× gave NaN).
- **Fix:** Add both to the Replications limitation.

### 16. LOW: Two smaller text inaccuracies
- **Turkish wording:** `tr:561-562` says "Holm düzeltmesi henüz uygulanmamıştır" ("has not yet been applied"). EN says "before the Holm correction" (`en:553`), and the correction is in fact applied later in the section.
  - **Fix:** "Holm düzeltmesinden önceki aralıklardır".
- **"Stronger recipe":** `en:547` says "the stronger recipe narrows the gap". Recipe B is not stronger for ResNet on clean accuracy (CIFAR-100 R-B 77.2 vs R-A 78.0).
  - **Fix:** Say "the ViT-style recipe B".

### 17. INFO: The telemetry note's "No segment was lost" is slightly inaccurate
- **Recovery check against git history:**
  - `x_gpu_log_segments.md`: 4 of 5 segments are byte-identical to `git show <commit>:…` (0b2de4a, 3764d95, 569cfac, 0df0745).
  - seg2 differs from blob 12f2094 only by CRLF (3869 vs 3825 bytes, 44 lines). It is a copy of the working file, as stated.
- **Lost segment:** the first queue start, 05:41:19–05:43:32 local on 11-29, is not recovered. It covers the X1 R-A ×0.5 pilot epochs 0–5, and `x1_train_gpu_log.csv` starts at 05:44:02.
- **Accounting impact:** none, because X1 and X8 training are counted from `compute_log.csv` (x1 27.46 h, x8 28.88 h, consistent with the queue wall time).
- **Other inaccuracies:**
  - The note names `gpu_queue_x2.ps1`, but the X1 part ran under `gpu_queue_x.ps1`.
  - `PROGRESS.md:37` says the pilot restarted "baştan" (from scratch). It actually resumed at epoch 5 (`results/runs/x1/lr/R-A/x0.5.json` segments).
- **Fix:** Correct the note and PROGRESS.

### 18. INFO: Some runs were resumed mid-training, including a c*-selecting model
- **Evidence:** Three X runs were resumed mid-run in default (non-deterministic) mode: X8 V-A s1 at epoch 58 (a c*-selecting model), X8 R-B ×0.5 pilot at epoch 3, and X1 R-A ×0.5 pilot at epoch 5.
- `tests/test_train_resume.py` checks resume equivalence only in deterministic mode.
- **Fix:** Disclose in the Replications limitation or the appendix.

### 19. INFO: Per-image result flags are committed
- **Evidence:** The 472 committed X npz files hold per-image success flags, `first_iter` and `best_margin` with image indices. There are no patches or locations. Addendum v1 X4 Ethics allows only aggregate rates to be published.
- **Fix:** Decide before release whether `results/*/raw` is excluded from the public artefact, and record the decision in `docs/ethics_statement.md`.

### 20. INFO: Remaining confounds are disclosed but should be kept in view
- Output-head parameters differ (+46,170 ResNet vs +28,890 ViT on CIFAR-100), as pre-registered.
- Clean-accuracy flags are large (X1 25.1, X8 28.8 points). S2 keeps the signs.
- The X8 sensitivity analysis without seed 1 has ν ≈ 1.06, so "labels do not survive" (`en:634`) partly reflects lost power. Consider saying so.

---

### Commands used (all read-only)
- Contrasts and bootstrap: `.venv-tools\Scripts\python.exe` (scipy present; `.venv` has none) reading `results/{x1,x8}/test/raw/ac9d497f6b2b/**/s4a/unit.npz` and `clean_correct.npz`. Weights as in prereg 5.1, `default_rng(20261110)`, B = 10,000, shared index vector, Welch ν over seed variances, two-sided t p. Output is in V5.
- Holm: sort the 13 `p_raw`, running max of (m − i)·p. Matches `p_holm` (True).
- Freeze check: `vitcnn.provenance.file_hashes` against `code_freeze_x.json`, which returned "55 files; differ: []".
- Segment check: `git -c safe.directory=* show <commit>:results/logs/<f>.csv | sha256sum` vs the seg files.
- Phase 3 start: earliest `segments[].utc_start` in `results/runs/phase3`, which is 2026-11-17T13:22:36Z.
