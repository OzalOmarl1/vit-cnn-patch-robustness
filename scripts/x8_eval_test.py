"""X8 (SVHN) test evaluation; see scripts/x_eval_lib.py (addendum v2 X8.4, X8-S step 7; DV29).

This entry script is the ONLY place that opens the SVHN test images (static unit test).
Usage: python scripts/x8_eval_test.py --x8-test
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--x8-test", action="store_true", help="required to open the SVHN test images")
    args = ap.parse_args()
    if not args.x8_test:
        raise SystemExit("pass --x8-test to open the SVHN test images")
    from vitcnn import x8_data as XD
    import x_eval_lib
    x_eval_lib.run("x8", lambda purpose: XD.load_svhn_test_images(purpose, phase_x8_test=True))


if __name__ == "__main__":
    main()
