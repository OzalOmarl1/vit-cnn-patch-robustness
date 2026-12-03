"""ViT vs CNN adversarial-patch robustness study (training-recipe-controlled).

Implementation of the frozen pre-registration `docs/preregistration.tr.md`
(git tag `prereg-v1`) and the clarifications in `docs/deviations.md`.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
CONFIGS_DIR = ROOT / "configs"
CHECKPOINT_DIR = ROOT / "checkpoints"
