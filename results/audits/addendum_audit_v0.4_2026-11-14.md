# Re-audit of docs/prereg_addendum_exploratory.tr.md v0.4 (commit 9f0353a)

Independent read-only audit sub-agent, 2026-11-14. Report reproduced verbatim below.

---

## Audit of `docs/prereg_addendum_exploratory.tr.md` v0.4 (commit 9f0353a), 2026-11-14

**Verdict: FREEZABLE WITH FIXES.**
- All 11 v0.3 findings are resolved. P2, P7 and P11 have small leftovers.
- I checked the algebra of the M, Q and L identities and all of it is correct.
- The X1 split-name scheme works with the frozen seed-string code.
- The freeze precondition holds now.
- Nothing here is a blocker. Two MEDIUM wording problems should still be fixed before tagging, because each leaves a choice open that would be made after results are seen (N1, N2).

All `:NN` references are to the addendum unless another file is named.

### Freeze precondition (checked 2026-11-14 08:41): holds
- There is no `results/phase2/phase2_report.json`. The only phase-2 report is `results/phase2_smoke/phase2_report.json`, which the timing statement already discloses.
- `results/phase2/raw/70505bc8d635/` holds 257 npz files:
  - 180 are α-stage files: `a{0.05,0.1,0.2}_K200_r0`, 60 each.
  - 77 are K-stage files: K100 = 20, K400 = 20, K800 = 19, K1000 = 18.
  - None is an `_r1`+ file, and there are no `noise_*` or `random_search*` files.
  - Since the v0.3 audit file was written, only one npz is newer than it: `R-B_s1/s12a/ce/a0.05_K800_r0.npz`.
- The log `results/logs/phase2_2026-11-13.log` has 31 lines. Line 31 is the last "MODE: resume" line (19:50:39; file mtime 19:50:40), and nothing follows it. There are no `"alpha"`, `"selection"` or `all_pass` lines anywhere in the file.
- Prereg Ek B is still "(henüz boş)" (`docs/preregistration.tr.md:788`).
- The only existing tag is `prereg-v1`.
- **Time margin.** `scripts/phase2.py:136-147` computes every K for all 30 (cell, config) pairs before any R-stage file is written. That needs 60 files per K, so about 163 K-stage files remain. The margin is many hours, but K1000 runs dominate it.

### P1–P11

| # | Status | Evidence |
|---|---|---|
| P1 | RESOLVED | `:353-357`: the target is the V-A val mean over S = 5, which is the same quantity as the main S1 target for H1–H3 (DV23). The value 79.81 is disclosed as prior knowledge.<br>`:383-393`: S1-k uses R-A^{S1} and V-B^{S1}, V-A final models and R-B-kısa. The largest pairwise accuracy gap is reported.<br>`:394-399`: Δ^k is stated to be not matched and descriptive only.<br>The X4 order (`:441-449`) puts X6 pilots after Phase 3, so the S = 5 val target exists when it is needed. |
| P2 | RESOLVED (small gap, see N5) | `:365` NaN or <40% counts as a failed pilot; `:366-371` the 3-point tolerance and one extension; `:360-362` warmup = 1 epoch, with the shape caveat. The warmup matches main 2.4's ⌈5·len/E⌉ rule (`preregistration.tr.md:139-141`). |
| P3 | RESOLVED | `:325-327`: X5 uses the main V-A slot-1 seed, which is the same seeding as the Phase-1 pilot (`scripts/phase1.py` runs pilots with seed 1 of the cell).<br>`:358-359`: x6 i = 1 for all X6 pilots.<br>`:362-364`: each pilot is a full 2.7 run with hashes.<br>`:375-377`: accuracy is also reported from members 2–3 only. |
| P4 | RESOLVED | `:328-330`: the 0.25× pilot is always re-run, and the drift is reported. |
| P5 | RESOLVED | `:332-335`. |
| P6 | RESOLVED | `:341-343`, `:378-380`: X-T (i)–(iii) plus the [10, 90] band; `:459-461`: separate lines in `x_budget.json`. |
| P7 | RESOLVED (S1-k gap, see N1) | X-Y `:404-421`: the insensitivity sentence is allowed only with EŞDEĞER; caveats go in Discussion or Limitations; H1–H3 labels are unchanged; identities at `:348-349` and `:398-399`. |
| P8 | RESOLVED | `:432` covers X0–X6; the contrast is renamed Q1. |
| P9 | RESOLVED | `:185-188`. The code builds seed strings as `init|{split}|{idx}|…` (`evaluation.py:67`), `noise|{split}|…` (`:122`), `rs|{split}|…` (`:142`), `loc|{split}|{idx}|{s}` (`attack.py:40`), `bai|{split}|…` (`:54`) and `wok|{split}|…` (`:72`). With `split="x1|test"` this gives `loc|x1|test|…`, which matches the addendum. No main split name contains `x1`, so collisions are impossible. Path caveat: see N7. |
| P10 | RESOLVED | `:21-25`. The untracked `scripts/addendum_freeze_manifest.py` implements it: two passes ≥60 s apart, only stable files kept, bytes only, bytewise sort, preconditions re-checked after the second pass. See N8. |
| P11 | RESOLVED (cosmetic leftover) | Red team header is v1.7 (`red_team.md:1`). Items 13 and 17 now point to X-R (`red_team.md:158-159`, `:201-202`). Plan line 100 says X0–X6 with the X5/X6 note, and row c now names X0, X5 and X6 (plan `:47`). The code rule is stated as the addendum's own (`:452-454`). Leftover: plan `:87-88` still says "Faz 3 bitene kadar (DV18c)". The addendum overrides it (`:7-8`), but aligning it is cheap. |

**Identity checks (verified algebraically):**
- M2 − Δ_arch = ½(V-A-lowLR − V-A) = ½M1; M3 − Δ_rec = −½M1; M4 − Δ_int = −M1.
- Δ_arch^k − Δ_arch = ½(R-B − R-B-kısa) = −½Q1; Δ_rec^k − Δ_rec = +½Q1; Δ_int^k − Δ_int = −Q1.
- The L1 identities are unchanged and still correct.
- All of these hold exactly for point estimates under the 5.1 estimator, because cell means are linear. They also hold in the excluded-selection-model sensitivity, as long as the same model sets are used.

### New findings

**N1. MEDIUM (fix before tag): the S1-k caveat rule compares labels that are not comparable, which leaves a free choice after results are seen.**
- **Location:** `:416-418`, read with `:390` and prereg 3.3 (`preregistration.tr.md:280-292`).
- **Problem:**
  - The rule says "S1-k'nin etiketi ana etiketten farklıysa → Tartışma'da karıştırıcı cümlesi". But S1-k gets the non-directional 3.3 labels at 95%. The main labels differ in two ways:
    - (a) they are at 98.33% (H1–H3);
    - (b) for H2 (Δ_rec) they are the *directional* set (DESTEKLENDİ / YÖN DESTEKLENDİ…), so the two vocabularies never match.
  - A label "difference" can therefore come from the CI level alone. On top of that, the S differs (R-B-kısa S = 3, others S = 5) and three of the four cells change.
  - The author would decide afterwards which main label to compare against: the 98.33% one or a 95% recomputation.
  - There is also no rule that stops an insensitivity claim ("doğruluk eşlemesiyle sonuç değişmedi") when the labels happen to agree. That is the asymmetry P7 fixed for L1, M1 and Q1.
- **Fix:**
  - Compare S1-k with the main contrast computed at 95% (descriptive, same 5.1 method), as X0 does (`:127-130`).
  - Use X0's pair labels 1–5 ("ikisi de eşdeğer" … "belirlenemedi").
  - Allow the Discussion sentence only for "zıt yön" or "uyumsuz".
  - State that agreement ("aynı yön", "ikisi de eşdeğer") supports only "S1-k ile tutarlı", never "karıştırıcı dışlandı". The training-stage confound (`:400-402`) must be named in the same sentence.

**N2. MEDIUM: X-R (ii) conflicts with the main DUR procedure if the always-applied checklist finds a bug.**
- **Location:** `:423-429`; `preregistration.tr.md:643-655`; DV6; CLAUDE.md rule 6.
- **Problem:**
  - X-R says it changes no selection or gate decision. If the checklist, now applied even when gates pass, finds an attack-code or training-code bug, prereg 9 step 2 and DV6 require a fix and a re-run of the affected Phase-2 steps.
  - The frozen text would then either be contradicted or be read as permission to ignore a found bug.
  - X-R (i) also does not say which files feed the per-cell α table.
- **Fix:**
  - Add: "Kontrol listesi bir hata bulursa ana ön kayıt 9 madde 2 ve DV6 aynen uygulanır; 'değiştirmez' yalnızca hata bulunmadığında geçerlidir."
  - Specify (i): seed-1 models, the α-stage files `a{α}_K200_r0`, both losses combined (ce ∪ margin) as in `phase2.py:105-111,130-133`, and each model's initially-correct set.

**N3. LOW: S1-k depends on main S1 checkpoint selection, which is conditional, and V-B's family is ambiguous.**
- **Location:** `:383-393`; prereg 6 (`:522-529`, S1 runs only if the Phase-4 flag fires); prereg 8 (`:563-564`); DV14 (1); DV23.
- **Problem:**
  - (a) The fallback covers only "DV14 nedeniyle". If the test-subset flag does not fire, main S1 checkpoints are never selected or attacked. This is unlikely given the 15.4-point val gap, but it is not excluded.
  - (b) Under DV23, V-B is in the H4 family as well, where it *is* the target, so its H4 S1 model is its final model. The rule's family wording ("aile başına") does not say that S1-k uses the H1–H3 family selection.
  - (c) If S1 attacks are run from the X budget, it is unstated whether main S1 (which also needs R-B^{S1}) is then reconstructed and reported. Leaving this open is a small post-hoc route between DV14's "yapılmadı" list and an X-budget result.
- **Fix:** add one sentence:
  - S1-k checkpoint selection follows prereg 6's per-seed, val-only "closest to target" rule with the **H1–H3 family** target, and is applied regardless of the flag.
  - Attacks come from the X budget whenever they were not run in Phase 4 for any reason.
  - Main S1 is not completed from X-budget attacks, and stays as DV14 or the flag left it.

**N4. LOW: the "S = 5" target wording is fragile.**
- **Location:** `:353-357`.
- **Problem:** if DV16b ever reduces V-A's S_c, then "S = 5 son model" and "the H1–H3 S1 target" would disagree.
- **Fix:** define the target as "ana S1'in H1–H3 hedefiyle aynı sayı: V-A'nın Faz 3 sonundaki geçerli son modellerinin val-clean ortalaması".

**N5. LOW: X6 extension rule gap.**
- **Location:** `:367-371`.
- **Problem:**
  - The rule covers only "target below all pilots" (E′ = 5) and "target above all pilots" (E′ = 60).
  - It does not cover a target that lies between pilots with none within 3 points (non-monotone or coarse grid).
  - The warmup for E′ = 60 is ⌈1.5⌉ = 2 epochs; the text says only that the four base E′ values get 1.
- **Fix:** add "diğer durumlarda uzatma yok; en yakın seçilir, 'eşleşme sağlanamadı (fark = x)'", and add the E′ = 60 warmup value.

**N6. LOW: the non-ASCII seed string is likely to be implemented differently.**
- **Location:** `:359`, `:372-373` (`"seed|x6|R-B-kısa|{i}"`); CLAUDE.md §1 (identifiers in English).
- **Problem:** code is likely to use `R-B-short`, which silently changes the frozen seed definition and would need a DV. `hash_int` encodes UTF-8 (`seeding.py:17`), so "ı" changes the bytes.
- **Fix:** freeze the exact ASCII byte strings now (for example `seed|x6|R-B-short|{i}`, `seed|x5|V-A-lowLR|{i}`), and keep "R-B-kısa" only as the prose name.

**N7. LOW: X1 split names and model loading in frozen code.**
- **Location:** `:185-188`, `:102-105`.
- **Problem:**
  - (a) `"x1|test"` is fine inside seed strings. But "|" is illegal in Windows paths, so X scripts must never put the split name into cache paths. The phase-2 layout does not (`phase2.py:94`), but this is not written down.
  - (b) The frozen `evaluation.load_model` calls `build_model(arch, mean, std, depth, width)` with no class-count argument (`evaluation.py:33`). So X1 (100 classes) and X2 (new architecture) must load models through new code.
- **Fix:** add "split adı dosya yollarında kullanılmaz", and "X model yükleyicisi `load_model` ile aynı SHA256 kayıt doğrulamasını yapar".

**N8. LOW: the manifest tool is not committed and does not check Ek B.**
- **Location:** `scripts/addendum_freeze_manifest.py` (untracked per `git status`); freeze rule (a) `:12-15`.
- **Fix:**
  - Add a check that prereg Ek B is still "(henüz boş)".
  - Commit the script before running it.
  - Put the script's commit hash in the tag message together with the manifest digest and the excluded-file list.

### Route from exploratory to confirmatory results
- No route found beyond the S1-k label comparison (N1) and the S1-attack ownership question (N3c).
- X runs after the confirmatory commit (`:442-444`). X5 and X6 decisions use val data only. The cut is decided only from time estimates (`:463-470`). Caveats are confined to Discussion or Limitations and leave H1–H3 labels unchanged (`:419-421`). X-R does not alter selections, except as N2 requires for real bugs.

I made no edits, created no files, ran no GPU jobs, did not decode any phase-2 npz (I only listed names and counts), did not touch G:, and ran git only with a per-command `safe.directory`.
