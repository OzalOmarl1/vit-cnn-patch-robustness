"""Planning-only helper (2026-11-14): pooled fraction of attacked attack-val
images NOT broken after the Phase-2 alpha sweep at alpha=0.05, K=200, r0,
union of the two losses, pooled over all six seed-1 cells and five configs.
Used only for a run-time estimate; reads only alpha-stage npz files
(a0.05_K200_r0.npz). Not used for any selection. Prereg addendum, timing
statement item 3."""
import glob, json, pathlib
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
ran = uns = 0
files = sorted(glob.glob(str(ROOT / "results/phase2/raw/*/*/*/ce/a0.05_K200_r0.npz")))
for p in files:
    z1 = np.load(p)
    z2 = np.load(str(pathlib.Path(p).parent.parent / "margin" / pathlib.Path(p).name))
    r = z1["ran"]; s = z1["success"] | z2["success"]
    ran += int(r.sum()); uns += int((r & ~s).sum())
out = {"n_ce_files": len(files), "attacked": ran, "unsolved": uns,
       "pooled_unsolved_fraction": round(uns / ran, 3)}
(ROOT / "results/planning/pooled_unsolved_k200.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
