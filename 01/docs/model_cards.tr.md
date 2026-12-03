# Model kartları

Bu dosya `scripts/make_model_cards.py` tarafından kayıtlı sonuç dosyalarından üretilir; elle düzenlenmez. Şablon: Mitchell ve ark. (2019), `mitchell2019modelcards` (doğrulama: `docs/refs_check.md`). Eğitilmiş ağırlıklar yayımlanmaz (`docs/ethics_statement.md`); kartlar, SHA256 özetleri yayımlanan modelleri tanımlar.

## Tüm modeller için ortak bilgiler

**Amaçlanan kullanım.** Yalnızca araştırma: CIFAR ölçeğinde mimari ve eğitim tarifinin dijital, beyaz kutu yama saldırılarına karşı dayanıklılığa etkisini ölçen ön kayıtlı bir çalışmanın değerlendirme nesneleri. Savunma amaçlı.

**Kapsam dışı kullanım.** Herhangi bir üründe veya güvenlik açısından kritik bir sistemde konuşlandırma; fiziksel dünya yama tasarımı; gerçek sistemleri hedefleme. Modeller 32×32 görüntülerde sıfırdan eğitilmiştir ve genel amaçlı sınıflandırıcı değildir.

**Veri.** Kamuya açık araştırma veri kümeleri (CIFAR-10, CIFAR-100, SVHN); lisans ve koşullar `docs/licenses.md`. Kişisel veri yok. Eğitim bölünmesi tüm seed'ler için sabittir; test görüntüleri yalnızca değerlendirme fazında, kayıtlı tek bir fonksiyonla okunmuştur.

**Ölçüler.** Temiz doğruluk (val-clean, tam test kümesi ve değerlendirme alt kümesi) ve birincil yapılandırmada saldırı başarı oranı (ASR): saldırıdan önce doğru sınıflanan görüntülerin saldırı sonrası yanlış sınıflanan payı, iki kaybın en iyisi.

**Uyarılar.** ASR değerleri daha güçlü bir saldırgan için alt sınırdır (G3 kapısı ve adım boyu analizi). ViT hücrelerinin temiz doğruluğu daha düşüktür; karşılaştırmalar temiz doğruluk bayrağı taşır. Sonuçlar bu iki somut modelin ötesine genellenemeyebilir.

## CIFAR-10 (ön kayıtlı ana çalışma)

### Hücre R-A

- Mimari: ResNet-18 (CIFAR varyantı) (11.173.962 parametre)
- Tarif A: SGD, temel LR 0,1, batch 128, weight decay 0,0005, warmup 0 epok, RandAugment yok, karıştırma yok, etiket yumuşatma 0
- LR çarpanı: 1,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `phase1/train/R-A/s1` | 4215465689 | done | 95,14 | 94,88 | 94,8 | 41,0 | 1,27 | `5dc81f3739b0290f` |
| `phase3/train/R-A/s2` | 3452594396 | done | 95,23 | 95,43 | 95,2 | 45,9 | 1,10 | `0b30f46360000ba5` |
| `phase3/train/R-A/s3` | 2613140107 | done | 95,11 | 95,29 | 95,3 | 45,3 | 1,18 | `d929372742ed8778` |
| `phase3/train/R-A/s4` | 492146766 | done | 94,97 | 95,26 | 94,4 | 38,9 | 1,11 | `30ed768aa9ab6742` |
| `phase3/train/R-A/s5` | 1318798429 | done | 95,20 | 95,01 | 94,5 | 43,9 | 1,10 | `172c9a9111595902` |

### Hücre R-B

- Mimari: ResNet-18 (CIFAR varyantı) (11.173.962 parametre)
- Tarif B: AdamW, temel LR 0,0005, batch 512, weight decay 0,05, warmup 5 epok, RandAugment var, karıştırma mixup α=0,8 / CutMix α=1,0 (p=0,5), etiket yumuşatma 0,1
- LR çarpanı: 4,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `phase1/train/R-B/s1` | 2987721347 | done | 95,26 | 95,51 | 95,7 | 18,3 | 2,65 | `5297eb3ebbf4fce8` |
| `phase3/train/R-B/s2` | 4159676837 | done | 95,83 | 95,73 | 95,2 | 19,4 | 1,92 | `de46e6e1f051a1e7` |
| `phase3/train/R-B/s3` | 3905872843 | done | 95,57 | 95,93 | 96,8 | 21,6 | 2,16 | `2f0cd2d05ba8a12a` |
| `phase3/train/R-B/s4` | 925954752 | done | 95,46 | 95,89 | 96,8 | 20,6 | 2,06 | `876dad31f719da24` |
| `phase3/train/R-B/s5` | 1402231661 | done | 95,34 | 95,41 | 95,4 | 18,2 | 1,98 | `f80cccffdde3937a` |

### Hücre V-A

- Mimari: ViT, derinlik 9, genişlik 320, 4×4 yama (11.137.290 parametre)
- Tarif A: SGD, temel LR 0,1, batch 128, weight decay 0,0005, warmup 0 epok, RandAugment yok, karıştırma yok, etiket yumuşatma 0
- LR çarpanı: 0,25; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `phase1/train/V-A/s1` | 2758408019 | done | 79,54 | 79,23 | 79,8 | 73,1 | 1,76 | `8bc590ac835267a7` |
| `phase1/train/V-A/s2` | 3778974006 | done | 80,29 | 81,14 | 80,2 | 68,8 | 1,62 | `93654bcfcdd0e990` |
| `phase1/train/V-A/s3` | 1177194908 | done | 79,60 | 79,68 | 80,6 | 65,5 | 1,62 | `243f2cdaa0bf41ce` |
| `phase3/train/V-A/s4` | 3420176828 | done | 80,51 | 81,21 | 82,4 | 67,5 | 1,60 | `616be3c89c484dd5` |
| `phase3/train/V-A/s5` | 3697211550 | done | 78,63 | 79,97 | 81,1 | 68,4 | 1,63 | `11ef2ef03e6d8834` |

### Hücre V-B

- Mimari: ViT, derinlik 9, genişlik 320, 4×4 yama (11.137.290 parametre)
- Tarif B: AdamW, temel LR 0,0005, batch 512, weight decay 0,05, warmup 5 epok, RandAugment var, karıştırma mixup α=0,8 / CutMix α=1,0 (p=0,5), etiket yumuşatma 0,1
- LR çarpanı: 1,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `phase1/train/V-B/s1` | 531804792 | done | 88,03 | 89,23 | 89,9 | 38,5 | 3,16 | `aeef025dc796fe7a` |
| `phase3/train/V-B/s2` | 3178624465 | done | 88,34 | 89,24 | 89,3 | 39,3 | 2,68 | `233bc692e96e698e` |
| `phase3/train/V-B/s3` | 4174310738 | done | 88,60 | 89,55 | 91,0 | 38,5 | 2,87 | `6b79722615eb2a33` |
| `phase3/train/V-B/s4` | 2713878246 | done | 89,03 | 89,22 | 89,3 | 36,3 | 2,63 | `4a41ca71656c23c6` |
| `phase3/train/V-B/s5` | 2008792601 | done | 88,77 | 89,54 | 90,3 | 38,9 | 2,67 | `fd5a129489f4d41f` |

### Hücre R-Bm

- Mimari: ResNet-18 (CIFAR varyantı) (11.173.962 parametre)
- Tarif Bm: AdamW, temel LR 0,0005, batch 512, weight decay 0,05, warmup 5 epok, RandAugment var, karıştırma mixup α=0,8 (p=1,0), etiket yumuşatma 0,1
- LR çarpanı: 4,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `phase1/train/R-Bm/s1` | 3430887818 | done | 95,43 | 95,43 | 95,2 | 23,4 | 2,01 | `e8a963514b70d5eb` |
| `phase3/train/R-Bm/s2` | 2033811964 | done | 95,29 | 95,71 | 95,9 | 21,4 | 1,96 | `759080de31d1ee9a` |
| `phase3/train/R-Bm/s3` | 1797902074 | done | 95,51 | 95,91 | 96,2 | 22,2 | 1,95 | `a12f9e4d6ff23140` |
| `phase3/train/R-Bm/s4` | 533956563 | done | 95,66 | 95,55 | 96,0 | 22,7 | 1,93 | `8444ba54ae7cb551` |
| `phase3/train/R-Bm/s5` | 2269831048 | done | 95,43 | 95,58 | 95,6 | 22,3 | 1,93 | `26a8b4bec4df753e` |

### Hücre V-Bm

- Mimari: ViT, derinlik 9, genişlik 320, 4×4 yama (11.137.290 parametre)
- Tarif Bm: AdamW, temel LR 0,0005, batch 512, weight decay 0,05, warmup 5 epok, RandAugment var, karıştırma mixup α=0,8 (p=1,0), etiket yumuşatma 0,1
- LR çarpanı: 1,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `phase1/train/V-Bm/s1` | 831050429 | done | 89,40 | 90,40 | 90,7 | 49,3 | 2,65 | `d291162d5d19c34e` |
| `phase3/train/V-Bm/s2` | 3919687891 | done | 89,23 | 89,56 | 89,1 | 55,0 | 2,67 | `f417566e2f96b5fd` |
| `phase3/train/V-Bm/s3` | 4280717252 | done | 89,00 | 89,73 | 90,5 | 56,7 | 2,65 | `69ba30fba343aed2` |
| `phase3/train/V-Bm/s4` | 927472293 | done | 89,77 | 89,59 | 90,6 | 57,4 | 2,64 | `9d20ced2dfdfc2d4` |
| `phase3/train/V-Bm/s5` | 545613155 | done | 89,14 | 90,02 | 90,6 | 52,3 | 2,63 | `9666f27c1557d999` |

### Hücre V-A-long

- Mimari: ViT, derinlik 9, genişlik 320, 4×4 yama (11.137.290 parametre)
- Tarif A: SGD, temel LR 0,1, batch 128, weight decay 0,0005, warmup 0 epok, RandAugment yok, karıştırma yok, etiket yumuşatma 0
- LR çarpanı: 0,25; Epok: 400

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `phase3/train/V-A-long/s1` | 3343218242 | done | 80,63 | 80,77 | 82,1 | 70,2 | 3,17 | `ab7ef5bb2427f36b` |
| `phase3/train/V-A-long/s2` | 4026249209 | done | 79,94 | 79,66 | 81,5 | 63,8 | 3,18 | `811647e3f563af77` |
| `phase3/train/V-A-long/s3` | 3170511650 | done | 79,74 | 80,43 | 81,7 | 71,0 | 3,18 | `3775a5a7409df206` |

## CIFAR-100 (X1, keşifsel tekrar)

Test ölçüleri bu çalışmanın analiz dosyasındadır (`results/x1/analysis.json`); kartlarda yalnızca eğitim tarafı gösterilir.

### Hücre R-A

- Mimari: ResNet-18 (CIFAR varyantı)
- Tarif A: SGD, temel LR 0,1, batch 128, weight decay 0,0005, warmup 0 epok, RandAugment yok, karıştırma yok, etiket yumuşatma 0
- LR çarpanı: 1,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `x1/train/R-A/s1` | 637779694 | done | 77,77 | -- | -- | -- | 1,08 | `d3025b6d17c4a560` |
| `x1/train/R-A/s2` | 985095618 | done | 78,17 | -- | -- | -- | 1,10 | `242aaf38763bd16a` |
| `x1/train/R-A/s3` | 1768181845 | done | 78,06 | -- | -- | -- | 1,08 | `efd634627fa2ba3b` |

### Hücre R-B

- Mimari: ResNet-18 (CIFAR varyantı)
- Tarif B: AdamW, temel LR 0,0005, batch 512, weight decay 0,05, warmup 5 epok, RandAugment var, karıştırma mixup α=0,8 / CutMix α=1,0 (p=0,5), etiket yumuşatma 0,1
- LR çarpanı: 1,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `x1/train/R-B/s1` | 4136226910 | done | 77,43 | -- | -- | -- | 1,85 | `8842c00899281904` |
| `x1/train/R-B/s2` | 1595894305 | done | 77,54 | -- | -- | -- | 1,94 | `35ed3bc279ac51e8` |
| `x1/train/R-B/s3` | 2791364906 | done | 77,40 | -- | -- | -- | 1,84 | `b5dc05e9553c2c41` |

### Hücre V-A

- Mimari: ViT, derinlik 9, genişlik 320, 4×4 yama
- Tarif A: SGD, temel LR 0,1, batch 128, weight decay 0,0005, warmup 0 epok, RandAugment yok, karıştırma yok, etiket yumuşatma 0
- LR çarpanı: 0,25; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `x1/train/V-A/s1` | 4132863404 | done | 51,11 | -- | -- | -- | 1,58 | `f9227fdeab4eff98` |
| `x1/train/V-A/s2` | 1127666490 | done | 52,29 | -- | -- | -- | 1,57 | `ba2c3a2306589a86` |
| `x1/train/V-A/s3` | 2628899183 | done | 50,29 | -- | -- | -- | 1,57 | `dbf90d75e151cc02` |

### Hücre V-B

- Mimari: ViT, derinlik 9, genişlik 320, 4×4 yama
- Tarif B: AdamW, temel LR 0,0005, batch 512, weight decay 0,05, warmup 5 epok, RandAugment var, karıştırma mixup α=0,8 / CutMix α=1,0 (p=0,5), etiket yumuşatma 0,1
- LR çarpanı: 1,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `x1/train/V-B/s1` | 3293620781 | done | 68,94 | -- | -- | -- | 2,60 | `04a206bab6d74457` |
| `x1/train/V-B/s2` | 3092795851 | done | 67,77 | -- | -- | -- | 2,54 | `2cc7aef76869f8ed` |
| `x1/train/V-B/s3` | 3714277910 | done | 67,89 | -- | -- | -- | 2,72 | `3e081f92b69bf8f6` |

## SVHN (X8, keşifsel tekrar)

Test ölçüleri bu çalışmanın analiz dosyasındadır (`results/x8/analysis.json`); kartlarda yalnızca eğitim tarafı gösterilir.

### Hücre R-A

- Mimari: ResNet-18 (CIFAR varyantı) (11.173.962 parametre)
- Tarif A: SGD, temel LR 0,1, batch 128, weight decay 0,0005, warmup 0 epok, RandAugment yok, karıştırma yok, etiket yumuşatma 0
- LR çarpanı: 1,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `x8/train/R-A/s1` | 594780448 | done | 95,54 | -- | -- | -- | 1,14 | `427a56b86d80418f` |
| `x8/train/R-A/s2` | 3842400155 | done | 95,60 | -- | -- | -- | 1,12 | `b610ce2e0454053c` |
| `x8/train/R-A/s3` | 1580281348 | done | 95,37 | -- | -- | -- | 1,31 | `9514edb0d3339cf1` |

### Hücre R-B

- Mimari: ResNet-18 (CIFAR varyantı) (11.173.962 parametre)
- Tarif B: AdamW, temel LR 0,0005, batch 512, weight decay 0,05, warmup 5 epok, RandAugment var, karıştırma mixup α=0,8 / CutMix α=1,0 (p=0,5), etiket yumuşatma 0,1
- LR çarpanı: 1,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `x8/train/R-B/s1` | 3726474451 | done | 96,37 | -- | -- | -- | 2,06 | `1b7d4381c0f16edd` |
| `x8/train/R-B/s2` | 2048286986 | done | 96,51 | -- | -- | -- | 1,95 | `ce5b98c0e0b241bb` |
| `x8/train/R-B/s3` | 190832654 | done | 96,83 | -- | -- | -- | 2,33 | `ade99d351a0e3f76` |

### Hücre V-A

- Mimari: ViT, derinlik 9, genişlik 320, 4×4 yama (11.137.290 parametre)
- Tarif A: SGD, temel LR 0,1, batch 128, weight decay 0,0005, warmup 0 epok, RandAugment yok, karıştırma yok, etiket yumuşatma 0
- LR çarpanı: 1,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `x8/train/V-A/s1` | 2579753451 | done | 63,97 | -- | -- | -- | 1,63 | `b80a9f1b93da5c21` |
| `x8/train/V-A/s2` | 165022148 | done | 87,20 | -- | -- | -- | 1,62 | `d547b604ab8c12bf` |
| `x8/train/V-A/s3` | 4286912682 | done | 61,54 | -- | -- | -- | 1,59 | `c4a200a58244fc78` |

### Hücre V-B

- Mimari: ViT, derinlik 9, genişlik 320, 4×4 yama (11.137.290 parametre)
- Tarif B: AdamW, temel LR 0,0005, batch 512, weight decay 0,05, warmup 5 epok, RandAugment var, karıştırma mixup α=0,8 / CutMix α=1,0 (p=0,5), etiket yumuşatma 0,1
- LR çarpanı: 1,00; Epok: 200

| Koşu | Seed | Durum | Val-clean (%) | Tam test temiz (%) | Alt küme temiz (%) | ASR s4a (%) | GPU saati (duvar) | SHA256 (son checkpoint, ilk 16) |
|---|---|---|---|---|---|---|---|---|
| `x8/train/V-B/s1` | 1132765150 | done | 96,00 | -- | -- | -- | 2,67 | `a615e9d242f2c848` |
| `x8/train/V-B/s2` | 882237135 | done | 95,83 | -- | -- | -- | 2,66 | `910ad08438bff02b` |
| `x8/train/V-B/s3` | 278570848 | done | 96,03 | -- | -- | -- | 2,62 | `6b70f9a9b89aa71d` |

