"""Train one X1 (CIFAR-100) run; see scripts/x_train_one.py (addendum v1 X1, X-K; DV28)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from x_train_one import main  # noqa: E402

if __name__ == "__main__":
    main("x1")
