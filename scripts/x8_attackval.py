"""X8 (SVHN) attack-val step: c*_svhn and X-T checks; see scripts/x_attackval_lib.py (addendum v2 X8.4, X8-S step 6; DV29).

Usage: python scripts/x8_attackval.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from x_attackval_lib import main  # noqa: E402

if __name__ == "__main__":
    main("x8")
