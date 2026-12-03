"""Train one X8 (SVHN) run; see scripts/x_train_one.py (addendum v2 X8.3; DV29).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from x_train_one import main  # noqa: E402

if __name__ == "__main__":
    main("x8")
