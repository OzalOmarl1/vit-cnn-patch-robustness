# ViT Gerçekten CNN'lerden Daha mı Dayanıklı? Adversarial Yamalar Üzerine Eğitim Tarifi Kontrollü Bir Çalışma

[![Kod lisansı: MIT](https://img.shields.io/badge/kod-MIT-blue.svg)](LICENSE)
[![Kayıt lisansı: CC BY 4.0](https://img.shields.io/badge/kay%C4%B1tlar-CC%20BY%204.0-lightgrey.svg)](#lisans)
[![Ön kayıtlı](https://img.shields.io/badge/%C3%B6n%20kay%C4%B1t-var-success.svg)](docs/preregistration.tr.md)

Ön kayıtlı 2×2 faktöriyel bir çalışma: **mimari** (ResNet-18 ile parametre sayısı eşlenmiş bir ViT) ve **eğitim
tarifi** (CNN tarzı A, ViT tarzı B) beyaz kutu dijital adversarial yamalara karşı dayanıklılıkta birbirinden
ayrılır. Ana çalışma CIFAR-10'da, hücre başına 5 model; CIFAR-100 ve SVHN'de keşifsel tekrarlar. Yalnızca
savunma amaçlı değerlendirme. English: [README.md](README.md)

![Doğrulayıcı karşıtlıklar](figures/fig_contrasts.png)

## Ana sonuç: ön kayıtlı doğrulayıcı testler (CIFAR-10)

| Hipotez | Karşıtlık | Tahmin [GA] (puan) | Etiket |
|---|---|---|---|
| H1 | Mimari (aynı tarifte ViT − ResNet) | 22.2 [17.9, 26.4] | EFFECT (+) |
| H2 | Tarif (B − A) | −26.9 [−30.6, −23.1] | SUPPORTED |
| H3 | Etkileşim | −7.0 [−14.2, 0.3] | INCONCLUSIVE |

Tarif eşlenince ViT daha kırılgandır; CIFAR-10'da tarif etkisi mimari etkisinden büyüktür. Tarifler eşlenmezse
yön tersine döner. SVHN'de B tarifinde mimari farkı saptanamadı: 4.4 [−4.3, 13.2]
puan. Ayrıntılar, sapmalar ve denetimler: makale, `docs/`, `results/audits/`. Sayılar `results/` dosyalarından
`scripts/build_release.py` ile üretilir.

## Kurulum ve yeniden üretme

Kurulum adımları [README.md](README.md) içinde; faz faz komutlar ve ölçülen süreler [reproduce.md](reproduce.md)
içinde.

## Lisans

Kod: MIT (`LICENSE`). Belgeler, ayarlar ve sonuç kayıtları: CC BY 4.0. Veri kümeleri kendi koşullarına tabidir
(`docs/licenses.md`; SVHN yalnızca ticari olmayan kullanım).

## Atıf

Makale değerlendirme aşamasındadır; atıf bilgisi yayından sonra eklenecek (`CITATION.cff`).
