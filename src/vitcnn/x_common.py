"""Shared helpers for the exploratory replications X1 (CIFAR-100) and X8 (SVHN).

New module (addendum v1 X4, addendum v2 X8.3): the frozen Phase 1/2/4 files are not
modified or copied. Two places of the frozen code assume 10 classes or a fixed rule:

1. `vitcnn.train.train_run` builds the model with `build_model(...)` (10 outputs),
   builds `Mixer(recipe, gen)` whose default is `n_classes=10` (label smoothing and
   mixup/CutMix targets), and marks a run broken if final val-clean < `BROKEN_ACC` (0.40).
2. `vitcnn.evaluation.load_model` rebuilds a checkpoint with `build_model(...)`.

`bound_training(...)` rebinds exactly these names inside the module `vitcnn.train`
for the duration of a `with` block (try/finally; the frozen objects are restored on
exit). X8 additionally rebinds `TrainTransform` (no horizontal flip). With
num_classes=10, broken_acc=0.40 and no transform the binding is a no-op; unit tests
(CUDA, deterministic mode, one epoch, ViT recipe B on random data and on a CIFAR-10 training
subset) show bit-identical weights with and without the binding.
Note: the frozen `train_run` writes the string "val_clean_below_40" as broken reason;
under X1 (threshold 10 %) the X orchestrator records the threshold it used.

`load_model_x` verifies the SHA256 against results/checkpoint_hashes.json exactly like
the frozen `load_model` (addendum v1 N7), then builds the model with the head size
stored in the checkpoint's own weights and checks it against the expected class count.
"""
from __future__ import annotations

import contextlib
import functools
import json

import numpy as np

from . import CHECKPOINT_DIR, RESULTS_DIR
from .models import ResNet18CIFAR, ViT
from .seeding import run_seed

X_CELLS = ["R-A", "R-B", "V-A", "V-B"]
# Single X code freeze (addendum v1 X4 step 4; v2 X8-S step 4): results/code_freeze_x.json
X_FREEZE_NAME = "x"
X_CELL_SPEC = {"R-A": ("resnet18", "A"), "R-B": ("resnet18", "B"), "V-A": ("vit", "A"), "V-B": ("vit", "B")}
SIZE_CFG = {4: "s4a", 8: "s8a", 12: "s12a"}
BAND = (10.0, 90.0)


def build_model_n(arch: str, mean, std, vit_depth: int | None = None, vit_width: int | None = None,
                  num_classes: int = 10):
    """Same constructors as the frozen `models.build_model`, with a class count."""
    if arch == "resnet18":
        return ResNet18CIFAR(mean, std, num_classes=num_classes)
    if arch == "vit":
        return ViT(mean, std, depth=vit_depth, width=vit_width, num_classes=num_classes)
    raise ValueError(arch)


@contextlib.contextmanager
def bound_training(num_classes: int, broken_acc: float, transform_cls=None):
    """Rebind build_model, Mixer, BROKEN_ACC (and optionally TrainTransform) in vitcnn.train."""
    import vitcnn.train as T
    from .recipes import Mixer
    saved = {k: getattr(T, k) for k in ("build_model", "Mixer", "BROKEN_ACC", "TrainTransform")}
    try:
        T.build_model = functools.partial(build_model_n, num_classes=num_classes)
        T.Mixer = functools.partial(Mixer, n_classes=num_classes)
        T.BROKEN_ACC = broken_acc
        if transform_cls is not None:
            T.TrainTransform = transform_cls
        yield T
    finally:
        for k, v in saved.items():
            setattr(T, k, v)


def make_seeds(study: str, cells=X_CELLS, max_index: int = 20) -> dict:
    """Run seeds SHA256("seed|{study}|{cell}|{i}")[:4] big-endian (= seeding.run_seed with
    cell name "{study}|{cell}"); i = 1..3 main, 4..5 replacements (prereg 7), 6.. extra
    spares (DV16b); 20 indices are pre-computed."""
    return {c: {str(i): run_seed(f"{study}|{c}", i) for i in range(1, max_index + 1)} for c in cells}


def freeze_lineage(rec: dict) -> list[str]:
    """Commits whose X artefacts stay valid under the current X freeze record: the compatible chain
    (oldest first, written by `record_freeze(..., compatible=True)` under a DV that states the change
    cannot alter results) plus the current commit (X re-audit 2026-11-28 N3; as phase4.py)."""
    return list(rec.get("compatible_commits") or []) + [rec["commit"]]


def artefact_commit(rec: dict) -> str:
    """Commit that names X cache directories: the first commit of the lineage (as phase4.py)."""
    return freeze_lineage(rec)[0]


def verify_data_configs(study) -> dict:
    """Data-derived configs must be committed, unmodified and equal to the committed
    results/<study>/data_provenance.json (split and test-subset canonical SHA256,
    normalization). Needed for X8 (configs created after the X freeze); applied to X1 too."""
    from .data import canonical_sha256
    from .provenance import require_clean
    from . import ROOT
    prov_rel = f"results/{study.name}/data_provenance.json"
    files = [study.split_file, study.norm_file, study.test_subset_file, prov_rel]
    missing = [f for f in files if not (ROOT / f).exists()]
    if missing:
        raise RuntimeError(f"missing data configs for {study.name}: {missing}")
    require_clean(files)
    prov = json.loads((ROOT / prov_rel).read_text(encoding="utf-8"))
    split = json.loads((ROOT / study.split_file).read_text(encoding="utf-8"))
    subset = json.loads((ROOT / study.test_subset_file).read_text(encoding="utf-8"))["test_subset"]
    norm = json.loads((ROOT / study.norm_file).read_text(encoding="utf-8"))
    bad = []
    if canonical_sha256(split) != prov["split_sha256"]:
        bad.append("split")
    if canonical_sha256(subset) != prov["test_subset_sha256"]:
        bad.append("test subset")
    if {"mean": norm["mean"], "std": norm["std"]} != prov["normalization"]:
        bad.append("normalization")
    if bad:
        raise RuntimeError(f"{study.name} data configs differ from {prov_rel}: {bad}")
    if not study.data_configs_frozen:   # created after the X freeze: must come from the frozen code
        rec = json.loads((RESULTS_DIR / f"code_freeze_{X_FREEZE_NAME}.json").read_text(encoding="utf-8"))
        if prov.get("freeze_commit") not in freeze_lineage(rec):
            raise RuntimeError(f"{prov_rel} was not produced under the current X freeze "
                               f"({prov.get('freeze_commit')} vs {rec['commit']})")
    return {"split_sha256": prov["split_sha256"], "test_subset_sha256": prov["test_subset_sha256"]}


# ------------------------------------------------------------------ step order (addendum v1 X4, v2 X8-S)
STEP_DONE = {  # study -> step -> (relative path, predicate on its JSON) meaning "this step is finished"
    5: ("state.json", lambda j: j.get("status") == "done"),
    6: ("attackval_report.json", lambda j: True),
    7: ("test/per_model.json", lambda j: j.get("meta", {}).get("status") == "done"),
}


def is_dropped(study_name: str, results_dir=None) -> bool:
    """A study is dropped by the step-4 budget rule or by a recorded cut (results/<study>/dropped.json,
    written together with its DV entry)."""
    res = results_dir or RESULTS_DIR
    if (res / study_name / "dropped.json").exists():
        av = res / study_name / "attackval"
        if av.exists() and any(av.iterdir()):   # X8-S: no cut once step 6 has started (re-audit N7)
            raise SystemExit(f"{study_name}: a recorded cut after step 6 started is not allowed (addendum v2 X8-S)")
        return True
    b = res / "planning" / "x_budget.json"
    if study_name != "x8" or not b.exists():
        return False
    return json.loads(b.read_text(encoding="utf-8")).get("step4_decision", "").startswith("drop X8")


def step_done(study_name: str, step: int, results_dir=None) -> bool:
    res = results_dir or RESULTS_DIR
    rel, ok = STEP_DONE[step]
    p = res / study_name / rel
    return p.exists() and ok(json.loads(p.read_text(encoding="utf-8")))


def step_gate(study_name: str, step: int, results_dir=None, check_git: bool = True) -> None:
    """Refuse a step that the global order forbids (pure apart from file reads; tested):
    step 4 (results/planning/x_budget.json, committed) must be done; a dropped study never runs;
    X8 step n needs X1 step n; X1 step n (n >= 6) needs X8 step n-1 unless X8 is dropped."""
    res = results_dir or RESULTS_DIR
    b = res / "planning" / "x_budget.json"
    if not b.exists():
        raise SystemExit("step 4 (results/planning/x_budget.json) is not done")
    if check_git:
        from .provenance import _git
        rel = "results/planning/x_budget.json"
        if _git("ls-files", "--error-unmatch", rel).returncode != 0 or _git("diff", "--quiet", "--", rel).returncode:
            raise SystemExit(f"{rel} must be committed")
        fr = res / f"code_freeze_{X_FREEZE_NAME}.json"   # re-audit N6: budget made by the frozen x_budget.py
        if fr.exists():
            want = json.loads(fr.read_text(encoding="utf-8"))["files"].get("scripts/x_budget.py")
            got = json.loads(b.read_text(encoding="utf-8")).get("x_budget_py_sha256")
            if want != got:
                raise SystemExit("results/planning/x_budget.json was not produced by the frozen scripts/x_budget.py")
    if is_dropped(study_name, res):
        raise SystemExit(f"{study_name} was dropped (step-4 rule or recorded cut)")
    other = "x1" if study_name == "x8" else "x8"
    if is_dropped(other, res):
        return
    if study_name == "x8" and not step_done("x1", step, res):
        raise SystemExit(f"X8 step {step} runs after X1 step {step} (addendum v2 X8-S)")
    if study_name == "x1" and step >= 6 and not step_done("x8", step - 1, res):
        raise SystemExit(f"X1 step {step} waits for X8 step {step - 1} (addendum v2 X8-S global order)")


def load_model_x(run_id: str, epoch: int, num_classes: int, device="cuda"):
    import torch
    from .data import file_digest
    path = CHECKPOINT_DIR / run_id / f"ep{epoch:03d}.pt"
    hp = RESULTS_DIR / "checkpoint_hashes.json"
    reg = json.loads(hp.read_text(encoding="utf-8")) if hp.exists() else {}
    key = f"{run_id}/ep{epoch:03d}"
    if not path.exists() or reg.get(key) != file_digest(path, "sha256"):
        raise RuntimeError(f"checkpoint {key} is not registered or its hash does not match")
    ck = torch.load(path, map_location=device, weights_only=False)
    c = ck["config"]
    head = ck["model"].get("fc.weight", ck["model"].get("head.weight"))
    if head is None or head.shape[0] != num_classes:
        raise RuntimeError(f"{key}: classifier head has {None if head is None else head.shape[0]} outputs, "
                           f"expected {num_classes}")
    model = build_model_n(c["arch"], c["mean"], c["std"], c.get("vit_depth"), c.get("vit_width"),
                          num_classes=num_classes).to(device)
    model.load_state_dict(ck["model"])
    return model.eval()


def select_cstar(cal: dict, cells: list[str]) -> dict:
    """Prereg 4.5 rule (incl. DV17c tie-break) exactly as in the frozen scripts/phase2.py:
    largest aligned size whose calibrated ASR is inside [10, 90] for every cell; else the
    size with the fewest out-of-band cells, then mean closest to 50, then the larger size.
    cal: {(cell, config): ASR in points}."""
    def out_band(v):
        return not (BAND[0] <= v <= BAND[1])
    sizes = {}
    for s, cfg in SIZE_CFG.items():
        vals = [cal[(c, cfg)] for c in cells]
        sizes[s] = {"n_out": sum(out_band(v) for v in vals), "mean": float(np.mean(vals))}
    ok = [s for s in sizes if sizes[s]["n_out"] == 0]
    cstar = max(ok) if ok else min(sizes, key=lambda s: (sizes[s]["n_out"], abs(sizes[s]["mean"] - 50), -s))
    return {"sizes": sizes, "c_star": cstar}


def pair_label(ci_a: list[float], ci_b: list[float], delta: float) -> str:
    """Addendum v1 X0 pair labels (descriptive), first that applies:
    1 both equivalent, 2 same direction, 3 opposite direction, 4 discordant, 5 undetermined."""
    def eqv(ci):
        return -delta < ci[0] and ci[1] < delta

    def sgn(ci):
        return 1 if ci[0] > 0 else -1 if ci[1] < 0 else 0
    sa, sb = sgn(ci_a), sgn(ci_b)
    if eqv(ci_a) and eqv(ci_b):
        return "both equivalent"
    if sa and sb and sa == sb:
        return "same direction"
    if sa and sb:
        return "opposite direction"
    if (eqv(ci_a) and sb) or (eqv(ci_b) and sa):
        return "discordant"
    return "undetermined"
