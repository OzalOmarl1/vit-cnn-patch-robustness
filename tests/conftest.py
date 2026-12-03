import os
import sys
from pathlib import Path

# Deterministic-mode tests need this before CUDA is initialised (DV3).
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
# tests run unthrottled (DV19 throttle is tested explicitly)
os.environ.setdefault("VITCNN_DUTY", "1.0")

ROOT = Path(__file__).resolve().parents[1]
for sub in ("scripts", "src"):
    p = str(ROOT / sub)
    if p not in sys.path:
        sys.path.insert(0, p)
