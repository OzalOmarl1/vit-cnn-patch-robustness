# Reproduction / Yeniden üretme

English first, Turkish summary at the end. Commands are for Windows PowerShell from the repository root; on
Linux/macOS replace `.venv\Scripts\python.exe` with `.venv/bin/python` and `\` with `/`.

## 0. Two levels of reproduction

1. **Rebuild every table, figure and PDF from the committed result files** (CPU only, a few minutes):
   `.venv\Scripts\python.exe -X utf8 scripts\build_papers.py --lang both`. This needs the Python environment and a LaTeX
   installation (we used MiKTeX: pdflatex + bibtex). No data, no GPU.
2. **Re-run the experiments from scratch** (days of GPU time; sections 2–5). The orchestrators check the frozen
   code hashes (git tags below) and **fail closed** when their output artefacts already exist, so a from-scratch
   run needs a fresh clone *without* `results/` artefacts of that phase, at the tagged commit.

**Expected durations.** Measured on one laptop GPU (NVIDIA RTX 4050, 6 GB, Windows 11). The per-phase wall-time
upper bounds are in `results/compute_cumulative.json` (`compute_log_by_phase_h` for training phases,
`telemetry_by_phase` for attack phases) and per run in `results/compute_log.csv`. They include pauses for
throttling; they are not given here by hand.

## 1. Environment

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-torch.txt --index-url https://download.pytorch.org/whl/cu132
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest -q tests
```

Exact installed versions: `results/env/pip_freeze.txt`. SVHN `.mat` conversion uses a separate tools
environment `.venv-tools` with scipy (`docs/licenses.md`, appendix); do not install extra packages into `.venv`,
because the code freeze fingerprints the installed packages. On an exFAT drive, git needs a process-scoped
`safe.directory` (`docs/git_on_exfat.md`, `scripts/git_env.ps1`).

Runtime settings used for the GPU phases (thread and duty settings; mode history in `docs/deviations.md` DV22,
thread check in `scripts/check_thread_invariance.py`):
`$env:VITCNN_DUTY='1'; $env:OMP_NUM_THREADS='1'; $env:MKL_NUM_THREADS='1'`.

## 2. Phase 0–1: data, seeds, budget, LR pilots (tag `train-freeze-v1` and DV19–DV21 tags)

```
.venv\Scripts\python.exe -X utf8 scripts\phase0_data.py          # CIFAR-10 download + MD5, splits
.venv\Scripts\python.exe -X utf8 scripts\phase0_seeds_arch.py    # seeds, parameter matching
.venv\Scripts\python.exe -X utf8 scripts\phase0_budget.py        # timing
.venv\Scripts\python.exe -X utf8 scripts\phase0_budget_lock.py   # locks E, S, T_max (configs/budget_lock.json)
.venv\Scripts\python.exe -X utf8 scripts\phase1.py               # LR pilots, determinism gate
.venv\Scripts\python.exe -X utf8 scripts\phase1_report.py
```

## 3. Phase 2: attack calibration and gates on attack-val (tag `attack-freeze-v1`, `phase2-done-v1`)

```
.venv\Scripts\python.exe -X utf8 scripts\phase2.py --deviation DV25 --compatible
.venv\Scripts\python.exe -X utf8 scripts\phase2_xr.py
.venv\Scripts\python.exe -X utf8 scripts\phase2_g3_sensitivity.py
```

## 4. Phase 3–4: full training and confirmatory evaluation (tags `train-freeze-phase3-DV27`, `eval-freeze-phase4-DV27`)

```
.venv\Scripts\python.exe -X utf8 scripts\phase3.py --deviation DV27
.venv\Scripts\python.exe -X utf8 scripts\phase3_report.py
.venv\Scripts\python.exe -X utf8 scripts\phase4.py --phase4 --deviation DV27      # opens the test set (logged)
.venv\Scripts\python.exe -X utf8 scripts\phase4_analysis.py                       # confirmatory analysis
.venv\Scripts\python.exe -X utf8 scripts\phase4_report_layer.py
.venv\Scripts\python.exe -X utf8 scripts\phase4_sg3b.py --phase4 --deviation DV27 # 2R sensitivity (DV27 c)
.venv\Scripts\python.exe -X utf8 scripts\phase2_xalpha.py                         # step-size check, s4a
.venv\Scripts\python.exe -X utf8 scripts\phase2_xalpha.py --config s4o            # step-size check, s4o (DV32 a)
.venv\Scripts\python.exe -X utf8 scripts\phase4_fulltest_clean.py --phase4        # full-test clean accuracy
.venv\Scripts\python.exe -X utf8 scripts\x0_x3_analysis.py                        # exploratory, no training
```

Every script that reads test images refuses to run before its preconditions are committed; every test access is
appended to `results/test_access_log.jsonl`.

## 5. Exploratory replications X1 (CIFAR-100) and X8 (SVHN) (tag `x-freeze-v1`)

The order is fixed by addendum v2 (X8-S) and enforced in code: X8 runs after X1 at every step, and X1 step n ≥ 6
waits for X8 step n−1.

```
.venv\Scripts\python.exe -X utf8 scripts\x_budget.py
.venv\Scripts\python.exe -X utf8 scripts\x_freeze.py
.venv\Scripts\python.exe -X utf8 scripts\x1_setup_data.py
.venv\Scripts\python.exe -X utf8 scripts\x1.py                       # X1 step 5: LR pilots + training
.venv-tools\Scripts\python.exe -X utf8 scripts\x8_convert_svhn.py    # X8 step 5: SVHN download/convert
.venv\Scripts\python.exe -X utf8 scripts\x8_make_test_subset.py
.venv\Scripts\python.exe -X utf8 scripts\x8.py                       # X8 step 5: LR pilots + training
.venv\Scripts\python.exe -X utf8 scripts\x1_attackval.py             # X1 step 6
.venv\Scripts\python.exe -X utf8 scripts\x8_attackval.py             # X8 step 6
.venv\Scripts\python.exe -X utf8 scripts\x1_eval_test.py --x1-test   # X1 step 7
.venv\Scripts\python.exe -X utf8 scripts\x1_analysis.py
.venv\Scripts\python.exe -X utf8 scripts\x8_eval_test.py --x8-test   # X8 step 7
.venv\Scripts\python.exe -X utf8 scripts\x8_analysis.py
.venv\Scripts\python.exe -X utf8 scripts\x_holm.py
```

## 6. Reporting

```
.venv\Scripts\python.exe -X utf8 scripts\compute_cumulative.py
.venv\Scripts\python.exe -X utf8 scripts\make_model_cards.py
.venv\Scripts\python.exe -X utf8 scripts\verify_refs.py              # needs internet
.venv\Scripts\python.exe -X utf8 scripts\build_papers.py --lang both  # manuscripts EN/TR (--lang slides: slides)
```

Long runs resume: training continues from `last.pt`, attacks from the per-unit `.npz` cache. A resumed run in the
default (non-deterministic) mode is not bitwise identical to an uninterrupted one (see the Limitations of the
paper and DV34 f).

---

## Türkçe özet

- **İki düzey:** (1) Tablo, şekil ve PDF'leri kayıtlı sonuçlardan yeniden üretmek yalnızca işlemci ve LaTeX ister:
  `scripts\build_papers.py`. (2) Deneyleri baştan koşmak günlerce GPU ister; orkestratörler dondurulmuş kod
  hash'lerini kontrol eder ve çıktıları zaten varsa çalışmayı reddeder. Bu yüzden ilgili fazın sonuçları olmayan
  temiz bir kopya ve etiketli commit gerekir.
- **Süreler:** tek bir dizüstü GPU'da (RTX 4050, 6 GB) ölçüldü; faz başına üst sınırlar
  `results/compute_cumulative.json`, koşu başına süreler `results/compute_log.csv` içindedir. Burada elle sayı
  yazılmaz.
- **Sıra:** Faz 0–1 → Faz 2 → Faz 3–4 → X1/X8 (ek v2 X8-S sırası, kodla zorlanır) → raporlama. Komutlar yukarıdaki
  bölümlerdedir. Test görüntülerini okuyan her betik ön koşulları commit'lenmeden çalışmaz ve her erişim
  `results/test_access_log.jsonl` dosyasına yazılır.
