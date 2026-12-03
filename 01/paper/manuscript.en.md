<!--
manuscript.en.md — plain-text manuscript (English). Mirror: manuscript.tr.md
(same section, table and figure IDs). Status: DRAFT of outcome-independent
sections only (2026-11-14). No result has been typed by hand.

Conventions
- Citations: [@key] = key in references.bib with status MATCH in docs/refs_check.md.
  [VERIFY-CITE: key — reason] = needed citation whose reference check is not MATCH;
  must be resolved before submission.
- <!-- Cnn --> = row in docs/claim_support.tsv that supports the sentence.
- {{file.key}} = value to be filled by a script from results/ (never by hand).
- [RESULT: ...] = result-dependent text, written only after the phase is done.
- [PENDING: ...] = outcome-independent material not yet written or generated.
- <!-- src: ... --> = source of a frozen design constant stated in the text.
- Double-blind: no author names, institutions or links that identify authors.
-->

# Is ViT Really More Robust to Adversarial Patches Than CNNs? A Training-Recipe-Controlled Study {#sec:title}

**Anonymous authors** (double-blind submission)

## Abstract {#sec:abstract}

[PENDING: final abstract, written after Phase 4. Fixed structure:]
1. Problem: published comparisons disagree on whether vision transformers
   (ViTs) are more robust than convolutional networks (CNNs) to adversarial
   patches, and the compared models were usually trained with different
   recipes.
2. Design: a pre-registered 2 × 2 factorial study (ResNet-18 vs.
   parameter-matched small ViT × CNN-style vs. ViT-style recipe) on
   CIFAR-10, with {{budget_lock.S}} independently trained models per cell
   and a calibrated white-box patch attack with pre-specified validity gates.
3. Main result: [RESULT: decision labels and estimates for H1 (architecture),
   H2 (recipe), H3 (interaction), with 98.33% CIs].
4. Secondary and exploratory results: [RESULT: CutMix ablation, alignment,
   literature-mapped protocols, clean-accuracy confound analysis].
5. Implication, stated within the scope of the evidence: [RESULT].

## 1 Introduction {#sec:intro}

Adversarial patches change all pixels inside a small, contiguous image
region [@brown2017patch]. They are a common way to test how much a
classifier depends on local evidence. Since vision transformers
[@dosovitskiy2021vit] became competitive with CNNs such as ResNet
[@he2016resnet], several studies have asked which family is more robust to
such patches. Their answers disagree.

Bai et al. trained a ResNet-50 with a standard CNN recipe and a DeiT-S with
a shortened DeiT recipe (100 epochs, several regularizers removed) to
similar clean accuracy on ImageNet. Against a black-box texture patch attack
(TPA [@yang2020patchattack]), DeiT-S was much more robust
[@bai2021transformers]. <!-- C01, C03, C24 --> When they added DeiT-style
augmentations to the ResNet-50 recipe, the gap closed and then reversed;
CutMix gave the largest single gain. <!-- C02 --> They concluded that
transformers are not more robust to patch attacks once CNNs use transformer
augmentations. <!-- C05 --> Gu et al. instead trained ResNets with the same
setting as DeiT [@gu2022vitpatch]. <!-- C07 --> Under a white-box patch
attack, the DeiT models were more vulnerable than the ResNets, although they
were more robust to naturally corrupted patches. <!-- C06 --> Fu et al.
compared officially released models, each trained with its own default
recipe, and found DeiT models consistently less robust to their Patch-Fool
attack [@fu2022patchfool]. <!-- C11 --> Croce and Hein used a stronger
greedy white-box attack. Both ViTs and ResNets were less robust than earlier
reports suggested, and they concluded that transformer-based models are not
necessarily more vulnerable to adversarial patches
[@croce2022interplay]. <!-- C14, C20, C28 -->

These studies differ in more than one factor at a time: the attack (black-
or white-box, loss, strength), the patch budget, the metric (robust accuracy
or fooling rate on commonly correct images), the patch placement relative to
the token grid, and the training recipe. <!-- C03, C09, C13, C37 --> Gu et
al. note that robustness differences between models trained with different
settings cannot be attributed to the architecture alone. <!-- C08 --> The
recipe is therefore a candidate explanation for the disagreement, but no
single study we found varies architecture and recipe independently under one
patch attack. Bai et al. changed the recipe in one direction only (a CNN
received transformer augmentations) and did not evaluate a ViT trained with
a CNN-style recipe. <!-- C02, C04 --> In the main text of the five studies we examined most closely (the four
above and Lee et al. [@lee2023patchmixing]) we did not find results over several independently trained models or
uncertainty intervals for the main patch comparison. <!-- C19 -->

We study this question with a 2 × 2 factorial design. The two factors are
architecture (ResNet-18 vs. a small ViT with a matched parameter count) and
training recipe (a CNN-style recipe A vs. a ViT-style recipe B). All four
cells are trained from scratch on CIFAR-10 [VERIFY-CITE: krizhevsky2009cifar
— technical report, NOT FOUND in API check, kept by user decision] with the
same number of epochs and several training seeds, and are evaluated with one
calibrated white-box patch attack. The factorial design separates the
architecture main effect, the recipe main effect and their interaction. The
interaction is the quantity that directly addresses the disagreement above.
The analysis plan, the decision rules and the attack calibration rules were
pre-registered and frozen before any model was trained (Section
[@sec:setup]).

Contributions. To our knowledge, within the literature we searched
(Section [@sec:related]):

1. We measure all four cells of an architecture × recipe design for
   adversarial patch robustness under one white-box attack, with
   {{budget_lock.S}} training seeds per cell and interval estimates. This
   includes a ViT trained with a CNN-style recipe, a cell for which we did not
   find patch results.
2. We pre-register three confirmatory hypotheses (architecture, recipe,
   interaction) with a smallest effect size of interest and decision labels
   that include equivalence and inconclusive outcomes, and we report them as
   labelled.
3. We calibrate the attack (step size, steps, restarts) on a held-out split
   with pre-written rules and check it with pre-written gates (patch-size
   monotonicity, step and restart saturation, a random-noise control and a
   gradient-free search).
4. Secondary analyses separate the contribution of CutMix within recipe B,
   test the effect of grid alignment, and map two published protocols onto
   our models.
5. We release the training code and the evaluation harness, but not
   optimized patches or trained weights (Section [@sec:ethics]).

The claims are limited to two concrete models at CIFAR scale (Section
[@sec:limitations]). Bai et al. already asked the main question on ImageNet;
our study is a controlled, multi-seed complement at a smaller scale, not a
replacement. <!-- C01, C02, C05, C24 -->

## 2 Related Work {#sec:related}

**ViT vs. CNN under adversarial patches.** Four studies are closest to ours.
Bai et al. compared ResNet-50 and DeiT-S on ImageNet under an equal-epoch,
partly unified setup and a black-box texture patch attack
[@bai2021transformers]. <!-- C01, C03, C24 --> Gu et al. built ResNet/DeiT
pairs trained with the DeiT setting and used a multi-step white-box
cross-entropy attack that replaces the patch pixels [@gu2022vitpatch].
<!-- C07, C10 --> Their patches were aligned with the DeiT input patches by
default; a non-aligned placement lowered the fooling rate of DeiT, but DeiT
remained more vulnerable than ResNet. <!-- C09 --> In an appendix they show
that training settings (weight standardization, group normalization) change
the fooling rate of a CIFAR-10 ResNet-18 substantially. <!-- C29 --> Fu et
al. proposed Patch-Fool, which perturbs whole ViT input patches and is
therefore aligned with the token grid by construction, and compared
official pretrained models [@fu2022patchfool]. <!-- C11, C21 --> They suggest
that the density and strength of the perturbation per patch influence the
ranking (abstract-level statement). <!-- C12 --> Croce and Hein pointed out
that earlier ViT evaluations used mostly aligned patches, compared aligned
and non-aligned positions, and used a greedy APGD attack on the margin loss
[@croce2022interplay]. <!-- C13, C20 --> With this attack, naturally trained
DeiT-S reached zero robust accuracy at both placements. <!-- C28 --> Among
the adversarially trained models they evaluated, which were released by Bai
et al., DeiT-S was the most robust; these two models share the adversarial
training step but not the base recipe. <!-- C25, C26, C27 --> The metrics
also differ: Gu et al. report fooling rate on images that both compared
models classify correctly, whereas Bai et al. and Fu et al. report robust
accuracy. <!-- C37 --> Other work studies ViT-specific patch attacks: Shao
argues that earlier ViT patch attacks assumed alignment with the input
patches and proposes a position-independent patch generator (abstract only)
[@shao2023gpatch]. <!-- C33 --> Soniya et al. study single- and multi-patch
attacks on ViTs on several datasets including CIFAR-10; their abstract does
not mention recipe control (we could not access the full text)
[@soniya2024vitpatch]. <!-- C34 --> Earlier patch attacks include LaVAN
[@karmon2018lavan]. <!-- VERIFY: topic mention only; no claim-support row -->

**Recipe- or training-controlled robustness comparisons.** RobustART
benchmarks many architectures and training techniques on ImageNet against
l_p adversarial, natural and system noise; it does not include patch
attacks [@tang2021robustart]. <!-- C16 --> It switches each training
technique on or off with all other settings fixed, and reports that
transformers are more robust than CNNs to l_p noise under aligned settings.
<!-- C30 --> An architecture × training-technique design is therefore not
new in general; to our knowledge it has not been applied with all four
cells to adversarial patches. Pinto et al. compare ViT/Swin with
BiT/ConvNeXt without changing their recipes and focus on out-of-distribution
detection, calibration and biases, not patch attacks
[@pinto2022impartial]. <!-- C15 --> Tian et al. study which ViT designs and
augmentations improve robustness to common corruptions (abstract only)
[@tian2024vitdesign]. <!-- C35 --> A 2025 conference paper applies the
controlled training framework of Bai et al. to query-limited black-box
attacks (abstract only) [VERIFY-CITE: C36 — no BibTeX key yet].
<!-- C36 -->

**Natural patches and occlusion.** Lee et al. train ConvNeXt and Swin with
and without Patch Mixing; the augmentation gives ConvNeXt a patch
selectivity similar to Swin and improves occlusion robustness for CNNs but
not clearly for ViTs [@lee2023patchmixing]. <!-- C17, C18 --> Their
evaluation uses natural patch replacement on fixed grids, not adversarial
optimization. <!-- C22 --> Gu et al. find DeiT more robust than ResNet to
naturally corrupted patches. <!-- C06 --> Our natural-occlusion control is
exploratory (Section [@sec:method-controls]).

**General adversarial robustness of ViTs and attack evaluation.** Several
works compare the l_p robustness of ViTs and CNNs
[@mahmood2021vitadv; @bhojanapalli2021understanding; @naseer2021intriguing;
@paul2022robustlearners; @benz2021mixer]. <!-- VERIFY: topic mention only;
claim-support rows pending; do not attribute findings --> The CIFAR-10 ViTs
of Shao et al. were fine-tuned from ImageNet rather than trained from
scratch [VERIFY-CITE: shao2022vitadv — NOT FOUND in API check]. <!-- C31 -->
Our attack follows projected gradient ascent with signed gradients
[@madry2018pgd] and adds a logit-margin loss [@carlini2017cw]. Weak or
masked gradients can make defenses look stronger than they are
[@athalye2018obfuscated]; <!-- VERIFY: claim-support row needed for this
attribution --> for ViTs, Jain and Dutta argue that floating-point underflow
in the attention softmax can act as gradient masking (abstract only)
[@jain2024aas]. <!-- C32 --> These concerns motivate our float32 attack and
our validity gates (Section [@sec:method-gates]).

[PENDING: literature search re-run at the start of Phase 4 (scoop check;
docs/search_log.md); update this section and the novelty wording if needed.]

## 3 Method {#sec:method}

### 3.1 Factorial design {#sec:method-design}

Table [@tab:cells] lists the cells. The confirmatory cells form a 2 × 2
design. Two secondary cells replace CutMix by mixup in recipe B (B-mix), and
one exploratory cell trains the ViT with recipe A for twice as many epochs.

Table {#tab:cells}: Cells of the design.
<!-- src: docs/preregistration.tr.md §2.1; configs/budget_lock.json (S) -->

| Cell | Architecture | Recipe | Role | Seeds |
|---|---|---|---|---|
| R-A | ResNet-18 (CIFAR variant) | A | confirmatory | {{budget_lock.S.R-A}} |
| R-B | ResNet-18 | B | confirmatory | {{budget_lock.S.R-B}} |
| V-A | small ViT | A | confirmatory | {{budget_lock.S.V-A}} |
| V-B | small ViT | B | confirmatory | {{budget_lock.S.V-B}} |
| R-Bm | ResNet-18 | B-mix | secondary (H4) | {{budget_lock.S.R-Bm}} |
| V-Bm | small ViT | B-mix | secondary (H4) | {{budget_lock.S.V-Bm}} |
| V-A-long | small ViT | A, 2E epochs | exploratory | {{budget_lock.S.V-A-long}} |

[PENDING: Figure {#fig:design} — schematic of the 2 × 2 design and the
contrasts; generated by script with --lang {en,tr}.]

### 3.2 Architectures {#sec:method-arch}

The CNN is the common CIFAR variant of ResNet-18 [@he2016resnet]: a 3 × 3
stem convolution with stride 1, no max pooling, and four stages with 64, 128,
256 and 512 channels (stride 2 in stages 2–4). The total downsampling factor
is 8. This adaptation is common practice; we do not attribute it to a
specific paper.

The ViT [@dosovitskiy2021vit] uses 4 × 4 pixel patches (an 8 × 8 token grid)
plus a class token, learned position embeddings, pre-norm blocks, GELU, an
MLP ratio of 4, 64 dimensions per head and no dropout. Its depth and width
were chosen in Phase 0 by a rule that uses only the parameter count: from
depth ∈ {6, 7, 8, 9, 10, 12} × width ∈ {256, 320, 384}, the configuration
closest to the ResNet-18 parameter count, within ±15%, with ties broken
towards the shallower model. <!-- src: docs/preregistration.tr.md §2.2 -->
The rule selected depth 9 and width 320. <!-- src: configs/models.json -->
Parameter counts: ResNet-18 {{phase0.arch_selection.resnet18_params}}, ViT
{{phase0.arch_selection.vit_selected_params}}; FLOPs
{{phase0.flops}} [PENDING: FLOPs table in the appendix].

### 3.3 Training recipes {#sec:method-recipes}

The recipes are fixed packages that do not depend on the architecture; the
only exception is the learning-rate (LR) grid (Section [@sec:method-lr]).
Recipe B takes its hyperparameters from the DeiT default recipe
[@touvron2021deit]. <!-- C38 --> Implementation details not listed in
Table [@tab:recipes] (for example, which parameters are excluded from weight
decay, the order of cropping/flipping and RandAugment, and the ViT weight
initialization) were frozen by committing the training code before the
first training run; the commit hash is recorded in
`results/code_freeze_phase1_training.json`.

Table {#tab:recipes}: Training recipes. <!-- src: docs/preregistration.tr.md §2.3 -->

| Component | Recipe A (CNN-style) | Recipe B (ViT-style) | B-mix |
|---|---|---|---|
| Optimizer | SGD, momentum 0.9 [@polyak1964momentum; VERIFY-CITE: sutskever2013momentum — NOT FOUND in API check, verified manually via DBLP record] | AdamW (β = 0.9/0.999) [VERIFY-CITE: loshchilov2019adamw — MISMATCH (arXiv 2017 vs ICLR 2019), venue verified manually] | = B |
| Base LR | 0.1 | 5 × 10⁻⁴ (DeiT scaling rule, 0.0005 × 512/512) <!-- C38 --> | = B |
| Batch size | 128 | 512 | = B |
| LR schedule | cosine [@loshchilov2017sgdr], no warmup | 5-epoch linear warmup [@goyal2017warmup] + cosine <!-- C38 --> | = B |
| Weight decay | 5 × 10⁻⁴ | 0.05 <!-- C38 --> | = B |
| Base augmentation | random crop (32, zero padding 4) + horizontal flip | same + RandAugment [@cubuk2020randaugment] | = B |
| Mixing | none | per batch: mixup [@zhang2018mixup] (α = 0.8) with probability 0.5, otherwise CutMix [@yun2019cutmix] (α = 1.0) | mixup (α = 0.8) on every batch; no CutMix |
| Label smoothing | none | 0.1 [@szegedy2016labelsmoothing] <!-- C38 --> | = B |
| Stochastic depth, random erasing, repeated aug. | none | none | none |
| Epochs | E | E | E |

E = {{budget_lock.E}} for all confirmatory and secondary cells; V-A-long
uses 2E. <!-- src: configs/budget_lock.json -->

Notes. (i) RandAugment: the DeiT table lists "9/0.5"; we read this as
magnitude 9 with magnitude standard deviation 0.5. This reading is ours.
<!-- C38 --> We use the torchvision RandAugment operation set with two
operations per image and 11 magnitude bins; for each image the magnitude is
drawn from N(9, 0.5²), clipped to [0, 10] and rounded. The torchvision and
timm operation sets are not identical, so we do not claim to reproduce the
DeiT recipe exactly. (ii) The DeiT table labels the mixup and CutMix values
as probabilities; reading them as Beta-distribution parameters is our
interpretation, and the switch probability of 0.5 is our choice.
<!-- C38 --> (iii) B-mix replaces every CutMix batch by a mixup batch, so
the share of mixed batches (100%) is the same as in B; it separates a
CutMix-specific effect from the total amount of mixing. (iv) With equal
epochs, recipe B takes about four times fewer optimizer steps than recipe A
because of its larger batch; this is part of the recipe package (Section
[@sec:limitations]). (v) Gradient accumulation for recipe B:
{{budget_lock.micro_batch_recipe_B}} [PENDING: state whether micro-batching
was used; if used, the mixing draw is made once per effective batch]. (vi)
All cells train with the same mixed precision (float16 autocast with a
gradient scaler); all attacks run in float32 (Section [@sec:method-attack]).

### 3.4 Learning-rate selection {#sec:method-lr}

Each confirmatory and secondary cell selects its LR from {0.5×, 1×, 2×} the
base LR of its recipe, using only clean validation accuracy and before any
attack is run. <!-- src: docs/preregistration.tr.md §2.4 --> Pilots use
seed 1 and a shortened schedule of ⌊E/4⌋ epochs with the same schedule
shape (recipe B pilots use a 2-epoch warmup). The criterion is last-epoch
accuracy on the val-clean split (3,500 images). If the best LR is within 0.5
points of 1×, 1× is selected. If the best LR is at the edge of the grid and
more than 0.5 points better than 1×, one more point (0.25× or 4×) is tried;
at most one extension is allowed. Additional tie and failure rules are
listed in the deviation log (DV9, DV16c, DV17). V-A-long uses the LR selected
for V-A. Selected multipliers: {{lr_selection.cells.*.selected}}
[RESULT: Table in appendix]. The rule stopped at the extension point for
some cells; this is discussed in Section [@sec:limitations].

### 3.5 Data and splits {#sec:method-data}

We use CIFAR-10 [VERIFY-CITE: krizhevsky2009cifar]. The split is fixed for
all seeds (generator seed 0): 45,000 training images and a class-balanced
held-out pool of 5,000 images that is divided into val-clean (3,500; clean
accuracy, LR selection, checkpoint matching), attack-val (1,000; attack
calibration, configuration selection, gates, seed-variance estimate) and
occluder-pool (500; source of natural occluders).
<!-- src: docs/preregistration.tr.md §2.5; configs/split_indices.json -->
The test evaluation subset contains 200 test images per class (2,000 in
total), drawn once in Phase 0 with a separate generator seed; its SHA256 is
committed. <!-- src: configs/test_subset_indices.json --> Test images are
read only in Phase 4, by a single function that requires an explicit flag
and logs every access. Unit tests check that training and selection code do
not access test indices. One disclosure: before this rule was fully
enforced, a unit test read the test labels (not images) at least four
times; the labels were not used or stored (DV15).

### 3.6 Seeds, checkpoints and exclusions {#sec:method-seeds}

A seed controls model initialization, data order and augmentation
randomness. Seeds are derived as the first four bytes of
SHA256("seed|{cell}|{i}") and were committed before training (DV10). All
training uses a single data-loader process and seeded generators. The
seed-1 model of each cell, trained in Phase 1 with the selected LR, is the
first member of the final set; for V-A, seeds 2 and 3 were also trained in
Phase 1 to estimate seed variance. Checkpoints are saved at ⌊E/4⌋, ⌊E/2⌋,
⌊3E/4⌋ and E epochs; the main analyses use only the final epoch (no early
stopping), and intermediate checkpoints serve only the clean-accuracy
sensitivity analysis S1 (Section [@sec:stats-confound]). A run is excluded
if any optimizer step gives a non-finite training loss or if its last-epoch
val-clean accuracy is below 40%; it is replaced by the next pre-specified
seed (at most two replacements per cell). This decision uses only
validation data. <!-- src: docs/preregistration.tr.md §2.6, §2.7, §7 -->

**Determinism gate.** Before the main training, the 1× LR pilots of R-A and
V-B were re-run with the same seed. The pre-specified tolerance was a
last-epoch val-clean difference of at most 0.1 points (with a fallback to
deterministic mode). Outcome: {{determinism_gate.status}}, mode
{{determinism_gate.mode}} [RESULT: report the measured difference and weight
L∞ difference].

### 3.7 Threat model {#sec:method-threat}

The threat model is digital, white-box and untargeted. The attacker replaces
all pixels of an s × s square with arbitrary values in [0, 1]
[@brown2017patch]. Input normalization is part of the model. The attacker
does not choose the location: each image receives a seeded random location
that is the same for all models (except in the worst-of-k analysis). The
physical world (printing, robustness to transformations) is out of scope.

### 3.8 Attack optimization {#sec:method-attack}

Models are attacked in evaluation mode (batch-norm running statistics), with
gradients taken only with respect to the input, in float32, with mixed
precision and TF32 disabled (DV4). We maximize two losses separately:
cross-entropy and the logit margin max_{j≠y} z_j − z_y [@carlini2017cw]. The
float32 choice addresses the risk that softmax underflow in ViT attention
masks gradients (abstract-level support). <!-- C32 --> Each restart
initializes the patch from U[0, 1]. Initializations are common random
numbers: the seed of restart r is derived from (image, size, placement,
loss, r), so the same restart has the same start in every calibration step,
every gate and every cell, and restart sets are nested. The update is a
signed-gradient step, p ← clip(p + α · sign(∇_p L), 0, 1) [@madry2018pgd],
with step size α for the first ⌈K/2⌉ steps and α/2 afterwards.

An image counts as successfully attacked if the model misclassifies it at
any iterate of any (loss, restart) run. Only images that the model
classifies correctly before the attack are attacked; for a given loss, a
restart is not run for images that an earlier restart already broke (DV13
i–ii). In Phase 2 every run continues for all K steps; in Phase 4 a run
stops for an image once it succeeds (DV13 iii). These efficiency rules do not
change success flags in exact arithmetic (unit test on CPU); on the GPU the
batch composition changes the floating-point path, so individual images may
differ slightly. A non-finite gradient triggers one retry with a different
restart seed; a second failure is a gate failure in Phase 2 and counts as a
successful attack in Phase 4, so that numerical problems never make a model
look robust.

### 3.9 Configurations and locations {#sec:method-configs}

Patch sizes are s ∈ {4, 8, 12} pixels. An *aligned* patch has its top-left
corner on the 4-pixel ViT token grid; an *offset* patch is shifted by
(+2, +2) pixels from an aligned corner. Aligned and offset patches use a
paired design: for each image one aligned corner valid for both placements
is drawn, and the offset patch is placed two pixels down and right of it.
Size 12 is used only aligned. This gives five configurations: s4a, s4o, s8a,
s8o and s12a. <!-- src: docs/preregistration.tr.md §4.3 --> Corners are
drawn uniformly among the allowed corners with a per-image seed derived from
a SHA256 hash; Python's salted `hash()` is not used. For ResNet-18,
"aligned" refers to the ViT grid; because the ResNet downsamples by 8, this
grid is not neutral for the CNN (Section [@sec:limitations]).

[PENDING: Figure {#fig:configs} — illustration of the five configurations on
a blank 32 × 32 canvas (no optimized patch content is shown).]

### 3.10 Attack calibration and configuration selection {#sec:method-calibration}

Calibration uses attack-val and the seed-1 models of the six confirmatory
and secondary cells (30 cell–configuration pairs), always with all five
configurations, both losses and the per-image strongest result. The order
is step size → K → R. <!-- src: docs/preregistration.tr.md §4.4 -->

1. Step size: with K₀ = 200 and R = 1, α ∈ {0.05, 0.1, 0.2}; the α with the
   highest mean ASR over the 30 pairs is selected (ties: smaller α).
2. Steps: with this α and R = 1, K ∈ {100, 200, 400, 800, 1000}; the first K
   for which the largest ASR increase to the next K over all 30 pairs is
   below 0.5 points is selected (otherwise K = 1000).
3. Restarts: with this α and K, R ∈ {1, 3, 5, 10}, with the same rule
   (otherwise R = 10).

The primary configuration c* (H1–H4) is the largest aligned size in
{4, 8, 12} for which every one of the six cells has attack-val ASR in
[10, 90]. If none qualifies, the size with the fewest cells outside the
band is selected (ties: mean ASR closest to 50, then the larger size; DV17).
The alignment configuration c₄ (H5) is the smallest size in {4, 8} for which
both its aligned and offset ASR lie in [10, 90] in all six cells (otherwise
4). <!-- src: docs/preregistration.tr.md §4.5 --> Selected values: α =
{{attack_calibration.alpha}}, K = {{attack_calibration.K}}, R =
{{attack_calibration.R}}, c* = {{attack_calibration.c_star}}, c₄ =
{{attack_calibration.c_4}} [RESULT]. The selection uses models that are later
evaluated (on test images); we report a sensitivity analysis that excludes
these models (Section [@sec:stats-sensitivity]).

### 3.11 Validity gates {#sec:method-gates}

Before any test image is read, the calibrated attack must pass six gates on
attack-val with the seed-1 models. <!-- src: docs/preregistration.tr.md §9 -->

Table {#tab:gates}: Pre-registered attack validity gates.

| Gate | Check | Fails if |
|---|---|---|
| G1 (size) | ASR grows with patch size (aligned) | ASR(4) > ASR(8) + 1 or ASR(8) > ASR(12) + 1 in any cell |
| G2 (steps) | ASR does not fall with more steps | ASR(K_{i+1}) < ASR(K_i) − max(0.5, 2·SE) for any consecutive pair and cell–configuration pair (paired image bootstrap SE, B = 2,000) |
| G3 (restarts) | doubling R adds little | ASR increase at 2R ≥ 1.0 point in any pair |
| G4 (noise) | optimization beats random noise | optimized ASR ≤ noise ASR in any pair, or optimized ASR at c* exceeds noise ASR by < 5 points in any cell |
| G5 (gradient-free) | no sign of gradient masking | random search (1,000 queries per image, 200 images) beats PGD by > 1 point in any cell |
| G6 (directional consistency) | literature directions hold on our models | Gu-style fooling rate V-B ≤ R-B, or Bai-style robust accuracy V-B ≤ R-A |
| Attack errors | numerics | any non-finite gradient after the retry |

G2 and G3 are largely implied by the calibration rules because restarts are
nested and initializations are shared; we therefore do not present them as
independent evidence of convergence (DV2). The main checks are the K and R
rules, the 5-point condition of G4 and G5. G6 uses a single seed and no
tolerance, so noise can flip it when values are close. If a gate fails, a
fixed bug checklist is applied; attack code is changed only for a bug that
is found, the change is logged, and affected steps are re-run. If no bug is
found, the study continues with the unchanged attack and reports the
failure (DV1, DV6). Outcome: [RESULT: Table {#tab:gate-results}].

### 3.12 Literature-mapped protocols and controls {#sec:method-controls}

**Gu-style protocol.** A single aligned 4 × 4 patch (one token of our ViT;
the mapping to one 16 × 16 DeiT token is our assumption). No separate attack
is run: the s4a runs are reused and the metric is the fooling rate on images
that all models of both compared cells classify correctly. <!-- C37 -->
Comparisons: V-B vs. R-B and V-B vs. R-A.

**Bai-style protocol.** Four disjoint 5 × 5 patches (100 pixels, about 9.8%
of the image), mapped to the budget of four patches and at most 10% of the
area used by Bai et al. <!-- C03 --> Locations are drawn sequentially with
rejection of overlapping candidates; the four patches are optimized jointly
with the same attack; the metric is robust accuracy on all 2,000 images.
Comparisons: V-B vs. R-A, R-B vs. R-A, V-B vs. R-B. Neither protocol is a
replication: TPA is a black-box attack and ours is white-box. <!-- C03 -->

**Random-noise control.** U[0, 1] patches at the attack locations in all
five configurations, 2R independent draws per image; success if any draw
causes a misclassification. Used in G4 and reported as secondary.

**Natural occlusion (exploratory).** An s × s crop from an occluder-pool
image of a different class, at the same locations.

**Worst-of-k locations (secondary).** At c*, k = 4 seeded aligned locations
per image, drawn without replacement; success if any location succeeds.

### 3.13 Measures {#sec:method-measures}

The primary measure is the attack success rate (ASR) of model m in
configuration c: the share of initially correct images that are
misclassified after the attack, on the 2,000-image test subset, in
percentage points. A positive ASR difference means *more vulnerable*.
Secondary measures are robust accuracy (RA; correct after attack / 2,000)
and clean accuracy. If ASR and RA point in opposite directions, the
confirmatory decision follows ASR and the conflict is discussed.

## 4 Statistical Analysis {#sec:stats}

### 4.1 Contrasts and hypotheses {#sec:stats-hyp}

Let Ȳ_c be the mean ASR of cell c over its seeds. The contrasts are

- Δ_arch = ½[(V-A − R-A) + (V-B − R-B)] (architecture main effect),
- Δ_rec = ½[(R-B − R-A) + (V-B − V-A)] (recipe main effect),
- Δ_int = (V-B − R-B) − (V-A − R-A) (interaction),
- Δ_cm = ½[(R-Bm − R-B) + (V-Bm − V-B)] (CutMix-specific, secondary),
- Δ_align = ½ Σ_{r∈{A,B}} [(V-r^aligned − V-r^offset) − (R-r^aligned − R-r^offset)] (alignment, secondary).

Table {#tab:hypotheses}: Pre-registered hypotheses. <!-- src: docs/preregistration.tr.md §3 -->

| H | Question | Contrast | Prediction | Configuration | Family |
|---|---|---|---|---|---|
| H1 | architecture main effect | Δ_arch | non-directional | c*, aligned | confirmatory (98.33% CI) |
| H2 | recipe main effect | Δ_rec | Δ_rec < 0 (recipe B lowers ASR) | c*, aligned | confirmatory (98.33% CI) |
| H3 | architecture × recipe interaction | Δ_int | non-directional | c*, aligned | confirmatory (98.33% CI) |
| H4 | CutMix-specific contribution | Δ_cm | Δ_cm > 0 | c*, aligned | secondary (95% CI) |
| H5 | alignment matters more for ViT | Δ_align | Δ_align > 0 | c₄ | secondary (95% CI) |
| H3-logit | scale sensitivity of H3 | Δ_int on the logit scale | — | c*, aligned | secondary (98.33% CI) |

The direction of H2 generalizes Bai et al.'s ResNet-50 augmentation-adding
ablation to two architectures and the whole recipe; this is an assumption.
<!-- C02, C05 --> H1 and H3 are non-directional because the literature
disagrees. For H3-logit, each model's ASR is transformed as
ℓ_m = logit((k_m + 0.5)/(n_m + 1)), where k_m is the number of successful
attacks and n_m the number of initially correct images.

### 4.2 Interval estimate {#sec:stats-interval}

For a contrast θ = Σ_c w_c Ȳ_c, the estimate is θ̂ = Σ_c w_c Ȳ_c. The seed
variance is V_seed = Σ_c w_c² s_c² / S_c, with s_c² the between-seed sample
variance in cell c. The image variance V_img is the variance of θ̂ under an
image bootstrap (B = 10,000) in which one index vector of 2,000 images is
drawn with replacement per replicate and applied to all models; the set of
initially correct images is recomputed and the models are held fixed. The
interval is θ̂ ± t_{1−α/2, ν} √(V_seed + V_img), where ν is the
Welch–Satterthwaite degree of freedom of the seed component (ν = min_c(S_c −
1) if V_seed = 0). Adding V_img partly double-counts image noise that is
already present in s_c², which makes the interval conservative; the
bootstrap is not stratified by class, which also widens it. The confirmatory
family uses α = 0.05/3 (98.33% intervals, Bonferroni); secondary contrasts
use 95% intervals, except H3-logit (98.33%). The same method is applied to
all secondary contrasts. The random seed of the analysis is fixed.
<!-- src: docs/preregistration.tr.md §5.1; configs/analysis.json -->

### 4.3 Decision rules {#sec:stats-decision}

The smallest effect size of interest is δ = 3 ASR points. Rules are applied
in order; the first rule that holds gives the label. For directional
hypotheses (H2; secondary H4, H5): (1) EQUIVALENT if −δ < L and U < δ; (2)
SUPPORTED if the CI excludes 0, θ̂ is on the predicted side and |θ̂| ≥ δ;
(3) DIRECTION SUPPORTED, SMALL EFFECT if the CI excludes 0, θ̂ is on the
predicted side and |θ̂| < δ; (4) OPPOSITE EFFECT if the CI excludes 0 and θ̂
is on the other side; (5) INCONCLUSIVE otherwise. For non-directional
hypotheses (H1, H3): (1) EQUIVALENT; (2) EFFECT (+/−) if the CI excludes 0
and |θ̂| ≥ δ; (3) EFFECT, SMALL if the CI excludes 0 and |θ̂| < δ; (4)
INCONCLUSIVE. Because of the |θ̂| ≥ δ condition, a true effect exactly equal
to δ receives the SUPPORTED/EFFECT label with probability of at most about
50%, independent of the number of seeds.

If H3 is labelled EFFECT or EFFECT, SMALL, the labels of H1 and H2 are
reported unchanged and marked "interaction present", and interpretation
uses the four simple effects (V-A − R-A, V-B − R-B, R-B − R-A, V-B − V-A)
with 95% CIs. For H3-logit only "CI excludes 0 (+/−)" or "CI includes 0" is
reported; if H3 shows an effect but H3-logit does not (or has the opposite
sign), the interaction is described as scale-dependent; the label of H3 does
not change.

### 4.4 Sensitivity and secondary reporting {#sec:stats-sensitivity}

(i) A two-stage percentile bootstrap (seeds within cells, then images;
B = 10,000) is reported as a sensitivity analysis; we expect it to be too
narrow with three to five seeds, which is why it is not primary. (ii) H1–H3
are recomputed without the seed-1 models used for calibration (S − 1 models
per cell). (iii) A table shows how the labels of H1–H3 would change with
δ = 2 and δ = 5. (iv) All secondary contrasts (Δ_arch, Δ_rec, Δ_int in each
configuration, per loss and for RA; worst-of-k; literature protocols; H4;
H5) are reported with 95% CIs and, descriptively, with Holm-adjusted p
values (DV8). None of these analyses changes a confirmatory label.

### 4.5 Clean-accuracy confound {#sec:stats-confound}

A contrast is flagged when the largest pairwise difference in mean clean
accuracy (test subset) between the cells it involves exceeds 3 points. A
preliminary flag is computed in Phase 1 on val-clean (a warning, not a
decision). <!-- src: docs/preregistration.tr.md §6 --> If the flag is
raised, the primary result and label are reported as pre-registered and
marked "clean-accuracy flagged", and two analyses are added. S1
(exploratory): within the flagged contrast family, the cell with the lowest
mean val-clean accuracy sets the target; for every seed of every other cell,
the saved checkpoint whose val-clean accuracy is closest to the target is
selected (validation data only), the remaining accuracy gap is reported and
the contrast is recomputed with a 95% CI. The family-wise reading (H1–H3
family: R-A, R-B, V-A, V-B; H4 family: R-B, V-B, R-Bm, V-Bm) is primary; a
global reading (target = lowest cell overall) is reported as a sensitivity
analysis. The family-wise reading was written down after the Phase 1
validation accuracies had been seen (DV23). Intermediate checkpoints come
from the middle of the cosine schedule, so training stage and accuracy are
confounded in S1. S2 (secondary): ASR restricted to images that all models
in the contrast classify correctly, with a 95% CI. Neither S1 nor S2 changes
or vetoes a confirmatory label. Preliminary flag:
{{phase1_summary.clean_accuracy_flag_preliminary}} [RESULT].

### 4.6 Exploratory: longer ViT training under recipe A {#sec:stats-valong}

V-A-long trains the ViT with recipe A for 2E epochs ({{budget_lock.S.V-A-long}}
seeds) and the LR selected for V-A. It is not used for any selection and is
reported descriptively, to indicate whether the equal-epoch budget limits
the ViT under recipe A. [PENDING: exact descriptive comparison, fixed before
Phase 4.]

### 4.7 Power {#sec:stats-power}

A planning table (`results/planning/power_table.csv`) gives detectable
effects in units of the seed standard deviation σ; it ignores image variance,
so true detectable effects are larger. The interaction is estimated with
about half the precision of a main effect, so H3 has the lowest power, and
an EQUIVALENT label for H3 is reachable only if σ is small. σ is estimated in
Phase 2 from the V-A seed 1–3 models on attack-val at c*; this estimate has
two degrees of freedom, comes from one cell and assumes equal σ across cells
(DV11). Estimated σ: {{phase2_report.sigma.sd}} [RESULT].

## 5 Experimental Setup, Pre-registration and Compute {#sec:setup}

**Pre-registration.** The study design, hypotheses, decision rules,
calibration rules, gates and exclusion rules were frozen before any model
was trained (git tag `prereg-v1`, document SHA256 recorded in
`docs/deviations.md`). The budget (E, S and a wall-clock ceiling T_max) was
locked at the end of Phase 0 and before the first training run:
E = {{budget_lock.E}}, S = {{budget_lock.S}}, T_max =
{{budget_lock.T_max_hours}} hours. <!-- src: configs/budget_lock.json --> The
attack code was frozen and tagged before the first attack-val run; it was
developed and debugged only on training images (DV7). Training and attack
freezes also record the software environment and are verified by every run
(DV18). Every post-freeze deviation or clarification is logged with date
and reason in `docs/deviations.md` (Appendix [PENDING]). Two items concern
the process rather than the analysis: the budget rule written in the
pre-registration was not applied as written, and E = 200, S = 5 were kept
because the cost is driven by attack evaluation rather than training (DV13);
and approval steps that the pre-registration assigned to the authors
were delegated to the AI assistant used in this project, which applied
pre-written default rules (DV1; see the AI-use statement). The phases were:
0 (setup and budget), 1 (LR selection, seed-1 models, determinism gate), 2
(attack calibration and gates on attack-val), 3 (remaining seeds), 4
(evaluation on the test subset). Each phase ended with an independent
read-only audit by a separate AI agent instance that had not seen the
working notes (see the AI-use statement); audit reports are kept verbatim in
`results/logs/`.

**Hardware and software.** All experiments run on a single laptop GPU
(NVIDIA GeForce RTX 4050 Laptop, 6 GB). <!-- src: PROGRESS.md (environment
check, 2026-11-10) --> Software: Python 3.12, PyTorch 2.15.0, torchvision
0.29.2, NumPy 2.5.4, CUDA 13.2. <!-- src:
results/code_freeze_phase2_attack.json --> GPU work was partly run with a
duty-cycle throttle that only inserts idle time (DV19–21). This does not
change any computation by design; bitwise identity under throttling was
verified only for the determinism-gate runs, which ran unthrottled (DV22).

**Compute.** [RESULT: GPU hours per phase from `results/compute_log.csv` and
`results/phase1_report.json`; wall-clock (upper bound) and unthrottled
estimates are reported separately (DV22). Phase 0 budget estimates:
central {{budget_estimate.table.E200_full.central_info_only.total_hours}} h,
upper {{budget_estimate.table.E200_full.upper.total_hours}} h.]

## 6 Results {#sec:results}

### 6.1 Clean accuracy and training {#sec:results-clean}
[RESULT: Table {#tab:clean} — clean accuracy per cell (test subset, mean ±
seed SD), excluded runs, determinism gate.]

### 6.2 Attack calibration and validity gates {#sec:results-gates}
[RESULT: Table {#tab:gate-results}; Figure {#fig:calibration} — ASR vs. K and
vs. R on attack-val; selected α, K, R, c*, c₄; σ estimate.]

### 6.3 Confirmatory hypotheses H1–H3 {#sec:results-confirmatory}
[RESULT: Table {#tab:confirmatory} — θ̂, 98.33% CI, ν, label, clean-accuracy
flag; Figure {#fig:cells} — cell means with seed-level points.]

### 6.4 Secondary analyses {#sec:results-secondary}
[RESULT: H4, H5, H3-logit; all configurations; per loss; RA; worst-of-k;
Holm table; δ = 2/5 label table; sensitivity without seed-1 models.]

### 6.5 Literature-mapped protocols {#sec:results-literature}
[RESULT: Gu-style fooling rates and Bai-style robust accuracies.]

### 6.6 Clean-accuracy confound {#sec:results-confound}
[RESULT: S1 (family-wise and global readings, remaining accuracy gaps) and
S2.]

### 6.7 Exploratory analyses {#sec:results-exploratory}
[RESULT: V-A-long; natural occlusion; noise control.]

## 7 Discussion {#sec:discussion}
[PENDING: written after Phase 4 within the scope of the evidence;
prepared outcome-specific skeletons are not used to select a story.]

## 8 Limitations {#sec:limitations}

The following limitations are known before the results; result-dependent
limitations will be added after Phase 4.

- **Scale and generality.** One CNN and one ViT, trained from scratch on
  32 × 32 CIFAR-10 images. Conclusions are about these two models and may not
  transfer to ImageNet-scale models or to other members of either family.
- **Threat model.** Digital, white-box only; no black-box or physical
  attacks. Locations are random rather than optimized (worst-of-k only
  partly addresses this), so success rates are lower bounds for an attacker
  who also chooses the location.
- **Recipes.** Recipes A and B are two points in a large space. Recipe B is a
  package of several components, so H2 cannot be attributed to a single
  component; H4 isolates only CutMix (relative to mixup). With equal epochs,
  recipe B takes about four times fewer optimizer steps than A, and equal
  epochs may disadvantage the ViT (V-A-long addresses this only in part).
- **Learning-rate grid.** For V-A, pilot accuracy increased monotonically as
  the LR decreased, and the rule stopped at its single allowed extension
  (0.25×); R-B and R-Bm were also selected at the extension edge. The best
  LR for V-A is therefore probably below our grid, and part of the clean
  accuracy gap between V-A and the other cells, and hence part of Δ_arch and
  Δ_int, may come from tuning. <!-- src: results/lr_selection.json; red team
  item 19 -->
- **Clean-accuracy confound.** The preliminary validation flag is raised in
  both contrast families. In the H1–H3 family, even the closest saved R-B
  checkpoint remains far above the V-A target, so S1 cannot remove the
  clean-accuracy confound for any of H1–H3; S2 and the "initially correct"
  definition of ASR reduce but do not remove it (preview values:
  {{phase1_report.s1_preview_val_only}}). <!-- src: red team item 20; DV23 -->
- **Grid neutrality.** The ResNet-18 downsamples by 8, so the 4-pixel ViT
  grid is not neutral for the CNN; Δ_align must be interpreted with care.
- **Seeds and intervals.** At most five seeds per cell; the t-based interval
  is approximate, and H3 has the lowest power.
- **Interaction scale.** ASR is a bounded rate; an interaction in percentage
  points can depend on the scale. H3-logit addresses this only in part.
- **Selection on evaluated models.** α, K, R, c* and c₄ are selected with the
  seed-1 models that are later evaluated on test images (not with test
  data); a sensitivity analysis excludes them.
- **Mappings to prior protocols.** "One token = 4 × 4 pixels" and "4 × 5 × 5
  ≈ 10% of the area" are our mappings, not replications.
- **Literature search.** Semantic Scholar and DBLP coverage was incomplete,
  and two related papers could not be read in full.
- **Reproducibility of interrupted runs.** Run-time modes (throttling,
  thread counts, concurrent load) were not recorded per run in Phase 1;
  bitwise identity of interrupted and uninterrupted default-mode runs is
  checked only before Phase 3 (DV22).

## 9 Broader Impact and Ethics Statement {#sec:ethics}
[PENDING: condensed from docs/ethics_statement.md — defensive purpose;
standard attack; digital benchmark threat model; no optimized patches,
attacked images or trained weights released; evaluation harness and training
code released with a threat-model header; licenses (docs/licenses.md).]

## 10 Reproducibility Statement {#sec:repro}
[PENDING: code, configuration and seed release; checkpoint SHA256 hashes;
`reproduce.md` with one command per phase that regenerates every table and
figure from `results/`; expected run times; AI-use statement
(docs/ai_use_statement.md).]

## Appendix (skeleton) {#sec:appendix}
- A. Full recipe and implementation details; LR pilot results.
  [RESULT]
- B. Attack calibration values (pre-registration Appendix B). [RESULT]
- C. Deviation log (`docs/deviations.md`, translated). [PENDING]
- D. Full secondary tables. [RESULT]
- E. Model cards and data note. [PENDING]
- F. Compute report. [RESULT]
