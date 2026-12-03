| Aile | GA % | Seed/hücre | df | t | Karşıtlık | GA yarı genişliği (σ) | MDE80 (σ) | Eşdeğerlik için en büyük σ (δ=3) |
|---|---|---|---|---|---|---|---|---|
| confirmatory H1-H3 (Bonferroni, 3) | 98.33 | 3 | 8.0 | 3.016 | main effect (H1 arch, H2 recipe) | 1.74 | 2.25 | 1.72 |
| confirmatory H1-H3 (Bonferroni, 3) | 98.33 | 3 | 8.0 | 3.016 | interaction (H3) | 3.48 | 4.51 | 0.86 |
| confirmatory H1-H3 (Bonferroni, 3) | 98.33 | 5 | 16.0 | 2.673 | main effect (H1 arch, H2 recipe) | 1.2 | 1.58 | 2.51 |
| confirmatory H1-H3 (Bonferroni, 3) | 98.33 | 5 | 16.0 | 2.673 | interaction (H3) | 2.39 | 3.16 | 1.25 |
| secondary H4 (95%) | 95.0 | 3 | 8.0 | 2.306 | CutMix contrast (H4, Delta_cm) | 1.33 | 1.84 | 2.25 |
| secondary H4 (95%) | 95.0 | 5 | 16.0 | 2.12 | CutMix contrast (H4, Delta_cm) | 0.95 | 1.33 | 3.16 |
| secondary H4 (95%) | 95.0 | 5/5/3/3 | 8.7 | 2.275 | CutMix contrast (H4, Delta_cm), fallback (1) | 1.17 | 1.63 | 2.55 |

Planlama tablosu, sonuç değil (`scripts/power_table.py`). Görüntü varyansı dahil değil. Son sütun θ̂ = 0 olan en iyi durumu varsayar: eşdeğerlik için gerekli koşuldur, yeterli değildir. H5 model içi eşleştirilmiş farklar kullandığı için tabloda yok. Son satır: bütçe geri çekilme adımı (1), R-Bm ve V-Bm için S = 3.
