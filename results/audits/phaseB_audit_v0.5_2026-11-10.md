# Phase B audit of preregistration v0.5 (verbatim report)

Independent, read-only AI audit subagent; it had not seen the main reasoning.
Audited commit: f7fa955. `docs/preregistration.tr.md` SHA256:
F5C8619EC17C29AD8FEF7592786D2C28DE601ED9020A9400722CD0CEDFA46A3A.
Date: 2026-11-10. The report below is copied verbatim.

---

Audit of preregistration v0.5. I found no HIGH or MEDIUM issues. There are 14 LOW findings. Nothing has been frozen or tagged yet.

**Checks run:**
- Full test suite: 65 passed.
- Power table: recomputed in memory with the project's own functions. All seven rows match `power_table.csv` and `power_table.md`, including the 5/5/3/3 fallback row (df 8.7, t 2.275, half-width 1.17, MDE80 1.63, equivalence σ 2.55).
- Git: working tree is clean and there are no tags.
- Bibliography: all 20 keys cited in the prereg, red team, ethics, licenses and FAQ exist in `references.bib` (44 entries). The year-rule evidence file has 29 VERIFIED, 8 PREPRINT, 1 KEPT and 6 SKIP. The years and venues match the bib, and these counts match the follow-up log. `refs_check.json` gives 37 MATCH, 3 MISMATCH, 4 NOT FOUND and 0 UNCHECKED, as PROGRESS says.

## Findings

1. **LOW — prereg §9 G2 and red team item 4: G2 can hardly fail, and the documents describe the wrong risk.**
   - Runs for different K start from the same patch (common random numbers). They are identical for the first ⌈K_i/2⌉ steps, and success counts at any step, including step 0.
   - So ASR(K_{i+1}) can only drop by more than the tolerance in rare cases. Even a flipped loss sign would pass, because the success-producing early steps are shared.
   - The documents stress "spurious DUR" risk and say nothing about this lack of power.
   - Fix: add one sentence, as was done for G3: G2 has very low power and is not presented as convergence evidence. The real checks are the K/R selection rules, G4's 5-point margin and G5.
   - Related edge case: G4's strict ">" fails if a cell's optimized and noise ASR are both 100% (e.g., s12). Add "unless both are 100".

2. **LOW — prereg §2.6 determinism gate step 2: a crash in deterministic mode is not covered, and this is a known risk.**
   - With `torch.use_deterministic_algorithms(True)`, some CUDA ops raise a RuntimeError instead of running. One documented case is the backward pass of `AdaptiveAvgPool2d`, which is common in CIFAR ResNet-18 code.
   - The prereg does not say whether such an error counts as a gate failure (DUR) or whether `warn_only` is allowed.
   - Fix: build the models from deterministic-capable ops (e.g., `.mean((2,3))` for pooling). Add a Phase 0 test that runs one training step per cell in deterministic mode. State that an error in this mode counts as a gate failure.

3. **LOW — prereg §2.6 and §4.2: which execution mode the attacks and evaluation use is not specified.**
   - Deterministic mode is defined only for training.
   - The R and K sequences are described as exactly nested. That holds only if per-restart results are reused, not re-run, when ops are non-deterministic.
   - TF32 is not mentioned. In PyTorch, cuDNN convolutions use TF32 by default, so the ResNet attacks may not be true float32 while ViT matmuls are.
   - Fix: add one line: attacks run with TF32 off, in the gate's chosen mode, and nested sequences reuse per-restart results.

4. **LOW — prereg §8 vs §2.6: the budget lock and deterministic-mode time do not fit together.**
   - The prereg says "Belirlenimci modun ek süresi bütçe kuralına girer", but E, S and T_max are locked at the end of Phase 0, before the gate runs.
   - The Phase 0 timing does not say whether it uses `num_workers=0` or deterministic mode.
   - Fix: say the extra time only falls under the overrun rule (report the overrun), or time both modes in Phase 0 and use the slower one.

5. **LOW — prereg §9 DUR procedure item 4: some stop cases have no "continue" path.**
   - Only the "user does not continue" rule is extended to Phase 1 stops (determinism, LR grid, third failed run).
   - There is no "user continues" path for those Phase 1 stops.
   - Phase 3 stops (the third failed run in a cell) are not covered at all.
   - The checklist item "(g) etiket–görüntü eşleşmesi" could expose a training-code bug, but only attack-code fixes are defined.
   - Fix: state that any such continuation is a new decision recorded in `deviations.md`, taken without test data.

6. **LOW — prereg §2.3 code freeze vs PROGRESS to-do: the attack code is not covered.**
   - The freeze covers training details only. The PROGRESS to-do says "eğitim/saldırı kodunu commit'le".
   - Nothing stops attack-val evaluations during attack-code development.
   - Fix: freeze the attack and evaluation code (commit hash in `results/`) before the first attack-val run. Develop and debug only on training images.

7. **LOW — prereg §4.10: the secondary analyses are not fully specified.**
   - "Tüm 5 yapılandırma" does not say which contrasts are computed at each configuration.
   - The Holm family is a list of analyses, not contrasts.
   - Holm needs p-values, and how to get them is not stated. The brief says "no p-value thresholds", which is fine here only because the table is descriptive.
   - Fix: list the contrasts and derive p from t = θ̂/√(V_seed+V_img) with Welch ν.

8. **LOW — `scripts/stats_utils.py` `welch_df`: it disagrees with the prereg.**
   - It returns `inf` when all seed variances are zero; prereg §5.1 uses ν = min(S_c − 1).
   - It silently skips cells with n = 1.
   - The docstring says it will be used for the prereg intervals.
   - Fix it before Phase 4. The `power_table.py` docstring also still says "preregistration v0.4".

9. **LOW — prereg §2.4 LR rule edge cases.**
   - The tie tolerance refers to 1×, which is undefined if the 1× point is NaN.
   - It is not stated that the edge point is kept when the extension point is not best.
   - The determinism gate needs the 1× pilots of R-A and V-B to exist; this is undefined if those points NaN.

10. **LOW — red team v1.4: two strong objections are missing.**
    - (a) α is picked once for all cells by mean ASR. If the best α differs by architecture, the attack is relatively weaker on one of them, which biases Δ_arch. The per-pair K and R rules only partly offset this.
    - (b) The LR is chosen on a ⌊E/4⌋ pilot and may not carry over to full E.

11. **LOW — FAQ S4 and the PROGRESS decision row for Bai/Pinto say OpenAlex hit a "hız sınırı" (rate limit).**
    - `refs_check.json` records only "network: failed after 5 attempts" for all 44 OpenAlex lookups. PROGRESS's own "Yapılanlar" says "ağ hatası".
    - Fix: change the wording to "ağ hatası".

12. **LOW — editorial.**
    - §0 lists D12 before D11.
    - "Belirlenimcilik" is first used without "(determinism)", and the glossary has no entry for determinism or Holm.
    - §11's "Tarif B altı bileşenli bir pakettir": the count of six depends on how batch/LR and warmup are counted.
    - PROGRESS "Faz B'ye taşınacak" item 6 still says "H2" using the brief's numbering (now H5, secondary).

13. **LOW — `configs/seeds.json` derivation is unspecified.**
    - Neither the derivation rule nor the spare seeds for replacement runs are written down.
    - This is acceptable because it is committed in Phase 0 before any training, but say so in §2.6.

14. **LOW — prereg §5.4.**
    - σ comes from 3 V-A models (df = 2), so it is very imprecise.
    - It is also a single-cell estimate, while the power note assumes equal σ in all cells.
    - Disclose this in Appendix B when it is filled in.

## Checked, no issue
- **Contrasts and power numbers:** weights correct; variance ratio 4× and SE ratio 2× consistent between §3.1 and §5.4. The 0.86/1.25 equivalence column is correctly called a necessary, not sufficient, condition. The "≈50% at θ = δ" note is correct.
- **Decision rules:** applied in order, labels cannot overlap, and every outcome gets a label (directional and non-directional). The H3-logit interpretation rules, the δ = 2/5 table and the simple-effects rule are consistent everywhere.
- **Primary interval:** the t/Welch + image-bootstrap definition is complete, uses a common index vector across models, and recomputes the initially-correct set. Applied to all secondary analyses; the V_seed = 0 rule is stated.
- **Arithmetic and specification:** split 350/100/50/4500 per class; location ranges for s4, s8, s12 and 5×5; Bai area 100/1024 = 9.8%; checkpoint epochs; warmup ⌈5/4⌉ = 2; 120 G2 checks; downsampling ×8. The SHA256 seed-string scheme is fully specified.
- **No test data in selection:** calibration, c*/c_4, gates, LR, exclusions and S1 all use validation data only. Test-label read in Phase 0 is logged. The E/S/T_max lock happens before any training. Appendix B is filled by rule, and any change is a deviation.
- **Gate failure procedure:** G1, G3 (disclosed as derived from the R rule), G5 and G6 (single-seed noise disclosed) are well-defined. The "user does not continue" case is defined.
- **Recipe fairness:** recipes A/B/B-mix; the DeiT Table 9 values match `lit_cache` (LR 0.0005×batch/512, WD 0.05, warmup 5, LS 0.1, RA 9/0.5, 0.8/1.0, "prob." labels flagged VERIFY). Gradient accumulation and BatchNorm caveat, equal epochs, same AMP for all cells, ±15% parameter-matching rule, and the clean-accuracy plan are all present.
- **Claims and quotes:** claim rows C01–C09, C13, C24, C28, C32, C37–C40 support their uses, and the quotes were found in `lit_cache` (Bai l.95/226/325; Gu l.128/495/915; Croce l.108/142). Quoted brief phrases ("loss falls with more steps", "re-run identical", "directional replication", "eval images within run") match the brief exactly.
- **Ethics and licenses:** dual-use risk, mitigation, who benefits, no release of weights or patches (`.gitignore` excludes them), model cards and data note planned, CIFAR-10 license marked VERIFY, AI-use statement and reminders, TODO placeholders.
- **Cross-document consistency:** the phaseB_decisions header covers all stale v0.1 points. PROGRESS decision rounds 1–4 match prereg Appendices A–A4. Red team, FAQ and ai_use match v0.5.
- **Phase B deliverables:** all present. No experiment code, no `data/`, no checkpoints.

None of the findings needs a new design decision; all are `[FACTUAL]` or editorial and can be fixed before or after tagging.

VERDICT: FREEZABLE
