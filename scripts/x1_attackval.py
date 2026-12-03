"""X1 (CIFAR-100) attack-val step: c*_100 and X-T checks; see scripts/x_attackval_lib.py
(addendum v1 X1, X-T, X4 step 6; DV28).

Usage: python scripts/x1_attackval.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from x_attackval_lib import main  # noqa: E402

if __name__ == "__main__":
    main("x1")
