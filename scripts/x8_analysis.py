"""X8 (SVHN) analysis; see scripts/x_analysis_lib.py (addendum v2 X8.5, X8.6, X8-Y; DV29).

Usage: python scripts/x8_analysis.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from x_analysis_lib import main  # noqa: E402

if __name__ == "__main__":
    main("x8")
