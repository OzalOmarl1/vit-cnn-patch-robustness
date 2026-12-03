σ = 2.85 puan (V-A seed 1–3, c* = 4, attack-val; df = 2). S = 5.

**σ belirsizliği (DV11):** σ yalnızca **tek hücreden (V-A)** ve 3 seed'den (df = 2) tahmin edildi; tüm hücrelerde eşit σ varsayılır. σ için %95 χ² aralığı ≈ [1.48, 17.92] puan; yani tespit edilebilir etkiler aşağıdaki değerlerin yaklaşık 0.5 ile 6.3 katı olabilir (MDE80 aralık sütunu).

**Önemli:** σ'nın nokta tahminiyle bile, θ̂ = 0 olan en iyi durumda, doğrulayıcı ailede (H1–H3) δ = 3'te EŞDEĞER etiketi **ulaşılamaz**. Yani H1–H3 için olası etiketler pratikte ETKİ / ETKİ VAR, KÜÇÜK / SONUÇSUZ'dur.

| Aile | Karşıtlık | GA % | GA yarı genişliği (puan) | MDE80 (puan) | MDE80, σ'nın %95 aralığında (puan) | Eşdeğerlik (δ = 3) ulaşılabilir mi |
|---|---|---|---|---|---|---|
| confirmatory H1-H3 (Bonferroni, 3) | main effect (H1 arch, H2 recipe) | 98.33 | 3.41 | 4.51 | 2.35 – 28.35 | hayır |
| confirmatory H1-H3 (Bonferroni, 3) | interaction (H3) | 98.33 | 6.82 | 9.02 | 4.7 – 56.7 | hayır |
| secondary H4 (95%) | CutMix contrast (H4, Delta_cm) | 95.0 | 2.7 | 3.81 | 1.98 – 23.92 | evet |

Planlama ifadesi, sonuç değil (`scripts/phase2_appendix_b.py`). Görüntü varyansı dahil değil; gerçek tespit edilebilir etkiler daha büyüktür. Değerler yuvarlanmamış planlama katsayılarıyla hesaplandı (`power_table.rows_raw`).
