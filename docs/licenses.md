# Lisanslar ve Kullanım Koşulları — v0.2 (Faz 0)

Tarih: 2026-11-10 (Faz B), Faz 0'da (2026-11-11) kurulu sürümlerle güncellendi. Kaynak: `scripts/collect_licenses.py` →
`results/licenses_raw.json` (PyPI JSON API ve CIFAR-10 resmî sayfası).
Lisans metinleri hafızadan yazılmadı; aşağıdaki değerler ham kayıttan
alındı. Sürümler Faz 0'da (2026-11-11) kurulan gerçek sürümlerdir
(`results/env/pip_freeze.txt`).

## 1. Veri kümesi

| Kaynak | Kullanım | Resmî sayfada bulunan koşul | Durum |
|---|---|---|---|
| CIFAR-10 [krizhevsky2009cifar] | Eğitim, doğrulama, test | Sayfa, veri kümesini kullananlardan teknik raporun atıflanmasını istiyor. Sayfada açık bir lisans metni bulunamadı (`mentions_license: false`). | **VERIFY:** açık lisans yok. Akademik araştırmada atıfla kullanım yaygın; yeniden dağıtım YAPILMAYACAK (veri `.gitignore` ile hariç, indirme script'i resmî kaynaktan indirir). Gerekirse kullanıcı kurumundan görüş alınır. |
| CIFAR-100 [krizhevsky2009cifar] (X1, keşifsel) | Eğitim, doğrulama, test (alt küme) | Aynı resmî sayfa ("CIFAR-10 and CIFAR-100 datasets"; 2026-12-03'te https://cave.cs.toronto.edu/kriz/cifar.html adresine yönlendirdi). Sayfa sonundaki tek kaynak bölümü: "Please cite it if you intend to use this dataset." Lisans, kullanım koşulu veya yeniden dağıtım metni bulunamadı. | **VERIFY:** açık lisans yok; CIFAR-10 ile aynı yaklaşım: atıf yapılır (makalede `krizhevsky2009cifar`), veri yeniden dağıtılmaz (`data/` git dışı). |
| SVHN [netzer2011svhn] (X8, keşifsel) | Eğitim, doğrulama, test (alt küme) | Resmî sayfa http://ufldl.stanford.edu/housenumbers/ (2026-12-03): indirme satırlarında "(Note: for non-commercial use only)"; "Please cite the following reference in papers using this dataset:" (Netzer vd., NIPS Workshop 2011). Ayrı lisans metni ve yeniden dağıtım ifadesi bulunamadı. | Yalnızca ticari olmayan akademik araştırma (uygun). Atıf yapılır (makalede `netzer2011svhn`); veri yeniden dağıtılmaz. Alıntılar web-fetch aracının işlenmiş çıktısından; yayından önce sayfa elle kontrol edilmeli (VERIFY noktalama). |

Veri notu (data note) Faz 0'da `docs/data_note.md` olarak yazılacak:
kaynak, bölünmeler, indeks hash'leri, bilinen sınırlılıklar.

**Model kartları:** Faz 3'te her eğitilmiş model için kısa bir model kartı
yazılacak. Bir şablon izlenirse (ör. "Model Cards for Model Reporting"
makalesi), şablon kaynağı atıflanmadan önce API ile doğrulanacak (VERIFY;
henüz `references.bib`'de değil).

## 2. Kütüphaneler (planlanan)

| Paket | Sürüm | PyPI `license_expression` | PyPI `license` alanı / sınıflandırıcı | Not |
|---|---|---|---|---|
| torch | 2.15.0 (+cu132; kuruldu, Faz 0) | Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib | — | Birden çok bileşen lisansı (gömülü üçüncü taraf kodlar). CUDA wheel'i download.pytorch.org'dan; NVIDIA CUDA bileşenlerinin koşulları Faz 0'da ayrıca kaydedilecek (VERIFY). |
| torchvision | 0.29.2 (+cu132) | (yok) | "BSD" | Faz 0: kurulu paketin `LICENSE` dosyası okundu: başlığı "BSD 3-Clause License". |
| numpy | 2.5.4 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | — | |
| matplotlib | 3.11.2 | (yok) | Sınıflandırıcı: "Python Software Foundation License" (matplotlib lisans sözleşmesi) | |
| pyyaml | 6.0.3 | (yok) | "MIT"; sınıflandırıcı: MIT | |
| pytest | 9.2.0 | MIT | — | Yalnızca geliştirme. |

**Faz 0 doğrulaması (2026-11-11):** kurulu sürümler `results/env/pip_freeze.txt`'te; doğrudan kurulan paketlerin sürümleri tablodakiyle aynı. Bağımlılık olarak gelen paketlerin (pillow, sympy, networkx, jinja2, filelock, fsspec, typing_extensions, mpmath, MarkupSafe, contourpy, cycler, fonttools, kiwisolver, pyparsing, python-dateutil, tzdata, setuptools) kurulu meta verisindeki lisans alanları MIT, MIT-CMU, BSD/BSD-3-Clause, PSF-2.0 veya Apache-2.0'dır (paket meta verisinden okundu).

PyPI meta verisine göre listelenen Python paketleri açık kaynak lisanslıdır; NVIDIA
CUDA/cuDNN bileşenlerinin koşulları ayrıca doğrulanacak (VERIFY). Faz 0'da
`pip freeze` çıktısı ile bu tablo yeniden üretilecek.

## 2b. Diğer yazılım bileşenleri (Faz 0'da doğrulanacak)

| Bileşen | Kullanım | Durum |
|---|---|---|
| Python 3.12.15 (uv ile kurulmuş yorumlayıcı) | Çalışma ortamı | Faz 0: kurulu `LICENSE.txt` okundu: "PYTHON SOFTWARE FOUNDATION LICENSE VERSION 2" (+ belgelerdeki kod için Zero-Clause BSD) |
| uv 0.12.23 | Python yorumlayıcısını kurmak için (kullanıcının mevcut kurulumu; projeyle dağıtılmaz) | Kurulumda lisans dosyası yok; lisans doğrulanmadı (VERIFY) |
| NVIDIA CUDA / cuDNN (torch cu132 wheel içinde) | GPU hesaplama | Faz 0'da doğrulanamadı: wheel içindeki NVIDIA bileşenlerinin koşulları ayrı bir metin olarak bulunmadı; yayın öncesi NVIDIA lisans sayfasından kontrol edilecek (VERIFY). Proje bu bileşenleri dağıtmaz. |
| NVIDIA sürücüsü 621.14 | Sistemde kurulu | Proje tarafından dağıtılmaz |
| timm | **Kullanılmıyor**; RandAugment torchvision işlemleriyle kendi kodumuzda (ön kayıt 2.3) | — |

## 3. Modeller
- Önceden eğitilmiş model **kullanılmıyor**. Tüm modeller sıfırdan eğitilir.
- Mimari tanımları kendi kodumuzdur (ResNet-18 [he2016resnet], ViT
  [dosovitskiy2021vit] makalelerine dayanarak). Üçüncü taraf model kodu
  kopyalanmaz; kopyalanırsa lisansı buraya eklenir.
- Faz 5'teki isteğe bağlı "önceden eğitilmiş model kontrolü" yapılırsa,
  kullanılacak ağırlıkların lisansı önceden buraya yazılır.

## 4. Literatür araçları ve API'ler
| Servis | Kullanım | Not |
|---|---|---|
| arXiv API | Meta veri, tam metin HTML (okuma için) | Tam metinler yerel kopyadır (`lit_cache/`), git'e girmez, yayımlanmaz. |
| Crossref API, OpenAlex API, OpenReview API | Meta veri doğrulama | Kişisel veri gönderilmedi (genel User-Agent). |
| Semantic Scholar API | Meta veri | Hız sınırı nedeniyle kısmi. |
| DBLP | — | Bot doğrulaması nedeniyle kullanılamadı. |

## 5. Bu projenin kendi lisansı
LICENSE: **TODO** (kullanıcı kararı, henüz seçilmedi).

## Ek (2026-12-03): X hattı araç ortamı (`.venv-tools`)

SVHN `.mat` dönüşümü (`scripts/x8_convert_svhn.py`) ayrı `.venv-tools` ortamında çalıştı; ana `.venv` değişmedi. Değerler kurulu paketlerin `METADATA` dosyalarından okundu (2026-12-03).

| Paket | Sürüm | `METADATA` lisans alanı | Not |
|---|---|---|---|
| numpy | 2.5.4 | License-Expression: BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | ana ortamla aynı sürüm |
| scipy | 1.18.1 | License alanı yalnızca telif satırıyla başlıyor ("Copyright (c) 2001-2002 Enthought, Inc. 2003, SciPy Developers.") | **VERIFY:** SciPy genelde BSD-3-Clause olarak dağıtılır; paketin `LICENSE.txt` dosyası yayından önce okunmalı. Yalnızca `.mat` okumak için kullanıldı. |
