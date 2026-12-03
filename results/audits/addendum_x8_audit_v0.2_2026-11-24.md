# Independent re-audit — docs/prereg_addendum_x8_svhn.tr.md v0.2 (commit 136c50d), 2026-11-24

Fresh read-only audit subagent; did not see the author's reasoning. Report reproduced verbatim below.

---

VERDICT: FREEZABLE WITH FIXES

Scope: I read `docs/prereg_addendum_x8_svhn.tr.md` v0.2 (commit 136c50d) against the v0.1 audit, the main prereg (2.5, 2.6, 3.2, 3.3, 4.5, 4.8, 5.1, 7), addendum v1 (X-K, X0, X1, X-T, X-M, X4, X7), DV1–DV28, and the code it names. I also read `.venv`'s torchvision `svhn.py`. I ran `scripts/addendum2_freeze_check.py`, which only reads: all_ok = true, 1 log line, no phase4 outputs, no SVHN or .mat files, 12 Phase 3 runs done, addendum SHA256 9838ba9b…d5d506, file has LF line endings. I made no edits.

Claims I checked and found correct:
- NHWC transpose (3,0,1,2) is the equivalent of torchvision's (3,2,0,1).
- torchvision maps label 10 to 0, and its URLs are http with MD5 values.
- `train_run` looks up `TrainTransform` from module globals when it is called, so rebinding `vitcnn.train.TrainTransform` works.
- `x8/...` run_ids nest correctly under `checkpoints/`, `results/runs/` and the hash keys.
- `load_model` resolves `CHECKPOINT_DIR/run_id`.
- Seed strings follow `run_seed`, and the split-name fields pass through `loc|`, `init|`, `noise|` and `rs|` unchanged.
- `g5_subset` can be reused, since there are 100 attack-val images per class.
- The Phase 2 pattern stated in info item 1 matches `phase2_report.json`: R-A 42.4, R-B 17.7, V-A 73.4, V-B 41.9 at s4a; α 0.05, K 1000, R 3, c* 4.
- `x8_power.{json,md}` matches the text (3.8 / 7.59, equivalence unreachable at S = 3).
- The "≈ 21 h training" figure is consistent with the 10th-percentile Phase 3 epoch times (about 19 / 33.5 / 27.6 / 45.6 s, × 600 epochs).
- `netzer2011svhn` is now MATCH in `refs_check`.
- Neither `.venv` nor `.venv-tools` has scipy yet.

A. Status of the 16 v0.1 findings
1 (HIGH, cut rule): PARTIAL. Step-4 knowledge, the mechanical rule and the stage definition were added. But "Başlanmış bir X8 aşaması sonuna kadar koşulur" conflicts with "kısmen koşulmaz". Also, a cut is still allowed after step 6, when SVHN attack-val ASRs exist (see B1).
2 (info state): RESOLVED. Items (a)–(e) and the S = 3 inheritance sentence were added; item 7 overclaims (see B11).
3 (training code): PARTIAL. The mechanism and namespace are stated. The equivalence test rebinds the original class, so it is tautological. The determinism re-run has no run_id (see B3, B4).
4 (split/subset): RESOLVED. Exact numpy calls, mapped labels, a single rng, permutation order, guards and the transpose are all given.
5 (test conversion): RESOLVED. The description is honest, and the flag-gated loader, static test and dataset field were added. Log format and static-test scope have minor gaps (see B5, B7).
6 (inheritance): RESOLVED. There is now an explicit list, a precedence line, the 40% threshold, an own X-T(iv) subset and an own cut order.
7 (label set): RESOLVED. Non-directional 3.3 labels; H3-logit rules (i) and (ii) are mapped to the X8 Δ_int.
8 (logit agreement): RESOLVED. Sign-only labels.
9 (sentence rules): RESOLVED for SVHN: primary configuration only, a two-dataset case, the no-flip qualifier. A new asymmetry appears with X1 (see B2).
10 (unit-test scope): RESOLVED. Bit-identity on no-flip samples for A and B, RNG state after each call, and a statement that this has no inferential weight.
11 (name): RESOLVED. Renamed X8 and added to the Holm table; which contrasts join is not listed (see B9).
12 (power): RESOLVED. Script-generated and matching; hour figures marked "kaba".
13 (citations/licences): RESOLVED. VERIFY tags, claim_support promise, the CIFAR claim removed, the largest-class figure marked VERIFY, licences promised, MD5/http noted.
14 (SVHN threats): RESOLVED. Source-image dependence and semantic change are listed; directions only; noise control on test.
15 (test scope): RESOLVED. The sentence was split and an explicit list of test configurations added.
16 (freeze verifiability): RESOLVED. The script exists and passes now; its condition (c) has a naming hole (see B8).

B. New or remaining problems

B1. MEDIUM. Location: X8-S, the post-step-4 cut bullet.
- Problem: X8 must be completed only once step 7 has started. A user or compute cut can still come after step 6 (c*_svhn selection and X-T). At that point the SVHN attack-val ASRs of all four seed-1 models exist, so the SVHN direction is effectively visible. Dropping X8 then is an outcome-informable choice. "Karar … sonuçlarına dayandırılamaz" cannot be verified.
- Problem: "Başlanmış bir X8 aşaması sonuna kadar koşulur" combined with "tamamen koşulur ya tamamen çıkarılır" leaves open whether X8 can stop after finishing step 5 or 6. That would be a partial run.
- Fix: "Adım 6 başladıysa X8 adım 7 dahil tamamlanır. Adım 6'dan önce kesilirse X8 tamamen çıkarılır; eğitilmiş X8 modelleri hiçbir saldırıyla değerlendirilmez; yalnızca val-clean doğrulukları 'kesildi' notuyla raporlanır." Delete the "aşama sonuna kadar" sentence or reconcile it with this.

B2. MEDIUM. Location: X8-Y, two-dataset sentence.
- Problem: the CIFAR-10 + SVHN sentence is banned when X1 runs ("tek bir karşılaştırma seçilmez"). The mirror case is not banned: when X8 runs and SVHN is "belirlenemedi" or "zıt yön", a CIFAR-10 + CIFAR-100 sentence can still be written. Addendum v1 has no sentence rule for X1. This is a selective-generalisation forking path that stays open until after the results are known.
- Fix: "X8 tamamlandıysa CIFAR-10 + CIFAR-100 iki veri kümesi cümlesi de yazılmaz; genelleme cümlesi yalnızca üç veri kümesi kuralıyla." State that this deliberately overrides v1 by precedence. Also say that the CIFAR-100 vs SVHN comparison in X8.6 is descriptive only and triggers no sentence.

B3. MEDIUM. Location: X8.3, "Eğitim kodu" and "Çevirmesiz dönüşüm".
- Problem (a): the equivalence test rebinds `TrainTransform` to the same original class, so bit-identity is guaranteed and proves nothing about the X8 path.
- Problem (b): nothing in the run record shows that flip was off. `RunConfig` has no augmentation field, and `res["recipe"]` is the unmodified `RECIPES[...]`. X8 checkpoints and JSONs therefore look like flip-on runs except for the run_id prefix.
- Problem (c): if the rebinding is not scoped, it can leak into other code in the same process or test session.
- Fix: give `TrainTransformNoFlip` a `flip: bool = False` argument. Test (i): with `flip=True`, the patched `train_run` is bit-identical to the unpatched one (the default mode already gave weight L∞ = 0 in `results/determinism_gate.json`). Test (ii): with `flip=False`, a spy confirms that `train_run` built NoFlip and never flipped. Rebind inside try/finally or a context manager. The entry script asserts `vitcnn.train.TrainTransform is TrainTransformNoFlip` before training. It writes `"augmentation": "no_flip"` plus the SHA256 of `x8_data.py` into a sidecar or manifest per run, through the `provenance` argument of `train_run` (which is stored as `code_freeze`).

B4. LOW. Location: X8.3 "Ad alanı" and "Belirlenimcilik".
- Problem: only `x8/train/...` and `x8/lr/...` are defined. If the determinism re-run reuses the pilot run_id, `train_run` either returns "already finished" or raises `RuntimeError` ("already registered with a different hash") for a non-identical checkpoint.
- Fix: add `x8/detgate/R-A/x1.0_rerun`, mirroring `phase1/detgate/default/R-A/x1.0_rerun`, and pin the multiplier format to `x1.0` (main uses `phase1/lr/default/R-A/x1.0`).

B5. LOW. Location: X8.1, static test.
- Problem: "scripts/x8_*.py içinde değerlendirme dışındaki betikler" includes `scripts/x8_convert_svhn.py` and the test-subset draw script. Both must touch `test_32x32.mat` / `x8_test.npz`, so the test as written fails or needs an unstated exclusion.
- Fix: enumerate the allow-list: convert script, label-only subset draw, and X8 test-evaluation script. All other `x8_*` scripts and modules are forbidden from referencing them.

B6. LOW. Location: X8.1, "Dönüşüm ortamı" and the unit test.
- Problem: the synthetic-.mat conversion test needs `scipy.io.savemat`, which `.venv` lacks (I verified that neither environment has scipy). So the test cannot run in the main pytest suite. Also, if the conversion script calls `provenance.verify_freeze` under `.venv-tools`, the environment comparison fails.
- Fix: state that the conversion test runs as a separate pytest invocation in `.venv-tools` and is logged in the phase report. State that the conversion script verifies frozen-file hashes only and records the `.venv-tools` pip freeze, without the `.venv` environment check.

B7. LOW. Location: X8.1, log record format.
- Problem: the specified record `{"dataset","kind","note"}` lacks the `utc` and `purpose` fields that the frozen `_log_test_access` writes, and existing CIFAR records lack `dataset`.
- Fix: X8 records are `{"utc","dataset":"svhn","kind","purpose","note"}`, and records without `dataset` count as CIFAR-10.

B8. LOW. Location: `scripts/addendum2_freeze_check.py`, `find_svhn_files`.
- Problem: it flags `*.mat` files and file names containing "svhn". The addendum's own output names (`data/svhn/x8_train.npz`, `x8_test.npz`) would pass unflagged once the `.mat` files are deleted, because only the directory carries "svhn". The script also does not check that the addendum and script are committed and clean, and does not print HEAD.
- Fix: match "svhn" or "x8_" in any path component. Print HEAD and `git status --porcelain` for both files (with process-scoped `safe.directory`, as in `provenance._git`) and require them to be clean. Optionally print the line-ending-normalised SHA256, as `provenance.file_hashes` does.

B9. LOW. Location: the "Bağlantı ve öncelik" paragraph and X-M.
- Problem: "Tek etkisi … bütçe tavanının paylaşımıdır" is incomplete. v0.2 also:
  - adds members to v1's Holm family, which changes Holm-adjusted p-values for X0/X1;
  - replaces v1's cut order without saying where X2 goes (X2 is not run per DV25(d), but the text does not cite this);
  - imposes sentence rules on X1 reporting (B2).
- Problem: the X8 members of the Holm table are not listed (Δ_arch/Δ_rec/Δ_int only? Δ_int^logit? simple effects? S2?).
- Fix: list all effects on v1. Cite DV25(d)/DV28 to justify "X1 + X8" as the budget sum. Enumerate the Holm members.

B10. LOW. Location: X8-Z.
- Problem: limitations inherited from the attack are missing:
  - α, K and R were calibrated on CIFAR-10 and are not recalibrated for SVHN;
  - G3 failed, so ASR is a lower bound (DV25, DV27);
  - DV27(g)(iii): α sits at the grid edge, making ViT ASR a looser lower bound. This biases Δ_arch in a known direction on both datasets, so an "aynı yön" for Δ_arch across datasets can partly reflect a shared attack artefact.
- Fix: add these to X8-Z, and report the SVHN X-T (i)/(ii) results next to the agreement labels.

B11. LOW. Location: info item 7.
- Problem: "proje dışı dahil; bu makinede SVHN hiç indirilmedi" is not verifiable by the AI. Other projects, user caches and the forbidden G: drive cannot be inspected.
- Fix: write "bu proje kapsamında indirilmedi/okunmadı; proje dışı için kullanıcı beyanı (VERIFY)".

B12. LOW. Location: X8.3 "Dışlama".
- Problem: the stated reason for the 40% threshold (the largest class's training proportion is < 40%) is irrelevant. val-clean has 350 images per class, so a model that always predicts the majority class scores 10% there, whatever the training imbalance.
- Fix: "val-clean sınıf dengeli; tek sınıf tahmini %10 verir; %40 anlamlı bir eşiktir." Keep the measured proportions in the manifest as descriptive data.

B13. LOW. Location: X8-S, step-4 rule.
- Problem: the estimation method for `x_budget.json` is not pinned (which epoch-time statistic, which attack-speed source). It is also unclear which other exploratory compute (X-α ≈ 2.5 h; S-G3b, main or X budget?) counts toward T_max,X. Risk is low (about 120 h against 300 h), but this is computed after the CIFAR-10 test results are known.
- Fix: say the estimate uses the DV22 10th-percentile Phase 3 epoch times and the attack throughput measured in Phase 2/4, and list the line items counted against T_max,X.

No HIGH issues remain. B1–B3 are wording and test-spec changes that can be made before tagging `prereg-addendum-v2`. After those edits, re-run `scripts/addendum2_freeze_check.py`, since the addendum's SHA256 will change.
