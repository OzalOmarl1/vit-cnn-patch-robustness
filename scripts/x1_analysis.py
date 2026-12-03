"""X1 (CIFAR-100) analysis; see scripts/x_analysis_lib.py (addendum v1 X1, X-M; DV28).

Usage: python scripts/x1_analysis.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from x_analysis_lib import main  # noqa: E402

if __name__ == "__main__":
    main("x1")
