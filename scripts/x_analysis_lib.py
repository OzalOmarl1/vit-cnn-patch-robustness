"""Analysis of the exploratory replications X1 / X8 (addendum v1 X1 "Analiz", "Ana çalışmayla
uyum", X-M; addendum v2 X8.5, X8.6, X8-Y; DV28, DV29). CPU only.
Entry points: scripts/x1_analysis.py, scripts/x8_analysis.py.

Input: results/<study>/test/per_model.json (+ unit.npz) and the committed confirmatory file
results/phase4_analysis.json (CIFAR-10); for X8 also results/x1/analysis.json if X1 was run.
All intervals use the frozen prereg 5.1 method (`phase4_analysis.contrast`, imported
unchanged) at the 95 % level; every label is EXPLORATORY.
- Primary (c*_<study> aligned): Delta_arch, Delta_rec, Delta_int with the non-directional
  prereg 3.3 labels (delta = 3 points); Delta_int^logit with the sign label and the prereg
  3.2 interpretation rules (i)/(ii) applied to the study's Delta_int label (descriptive).
- Four simple effects (95 %), descriptive; flagged as required when an interaction is present
  (prereg 3.3 rule).
- Clean-accuracy flag (max pairwise cell-mean clean accuracy difference > 3 points) and S2
  (common-correct images of all models), 95 %.
- Sensitivity without the seed-1 models (S = 2; they selected c*_<study>), descriptive.
- If c*_<study> differs from the CIFAR-10 c*: the same contrasts at the CIFAR-10 c*
  (descriptive; triggers no sentence).
- Concordance with CIFAR-10 (primary configurations only): each contrast is paired with the
  CIFAR-10 contrast at c* with a 95 % interval (`per_config|<contrast>|s<c*>a|best` of
  phase4_analysis.json, same method) and gets one of the pair labels; Delta_int^logit gets
  sign labels only ("same sign", "opposite sign", "undetermined"; X8.6). X8 also compares with
  X1 (CIFAR-100 vs SVHN; descriptive). ASR LEVELS are never compared across datasets.
- X8-Y sentence eligibility (X8 only): the three-dataset sentence for a contrast is allowed only
  if both CIFAR-10 vs X1 and CIFAR-10 vs X8 are "same direction"; if X1 was not run, the
  two-dataset sentence only if CIFAR-10 vs X8 is "same direction". No pooling or meta-analysis.
- p-values of all contrasts for the descriptive X-wide Holm table (X-M).
Output: results/<study>/analysis.json.
"""
from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from phase4_analysis import (MAIN4, SIMPLE, W_ARCH, W_INT, W_REC, boot_weights, contrast,  # noqa: E402
                             label, load_data, m_asr, m_common, m_logit, sign_label)

ALPHA = 0.05
FAM = {"arch": W_ARCH, "rec": W_REC, "int": W_INT}
EXPLORATORY = " [exploratory]"
EFFECT_LABELS = ("EFFECT (+)", "EFFECT (-)", "EFFECT, SMALL")


def contrasts_at(d, config: str, W, delta: float, drop_slot1: bool = False, strict: bool = True,
                 rec_sign: int | None = None) -> dict:
    """rec_sign = -1 gives Delta_rec the directional label set of main H2 (X1: addendum v1 "Ana 3.3
    etiketleri"; DV33); None = non-directional (X8: addendum v2 X8.5). `label_nondirectional` is always given."""
    out = {}
    for nm, w in FAM.items():
        r = contrast(d, w, m_asr(d, config), W, ALPHA, drop_slot1=drop_slot1, strict=strict)
        r["label_nondirectional"] = label(r["theta"], *r["ci"], delta, None) + EXPLORATORY
        sign = rec_sign if nm == "rec" else None
        r["label"] = label(r["theta"], *r["ci"], delta, sign) + EXPLORATORY
        out[nm] = r
    return out


def clean_summary(d, config: str, cells=MAIN4) -> dict:
    clean = {c: float(np.mean([100.0 * d.get(r, config)["correct"].mean() for r in d.runs(c)])) for c in cells}
    mx = max(abs(clean[a] - clean[b]) for a, b in combinations(cells, 2))
    return {"cell_mean_pt": clean, "max_pairwise_diff_pt": mx}


def logit_interpretation(int_label: str, lg: dict) -> str:
    """Prereg 3.2 rules (i)/(ii) with the study's Delta_int label (as in phase4_analysis)."""
    eff = int_label.replace(EXPLORATORY, "") in EFFECT_LABELS
    excl = not lg["label"].startswith("CI includes 0")
    if eff and (not excl or np.sign(lg["theta"]) != np.sign(lg["int_theta"])):
        return "interaction scale-dependent (rule i)"
    if not eff and excl:
        return "sign on the logit scale, not on the primary scale (rule ii; descriptive)"
    return "consistent with Delta_int"


def sign_pair(ci_a: list[float], ci_b: list[float]) -> str:
    """X8.6 sign labels for Delta_int^logit (delta is not defined on the logit scale)."""
    def sgn(ci):
        return 1 if ci[0] > 0 else -1 if ci[1] < 0 else 0
    a, b = sgn(ci_a), sgn(ci_b)
    if a and b:
        return "same sign" if a == b else "opposite sign"
    return "undetermined"


def concordance_pairs(ours: dict, other: dict, delta: float) -> dict:
    """ours/other: {"arch"|"rec"|"int": {"theta", "ci"}, optional "int_logit"} (pure; tested)."""
    from vitcnn.x_common import pair_label
    out = {}
    for nm in FAM:
        out[nm] = {"reference": {"theta": other[nm]["theta"], "ci": other[nm]["ci"]},
                   "this_study": {"theta": ours[nm]["theta"], "ci": ours[nm]["ci"]},
                   "pair_label": pair_label(other[nm]["ci"], ours[nm]["ci"], delta)}
    if "int_logit" in ours and "int_logit" in other:
        out["int_logit"] = {"reference": {"theta": other["int_logit"]["theta"], "ci": other["int_logit"]["ci"]},
                            "this_study": {"theta": ours["int_logit"]["theta"], "ci": ours["int_logit"]["ci"]},
                            "sign_label": sign_pair(other["int_logit"]["ci"], ours["int_logit"]["ci"])}
    return out


def cifar10_reference(c10_analysis: dict, cstar10: int, logit95: dict | None = None) -> dict:
    """CIFAR-10 95 % contrasts at c* from the committed phase4_analysis.json (same 5.1 method).
    Delta_int^logit there is at the confirmatory level (98.33 %), so its 95 % version is passed in
    (`cifar10_logit95`, recomputed from the frozen Phase 4 data) for the X8.6 sign labels."""
    pc = c10_analysis["secondary"]["per_config"]
    ref = {nm: {"theta": pc[f"{nm}|s{cstar10}a|best"]["theta"], "ci": pc[f"{nm}|s{cstar10}a|best"]["ci"],
                "level": pc[f"{nm}|s{cstar10}a|best"]["level"]} for nm in FAM}
    if logit95 is not None:
        ref["int_logit"] = {"theta": logit95["theta"], "ci": logit95["ci"], "level": logit95["level"]}
    return ref


def cifar10_logit95(cfg: dict) -> dict:
    """CIFAR-10 Delta_int^logit at 95 % on the frozen Phase 4 data (load_data, contrast, m_logit,
    the same bootstrap seed and B as the confirmatory analysis)."""
    d10, s10 = load_data(RES / "phase4" / "per_model.json")
    W10 = boot_weights(d10.n, cfg["bootstrap_B"], np.random.default_rng(cfg["seed"]))
    r = contrast(d10, W_INT, m_logit(d10, f"s{s10['meta']['c_star']}a"), W10, ALPHA, strict=True)
    return {"theta": r["theta"], "ci": r["ci"], "level": r["level"]}


def sentence_eligibility(c10_vs_x8: dict, c10_vs_x1: dict | None) -> dict:
    """Addendum v2 X8-Y (pure; tested). Returns, per contrast, which generalisation sentence
    may be written ('three datasets', 'two datasets (CIFAR-10, SVHN)' or None)."""
    out = {}
    for nm in FAM:
        s8 = c10_vs_x8[nm]["pair_label"] == "same direction"
        if c10_vs_x1 is not None:
            out[nm] = "three datasets" if (s8 and c10_vs_x1[nm]["pair_label"] == "same direction") else None
        else:
            out[nm] = "two datasets (CIFAR-10, SVHN)" if s8 else None
    return out


def analyse(d, cstar_x: int, cstar10: int, cfg: dict, c10_analysis: dict, x1_analysis: dict | None = None,
            study: str = "x1", c10_logit95: dict | None = None) -> dict:
    rng = np.random.default_rng(cfg["seed"])
    W = boot_weights(d.n, cfg["bootstrap_B"], rng)
    delta = cfg["delta_pt"]
    cs = f"s{cstar_x}a"
    out = {"study": study, "c_star_study": cstar_x, "c_star_cifar10": cstar10, "n_images": d.n,
           "level": 1 - ALPHA, "S_c": {c: len(d.runs(c)) for c in MAIN4}, "status": "exploratory"}
    rec_sign = -1 if study == "x1" else None
    prim = contrasts_at(d, cs, W, delta, rec_sign=rec_sign)
    inter = prim["int"]["label"].replace(EXPLORATORY, "") in EFFECT_LABELS
    for nm in ("arch", "rec"):
        prim[nm]["interaction_present"] = inter
    lg = contrast(d, W_INT, m_logit(d, cs), W, ALPHA, strict=True)
    lg["label"] = sign_label(*lg["ci"]) + EXPLORATORY
    lg["interpretation"] = logit_interpretation(prim["int"]["label"], {**lg, "int_theta": prim["int"]["theta"]})
    prim["int_logit"] = lg
    out["primary"] = prim
    out["simple_effects"] = {"required_by_prereg_3.3": inter,
                             "values": {k: contrast(d, w, m_asr(d, cs), W, ALPHA) for k, w in SIMPLE.items()}}
    clean = clean_summary(d, cs)
    clean["flag"] = clean["max_pairwise_diff_pt"] > cfg["clean_flag_pt"]
    clean["S2_common_correct"] = {nm: contrast(d, w, m_common(d, cs, MAIN4), W, ALPHA, strict=True)
                                  for nm, w in FAM.items()}
    out["clean_accuracy"] = clean
    out["sensitivity_without_seed1"] = {nm: {"theta": r["theta"], "ci": r["ci"], "nu": r["nu"],
                                             "label_descriptive": r["label"]}
                                        for nm, r in contrasts_at(d, cs, W, delta, drop_slot1=True,
                                                                  strict=False, rec_sign=rec_sign).items()}
    if cstar10 != cstar_x:
        out["at_cifar10_c_star_descriptive"] = contrasts_at(d, f"s{cstar10}a", W, delta, strict=False,
                                                            rec_sign=rec_sign)
    ref = cifar10_reference(c10_analysis, cstar10, c10_logit95)
    c10_flag = c10_analysis["clean_accuracy"]["flags"].get("H1/H2/H3", {})
    conc = {"cifar10": concordance_pairs(prim, ref, delta),
            "max_pairwise_clean_diff_pt": {"cifar10": c10_flag.get("max_pairwise_diff_pt"),
                                           study: clean["max_pairwise_diff_pt"]},
            "note": "descriptive; primary configurations only; directions only, ASR levels are not "
                    "compared across datasets; S = 3 vs S = 5 (CIFAR-10), so interval widths differ"}
    if x1_analysis is not None:
        conc["x1_cifar100_descriptive"] = concordance_pairs(prim, x1_analysis["primary"], delta)
        conc["max_pairwise_clean_diff_pt"]["x1"] = x1_analysis["clean_accuracy"]["max_pairwise_diff_pt"]
    out["concordance"] = conc
    if study == "x8":
        x1_vs = x1_analysis["concordance"]["cifar10"] if x1_analysis is not None else None
        out["X8-Y_sentence_eligibility"] = sentence_eligibility(conc["cifar10"], x1_vs)
    out["p_values_for_X_holm_table"] = {f"{study}|{nm}": prim[nm]["p_two_sided"] for nm in FAM} | \
        {f"{study}|int_logit": lg["p_two_sided"]}
    return out


def main(study_name: str) -> None:
    from vitcnn import provenance as PV
    from vitcnn import x_common as XC
    from vitcnn.x_study import STUDIES
    study = STUDIES[study_name]
    freeze = PV.verify_freeze(XC.X_FREEZE_NAME, expected_files=study.eval_files() + [
        "scripts/phase4_analysis.py", "scripts/stats_utils.py", "configs/analysis.json"])
    XC.verify_data_configs(study)
    PV.require_clean(["results/phase4/per_model.json", "results/phase4_analysis.json"])   # re-audit N5
    cfg = json.loads((ROOT / "configs" / "analysis.json").read_text(encoding="utf-8"))
    d, summ = load_data(RES / study.name / "test" / "per_model.json")
    if summ["meta"].get("status") != "done":
        raise SystemExit(f"{study.name} test evaluation is not finished")
    if summ["meta"].get("freeze_commit") not in XC.freeze_lineage(freeze):
        raise SystemExit("the test evaluation was run under a different X freeze")
    c10 = json.loads((RES / "phase4_analysis.json").read_text(encoding="utf-8"))
    x1 = None
    if study.name == "x8":
        # X8-Y: the two-dataset sentence is allowed only if X1 was NOT run; fail closed
        x1_ran = (RES / "x1" / "state.json").exists() and not XC.is_dropped("x1")
        if x1_ran and not (RES / "x1" / "analysis.json").exists():
            raise SystemExit("X1 was run but results/x1/analysis.json is missing (X8-Y needs it)")
        if x1_ran:
            x1 = json.loads((RES / "x1" / "analysis.json").read_text(encoding="utf-8"))
    res = analyse(d, summ["meta"]["c_star"], summ["meta"]["c_star_cifar10"], cfg, c10, x1, study.name,
                  cifar10_logit95(cfg))
    if study.full_test_clean:
        res["full_test_clean_acc_pt"] = summ.get("full_test_clean_acc_pt")
    res["meta"] = {**summ["meta"], "analysis_config": cfg}
    PV.atomic_write_json(RES / study.name / "analysis.json", res)
    for nm in ("arch", "rec", "int", "int_logit"):
        r = res["primary"][nm]
        print(nm, round(r["theta"], 3), [round(x, 3) for x in r["ci"]], r["label"])
