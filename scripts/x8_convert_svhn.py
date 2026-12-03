"""X8 data download and conversion (prereg addendum v2, X8.1; DV29). Runs in the TOOLS
environment (.venv-tools: numpy, scipy), never in the training environment .venv.

  .venv-tools\\Scripts\\python.exe -X utf8 scripts/x8_convert_svhn.py

1. Download `train_32x32.mat` and `test_32x32.mat` from the torchvision SVHN addresses
   (http; `extra_32x32.mat` is NOT used); MD5 must equal torchvision's values (a unit test in
   .venv checks that the constants below equal torchvision.datasets.SVHN.split_list), else STOP.
2. Convert each file: m = scipy.io.loadmat(path);
   x = np.ascontiguousarray(np.transpose(m["X"], (3, 0, 1, 2)))  (uint8, N x 32 x 32 x 3);
   y = m["y"].astype(np.int64).reshape(-1); y[y == 10] = 0; index i = column i of the .mat.
   Output data/svhn/x8_train.npz, data/svhn/x8_test.npz (keys x, y).
3. The test file is decoded in memory for the conversion only: no statistics, no model, nothing
   displayed or printed except array shapes and file SHA256s. This access is logged to
   results/test_access_log.jsonl (dataset "svhn", kind "conversion").
4. results/x8_data_manifest.json: URLs, MD5/SHA256 of the .mat and .npz files, shapes, numpy and
   scipy versions and `pip freeze` of the tools environment. Before converting, the frozen files
   of results/code_freeze_x.json are hash-checked (no environment comparison: different env).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "svhn"
RES = ROOT / "results"
USER_AGENT = "research-client/0.1 (SVHN download)"
# torchvision.datasets.SVHN.split_list (checked by tests/test_x8.py)
FILES = {"train": ("http://ufldl.stanford.edu/housenumbers/train_32x32.mat", "train_32x32.mat",
                   "e26dedcc434d2e4c54c9b2d4a06d8373"),
         "test": ("http://ufldl.stanford.edu/housenumbers/test_32x32.mat", "test_32x32.mat",
                  "eb5a983be6a315427106f1b164d9cef3")}
OUT_NPZ = {"train": "x8_train.npz", "test": "x8_test.npz"}


def digest(path: Path, algo: str) -> str:
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def convert_arrays(m: dict) -> tuple[np.ndarray, np.ndarray]:
    """Pure conversion of a loadmat dict (tested on a synthetic .mat)."""
    x = np.ascontiguousarray(np.transpose(m["X"], (3, 0, 1, 2)))
    if x.dtype != np.uint8 or x.shape[1:] != (32, 32, 3):
        raise RuntimeError(f"unexpected image array {x.dtype} {x.shape}")
    y = m["y"].astype(np.int64).reshape(-1)
    y[y == 10] = 0
    if len(y) != len(x) or y.min() < 0 or y.max() > 9:
        raise RuntimeError("unexpected labels")
    return x, y


def log_test_access(purpose: str) -> None:
    rec = {"utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "dataset": "svhn",
           "kind": "conversion", "purpose": purpose, "note": "images+labels decoded, not inspected"}
    with open(RES / "test_access_log.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec) + "\n")


def check_frozen_hashes() -> str:
    sys.path.insert(0, str(ROOT / "src"))
    from vitcnn.provenance import file_hashes   # stdlib only
    rec = json.loads((RES / "code_freeze_x.json").read_text(encoding="utf-8"))
    now = file_hashes(list(rec["files"]))
    diff = [p for p in rec["files"] if now[p] != rec["files"][p]]
    if diff:
        raise SystemExit(f"frozen X files differ from results/code_freeze_x.json: {diff}")
    if "scripts/x8_convert_svhn.py" not in rec["files"]:
        raise SystemExit("this script is not covered by the X code freeze")
    return rec["commit"]


def check_step_order() -> None:
    """X8 step 5 needs step 4 (committed budget saying "run X8") and X1 training done (X8-S).
    Same rule as vitcnn.x_common.step_gate, re-implemented here without torch (tools env)."""
    b = RES / "planning" / "x_budget.json"
    if not b.exists() or json.loads(b.read_text(encoding="utf-8")).get("step4_decision") != "run X8":
        raise SystemExit("step 4 is not done or decided to drop X8")
    if (RES / "x8" / "dropped.json").exists():
        raise SystemExit("X8 was dropped")
    x1_state = RES / "x1" / "state.json"
    if not (RES / "x1" / "dropped.json").exists() and (
            not x1_state.exists() or json.loads(x1_state.read_text(encoding="utf-8")).get("status") != "done"):
        raise SystemExit("X8 step 5 runs after X1 training (addendum v2 X8-S)")


def download(url: str, path: Path) -> None:
    if path.exists():
        return
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    tmp = path.with_suffix(".part")
    with urllib.request.urlopen(req, timeout=300) as r, open(tmp, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    tmp.replace(path)


def main() -> None:
    import scipy
    import scipy.io
    commit = check_frozen_hashes()
    check_step_order()
    DATA.mkdir(parents=True, exist_ok=True)
    man = {"freeze_commit": commit, "numpy": np.__version__, "scipy": scipy.__version__,
           "pip_freeze": subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True,
                                        text=True).stdout.splitlines(), "files": {}}
    for split, (url, name, md5) in FILES.items():
        mat = DATA / name
        download(url, mat)
        if digest(mat, "md5") != md5:
            raise SystemExit(f"MD5 mismatch for {name} (X8.1: STOP)")
        out = DATA / OUT_NPZ[split]
        if not out.exists():
            if split == "test":
                log_test_access("X8: convert test_32x32.mat to x8_test.npz (addendum v2 X8.1)")
            x, y = convert_arrays(scipy.io.loadmat(mat))
            tmp = out.with_name(out.stem + ".tmp.npz")
            np.savez(tmp, x=x, y=y)
            tmp.replace(out)
            shape = list(x.shape)
            del x, y
        else:
            with np.load(out) as z:
                shape = list(z["x"].shape)
        man["files"][split] = {"url": url, "mat": name, "mat_md5": md5, "mat_sha256": digest(mat, "sha256"),
                               "npz": OUT_NPZ[split], "npz_sha256": digest(out, "sha256"), "x_shape": shape}
        print(split, shape, man["files"][split]["npz_sha256"], flush=True)
    p = RES / "x8_data_manifest.json"
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(man, indent=1) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(p)


if __name__ == "__main__":
    main()
