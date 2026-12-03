"""Appendix B of the preregistration (prereg 4.4, 4.5, 5.4): copy the rule outputs of
Phase 2 into results/attack_calibration.json and turn the planning table (in sigma
units) into detectable effects in ASR points with the measured sigma.

Inputs : results/phase2/phase2_report.json (written by scripts/phase2.py; read-only)
Outputs: results/attack_calibration.json, results/planning/detectable_effects.{json,md}

Every value is copied from the report or computed by the formulas of
scripts/power_table.py; nothing is typed by hand. The detectable effects are a
planning statement (prereg 5.4: "Appendix B does not change hypotheses, thresholds
or analyses"); they ignore image-sampling variance, so real detectable effects are larger.

Usage: python scripts/phase2_appendix_b.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import power_table as PT  # noqa: E402
from vitcnn.provenance import atomic_write_json  # noqa: E402

RES = ROOT / "results"
S_MAIN = 5          # budget lock (DV13), kept by DV25


def calibration(rep: dict) -> dict:
    g = rep["gates"]
    return {
        "source": "results/phase2/phase2_report.json",
        "alpha": rep["alpha"]["selected"], "K": rep["K"]["selected"], "R": rep["R"]["selected"],
        "c_star": rep["selection"]["c_star"], "c_4": rep["selection"]["c_4"],
        "sigma_va_seeds_1_3": rep["sigma"]["va_asr_seeds_1_3"], "sigma_sd": rep["sigma"]["sd"],
        "sigma_df": rep["sigma"]["df"],
        "gates_pass": {k: g[k] for k in ("G1_pass", "G2_pass", "G6_pass", "all_pass")}
        | {"G3_pass": g["G3"]["pass"], "G4_pass": g["G4"]["pass"], "G5_pass": g["G5"]["pass"],
           "attack_errors_after_retry": g["attack_errors_after_retry"]},
    }


def sigma_ci95(sd: float, df: int) -> tuple[float, float]:
    """95% chi-square interval for a normal SD (DV11; audit finding 4). Closed form for
    df = 2, where chi2 is exponential: ppf(p) = -2 ln(1 - p)."""
    if df != 2:
        raise NotImplementedError("closed form only for df = 2")
    q_lo, q_hi = -2 * math.log(1 - 0.025), -2 * math.log(1 - 0.975)
    return sd * math.sqrt(df / q_hi), sd * math.sqrt(df / q_lo)


def detectable(sigma: float) -> list[dict]:
    """Planning rows times sigma, from UNROUNDED planning values (audit finding 4)."""
    out = []
    for r in PT.rows_raw():
        if r["seeds_per_cell"] != S_MAIN:
            continue
        out.append({"family": r["family"], "contrast": r["contrast"], "ci_level_pct": r["ci_level_pct"],
                    "seeds_per_cell": r["seeds_per_cell"],
                    "ci_halfwidth_pt": round(r["ci_halfwidth_in_sigma"] * sigma, 2),
                    "mde80_pt": round(r["mde80_in_sigma"] * sigma, 2),
                    "equivalence_reachable_at_delta3": bool(sigma <= r["max_sigma_for_equivalence_at_delta3"]),
                    "max_sigma_for_equivalence_at_delta3": round(r["max_sigma_for_equivalence_at_delta3"], 2)})
    return out


def appendix_b_doc(cal: dict, effects_md: str) -> str:
    """docs/prereg_appendix_B.tr.md (GENERATED; prereg 4.4, 4.5, 5.4 'Ek B')."""
    g = cal["gates_pass"]
    ok = lambda v: "geçti" if v else "BAŞARISIZ"  # noqa: E731
    return "\n".join([
        "# Ön kayıt Ek B — Faz 2 kural çıktıları (OTOMATİK ÜRETİLDİ)",
        "",
        "Bu dosya `scripts/phase2_appendix_b.py` tarafından `results/phase2/phase2_report.json` dosyasından "
        "üretilir; elle düzenlenmez. Dondurulmuş `docs/preregistration.tr.md` (etiket `prereg-v1`) değiştirilmez; "
        "Ek B bu ayrı dosyadır. Değerler kuralların (4.4, 4.5, 5.4; DV25) çıktısıdır.",
        "",
        "**Sıra notu (Faz 2 denetimi bulgu 5):** değerler `results/attack_calibration.json` ve "
        "`results/planning/detectable_effects.*` olarak Faz 3'ten önce commit'lendi (9e40670); bu belge Faz 3 "
        "başladıktan sonra yazıldı. Ön kayıt 4.4 Ek B'nin Faz 3'ten önce eklenmesini ister.",
        "",
        "## Saldırı kalibrasyonu ve yapılandırmalar",
        "",
        "| Öğe | Değer | Kural |",
        "|---|---|---|",
        f"| α | {cal['alpha']} | 4.4 adım 1 |",
        f"| K | {cal['K']} | 4.4 adım 2 (geri dönüş değeri) |",
        f"| R | {cal['R']} | 4.4 adım 3, DV25 R dizisi {{1, 3}} (geri dönüş değeri) |",
        f"| c* | {cal['c_star']} | 4.5 |",
        f"| c_4 | {cal['c_4']} | 4.5 |",
        "",
        "## Kapılar",
        "",
        f"G1 {ok(g['G1_pass'])}; G2 {ok(g['G2_pass'])}; G3 {ok(g['G3_pass'])}; G4 {ok(g['G4_pass'])}; "
        f"G5 {ok(g['G5_pass'])}; G6 {ok(g['G6_pass'])}; tekrar denemeden sonra saldırı hatası "
        f"{g['attack_errors_after_retry']}. Başarısız kapılar için: `docs/phase2_stop_checklist.tr.md`, DV27.",
        "",
        "## σ ve tespit edilebilir etkiler (5.4)",
        "",
        effects_md.rstrip("\n"),
        "",
    ])


def main() -> int:
    rep = json.loads((RES / "phase2" / "phase2_report.json").read_text(encoding="utf-8"))
    cal = calibration(rep)
    atomic_write_json(RES / "attack_calibration.json", cal)
    rows = detectable(cal["sigma_sd"])
    lo, hi = sigma_ci95(cal["sigma_sd"], cal["sigma_df"])
    rows_lo, rows_hi = detectable(lo), detectable(hi)
    for r, a, b in zip(rows, rows_lo, rows_hi):
        r["mde80_pt_at_sigma_ci95"] = [a["mde80_pt"], b["mde80_pt"]]
    eq_none = [r["contrast"] for r in rows if r["family"].startswith("confirmatory")
               and not r["equivalence_reachable_at_delta3"]]
    atomic_write_json(RES / "planning" / "detectable_effects.json",
                      {"note": "planning statement, not a result; image variance ignored (prereg 5.4)",
                       "sigma_sd_pt": cal["sigma_sd"], "sigma_ci95_pt": [lo, hi],
                       "sigma_source": "V-A seeds 1-3 only; equal sigma assumed in all cells (DV11)",
                       "confirmatory_equivalence_unreachable": eq_none, "S": S_MAIN, "rows": rows})
    lines = [f"σ = {cal['sigma_sd']:.2f} puan (V-A seed 1–3, c* = {cal['c_star']}, attack-val; df = {cal['sigma_df']}). "
             f"S = {S_MAIN}.", "",
             f"**σ belirsizliği (DV11):** σ yalnızca **tek hücreden (V-A)** ve 3 seed'den (df = {cal['sigma_df']}) "
             f"tahmin edildi; tüm hücrelerde eşit σ varsayılır. σ için %95 χ² aralığı ≈ [{lo:.2f}, {hi:.2f}] puan; "
             "yani tespit edilebilir etkiler aşağıdaki değerlerin yaklaşık "
             f"{lo / cal['sigma_sd']:.1f} ile {hi / cal['sigma_sd']:.1f} katı olabilir (MDE80 aralık sütunu).", ""]
    if eq_none:
        lines += ["**Önemli:** σ'nın nokta tahminiyle bile, θ̂ = 0 olan en iyi durumda, doğrulayıcı ailede "
                  "(H1–H3) δ = 3'te EŞDEĞER etiketi **ulaşılamaz**. Yani H1–H3 için olası etiketler pratikte "
                  "ETKİ / ETKİ VAR, KÜÇÜK / SONUÇSUZ'dur.", ""]
    lines += [
             "| Aile | Karşıtlık | GA % | GA yarı genişliği (puan) | MDE80 (puan) | MDE80, σ'nın %95 aralığında (puan) | Eşdeğerlik (δ = 3) ulaşılabilir mi |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        a, b = r["mde80_pt_at_sigma_ci95"]
        lines.append(f"| {r['family']} | {r['contrast']} | {r['ci_level_pct']} | {r['ci_halfwidth_pt']} | "
                     f"{r['mde80_pt']} | {a} – {b} | {'evet' if r['equivalence_reachable_at_delta3'] else 'hayır'} |")
    lines += ["", "Planlama ifadesi, sonuç değil (`scripts/phase2_appendix_b.py`). Görüntü varyansı dahil değil; "
              "gerçek tespit edilebilir etkiler daha büyüktür. Değerler yuvarlanmamış planlama katsayılarıyla "
              "hesaplandı (`power_table.rows_raw`)."]
    text = "\n".join(lines) + "\n"
    (RES / "planning" / "detectable_effects.md").write_text(text, encoding="utf-8", newline="\n")
    (ROOT / "docs" / "prereg_appendix_B.tr.md").write_text(appendix_b_doc(cal, text), encoding="utf-8", newline="\n")
    print(json.dumps(cal, indent=1, ensure_ascii=False))
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
