"""Specification of the exploratory dataset replications X1 (CIFAR-100) and X8 (SVHN).

One generic implementation (scripts/x_*.py) serves both studies; the thin entry
scripts scripts/x1_*.py and scripts/x8_*.py only choose the study. Everything that
differs between the two addenda is listed here (addendum v1 X1; addendum v2 X8):

| item                         | X1 (CIFAR-100)            | X8 (SVHN)                         |
|------------------------------|---------------------------|-----------------------------------|
| classes                      | 100 (fine labels)         | 10                                |
| broken run: final val-clean  | < 10 %                    | < 40 % (main threshold)           |
| horizontal flip              | as main recipes           | off in all four cells             |
| test subset                  | 20 per class (2,000)      | 100 per class (1,000)             |
| X-T (iv) subset              | first 2 attack-val/class  | first 20 attack-val/class         |
| full-test clean accuracy     | not specified             | yes (12 models)                   |
| data-derived configs         | before the X code freeze  | after it (X8-S step 5)            |

Shared: cells R-A, R-B, V-A, V-B; S = 3, at most 2 replacements per cell (indices 4, 5), extra spares
6.. only while a cell has < 2 valid runs (DV30 c; scripts/x_orchestrate.py); E = main E; LR rule re-applied;
c* rule; alpha, K, R from Phase 2; 95 % intervals; exploratory labels.
Data-derived configs (split, normalization, test subset) of X8 are created after the X code
freeze (addendum v2 X8-S step 5), so they are not in the freeze record; for both studies they
are verified at every step against the committed results/<study>/data_provenance.json
(`x_common.verify_data_configs`). The run seeds (configs/seeds_x.json) are pure and frozen.
The test-image loaders stay in the data modules and are called only by the
`scripts/x{1,8}_eval_test.py` entry scripts (static unit tests).
"""
from __future__ import annotations

import importlib
from dataclasses import dataclass


@dataclass(frozen=True)
class Study:
    name: str
    n_classes: int
    broken_acc: float
    no_flip: bool
    data_module: str
    test_per_class: int
    full_test_clean: bool
    data_configs_frozen: bool

    @property
    def split_file(self) -> str:
        return f"configs/split_indices_{self.name}.json"

    @property
    def norm_file(self) -> str:
        return f"configs/normalization_{self.name}.json"

    @property
    def test_subset_file(self) -> str:
        return f"configs/test_subset_indices_{self.name}.json"

    def data(self):
        return importlib.import_module(self.data_module)

    def train_files(self) -> list[str]:
        """Files the training entry point verifies against the X code freeze."""
        files = ["src/vitcnn/x_common.py", "src/vitcnn/x_study.py", f"src/vitcnn/{self.data_module.split('.')[-1]}.py",
                 "scripts/x_train_one.py", "scripts/x_orchestrate.py", f"scripts/{self.name}_train_one.py",
                 f"scripts/{self.name}.py", "configs/seeds_x.json"]
        return files + ([self.split_file, self.norm_file] if self.data_configs_frozen else [])

    def eval_files(self) -> list[str]:
        files = ["scripts/x_attackval_lib.py", "scripts/x_eval_lib.py", "scripts/x_analysis_lib.py",
                 f"scripts/{self.name}_attackval.py", f"scripts/{self.name}_eval_test.py",
                 f"scripts/{self.name}_analysis.py"]
        return files + ([self.test_subset_file] if self.data_configs_frozen else [])


STUDIES = {
    "x1": Study("x1", n_classes=100, broken_acc=0.10, no_flip=False, data_module="vitcnn.x_data",
                test_per_class=20, full_test_clean=False, data_configs_frozen=True),
    "x8": Study("x8", n_classes=10, broken_acc=0.40, no_flip=True, data_module="vitcnn.x8_data",
                test_per_class=100, full_test_clean=True, data_configs_frozen=False),
}
