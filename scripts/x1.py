"""X1 (CIFAR-100) training orchestrator; see scripts/x_orchestrate.py (addendum v1 X1, X4 step 5; DV28).

Usage: python scripts/x1.py [--dry-run]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from x_orchestrate import main  # noqa: E402

if __name__ == "__main__":
    main("x1")
