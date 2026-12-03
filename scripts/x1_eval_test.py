"""X1 (CIFAR-100) test evaluation; see scripts/x_eval_lib.py (addendum v1 X1, X4 step 7; DV28).

This entry script is the ONLY place that opens the CIFAR-100 test images (static unit test).
Usage: python scripts/x1_eval_test.py --x1-test
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--x1-test", action="store_true", help="required to open the CIFAR-100 test images")
    args = ap.parse_args()
    if not args.x1_test:
        raise SystemExit("pass --x1-test to open the CIFAR-100 test images")
    from vitcnn import x_data as XD
    import x_eval_lib
    x_eval_lib.run("x1", lambda purpose: XD.load_test_images(purpose, x1_test=True))


if __name__ == "__main__":
    main()
