# Is ViT Really More Robust to Adversarial Patches Than CNNs? A Training-Recipe-Controlled Study

[![Code licence: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Records licence: CC BY 4.0](https://img.shields.io/badge/records-CC%20BY%204.0-lightgrey.svg)](#licence)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](requirements.txt)
[![PyTorch 2.15.0](https://img.shields.io/badge/pytorch-2.15.0-orange.svg)](requirements-torch.txt)
[![Pre-registered](https://img.shields.io/badge/pre--registered-yes-success.svg)](docs/preregistration.tr.md)
[![Status: under review](https://img.shields.io/badge/status-under%20review-yellow.svg)](#citation)

A pre-registered 2×2 factorial study that separates the **architecture** (ResNet-18 vs a parameter-matched ViT)
from the **training recipe** (CNN-style recipe A vs ViT-style recipe B) in robustness to white-box digital
adversarial patches. Main study on CIFAR-10 with 5 independently trained models per cell; exploratory
replications on CIFAR-100 and SVHN. Defensive robustness evaluation only.

> **Is ViT Really More Robust to Adversarial Patches Than CNNs? A Training-Recipe-Controlled Study**<br>
> Paper under review. Türkçe: [README.tr.md](README.tr.md)

![Confirmatory contrasts](figures/fig_contrasts.png)

*Fig. 2 of the paper. Pre-registered contrasts on CIFAR-10 as attack success rate (ASR) differences in percentage
points: primary estimates with their intervals (black), the doubled-restart sensitivity (blue) and the analysis on
images that all compared models classify correctly (orange); dotted lines mark the equivalence margin δ. Numbers in
this README are generated from `results/` by `scripts/build_release.py`.*

## The study in brief

- **Design.** Architecture × recipe, both crossed, same epochs (E = 200), same attack, 5 seeds per cell.
  The analysis plan, decision rules and gates were frozen before any model was trained (git tag `prereg-v1`).
- **Main finding.** With the recipe matched, the ViT is more vulnerable; the recipe effect is larger than the
  architecture effect on CIFAR-10. With the recipes *not* matched (ViT with recipe B vs ResNet with recipe A), the
  direction reverses, which can explain why earlier studies disagree.
- **Honest reporting.** Every deviation is logged (`docs/deviations.md`), every audit is kept verbatim
  (`results/audits/`), negative and inconclusive results are reported as they came out.
- **No attack artefacts.** No optimized patches, patch locations or per-image attack records are released.

## Main result: pre-registered confirmatory tests (CIFAR-10)

| Hypothesis | Contrast | Estimate [98.33% CI] (pt) | Label |
|---|---|---|---|
| H1 | Architecture (ViT − ResNet, same recipe) | 22.2 [17.9, 26.4] | EFFECT (+) |
| H2 | Recipe (B − A) | −26.9 [−30.6, −23.1] | SUPPORTED |
| H3 | Interaction | −7.0 [−14.2, 0.3] | INCONCLUSIVE |

Unmatched recipes (ViT-B vs ResNet-A, fooling-rate difference): −7.2 [−12.7, −1.7] pt.
Under recipe B the ViT–ResNet gap is 18.7 [15.2, 22.2] pt. Clean accuracy (test subset, %): ResNet-A 94.8,
ResNet-B 96.0, ViT-A 80.8, ViT-B 90.0; because the ViT cells are less accurate,
every label carries a clean-accuracy flag and the paper reports the analysis on commonly correct images (S2).

## Exploratory replications (three seeds per cell, 95% CI)

| Contrast | CIFAR-100 (X1) | SVHN (X8, no horizontal flips) |
|---|---|---|
| Architecture | 27.5 [24.8, 30.3] · EFFECT (+) · same direction | 41.2 [29.0, 53.4] · EFFECT (+) · same direction |
| Recipe | −24.4 [−26.9, −21.8] · SUPPORTED · same direction | −41.1 [−53.2, −29.1] · EFFECT (-) · same direction |
| Interaction | −15.3 [−20.2, −10.4] · EFFECT (-) · same direction | −73.5 [−97.6, −49.4] · EFFECT (-) · same direction |

Each cell: estimate [CI] · label · agreement with the CIFAR-10 direction. On SVHN all three contrasts come almost
entirely from the recipe-A ViT, which learned SVHN poorly; under recipe B the SVHN architecture gap is
4.4 [−4.3, 13.2] pt (not detectable). See the paper for all caveats.

![Cell ASRs](figures/fig_cells.png)

## Repository layout

| Folder | Contents |
|---|---|
| `src/vitcnn/` | Library: models, recipes, training loop, patch attack, evaluation, statistics |
| `scripts/` | One script per phase (training, calibration, evaluation, analysis, reporting) |
| `configs/` | Frozen configurations, seeds, budget lock, test-subset indices |
| `tests/` | pytest suite (CPU; a few tests need CUDA and are skipped without it) |
| `results/` | Aggregate result files, run records, code-freeze hashes, audits (no raw per-image records) |
| `docs/` | Pre-registration and addenda, deviation log, red team, licences, ethics, model cards |
| `paper/` | Manuscript and slide PDFs (EN, TR) |
| `sonuçlarım/` | LaTeX sources of the manuscripts and slides (official TMLR style) |
| `figures/` | Figures used in this README |

Each folder has its own short README. Most planning documents are in Turkish; the paper and code are in English.

## Installation

Tested on Windows 11, Python 3.12, PyTorch 2.15.0+cu132, one NVIDIA RTX 4050 Laptop GPU (6 GB).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements-torch.txt --index-url https://download.pytorch.org/whl/cu132
pip install -r requirements.txt
python -m pytest -q tests      # run inside the cloned repository: some tests read git metadata
```

## Reproducing the experiments

Step-by-step commands, phase order and the measured GPU hours are in [reproduce.md](reproduce.md). To rebuild
the paper tables and figures from the recorded results only (CPU, minutes):

```bash
python -X utf8 scripts/build_papers.py --lang both
```

Total compute, upper bound: 306 GPU hours (`results/compute_cumulative.json`).

## Data

CIFAR-10 and CIFAR-100 (Krizhevsky, 2009) and SVHN (Netzer et al., 2011; non-commercial use only) are downloaded
from their official sources by the scripts and checked by MD5. No dataset images are redistributed.

## Licence

Code: MIT (see `LICENSE`). Documents, configurations and result records: CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/). Datasets keep their own terms (`docs/licenses.md`).

## Citation

The paper is under review. Citation details will be added here after publication; see `CITATION.cff`.
