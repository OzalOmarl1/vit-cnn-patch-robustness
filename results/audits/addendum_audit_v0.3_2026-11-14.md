# Re-audit of docs/prereg_addendum_exploratory.tr.md v0.3 (commit 54ffd89)

Independent read-only audit sub-agent, 2026-11-14. Report reproduced verbatim below.

---

## Audit of `docs/prereg_addendum_exploratory.tr.md` v0.3 (commit 54ffd89), 2026-11-14

**Verdict: FREEZABLE WITH FIXES.** All ten v0.2 findings (N1–N10) are resolved. The F1 timing statement now matches the repo. The new section X6 has one design flaw (P1, HIGH) that must be fixed before tagging, because it cannot be repaired after the freeze without being post hoc. The rest are MEDIUM or LOW fixes to wording and rules.

**Freeze precondition: satisfied now** (checked 2026-11-14 08:29, one minute after the v0.3 commit at 08:28:43).
- There is no `results/phase2/phase2_report.json`. There is no `attack_calibration*` file anywhere under `results/`.
- `results/phase2/raw/70505bc8d635/` holds 255 npz files:
  - 180 are α-stage files: `a{0.05,0.1,0.2}_K200_r0`, 60 each.
  - 75 are K-stage files: K100 = 20, K400 = 19, K800 = 18, K1000 = 18.
  - None is an `_r1`+ file, and there are no `noise_*` or `random_search*` files.
- The phase-2 log ends at line 31, which is the last "MODE: resume" line (19:50:39). No `"alpha"`, `"selection"` or `all_pass` line follows it.
- Prereg Ek B is still "(henüz boş)" (`docs/preregistration.tr.md:788`).
- The `prereg-addendum-v1` tag does not exist yet.
- The time window is short. `scripts/phase2.py:146-147` runs the R stage right after all K values. Its first new file is `a0.05_K{K_sel}_r1.npz`, and that file reveals K. Rough estimate: 75 K files took about 8 h, so the remaining ~165 should take ~15–20 h (K1000 runs dominate). Tag as soon as the fixes are in.

All `:NN` references are to the addendum unless another file is named.

### N1–N10 resolution

| # | Status | Evidence |
|---|---|---|
| N1 | RESOLVED | Freeze rule `:10-23`:<br>- names the report, the log summary line, Ek B and the `_r1`+ npz files;<br>- defines the manifest (relative POSIX path, bytewise sort, `"<path>  <sha256>\n"`, UTF-8, file count plus digest).<br>Timing item 3 (`:46-59`):<br>- says K-stage npz files were being written and gives 75 files; the repo agrees (255 − 180 = 75);<br>- gives the pooled-rate command and its value. `results/planning/pooled_unsolved_k200.json` matches the text exactly (30 ce files, 27,530 attacked, 7,755 unsolved, 0.282).<br>`scripts/planning_pooled_unsolved.py` globs only `*/ce/a0.05_K200_r0.npz` and its `margin` sibling (α-stage files) and writes nothing per cell.<br>The rest of F1 holds:<br>- smoke commit 298eb84 exists (2026-11-13 04:58);<br>- `test_access_log.jsonl` has exactly one entry (Phase-0 labels);<br>- DV15 matches the text;<br>- LR facts match `results/lr_selection.json` (V-A 0.25× with 2× = null; R-B and R-Bm 4×);<br>- the log's "all 54/74 npz load cleanly" checks (2026-11-13) touched only α-stage files (54 and 74 are both below 180), so they do not conflict with item 3.<br>Residual risk is in P10. |
| N2 | RESOLVED | `:128-137`. I checked the identities: L2−Δ_arch = ½L1, L3−Δ_rec = −½L1, L4−Δ_int = −L1. The main-text sentence depends only on L1. Pair labels are descriptive only (`:138-147`). L1 gets the 3.3 labels at 95% (`:131-132`). |
| N3 | RESOLVED | X5 `:319-338` and X6 `:340-364` are added. `:71-74` makes them the only valid definitions. `red_team.md:223-228` and `:249-252` point to them, and the binding note at `red_team.md:14-19` says nothing else is run. Content problems are in P1–P8. |
| N4 | RESOLVED | `:235-238` lists both other candidates. |
| N5 | RESOLVED | `:103-105`: the 10th percentile of the X cell's own epoch times. |
| N6 | RESOLVED | `:315-317`: X3c is at 95%. |
| N7 | RESOLVED | `:309-313`: `method="linear"`, boundary values go to the lower bin, cut points go into the X code freeze. |
| N8 | RESOLVED | (a) `:269-270`; (b) `:242-246`; (c) `:94-98`; (d) `:99-102`. Item (d) clashes with X1's seed prefix (see P9). |
| N9 | RESOLVED | `:7-8` and `publication_plan.tr.md:69-72` make the addendum authoritative. The plan's X1 entry now says c*₁₀₀ is primary (`:78-79`). The freeze wording is aligned. Small leftovers are in P11. |
| N10 | RESOLVED | `:405-408`. |

### New findings

**P1. HIGH. X6's Δ^k contrasts are not accuracy-matched, so X6 does not answer red team 20.**
- **Location:** `:354-358`; `red_team.md:230-252`; prereg 6 (`docs/preregistration.tr.md:525-532`) and DV23.
- **Problem:**
  - Val-clean values (`results/phase1_summary.json`): R-A 95.1, R-B 95.3, V-A 79.8 (seeds 1–3), V-B 88.0.
  - X6 replaces only R-B, with a model trained to about 79.8. R-A and V-B stay at their final epoch.
  - Δ_rec^k = ½[(R-B-kısa − R-A) + …] then compares an ~80% ResNet with a 95% ResNet. That creates a new 15-point mismatch inside the recipe effect.
  - The term (V-B − R-B-kısa) flips the sign of the accuracy gap (88 vs 80).
  - The largest pairwise gap in the X6 family stays ≈ 15 points (R-A vs V-A).
  - Red team 20 presents X6 as the fix for S1's failure on R-B. In S1, R-A and V-B are matched by checkpoints to the V-A target; X6 drops that matching.
  - Read literally, Δ^k is a hybrid that is matched neither by design nor by checkpoint.
- **Fix:**
  - Pre-register an "S1-k" contrast set. Use V-A final models. Use R-A and V-B at their Phase-4 S1 checkpoints, chosen with the same per-family DV23 val-only rule. Use R-B-kısa final models.
  - This needs no new attacks except on R-B-kısa, because prereg 8 already budgets S1 checkpoint attacks.
  - Report the remaining pairwise accuracy gap for S1-k.
  - State in the text that Δ^k (with final R-A and V-B) is not accuracy-matched and is descriptive only.
  - Write the numeric target (79.81) into the text. Say that it differs from the Phase-4 S1 target (V-A val mean over S = 5).

**P2. MEDIUM. X6 has no rule for when the E′ grid misses the target, and no rule for NaN or broken runs.**
- **Location:** `:344-351`.
- **Problem:**
  - R-B at 4× reached 91.2 val in the 50-epoch pilot. A 10-epoch run with full cosine decay may still sit several points above 79.8.
  - "En yakın E′" then picks E′ = 10 and calls it a match, with no tolerance.
  - A NaN pilot or a run below 40% val is not covered. The AdamW peak LR is 2e-3, and warmup is only 1 epoch.
  - The warmup formula gives ⌈5·E′/200⌉ = 1 for every E′ in {10, 20, 30, 40}. Warmup is then 10% of training at E′ = 10 but 2.5% at E′ = 40. The claim "tam plan şekli korunur" is not accurate.
- **Fix:**
  - Add a tolerance: match if |val − target| ≤ 3 points (the flag threshold).
  - If no point is within tolerance, allow one fixed extension (for example E′ = 5). Then proceed with the nearest point and label it "eşleşme sağlanamadı (fark = x)".
  - Treat a NaN pilot as a failed point, as in 2.4.
  - Broken full runs follow DV16b (spare seed).
  - State the warmup values (1 epoch for all four E′) and add the shape caveat.

**P3. MEDIUM. Pilot seed identity and pilot membership in S are under-specified in X5 and X6.**
- **Location:** `:321-330`, `:344-351`.
- **Problem:**
  - In X5, "V-A, seed 1" could mean the main V-A slot-1 seed in `configs/seeds.json` or the x5 namespace. The comparison with the Phase-1 0.25× pilot is only paired, with the same init and data order, if it is the main seed.
  - In X6, the pilots say "R-B … seed 1", but the S member uses SHA256("seed|x6|R-B-kısa|1"). It is unclear whether the pilots use the x6 i = 1 seed, which they must if the pilot is "ilk üye".
  - A pilot can join S only if it saves the 2.7 checkpoints at ⌊E′/4⌋ … E′ and records their hashes. The text does not say this.
  - The selected seed-1 model was chosen for being closest to the target, and it joins S. That is a small winner's-curse bias on R-B-kısa's clean accuracy.
- **Fix:**
  - State the exact seed values: the main V-A slot 1 for X5 pilots, and x6 i = 1 for all four X6 pilots.
  - State that the X6 pilots are full 2.7 runs with checkpoints and hashes.
  - Also report R-B-kısa's clean accuracy from seeds 2–3 only.

**P4. LOW/MEDIUM. The X5 comparator may come from a different software environment.**
- **Location:** `:324-325`; CLAUDE.md (folder rename, then `.venv` rebuild); DV18d.
- **Problem:**
  - The Phase-1 0.25× pilot is not re-run.
  - X5 runs after Phase 4, possibly after the planned rename and `.venv` rebuild, which DV18d treats as an environment change.
  - The decision margin of 0.5 points is small, and cross-environment drift has not been measured.
- **Fix:** if the environment summary differs from the Phase-1 one, re-run the 0.25× pilot in the X5 session and use it as the comparator. Report the Phase-1 value and the drift either way. Alternatively, always re-run it, as X1 and X2 already do for determinism.

**P5. LOW. X5 has no rule for choosing between two winning LRs.**
- **Location:** `:326-330`.
- **Problem:** if both 0.125× and 0.0625× beat 0.25× by more than 0.5 points and are close to each other, the choice is open.
- **Fix:** pick 0.125× unless 0.0625× is more than 0.5 points better. This mirrors the 2.4 tolerance toward the anchor. An exact tie also goes to the higher LR.

**P6. LOW. X5 and X6 models get no attack validation and no budget line.**
- **Location:** `:331-332`, `:352-353`, X-T `:280-293`, `:390-400`.
- **Problem:**
  - V-A-lowLR and R-B-kısa are new models evaluated with the calibrated attack.
  - They get no X-T checks and no attack-val [10, 90] band report. X2's C cells do get that band report.
  - X5 and X6 are exempt from the cut, yet they have no line in `x_budget.json`.
- **Fix:**
  - Add X-T checks (i)–(iii) on their seed-1 models at c* on attack-val, descriptive only. Or state explicitly that none are run, with the reason.
  - Add X5 and X6 estimates to `x_budget.json`.

**P7. LOW. The main-text caveat rules are asymmetric, and X5/X6 lack the ½ factor.**
- **Location:** `:133-137`, `:336-338`, `:361-364`.
- **Problem:**
  - Not triggering a caveat could be written up as "robust to V-A training length / LR / R-B accuracy".
  - X5 and X6 do not state the identities that X0 states (sensitivity is ½ for the main effects and 1 for Δ_int; for X6, Δ_arch^k − Δ_arch = −½N1, and so on).
  - Where the caveat goes is unspecified.
- **Fix:**
  - Allow insensitivity or robustness wording only if L1, M1 or N1 is labelled EŞDEĞER; otherwise say "belirlenemedi".
  - Copy the identities and the ½ wording into X5 and X6.
  - State that the caveat sits in Discussion or Limitations, is marked "keşifsel", and leaves the H1–H3 labels and result sentences unchanged.

**P8. LOW. Holm scope and naming.**
- **Location:** `:367`; `:354` vs Ek Z `:431`.
- **Problem:**
  - X-M says "X0–X3'teki aralıklar", so X5 and X6 are outside the Holm table.
  - The X6 contrast is called "N1", which collides with audit finding N1 in the same document.
- **Fix:** change the scope to "X0–X6", and rename the contrast (for example Q1).

**P9. LOW. N8d conflicts with X1's seed prefix.**
- **Location:** `:182-184` vs `:99-102`; `src/vitcnn/evaluation.py:67,122,142`, `attack.py:40,54,72`.
- **Problem:**
  - The evaluation code that will be frozen builds seed strings internally, for example `init|{split}|{idx}|…` and `loc|{split}|{idx}|…`.
  - Putting "x1|" at the start of the string is impossible without editing frozen code. Only the `split` argument can carry a namespace, which gives `init|x1|test|…`.
- **Fix:** redefine the X1 namespace as the split identifier (for example `split = "x1|test"` / `"x1|attackval"`), so it fits the frozen code.

**P10. LOW. The freeze manifest can hash a half-written file.**
- **Location:** `:17-21`; `src/vitcnn/evaluation.py:105-107`.
- **Problem:** `np.savez_compressed` writes straight to the final path, not atomically. The job is running, so the manifest can catch a file mid-write.
- **Fix:** compute the manifest twice, about a minute apart, and require identical results. Or exclude files modified in the last few minutes and list them by name in the tag message.

**P11. LOW. Leftover inconsistencies in the plan, red team and addendum.**
- `publication_plan.tr.md:100` says "X1–X3 sonuçlar görülmeden". It should cover X0–X6 and note that X5 and X6 were written with Phase-1 val results known.
- The plan's table row c (`:46`) does not mention X6 or X0, and no row refers to red team 19 or X5.
- `red_team.md` was changed on 2026-11-14, but its header still says v1.6.
- The new binding note (`red_team.md:14-19`) now forbids two cheap reporting items:
  - item 17: the per-cell α table, from data that already exists but has not been viewed;
  - item 13: applying the checklist in every case.
  - Either register them now (descriptive, attack-val, from `phase2_report.json`) or mark them "koşulmaz".
- Addendum `:387-388` cites DV18c for an unconditional ban. DV18c (`docs/deviations.md:34`) and the plan (`:87-88`) both say "until Phase 3 ends". Either state the stricter X rule as the addendum's own rule, or align the wording.

### Can exploratory results leak into confirmatory reporting?
Only through the three main-text caveats: L1, M1 and N1/Q1.
- They are tied to single pre-specified contrasts, require the 95% CI to exclude 0 and the estimate to be at least δ in size, and do not change labels.
- The run order puts X5 and X6 after the confirmatory commit, with decisions on val data only, and the cut rule is decided only from time estimates.
- The remaining risk is the asymmetric wording in P7, plus P1's non-matched Δ^k being read as an accuracy-controlled result.

I made no edits and no git changes, ran no GPU work, did not decode any phase2 npz, and did not touch G:. Git was run only with a per-command `-c safe.directory=*`.
