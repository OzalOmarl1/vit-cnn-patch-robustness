# Re-audit of docs/prereg_addendum_exploratory.tr.md v0.2 (commit 9106f9e)

Independent read-only audit sub-agent, 2026-11-14. Report reproduced verbatim below.

---

**Verdict: FREEZABLE WITH FIXES.** v0.2 fully resolves 13 of the 15 v0.1 findings and partly resolves F1 and F2. One new HIGH finding (N1) must be fixed before tagging, and the tag has to be made before the Phase-2 R stage writes its first file. That should happen in roughly a day.

**Freeze precondition (task 3): satisfied right now** (checked 2026-11-14 08:23).
- `results/phase2/` holds only `raw/`. There are 252 npz files under `raw/70505bc8d635/` for the six seed-1 cells.
- There is no `results/phase2/phase2_report.json` and no `results/attack_calibration.json` anywhere.
- Prereg Ek B is still empty (`docs/preregistration.tr.md:788`).
- The only `phase2_report.json` in the repo is the smoke one, at `results/phase2_smoke/`.
- Note: the running job writes the report on its own when it finishes (`scripts/phase2.py:246,260-262`).

All `:NN` references below are to `docs/prereg_addendum_exploratory.tr.md` unless another file is named.

### F1–F15 resolution

| # | Status | Evidence |
|---|---|---|
| F1 | PARTIALLY | `:26-48` now lists the smoke test (commit 298eb84 confirmed), the Phase-1 val/LR results (match `results/lr_selection.json`: V-A 0.25× with 2× null; R-B and R-Bm 4×), α, the pooled rate and DV15. `test_access_log.jsonl` has exactly one entry, as stated. **But** `:41` says "K/R/kapı çıktıları henüz yazılmadı", and `:326-327` repeats it. That is false: see N1. |
| F2 | PARTIALLY | `:8-15` ties the freeze to Phase-2 outputs and adds a manifest digest. As worded, though, the condition is already violated, `K` will leak through filenames, and the manifest format is not defined (N1). |
| F3 | RESOLVED | `:57-77`. The cited DVs and sections say what the addendum claims: 2.6 (`num_workers=0`, AMP), 2.7, DV4, DV9, DV10, DV13(i)–(iii), DV16(a)–(c), DV17c, DV18, DV19, DV22. The S1 and 5.2 decisions are stated. |
| F4 | RESOLVED | `:96-110` and `:163-169`: labels 1–5, all CIs at 95%, X1 logit CI at 95%. The new structural issue is N2; one level exception is N6. |
| F5 | RESOLVED | `:117-160`: fine labels, normalization, seed string, `x1|` prefix, logged label read, c*₁₀₀ primary. Split arithmetic is 35+10+5+450 = 500. |
| F6 | RESOLVED | X-T table `:237-250`; [10, 90] band report for C cells `:216-218`. |
| F7 | RESOLVED | `:181-214`: no layer scale, wider LR grid, LN defined, determinism reruns. A count error remains (N4). |
| F8 | RESOLVED | `:228-235`. A small gap remains (N8a). |
| F9 | RESOLVED | `:297-307`: unthrottled time, cut decided at step 4 before any X result, about 10 h for the LR grid (177.86 s × 4 × 50 = 9.9 h). Order is X after Phase 4. Gaps: N5, N9. |
| F10 | RESOLVED | `:83-88`, `:284-286`. The claim is backed by `scripts/phase0_budget_lock.py:70`, which already counts V-A-long × (5 configs + Bai + worst-of-k) in the Phase-4 budget, and by DV14 step 2. |
| F11 | RESOLVED | `:274-279` plus the abstract rule at `:21-23`. |
| F12 | RESOLVED | `:252-269`. One minor gap (N7). |
| F13 | RESOLVED | `:285-287`. |
| F14 | RESOLVED | VERIFY marks at `:117-119` and `:173-179`; rationale narrowed at `:50-55`. Consequence: N3. |
| F15 | RESOLVED | `:121-122`, `:181`, `:308-311`. Minor gap (N10). |

### New findings

**N1. HIGH. The timing statement and freeze rule do not match the actual Phase-2 state.**
- **Location:** `:8-15`, `:38-41`, `:326-327`; also `docs/publication_plan.tr.md:68`.
- **Problem (a), outputs already written:**
  - 72 K-stage raw outputs already exist (252 − 180 α-stage). They are `a0.05_K{100,400,800,1000}_r0.npz` for all of R-A and part of R-B.
  - They were written from 2026-11-14 00:26 (PROGRESS.md:100-102) to 08:21. The v0.2 commit is at 08:17.
  - So "K/R/kapı çıktıları henüz yazılmadı" is false. Read literally, "K/R aşaması … çıktılarından hiçbiri … yazılmadan önce" cannot be met any more.
- **Problem (b), K will leak through filenames:**
  - R-stage files are named `a{α}_K{K_sel}_r{r}.npz` (seen in the smoke `raw/`).
  - Once the R stage starts, any directory listing reveals the selected K. That includes the listing needed to build the tag manifest. This is the same way α was learned.
  - Rough estimate: 72 K files took about 7.9 h, so the remaining 168 take about 18 h or more. The R stage would start around 2026-11-15 early morning at the earliest.
- **Problem (c), outputs the rule does not name:**
  - When the job finishes, `scripts/phase2.py:262` prints α, K, R, the selection and `all_pass` into `results/logs/phase2_2026-11-13.log`. That log is not in the list.
  - `attack_calibration` has no path, and `phase2.py` does not write that file at all.
  - The manifest format (path form, separator, sort order) is not defined, so the digest cannot be reproduced.
  - The pooled K = 200 rate that was viewed is not recorded anywhere in the repo.
- **Fix:**
  - Reword the rule as: "before any aggregated Phase-2 output is written or read (`results/phase2/phase2_report.json`, the final summary line of `results/logs/phase2_2026-11-13.log`, prereg Ek B), and before any R-stage npz (`_r1` or higher) exists, so that K cannot be inferred from filenames".
  - In item 3, state that N K-stage npz files existed at commit/tag time and were not opened.
  - Define the manifest exactly, for example: relative POSIX paths, sorted bytewise, lines `"<path>  <sha256>\n"`, UTF-8.
  - Record the pooled-rate value and the command that produced it.
  - Fix Ek Z and the plan's wording to match.
  - Tag before the R stage starts.

**N2. MEDIUM. X0's label comparison is a function of L1 alone, but it triggers a main-text statement.**
- **Location:** `:91-110`.
- **Problem:**
  - Each L contrast shares three of its four cells with its main contrast. So L2 − Δ_arch = ½L1, L3 − Δ_rec = −½L1 and L4 − Δ_int = −L1.
  - "Uyumsuz" can therefore fire just because V-A-long has S = 3 and V-A has S = 5, which makes CI widths differ, even when L1's CI contains 0.
  - That label then forces the main-text sentence that the main finding "may be sensitive to V-A training length" (`:108-110`).
  - L1 itself has no labelling rule.
- **Fix:**
  - Base the main-text sentence on L1 directly. For example: the 95% CI of L1 excludes 0 and |L̂1| ≥ δ, or for Δ_int, |L̂1| ≥ δ.
  - Keep the pair labels as description only.
  - State the identity above in the text.
  - Give L1 the 3.3 non-directional labels at 95%.

**N3. MEDIUM. A promised exploratory experiment is left unregistered.**
- **Location:** `:53-55` versus `docs/red_team.md:212-214` (item 19 "Ek deney": lower-LR V-A pilots and full training) and the item 20 "Ek deney".
- **Problem:**
  - The addendum declines these experiments, but `red_team.md` still promises them.
  - If they are run later, they would sit outside any frozen registration. They could be chosen after Phase-4 V-A results are seen, and V-A drives Δ_arch and Δ_int.
- **Fix:** do one of two things.
  - Register a fixed rule now. For example: V-A pilots at 0.125× and 0.0625× on val-clean; full training with S = 3 only if the best point beats 0.25× by more than 0.5 pt; evaluation at c* aligned; L-type contrasts as in X0.
  - Or state "not run in this study" and update red_team items 19 and 20 to match.

**N4. LOW. The ConvNeXt candidate list is incomplete.**
- **Location:** `:198-200`.
- **Problem:** I recomputed the counts with CPU arithmetic, using the addendum's own definition (biases everywhere, LN at the stem, before each downsample and in the head, no layer scale).
  - Selected point confirmed: [2,2,6,2], base 72 = 10,775,242 (−3.6%).
  - [3,3,9,3], base 56 = 9,561,618 (−14.4%), as stated.
  - But [3,3,9,3], base 64 = 12,451,274 (+11.4%) is also inside ±15%. "Diğer ±%15 adayı" names only one.
  - The selection itself does not change.
- **Fix:** list both other candidates.

**N5. LOW. The DV22 time estimator is undefined for X cells.**
- **Location:** `:297-302`.
- **Problem:** DV22's unthrottled estimate uses the 10th percentile of each cell's Phase-1 epoch times. X1₁₀₀ cells and C cells have no such history.
- **Fix:** specify the reference. Either the 10th percentile of the X cell's own completed epochs, or the main cell with the same architecture and recipe.

**N6. LOW. One CI level breaks the single-level rule.**
- **Location:** `:270-272`.
- **Problem:** X3c uses a 98.33% CI. The F4 fix set one level (95%) for all exploratory comparisons, and the X-M Holm table assumes that.
- **Fix:** either justify 98.33% explicitly (it mirrors H3-logit) or use 95%.

**N7. LOW. The X3b binning method is not fixed.**
- **Location:** `:264-268`.
- **Problem:** The quantile method is not stated, and bins depend on it. For s = 8 (36 corners), the bin counts are:
  - `linear` or `lower`: [9, 12, 6, 9]
  - `higher`: [13, 8, 10, 5]
  - `nearest`: [13, 8, 6, 9]
- **Fix:** name the method (for example numpy `linear`) and write the cut points into the X code freeze.

**N8. LOW. X2 leaves four points open.**
- **Location:** `:216-235`, `:75-77`.
- **Problems and fixes:**
  - (a) There is no wording or label rule for difference outcomes, i.e. when a CI excludes 0. X1 says the 3.3 labels are used with an "exploratory" mark; X2 does not. Add the same line.
  - (b) Per-image seed strings are not stated. Inheriting 4.3 implies the same strings as the main study, which pairs C with R/V. Say so explicitly.
  - (c) The text says 5.2 "gerekmez" for X2. But the R/V seed-1 models inside the X2 contrasts are selection models, and they also chose c*, which X2 reuses. Either run the drop-seed-1 sensitivity or give a reason.
  - (d) State that X test evaluations use the frozen Phase-4 evaluation code unchanged, with its hash, and that only the loaders differ.

**N9. LOW. The publication plan disagrees with the addendum.**
- **Location:** `docs/publication_plan.tr.md`.
- **Problem:**
  - `:77-83`: X1 attack uses "c* aynen; yalnızca c*". The addendum makes c*₁₀₀ primary.
  - `:95-99`: frozen modules may be edited after the Phase-2 report with a new freeze. The addendum (`:294-296`) and DV18c forbid this until Phase 3 ends.
  - `:68`: the freeze condition says only "okunmadan".
- **Fix:** align the plan with the addendum, or declare the addendum authoritative.

**N10. LOW. The model-card template does not exist yet.**
- **Location:** `:310-311`.
- **Problem:** `docs/model_cards/` does not exist, and there is no main-model card template yet. "Ana modellerle aynı şablon" points to nothing.
- **Fix:** say the cards will be created, and that the template is cited only after it is verified (CLAUDE.md §5).

### Can exploratory results influence confirmatory reporting?
Only one channel exists: the X0 main-text caveat, which N2 makes too easy to trigger. Otherwise:
- Ordering puts X0 and X3 after the confirmatory commit, and Phase-4 analysis code is frozen first (`:283-293`).
- The abstract rule (`:21-23`) and the X-M section are adequate.
- The cut rule is decided only from time estimates, before any X result (`:302-307`).
- X does not change any labels, δ, cells, S, E or the budget.

I made no edits and no git state changes, ran no GPU work, and did not touch G:. Git was run only with a per-command `-c safe.directory=*`.
