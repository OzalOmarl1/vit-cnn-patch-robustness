"""X8 (SVHN) training orchestrator; see scripts/x_orchestrate.py (addendum v2 X8.3, X8-S step 5; DV29).

Usage: python scripts/x8.py [--dry-run]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from x_orchestrate import main  # noqa: E402

if __name__ == "__main__":
    main("x8")
