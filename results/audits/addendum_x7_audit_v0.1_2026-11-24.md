# Independent audit — docs/prereg_addendum_x7_svhn.tr.md v0.1 (commit 9efa288), 2026-11-24

Read-only audit subagent; did not see the author's reasoning. Report reproduced verbatim below.

---

VERDICT: FREEZABLE WITH FIXES

Scope: I read `docs/prereg_addendum_x7_svhn.tr.md` v0.1 against the main prereg (2.3–2.7, 3.3, 4.2–4.5, 5.1, 7), addendum v1, DV9–DV28, `src/vitcnn/recipes.py`, `src/vitcnn/train.py`, `src/vitcnn/data.py`, `src/vitcnn/seeding.py`, `src/vitcnn/evaluation.py`, and torchvision's `svhn.py` in `.venv`. I made no edits.

State at audit time:
- `results/test_access_log.jsonl` has one line, the Phase 0 label read.
- `results/phase4*` does not exist.
- `data/` holds only CIFAR-10.
- `results/phase3_runs.json` has 12 runs, all "done". This matches the draft.
- `.venv-tools` has neither scipy nor numpy yet.
- `netzer2011svhn` is already in `references.bib` but is not in `refs_check`.

One general point: every remaining ambiguity will be resolved after the CIFAR-10 Phase 4 test results are known, because SVHN data preparation is step 5 and comes after Phase 4. So pinning the implementation details now is the main protection against forking paths. Most of the findings below are about that.

1. HIGH — The budget cut rule has a gap that leaves room for outcome-dependent choices. Location: X7-S "Kesme kuralı … adım 4'teki tahmin tavanı aşarsa veya kullanıcı hesaplama süresini kısıtlarsa, kesme kararı o anda, hiçbir X1 veya X7 attack-val veya test sonucu yokken …"; also "Başlanmış bir X7 aşaması sonuna kadar koşulur".
   - Problem (a): a user compute restriction can come at any time. If it comes after X1 attack-val or test results exist (X1 runs before X7 at every step), the rule's precondition cannot be met and nothing says what happens. X7 could then be cut, or kept, depending on how X1 came out. DV25 shows that mid-study user cuts do happen here.
   - Problem (b): at step 4 the confirmatory CIFAR-10 test results already exist. The rule only rules out X1/X7 results, so a run/cut decision could be shaped by whether the main result is "interesting". The rule does not say this.
   - Problem (c): "aşama" (stage) is not defined.
   - Fix: say that at step 4 the CIFAR-10 test results are known. Make the step-4 cut purely mechanical (estimate > T_max,X → drop X7, nothing else). For any cut after step 4: X7 is either run completely or dropped completely, never partly, and never on the basis of X1, X7 or main results. The DV must state what information existed at that moment, and the paper must list it as "registered; cut after X1/main results were known (compute)". Define "aşama" by step numbers 5, 6 and 7.

2. MEDIUM — The information-state declaration is incomplete. Location: "Zamanlama ve görülen bilgi beyanı" items 1–6.
   - Missing (a): `results/phase2_xr/alpha_table.{json,csv}`. This is the X-R(i) table of per-cell ASR by α on attack-val. It exists and is cited in PROGRESS.
   - Missing (b): `results/planning/detectable_effects.{json,md}` and `power_table.{csv,md}`, which give σ = 2.85 and the MDEs. With these the author can work out which contrasts can reach "aynı yön" at S = 3.
   - Missing (c): the existing but unrun Phase 4 / S-G3b / X-α scripts (`scripts/phase4.py`, `phase4_analysis.py`, `phase4_sg3b.py`, `phase2_xalpha.py`). These carry no result information; listing them is for completeness.
   - Missing (d): background knowledge of SVHN from the literature. It is not a result of this study, but it should be declared.
   - Missing (e): who chose SVHN. PROGRESS records "kullanıcı kararı 'SVHN'yi de ekle'", while the text gives the AI's reasons. Say whether other datasets were considered.
   - Fix: add these items, and add one sentence saying S = 3 is inherited from X1 and was not chosen with the MDEs in view.

3. MEDIUM — The training loop cannot use the flip-free transform without touching frozen code, and the draft does not say how this is solved. Location: "Uygulama: dondurulmuş recipes.py değiştirilmez; çevirmesiz zincir yeni modülde (x_data.py) kurulur".
   - Problem: frozen `src/vitcnn/train.py` builds the transform itself, at line 216: `ds = ArrayDataset(x_train, y_train, TrainTransform(recipe.randaugment))`. X4 forbids touching Phase 1/2 frozen files.
   - Two careful implementers could solve this differently: replace `vitcnn.train.TrainTransform` at runtime from the X7 entry script, or copy `train_run` into a new module. The copy option weakens the "same training code" argument.
   - Fix: state the mechanism. Preferred: an X7 entry script that rebinds `vitcnn.train.TrainTransform` to the flip-free class and calls the frozen `train_run` unchanged. Add a test that, with the patched class, `train_run` gives bit-identical 1-epoch results to the frozen run when flip is re-enabled (in the style of the DV26 equivalence check). Also fix X7 `run_id`s and checkpoint-hash keys under a separate namespace (e.g. `x7/R-A/s1`) so they cannot collide with the main `R-A/...` keys in `checkpoint_hashes.json`.

4. MEDIUM — The split and test-subset procedures can be implemented in more than one way. Location: "Bölünme (sabit, tohum 0)" and "Test alt kümesi".
   - Unclear (a): whether the class order 0–9 means labels after the 10→0 mapping. The mapping must be applied before splitting; otherwise both RNG use and contents change.
   - Unclear (b): whether one `default_rng(0)` instance is used in sequence across classes (as `data.make_split` does) or a new one per class.
   - Unclear (c): the 45,000 draw. "default_rng(2) ile yerine koymadan" could be `rng.choice(pool, 45000, replace=False)` or `rng.permutation(pool)[:45000]`. These give different indices.
   - Unclear (d): the test subset ("sınıf başına tekdüze"). The main code uses `rng.permutation(class_idx)[:k]` with one rng across classes; `choice` would differ.
   - Unclear (e): list order. The draft says test indices are ascending, but the main code keeps per-class permutation order, which DV25 and G5 rely on. Val-clean and attack-val order is not stated at all. Order changes bootstrap draws and the X-T(iv) subset.
   - Unclear (f): the .mat→array conversion. The axis order is not given: torchvision uses `np.transpose(X, (3,2,0,1))` to get NCHW, so NHWC is `(3,0,1,2)`. Nor is it stated that index i in the `.npz` equals column i in the `.mat`; the `{indeks}` used in per-image seeds depends on this.
   - Missing guards: train pool ≥ 45,000 and every test class ≥ 100.
   - Fix: write the exact numpy calls. Mirror `make_split` and `make_test_subset`: one rng, `permutation`, mapped classes 0–9, and keep per-class permutation order for val-clean, attack-val and test, as in the main study. For the train subsample, give the call (e.g. `default_rng(2).permutation(pool)[:45000]`, then sort). Give the transpose. Add a unit test that converted train arrays equal the torchvision-style transform of the `loadmat` output.

5. MEDIUM — The test-data handling during conversion is described inaccurately. Location: "Test .npz'si dönüşümde yalnızca bayt olarak yazılır; test görüntüleri dönüşüm betiğinde çözülüp incelenmez".
   - Problem: `scipy.io.loadmat` decodes the test images and labels into arrays, and they must be transposed (and possibly relabelled 10→0). So images are decoded, and test labels are read during conversion. That is a second label read, beyond the promised single "yalnızca etiket okuyan" read.
   - Also unspecified: (i) the function that loads SVHN test images. It should be gated by an explicit flag, as `load_test_images(phase4=True)` is in main 2.5. (ii) A static test that X7 training and selection code never references the SVHN test file. (iii) A dataset field in `test_access_log.jsonl` entries.
   - Fix: say "decoded to arrays and transposed in memory; no statistics, no model, no display; test labels are read and remapped during conversion; this is logged as 'conversion: images+labels decoded, not inspected'". Say whether the 10→0 mapping happens at conversion. Add the flag-gated loader, the static test, and a dataset field in log entries.

6. MEDIUM — The blanket substitution rule creates precedence hazards. Location: "bu metinde 'X1 için' yazan her kural X7 için 'SVHN' verisiyle aynen uygulanır".
   - Problem: addendum v1 contains X1-specific rules that must not carry over. Examples: the X-K "7 (dışlama; X1 istisnası)" 10% broken-run threshold; the X-T(iv) "sınıf başına ilk 2"; the X4 cut order "X2 → X1". The draft overrides some of these, but only implicitly. Readers may also be unsure whether S1 is skipped for X7 (X-K: "S1 X1 ve X2'de koşulmaz").
   - Fix: replace the blanket rule with an explicit list of inherited items: X-K (DV list, 5.2 seed-1-excluded sensitivity, S1 not run, frozen evaluation code, hash-verifying loader), X-T rows (i)–(iii), X-M, and the X4 code rule. Add the precedence line "X7 text > addendum v1 > main prereg". State outright that X7 uses the 40% threshold, its own X-T(iv) subset and its own cut order.

7. MEDIUM — It is unclear which label set Δ_rec gets. Location: "Ana 3.3 etiketleri 'keşifsel' işaretiyle".
   - Problem: main 3.3 has a directional set (H2: Δ_rec, predicted sign −) and a non-directional set. Two implementers could label Δ_rec differently, e.g. "YÖN DESTEKLENDİ, ETKİ KÜÇÜK" vs "ETKİ VAR, KÜÇÜK". X1 has the same ambiguity.
   - Fix: say which set applies. Recommended: non-directional labels for all three contrasts, with the main H2 direction quoted only descriptively. Also say whether the H3-logit interpretation rules (i)/(ii) of 3.2 apply to X7.

8. MEDIUM — The agreement labels are undefined for Δ_int^logit. Location: "her karşıtlık için … X0'daki 1–5 etiketlerinden birini alır (… δ = 3,0)".
   - Problem: δ is not defined on the logit scale (main 3.2), so labels 1 ("ikisi de eşdeğer") and 4 ("uyumsuz") cannot be computed for Δ_int^logit.
   - Fix: either leave Δ_int^logit out of the agreement labels, or give it a sign-only set ("aynı işaret / zıt işaret / belirlenemedi").

9. MEDIUM — The rules for the text sentences have two forking paths. Location: X7-Y and X7-Z bullet 4.
   - (a) If c*_svhn ≠ c* = 4, two CIFAR–SVHN comparisons exist: the primary one (c*_svhn vs c*) and a same-size one (c* vs c*), shown side by side. Nothing stops the same-size comparison from being used for the sentences.
   - (b) The three-dataset sentence needs X1 as well. If X1 is cut or not run, it is unclear whether a CIFAR-10 + SVHN sentence is allowed.
   - (c) The sentence should also mention that the SVHN recipes have no flip.
   - Fix: say that agreement labels and every X7-Y sentence use only the primary configuration, and that the same-size comparison is descriptive and can neither trigger nor block a sentence. Define the two-dataset case explicitly ("keşifsel; test edilen iki 32×32 veri kümesinde"), or forbid any generalisation sentence without X1. Add the "yatay çevirmesiz tariflerle" qualifier to the sentence.

10. LOW — The unit-test statement understates what can be tested. Location: "Tarif B'de … yalnızca rastgele sayı akışının eşitliği test edilir".
    - Problem: on samples where the flip draw says "no flip", the frozen chain also skips the flip, and RandAugment's draws do not depend on image content. So recipe B output is also bit-identical on those samples.
    - Fix: test bit-identity on no-flip samples for both A and B, plus RNG-state equality after every call.
    - Note: the RNG-preservation claim carries no inferential weight, because SVHN data and x7 seeds have no paired CIFAR run. Say this to avoid overclaiming.

11. LOW — "X7" is already used as a section name. Addendum v1 has a section "## X7. Sınırlılıklar (şimdiden bilinen)", so "X7" is ambiguous across the two frozen documents. Fix: rename (e.g. X8) or add a disambiguation note. Also say whether X7 contrasts join the X-M Holm table, which currently covers "X0–X6".

12. LOW — Power is stated only qualitatively. Location: "S = 3 ile GA'ların geniş olması beklenir".
    - My own rough check, seed variance only, using σ = 2.85 from `detectable_effects.md`: the 95% half-width is about 3.8 points for main effects and about 7.6 for the interaction (ν ≈ 8). So "ikisi de eşdeğer" is practically unreachable, and "aynı yön" for Δ_int needs a large effect.
    - Fix: add a script-generated planning row (S = 3, 95%, 4 cells) from `scripts/power_table.py`, so the number is not hand-typed (CLAUDE.md rule 2). Apply the same treatment, or mark as rough, the hand-typed hour estimates (≈21 / 7 / 25–35 / 55–65 h; these also differ from addendum v1's X1 ≈ 30 h).

13. LOW — Citations, claims and licences.
    - The text says the bib entry "eklenecek" (will be added), but it is already in `references.bib` and still unchecked.
    - These dataset statements need VERIFY tags and claim_support rows tied to netzer2011svhn: "Format 2, 32×32 RGB", "sokak fotoğraflarından kırpılmış ev numarası", "SVHN sınıf dengeli değildir", and the dataset-level description.
    - "CIFAR-10 ve CIFAR-100 aynı kaynaktan" needs a citation; krizhevsky2009cifar is NOT FOUND in refs_check.
    - "en büyük sınıfın oranı da %40'ın çok altındadır" is an unverified data claim; write "VERIFY; measured from data and recorded in the manifest".
    - Licence stays VERIFY, as in the draft.
    - `licenses.md` needs entries for scipy and numpy in `.venv-tools`, and the tools-env package list should be recorded for reproducibility.
    - Note: the official URL is http. The MD5 check covers integrity; say so.

14. LOW — Validity threats specific to SVHN are not listed in X7-Z.
    - (a) Format 2 crops often include neighbouring distractor digits, and one source photo yields several digits. So val-clean/attack-val may correlate with training data at source-image level. Grouping is likely impossible because the .mat files probably lack source-image IDs (VERIFY).
    - (b) A patch on a digit can change its meaning (e.g. add a stroke), so some "successes" may be real label changes. This affects all cells equally but makes ASR levels incomparable across datasets.
    - Fix: list both in X7-Z. Compare only contrast directions across datasets, never ASR levels. Report the noise-patch control (4.8) at c*_svhn on the SVHN test subset too, and say whether it is run there.

15. LOW — The test-evaluation scope and one sentence are unclear. Location: "Saldırılar iki kayıpla (ana 4.2) ve DV13 (iii) (ilk başarıda bırakma) yalnızca test değerlendirmesinde uygulanır".
    - Problem: the sentence can be read as limiting both losses to test. The list of configurations evaluated on SVHN test is also not given.
    - Fix: split it into two sentences, and list the test configurations explicitly: c*_svhn aligned; c* aligned if different (descriptive); noise control yes/no; no other configurations.

16. LOW — The freeze conditions are only partly verifiable. Condition (c), "SVHN indirilmemiş", can only be checked inside the project.
    - Fix: as with v1, commit a small check script before tagging. It should print: test-log line count and SHA256; no `results/phase4*` or `results/logs/phase4*`; a glob for `*.mat` / `*svhn*` across the project excluding `.venv*`; finished Phase 3 runs; the SHA256 of this document. Put its output and commit hash in the tag message.
    - Also reword "bu ek … bütçesini değiştirmez": sharing T_max,X with X1 does change how the exploratory ceiling is allocated. X1 is protected by the cut order, so say "X1 öncelikli".

No issues found:
- Seed derivation matches `seeding.run_seed` ("seed|x7|R-A|i", 4 bytes, big-endian).
- Passing the split names `x7|attackval` / `x7|test` through the frozen `loc|{split}|…` strings works. Cache paths are passed separately in `evaluation.pgd_run`, as the draft requires.
- torchvision's mapping of label 10→0 is confirmed in `.venv/Lib/site-packages/torchvision/datasets/svhn.py` (`np.place(labels, labels == 10, 0)`), along with its MD5 list.
- torchvision RandAugment contains no flip op, so no hidden flip remains in recipe B.
- `Mixer` defaults to 10 classes and `BROKEN_ACC` = 0.40, both consistent.
- c*_svhn rule, X-T(iv) at 20 per class in permutation order (matching main G5's `g5_subset`), %95 levels, DV13(iii) test-only, S = 3 with spares, and the LR re-selection are all consistent with addendum v1 and the DVs.
- The analysis is symmetric with respect to the known CIFAR-10 direction.
- DV29 is free.
