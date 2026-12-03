# Ön Kayıt (Pre-registration) — TASLAK v0.5

**Durum: TASLAK. Dondurulmadı.** Kullanıcı v0.3, v0.4 ve v0.5 kararlarını
onayladı (2026-11-10) ve v0.5'in bağımsız denetimi "FREEZABLE" derse
`prereg-v1` etiketiyle dondurulmasını istedi. (Faz B denetimleri sürüme
göre adlandırılır: v0.1, v0.2, v0.3, v0.4 ve v0.5 denetimi.) Dondurulduktan sonra her değişiklik
`docs/deviations.md` dosyasına tarih ve gerekçeyle yazılır.
Tarih: 2026-11-10. Bu belgede hiçbir deney sonucu yoktur; hiçbir model
eğitilmedi, test kümesine dokunulmadı.

Çalışma başlığı: "Is ViT Really More Robust to Adversarial Patches Than
CNNs? A Training-Recipe-Controlled Study". Kapsam: **P1 + P2, yalnızca
beyaz kutu (white-box)** (Faz A kararı).

**v0.1 → … → v0.5:** Kullanıcı onayları (2026-11-10; `PROGRESS.md`
Kararlar günlüğü) ve v0.1–v0.4 denetimlerinin bulguları işlendi. Denetimden
gelen tasarım öğeleri (D5, D8, 4.4 kalibrasyonu, c* kuralı, G1–G6 eşikleri)
kullanıcı tarafından açıkça onaylandı (2026-11-10). Ayrıntılı değişiklik
listesi: Ek A.

---

## 0. Orijinal talimattaki taslaktan farklar

Bunlar dondurmadan önce yapıldı; sapma değildir, şeffaflık için listelenir.

| # | Taslak | Bu ön kayıt | Neden |
|---|---|---|---|
| D1 | H1: D = abs(gap_default) − abs(gap_matched) | 2x2 ayrıştırma: mimari, tarif, etkileşim | Taslak H1'in işaretli hali = tarif ana etkisi; mutlak değer yanıltıcı (kullanıcı onayı) |
| D2 | H1–H3 (ayrıştırma, boyut/hizalama, doğal–adversarial) | Doğrulayıcı H1–H3 = mimari, tarif, etkileşim; CutMix (H4) ve hizalama (H5) önceden belirlenmiş ikincil; doğal örtme keşifsel | Kullanıcı kararları |
| D3 | RA ve ASR | Birincil ölçü ASR (başlangıçta doğru sınıflananlarda); RA ikincil | Kullanıcı kararı |
| D4 | Seed = başlatma, bölünme, veri sırası | Bölünme tüm seed'lerde sabit | Kullanıcı kararı; saldırı-doğrulama alt kümesi sabit kalsın |
| D5 | İki aşamalı bootstrap, 2.000 tekrar, "eval images within run" | Birincil aralık: t-tabanlı (seed düzeyi, Welch df) + görüntü bootstrap varyansı; görüntüler tüm modellerde ortak indeksle yeniden örneklenir | Faz B denetimi: yüzdelik bootstrap az sayıda seed'le (3–5) aralığı dar tutma eğiliminde (bizim beklentimiz; 5.2); kullanıcı onayı (2026-11-10) |
| D6 | Eşikler 2,0 / 0,5 / 3,0 | Tek SESOI δ = 3,0 ASR puanı | Kullanıcı kararı |
| D7 | 2x2 = 4 hücre | 2 mimari × 3 tarif (A, B, B-mix) = 6 hücre + keşifsel uzun eğitimli ViT-A | P2 ve kullanıcı kararları |
| D8 | Birincil yama boyutu yazılı değil | Faz 2'de attack-val'de önceden yazılı kuralla seçilir | Taban/tavan riski; teste bakılmaz (Faz B denetimi; kullanıcı onayı 2026-11-10) |
| D9 | Tarif hiperparametreleri sabit | Hücre başına 3 noktalı LR ızgarası + kenar kuralı, yalnızca doğrulama temiz doğruluğuyla | Kullanıcı kararı |
| D10 | Faz 2 kapısı: adım sayısı arttıkça kayıp düşmeli ("loss falls with more steps") | G2: K arttıkça ASR, gürültü toleransından fazla düşmez; marj kaybının K ile değişimi yalnızca betimleyici (9) | Kullanıcı kararı (v0.4): kayıp tabanlı kontrol, K'ye bağlı adım planı ve gürültü nedeniyle sahte DUR üretebilir |
| D12 | Belirlenimcilik: yeniden koşu birebir aynı ("re-run identical") | Önceden belirtilen tolerans: son epoch val-clean farkı ≤ 0,1 puan; ilk deneme başarısızsa belirlenimci mod (2.6) | Kullanıcı kararı (Faz A sonrası tasarım maddesi 8; v0.5): GPU'da bit düzeyinde aynılık garanti değil |
| D11 | Faz 1: hücre başına 1 seed | Hücre başına seed 1 + V-A'da seed 2–3 (σ tahmini için; final S'ye sayılır) (2.6) | Kullanıcı kararı (seed-varyansı pilotu) |

---

## 1. Araştırma soruları
- **S1.** CIFAR-10 ölçeğinde, sıfırdan eğitilen ResNet-18 ile parametre
  sayısı eşlenmiş küçük bir ViT arasındaki adversarial yama dayanıklılığı
  farkının ne kadarı mimariden, ne kadarı eğitim tarifinden gelir?
- **S2.** Bai ve ark. ile Gu ve ark. arasındaki çelişki, aynı beyaz kutu
  saldırısı altında tarif × mimari etkileşimi olarak görünür mü?
- **S3 (ikincil).** Tarif B'nin etkisinin ne kadarı CutMix'ten gelir?
- **S4 (ikincil).** Token ızgarasına hizalı ve kaydırılmış yerleşim farkı
  ViT'te ResNet'ten daha mı büyüktür?

## 2. Tasarım

### 2.1 Hücreler

| Hücre | Mimari | Tarif | Rol |
|---|---|---|---|
| R-A | ResNet-18 (CIFAR) | A | Doğrulayıcı |
| R-B | ResNet-18 | B | Doğrulayıcı |
| V-A | Küçük ViT | A | Doğrulayıcı |
| V-B | Küçük ViT | B | Doğrulayıcı |
| R-Bm | ResNet-18 | B-mix (CutMix yerine mixup) | İkincil (H4) |
| V-Bm | Küçük ViT | B-mix | İkincil (H4) |
| V-A-long | Küçük ViT | A, 2E epoch | Keşifsel (koşulsuz; S = 3) |

Hücre başına **S = 5** bağımsız eğitim; bütçe kuralı (Bölüm 8) yalnızca
önceden yazılmış geri çekilme sırasına izin verir.

### 2.2 Mimariler
- **ResNet-18 (CIFAR varyantı)** [he2016resnet]: 3×3 giriş evrişimi (adım 1),
  max pooling yok, 4 aşama (64-128-256-512 kanal; aşama 2–4'te adım 2).
  Toplam aşağı örnekleme 8 kat; bu, 4 piksellik ViT ızgarasının ResNet için
  "nötr" olmadığı anlamına gelir (Bölüm 11). Bu CIFAR uyarlaması yaygın
  uygulamadır; belirli bir makaleye atfedilmez.
- **Küçük ViT** [dosovitskiy2021vit]: yama 4 (8×8 = 64 token) + sınıf
  token'ı, öğrenilen konum gömmesi, pre-norm, GELU, MLP oranı 4, baş başına
  64 boyut, dropout yok.
- **Boyut seçim kuralı (Faz 0; yalnızca parametre sayısı):** derinlik ∈
  {6, 7, 8, 9, 10, 12} × genişlik ∈ {256, 320, 384}; ResNet-18 parametre
  sayısına en yakın olan; ±%15 içinde olmalı; eşitlikte daha sığ olan.
  Parametre sayısı ve FLOPs (`torch.utils.flop_counter`) raporlanır.

### 2.3 Eğitim tarifleri
Tarifler mimariden bağımsız sabit paketlerdir; tek istisna LR ızgarasıdır
(2.4). Bileşenlerin orijinal kaynakları köşeli parantezde. Tarif B'nin
hiperparametreleri DeiT'in varsayılan tarifinden alınmıştır
[touvron2021deit] (Tablo 9, C38).

**Kodla dondurulan ayrıntılar:** bu tabloda yazılı olmayan uygulama
ayrıntıları (ör. bias ve normalizasyon parametrelerinin weight decay'den
hariç tutulup tutulmadığı, kırpma/çevirme ile RandAugment'in sırası, ViT
ağırlık başlatma) Faz 1'den önce commit'lenen kodla dondurulur; commit
hash'i `results/` altına yazılır. Sonraki her değişiklik bir sapmadır
(`docs/deviations.md`).

| Bileşen | Tarif A (CNN tarzı) | Tarif B (ViT tarzı) | B-mix |
|---|---|---|---|
| Optimizer | SGD, momentum 0,9 [polyak1964momentum, sutskever2013momentum] | AdamW (β 0,9/0,999) [loshchilov2019adamw] | = B |
| Temel LR | 0,1 | 5e-4 = 0,0005 × 512/512 (DeiT ölçekleme kuralı [touvron2021deit], C38) | = B |
| Batch | 128 | 512 (bellek yetmezse gradyan biriktirme, aynı etkin batch; bkz. not) | = B |
| LR planı | Cosine [loshchilov2017sgdr], warmup yok | 5 epoch doğrusal warmup [goyal2017warmup] + cosine (C38) | = B |
| Weight decay | 5e-4 | 0,05 (C38) | = B |
| Temel augmentation | Rastgele kırpma (32, 4 piksel sıfır dolgu) + yatay çevirme | Aynı + RandAugment [cubuk2020randaugment] (bkz. not) | = B |
| Karıştırma | Yok | Batch başına olasılık 0,5 ile mixup [zhang2018mixup] (α = 0,8), aksi halde CutMix [yun2019cutmix] (α = 1,0) | **Her batch mixup (α = 0,8)**; CutMix yok |
| Label smoothing | Yok | 0,1 [szegedy2016labelsmoothing] (C38) | = B |
| Stochastic depth, random erasing, repeated aug. | Yok | Yok (Bai ve ark. de çıkardı, C24) | Yok |
| Epoch | E (tüm doğrulayıcı ve ikincil hücrelerde aynı) | E | E |

Notlar ve VERIFY işaretleri:
- **RandAugment:** DeiT Tablo 9 "9/0.5" yazıyor (C38). Bunu "büyüklük 9,
  büyüklük std 0,5" (timm gösterimi) olarak okumak bizim yorumumuz
  (**VERIFY**). Uygulamamız: torchvision `RandAugment(num_ops=2,
  num_magnitude_bins=11)` işlem kümesi; büyüklük her görüntü için N(9; 0,5)
  dağılımından çekilip [0, 10]'a kırpılır ve en yakın tamsayıya yuvarlanır
  (kendi kodumuz). num_ops = 2 timm varsayılanıdır (**VERIFY**). torchvision
  ve timm işlem kümeleri birebir aynı değildir; DeiT'in tarifini birebir
  kopyaladığımızı iddia etmiyoruz.
- **Mixup/CutMix:** DeiT tablosu değerleri "prob." diye etiketliyor; Beta α
  olarak okumamız bizim yorumumuz (**VERIFY**, C38). 0,5 geçiş olasılığı
  bizim seçimimizdir.
- **B-mix (kullanıcı kararı):** CutMix batch'leri mixup batch'leriyle
  değiştirilir; karıştırılan batch oranı B ile aynıdır (%100). Böylece
  "CutMix'e özgü etki" ile "toplam karıştırma miktarı" ayrıştırılır.
- **Gradyan biriktirme (gerekirse):** mikro-batch boyutu Faz 0'da bellek
  ölçümüyle seçilir, tüm Tarif B/B-mix hücrelerinde aynıdır ve raporlanır.
  Mixup/CutMix seçimi ve λ **etkin batch başına** bir kez çekilir ve tüm
  mikro-batch'lere uygulanır; karıştırma eşleri mikro-batch içinde
  permütasyonla seçilir. ResNet'te BatchNorm istatistikleri mikro-batch
  üzerinden hesaplanır; bu fark sınırlılık olarak raporlanır.
- **Optimizer adım sayısı:** Eşit epoch'ta Tarif B'nin batch'i 4 kat büyük
  olduğu için B, A'dan yaklaşık 4 kat az optimizer adımı atar. Bu, tarif
  paketinin bir parçasıdır ve sınırlılık olarak yazılır (Bölüm 11).

### 2.4 Öğrenme oranı (LR) seçimi — saldırıdan bağımsız
- Izgara: her doğrulayıcı ve ikincil hücre için LR ∈ {0,5×, 1×, 2×} temel LR.
  V-A-long, V-A'nın seçtiği LR'yi kullanır.
- Pilot: seed 1, kısaltılmış plan **⌊E/4⌋ epoch**, aynı plan şekli; Tarif
  B'de warmup = ⌈5/4⌉ = 2 epoch (tam oran 1,25 epoch olurdu; yukarı
  yuvarlandığı için warmup oranı tam korunmaz).
- Ölçüt: son epoch **val-clean** doğruluğu (3.500 görüntü).
- **Eşitlik toleransı:** en iyi LR ile 1× arasındaki fark ≤ 0,5 puan ise
  1× seçilir.
- **Kenar kuralı:** en iyi LR ızgaranın kenarındaysa (0,5× veya 2×) ve
  1×'ten > 0,5 puan iyiyse, bir nokta daha denenir (0,25× veya 4×). En
  fazla bir uzatma. Uzatma noktası en iyiyse o seçilir.
- Bir ızgara noktasında kayıp NaN olursa o nokta "başarısız" sayılır (seed
  dışlama değildir); diğer noktalar arasından seçilir. Tüm noktalar
  başarısızsa kenar kuralıyla daha düşük LR denenir; yine başarısızsa DUR ve
  kullanıcıya bildir.
- Seçim hiçbir saldırı sonucu görülmeden Faz 1'de yapılır ve
  `results/lr_selection.json` dosyasına yazılır.

### 2.5 Veri ve bölünmeler
- **CIFAR-10** [krizhevsky2009cifar].
- **Sabit bölünme (tüm seed'lerde aynı; tohum 0):** eğitim 45.000; ayrılmış
  havuz 5.000 (sınıf başına 500), üç ayrık parçaya bölünür (hepsi sınıf
  dengeli). Çekim: her sınıfın 5.000 eğitim indeksi (orijinal dosyadaki
  artan sırayla) `numpy.random.default_rng(0)` ile sınıf sırasına göre
  (0–9) permüte edilir; permütasyonun ilk 350'si val-clean, sonraki 100'ü
  attack-val, sonraki 50'si occluder-pool, kalan 4.500'ü eğitimdir.
  - **val-clean** (3.500): temiz doğruluk, LR seçimi, checkpoint eşleme.
  - **attack-val** (1.000): saldırı kalibrasyonu, birincil yapılandırma
    seçimi, kapılar (gates), σ tahmini.
  - **occluder-pool** (500): keşifsel doğal örtme yamalarının kaynağı.
- **Test değerlendirme alt kümesi:** testten sınıf başına 200, toplam 2.000;
  indeksler Faz 0'da `numpy.random.default_rng(1)` ile (bölünme tohumundan
  ayrı) sınıf başına tekdüze yerine koymadan çekilir ve SHA256'sı commit'lenir. **Yalnızca Faz 4'te
  okunur.** Tam test kümesi temiz doğruluğu da yalnızca Faz 4'te.
- **Test erişimi:** test görüntülerini yükleyen tek fonksiyon `--phase4`
  bayrağı ister ve her erişimi `results/test_access_log.jsonl` dosyasına
  yazar. **Tek istisna (Faz 0):** sınıf dengeli test alt kümesini çekmek
  için ayrı bir fonksiyon yalnızca test **etiketlerini** okur (görüntüleri
  okumaz); bu okuma da aynı log dosyasına yazılır. Birim testleri, eğitim ve seçim kodunun test indekslerine
  erişmediğini doğrular.

### 2.6 Seed'ler ve pilot modellerin kullanımı
- Seed = model başlatma, veri sırası, augmentation rastgeleliği. Değerler
  Faz 0'da hücre ve seed indeksinden türetilen sabit bir listeden atanır
  (`configs/seeds.json`).
- **Pilot modeller final kümeye girer:** Faz 1'de her hücrede eğitilen seed
  1 (tam E epoch, seçilen LR) final S'nin ilk üyesidir. Seed-varyansı pilotu
  için **V-A hücresinde seed 2 ve 3** da Faz 1'de eğitilir ve final S'ye
  sayılır.
- **Seçimde kullanılan modeller (kullanıcı kararı):** adım boyu, K, R, c*,
  c_4 ve Faz 2 kapıları (G1–G6) **yalnızca altı doğrulayıcı/ikincil hücrenin
  (R-A, R-B, V-A, V-B, R-Bm, V-Bm) seed 1 modelleriyle** attack-val'de
  belirlenir. V-A'nın seed 2 ve 3 modelleri yalnızca σ tahmininde kullanılır
  (5.4). V-A-long seçimlerde kullanılmaz. Seçim test verisi olmadan, ama
  sonra değerlendirilecek modellerin bir kısmı üzerinde yapılır; red team'de
  açıklanır (madde 7).
- **Veri yükleyici (tüm eğitimler; kullanıcı kararı, v0.5):** LR pilotları,
  Faz 1, Faz 3 ve V-A-long dahil tüm eğitimler `num_workers=0` ve seed'den
  türetilen sabit tohumlu üreteçlerle (veri sırası ve augmentation) koşar.
- **Belirlenimcilik kapısı (kullanıcı kararı, v0.5):** ölçüt: iki koşu
  arasında son epoch val-clean doğruluk farkı ≤ 0,1 puan; ağırlıkların L∞
  farkı raporlanır. Koşular: R-A ve V-B hücrelerinin 1× LR pilot koşuları
  (seed 1, ⌊E/4⌋ epoch; 2.4).
  1. **İlk deneme (varsayılan mod):** bu iki pilot aynı tohumla yeniden
     koşulur ve orijinal pilotlarla karşılaştırılır. Geçerse tüm eğitimler
     varsayılan modda sürer.
  2. **Başarısızsa (belirlenimci mod):** `torch.use_deterministic_algorithms(True)`,
     cuDNN deterministic (benchmark kapalı) ve `CUBLAS_WORKSPACE_CONFIG`
     ile, aynı iki hücre için **iki yeni koşu** (aynı tohum) eğitilir ve
     **birbiriyle** karşılaştırılır. Geçerse sonraki tüm eğitimler bu modda
     yapılır ve LR pilotları da bu modda baştan koşulur (LR seçimi bu
     koşulardan yapılır); böylece çalışmanın tamamı tek bir modda yapılır.
     Belirlenimci modun ek süresi bütçe kuralına girer (Bölüm 8).
  3. **Yine başarısızsa:** DUR ve kullanıcıya bildir (ölçülen farklar
     raporlanır).
  Kullanılan mod `results/determinism_gate.json` dosyasına yazılır.
- **Eğitim hassasiyeti:** tüm hücrelerde aynı karma hassasiyet (AMP,
  float16 autocast + GradScaler). Saldırılar ise float32, AMP kapalı (4.2).

### 2.7 Checkpoint'ler
- ⌊E/4⌋, ⌊E/2⌋, ⌊3E/4⌋ ve E epoch'larının sonunda kayıt (ör. E = 150 için
  37, 75, 112, 150). **Ana analizlerde yalnızca son
  epoch** (erken durdurma yok).
- Ara checkpoint'ler yalnızca keşifsel S1 analizi içindir (Bölüm 6).
- SHA256'lar `results/checkpoint_hashes.json` dosyasına yazılır; dondurulmuş
  checkpoint'in üzerine asla yazılmaz.

## 3. Hipotezler

**Gösterim.** Model m, saldırı yapılandırması c:
ASR_m(c) = (başlangıçta doğru sınıflanıp saldırıdan sonra yanlış sınıflanan) /
(başlangıçta doğru sınıflanan), 2.000 görüntülük test alt kümesinde, yüzde
puan. Hücre değeri Ȳ_hücre = S seed üzerinden ortalama. Pozitif ASR farkı =
daha **kırılgan**.

**Karşıtlıklar:**
- Δ_arch = ½[(V-A − R-A) + (V-B − R-B)]
- Δ_rec = ½[(R-B − R-A) + (V-B − V-A)]
- Δ_int = (V-B − R-B) − (V-A − R-A)
- Δ_cm = ½[(R-Bm − R-B) + (V-Bm − V-B)] (ikincil)
- Δ_align = ½ Σ_{r∈{A,B}} [(V-r^hizalı − V-r^kaydırılmış) − (R-r^hizalı − R-r^kaydırılmış)] (ikincil)

### 3.1 Doğrulayıcı aile (Bonferroni, 3 hipotez → her biri için %98,33 GA)

| H | Soru | Karşıtlık | Öngörü | Yapılandırma |
|---|---|---|---|---|
| H1 | Mimari ana etkisi | Δ_arch | Yönsüz (literatür çelişkili) | c*, hizalı |
| H2 | Tarif ana etkisi | Δ_rec | Δ_rec < 0 (Tarif B ASR'yi düşürür; Bai ve ark. yönü, C02, C05) | c*, hizalı |
| H3 | Mimari × tarif etkileşimi | Δ_int | Yönsüz (Gu ile Bai arasındaki çelişki) | c*, hizalı |

H2'nin yön gerekçesi Bai ve ark.'nın yalnızca ResNet-50 üzerinde,
augmentation **ekleyerek** yaptığı ablasyondan (C02) iki mimariye ve tüm
tarife bir genellemedir; bu bir varsayımdır (Bölüm 10). Güç notu (bizim
hesabımız, Bölüm 5.4): etkileşim karşıtlığının varyansı ana etkilerin dört
katı olduğu için Bonferroni sonrası en zor desteklenecek hipotez H3'tür.

### 3.2 Önceden belirlenmiş ikincil analizler (aile dışı; %95 GA, H3-logit hariç: %98,33)
- **H4 (CutMix'e özgü katkı):** Δ_cm > 0 öngörülür (B-mix'te ASR artar).
- **H5 (hizalama ViT'te daha etkili):** Δ_align > 0 öngörülür (Gu ve ark.
  yönü, C09; Croce ve Hein'da kanıt karışık, C13, C28). Yapılandırma c_4.
- **H3-logit (etkileşimin ölçek duyarlılığı; kullanıcı kararı):** ASR sınırlı
  bir orandır; yüzde puanla ölçülen etkileşim kısmen ölçeğin ürünü olabilir.
  Bu yüzden Δ_int logit ölçeğinde de hesaplanır. Model m için
  ℓ_m = logit((k_m + 0,5) / (n_m + 1)); k_m = başarılı saldırı sayısı, n_m =
  başlangıçta doğru sayısı (0,5 düzeltmesi sıfır/tam sayımlar için).
  Hücre değeri = seed'ler üzerinden ℓ ortalaması.
  Δ_int^logit = (ℓ̄_V-B − ℓ̄_R-B) − (ℓ̄_V-A − ℓ̄_R-A), c*'de, hizalı.
  Aralık 5.1'deki yöntemle, **%98,33 GA** (H3 ile aynı düzey; kullanıcı
  kararı, v0.4). Logit ölçeğinde δ tanımlanmadığı için etiket yalnızca
  "GA 0'ı içermiyor (+/−)" veya "GA 0'ı içeriyor"dur.
  **Yorum kuralları:** (i) H3 "ETKİ (+)/(−)" veya "ETKİ VAR, KÜÇÜK" alır
  ama Δ_int^logit'in GA'sı 0'ı içerirse veya ters işaretliyse, makalede
  etkileşim "ölçeğe bağlı" diye nitelenir. (ii) H3 "EŞDEĞER" veya
  "SONUÇSUZ" alır ama Δ_int^logit'in GA'sı 0'ı içermezse, betimleyici
  olarak "logit ölçeğinde işaret var, birincil ölçekte yok" diye
  raporlanır. Her iki durumda da H3'ün etiketi değişmez.
- Aynı karar etiketleri kullanılır ama "ikincil" diye işaretlenir; makalede
  doğrulayıcı iddia olarak sunulmaz.

### 3.3 Karar kuralları (tek bölümleme; etiketler çakışmaz)
δ = 3,0 ASR puanı. [L, U] ilgili GA, θ̂ nokta tahmini. Kurallar **sırayla**
uygulanır; ilk sağlanan kural etiketi verir:

Yönlü hipotezler (H2; ikincil H4, H5), öngörülen işaret s ∈ {+1, −1}:
1. **EŞDEĞER (ihmal edilebilir):** −δ < L ve U < δ.
2. **DESTEKLENDİ:** GA 0'ı içermiyor, θ̂ öngörülen tarafta ve |θ̂| ≥ δ.
3. **YÖN DESTEKLENDİ, ETKİ KÜÇÜK:** GA 0'ı içermiyor, θ̂ öngörülen tarafta,
   |θ̂| < δ. (Hipotez "desteklendi" sayılmaz.)
4. **TERS YÖNDE ETKİ (çürütüldü):** GA 0'ı içermiyor ve θ̂ ters tarafta.
5. **SONUÇSUZ:** diğer tüm durumlar.

Yönsüz hipotezler (H1, H3):
1. **EŞDEĞER:** −δ < L ve U < δ.
2. **ETKİ (+)/(−):** GA 0'ı içermiyor ve |θ̂| ≥ δ.
3. **ETKİ VAR, KÜÇÜK:** GA 0'ı içermiyor ve |θ̂| < δ.
4. **SONUÇSUZ:** diğer durumlar.

Önemli not: "|θ̂| ≥ δ" şartı yüzünden, gerçek etki tam δ'ya eşitse
"DESTEKLENDİ/ETKİ" etiketini alma olasılığı seed sayısından bağımsız olarak
en fazla yaklaşık %50'dir.

**Etkileşim varken ana etkilerin yorumu:** H3'ün etiketi "ETKİ (+)/(−)"
veya "ETKİ VAR, KÜÇÜK" ise (kullanıcı kararı, v0.4)
H1 ve H2'nin karar etiketleri **değişmeden raporlanır** ve "etkileşim var"
diye işaretlenir, ama tek başına yorumlanmaz; dört basit etki (simple
effects: V-A − R-A, V-B − R-B, R-B − R-A, V-B − V-A) %95 GA ile betimleyici
olarak raporlanır ve yorum onlarla yapılır.

## 4. Saldırı ve ölçüm

### 4.1 Tehdit modeli
Dijital, beyaz kutu, hedefsiz. Saldırgan s×s'lik kare bölgedeki pikselleri
tamamen değiştirir (değerler [0,1]); adversarial yama kavramının özgün
kaynağı [brown2017patch]. Konum saldırgan tarafından seçilmez:
görüntü başına tohumlu rastgele atanır ve tüm modellerde aynıdır
(worst-of-k ikincil analizi hariç). Normalizasyon modelin içindedir.
Fiziksel dünya (yazdırma, dönüşüm dayanıklılığı) kapsam dışıdır.

### 4.2 Optimizasyon (uygulanabilir tanım)
- Model `eval()` modunda (BatchNorm koşu istatistikleri, dropout yok);
  gradyan yalnızca girdiye göre; tüm saldırı float32, AMP kapalı.
- Kayıplar (maksimize edilir): CE = −log softmax_y(z) (`log_softmax`);
  marj = max_{j≠y} z_j − z_y (logitlerden doğrudan). Float32 ve AMP kapalı
  seçiminin gerekçesi: ViT'lerin dikkat (attention) softmax'ında sayısal
  altına taşma (underflow) kaynaklı gradyan maskeleme riski [jain2024aas] (C32,
  yalnızca özet). Marj kaybı bu kaynağa dayanmaz; CE'ye ek ikinci kayıp
  olarak kullanılır (logit marjı kaybı [carlini2017cw]).
- Başlangıç: her restart için yama içeriği U[0,1].
- **Ortak rastgele sayılar (kullanıcı kararı):** restart r'nin başlangıç
  yaması, (görüntü indeksi, s, yerleşim, kayıp, r) üzerinden 4.3'teki sabit
  hash ile türetilen tohumdan çekilir. Böylece aynı restart, kalibrasyonun
  α, K ve R adımlarında, G2/G3 kontrollerinde ve tüm hücrelerde aynı
  başlangıcı kullanır; R dizisi iç içedir (R = 3, R = 5'in ilk üç
  restart'ıdır).
- Güncelleme: işaret gradyanı [madry2018pgd]: p ← clip(p + α·sign(∇_p L), 0, 1).
  Adım boyu planı: ilk ⌈K/2⌉ adım α, kalan adımlar α/2.
- **Başarı:** herhangi bir yinelemede (iterate) model yanılırsa, o
  (kayıp, restart) çalıştırması başarılıdır. Görüntü başına başarı = en az
  bir çalıştırma başarılı (iki kayıp × R restart üzerinden en güçlü sonuç).
  Bu tanım tüm hücrelere aynen uygulanır. **Optimizasyon ilk başarıdan
  sonra durmaz;** her çalıştırma K adımın sonuna kadar sürer (kullanıcı
  kararı, v0.4); başarı herhangi bir yinelemede sayılır.
- **Temiz değerlendirme:** "başlangıçta doğru" kümesi ve temiz doğruluk
  `eval()` modunda, float32, AMP kapalı hesaplanır.
- **Saldırı hataları** (NaN/sonsuz gradyan): farklı bir restart tohumuyla
  (tohum + 1000) bir kez yeniden denenir. Yine hata olursa: Faz 2'de bu bir
  **kapı başarısızlığıdır (DUR)**; Faz 4'te görüntü "saldırı BAŞARILI"
  sayılır (sayısal sorunu olan modeli dayanıklı göstermemek için) ve sayısı
  raporlanır.

### 4.3 Yapılandırmalar ve konumlar
- Yama boyutları s ∈ {4, 8, 12}.
- **Hizalı:** sol üst köşe (x, y) ∈ {0, 4, …} ve x + s ≤ 32 (genel tanım).
  **Kullanılan aralıklar:** s4a ve s4o için x, y ∈ {0, 4, …, 24}; s8a ve
  s8o için {0, 4, …, 20}; s12a için {0, 4, …, 20} (aşağıdaki eşleştirilmiş
  tasarım nedeniyle s = 4'te 28 kullanılmaz).
- **Kaydırılmış:** (x+2, y+2); burada (x, y) hizalı bir köşedir ve
  x + 2 + s ≤ 32. **Eşleştirilmiş tasarım:** her görüntü için önce
  her iki yerleşime de uyan bir hizalı köşe (x, y) çekilir (s = 4 için
  x, y ∈ {0, 4, …, 24}; s = 8 için {0, 4, …, 20}); hizalı yama (x, y)'de,
  kaydırılmış yama (x+2, y+2)'de konur.
- s = 12 yalnızca hizalı: x, y ∈ {0, 4, 8, 12, 16, 20}.
- Konumlar her boyut için ayrı çekilir, izin verilen köşeler arasından
  **tekdüze**. Tohum = SHA256("loc|{bölüm}|{görüntü indeksi}|{s}") özetinin
  ilk 8 baytı (büyük uçlu tamsayı) → `numpy.random.default_rng`. Python'un
  tuzlu `hash()` fonksiyonu kullanılmaz. Konumlar tüm modellerde aynıdır.
  Aynı şema diğer tüm görüntü başına tohumlarda da kullanılır. Dizgeler
  (UTF-8; alanlar "|" ile ayrılır; {bölüm} ∈ {attackval, test}; {indeks} =
  orijinal CIFAR-10 dosyasındaki indeks: eğitim için `data_batch_1` …
  `data_batch_5` dosyalarının bu sırayla art arda eklenmesiyle 0–49.999,
  test için `test_batch` içinde 0–9.999; 2.5'teki "orijinal dosyadaki
  sıra" da budur):
  - konum: `loc|{bölüm}|{indeks}|{s}`
  - restart başlangıcı: `init|{bölüm}|{indeks}|{yapılandırma}|{kayıp}|{r}`
    ({yapılandırma} ∈ {s4a, s4o, s8a, s8o, s12a, bai4x5, wok{j}};
    {kayıp} ∈ {ce, margin}; r = 0, 1, …)
  - gürültü kontrolü: `noise|{bölüm}|{indeks}|{yapılandırma}|{j}`
  - doğal örtme: `occl|{bölüm}|{indeks}|{s}`
  - Bai tarzı konumlar: `bai|{bölüm}|{indeks}`
  - worst-of-k konumları: `wok|{bölüm}|{indeks}`
  - G5 rastgele arama: `rs|{bölüm}|{indeks}`
- Toplam 5 yapılandırma: 4-hizalı, 4-kaydırılmış, 8-hizalı, 8-kaydırılmış,
  12-hizalı. ResNet için yerleşim adları ViT ızgarasına göredir.

### 4.4 Saldırı kalibrasyonu (Faz 2; attack-val; seed 1 modelleri; test yok)
Sıra: **adım boyu → K → R**. Modeller: 2.6'daki altı hücrenin seed 1
modelleri (6 hücre × 5 yapılandırma = 30 çift). Tüm adımlarda 5
yapılandırmanın tamamı, iki kayıp ve görüntü başına en güçlü sonuç
kullanılır; restart başlangıçları 4.2'deki ortak rastgele sayılarla
sabittir.
1. **Adım boyu (kullanıcı kararı):** K₀ = 200, R = 1 ile
   α ∈ {0,05; 0,1; 0,2}. 30 çiftin **ortalama ASR'sini en yükseğe çıkaran**
   α seçilir; eşitlikte küçük α.
2. **K:** bu α ve R = 1 ile K dizisi 100, 200, 400, 800, 1.000. Bir sonraki K
   ile **her** (hücre, yapılandırma) çiftinde ASR artışı < 0,5 puan olduğu
   ilk K seçilir (yani en büyük artış < 0,5); olmazsa K = 1.000.
3. **R:** bu α ve K ile R dizisi 1, 3, 5, 10. Bir sonraki R ile her çiftte
   ASR artışı < 0,5 puan olduğu ilk R seçilir; olmazsa R = 10.
4. c* ve c_4 (4.5) ile kapılar (Bölüm 9) **kalibre edilmiş α, K ve R** ile
   hesaplanır; istisnalar: G2 K adımının koşularını, G3 2R restart'ı
   kullanır (Bölüm 9).
Seçilen değerler `results/attack_calibration.json` dosyasına yazılır ve ön
kayda Ek B olarak eklenir (Faz 3'ten önce). **Ek B'deki değerler kuralın
çıktısıdır; kullanıcı yalnızca kuralın doğru uygulandığını onaylar. Kuralın
çıktısından her değişiklik bir sapmadır ve `docs/deviations.md` dosyasına
yazılır** (kullanıcı kararı).

### 4.5 Birincil yapılandırmaların seçimi (Faz 2; attack-val)
- Tüm ASR'ler kalibre edilmiş α, K, R ile ve altı hücrenin seed 1
  modelleriyle hesaplanır (2.6, 4.4).
- **c*** (H1–H3, H4): {4, 8, 12} içinde, **altı hücrenin her birinin**
  (seed 1) attack-val ASR'si [10, 90] aralığında olan **en büyük** boyut, hizalı.
  Hiçbiri yoksa: aralık dışında kalan hücre sayısı en az olan boyut;
  eşitlikte hücre ASR ortalaması 50'ye en yakın olan.
- **c_4** (H5): {4, 8} içinde, altı hücrenin her birinde (seed 1) hem hizalı hem kaydırılmış ASR'si
  [10, 90] aralığında olan **en küçük** boyut; yoksa 4. (Not: c_4 her zaman
  4 piksel olmayabilir.)
- Seçimler Ek B'ye yazılır.

### 4.6 Ölçüler
- **Birincil:** ASR (Bölüm 3).
- **İkincil:** RA = saldırıdan sonra doğru / 2.000; temiz doğruluk.
- **ASR ve RA zıt yön gösterirse:** doğrulayıcı karar ASR'ye göredir;
  çelişki makalede açıkça tartışılır.

### 4.7 Literatüre eşlenmiş protokoller (ikincil, %95 GA)
Replikasyon değildir (Bai ve ark.'nın TPA'sı kara kutudur; biz beyaz kutu
kullanıyoruz).
- **Gu tarzı:** tek 4×4 yama, hizalı (bir token; Gu ve ark.'nın 16×16 =
  bir DeiT token'ı ile yapısal eşleme, bizim varsayımımız). **Ayrı saldırı
  koşulmaz:** s4a koşuları (konum, başlangıçlar, başarı) aynen yeniden
  kullanılır; yalnızca ölçü değişir. Ölçü: karşılaştırılan
  iki hücredeki **tüm modellerin** doğru sınıfladığı görüntülerde FR (C37).
  Karşılaştırmalar: V-B vs R-B, V-B vs R-A.
- **Bai tarzı:** 4 ayrık 5×5 yama (100 piksel ≈ %9,8; Bai ve ark.'nın
  "4 yama, ≤ %10 alan" bütçesine eşleme, C03). Konumlar: sol üst köşeler
  {0, …, 27}² içinden sırayla tekdüze çekilir; önceki yamalarla piksel
  paylaşan aday reddedilir (görüntü başına tohumlu, en fazla 1.000 deneme).
  Dört yama aynı PGD ile birlikte optimize edilir. Ölçü: RA (tüm 2.000).
  Karşılaştırmalar: V-B vs R-A, R-B vs R-A, V-B vs R-B.

### 4.8 Kontrol yamaları
- **Rastgele gürültü** (U[0,1]), 5 yapılandırmanın hepsinde, saldırıyla
  aynı konumda: görüntü başına 2R bağımsız çekiliş (PGD çalıştırma sayısı
  kadar); herhangi birinde yanlış sınıflama = başarı. Kapı (G4) ve ikincil
  rapor.
- **Doğal örtme — KEŞİFSEL:** occluder-pool'dan, hedef sınıftan farklı
  sınıftaki bir görüntüden rastgele kırpılmış s×s bölge; aynı konumlar.

### 4.9 Worst-of-k konum (ikincil)
Görüntü başına k = 4 tohumlu hizalı konum, izin verilen hizalı köşeler
arasından **yerine koymadan** tekdüze çekilir (`wok` tohumu; birincil konumla
çakışabilir); herhangi birinde başarı. c*'de. Köşe kümesi, c*'nin hizalı
yapılandırmasının kullanılan aralığıdır (4.3).

### 4.10 İkincil raporlama (tam liste)
Tüm 5 yapılandırma; her kayıp ayrı ayrı (CE, marj) ve en güçlü sonuç; RA;
worst-of-k; literatür protokolleri; H4; H5; rastgele gürültü kontrolü.
Hepsi %95 GA ile (H3-logit: %98,33) ve "ikincil" etiketiyle. Ek olarak
bu listedeki ikincil karşıtlıklar için Holm düzeltmeli bir tablo
(betimleyici; red team madde 14).

## 5. İstatistiksel analiz

### 5.1 Birincil aralık (doğrulayıcı H1–H3)
- Model düzeyinde ASR tüm 2.000 görüntü üzerinde hesaplanır.
- θ̂ = Σ_c w_c Ȳ_c.
- Seed varyansı: V_seed = Σ_c w_c² s_c² / S_c (s_c² = hücre c'de seed'ler
  arası örneklem varyansı).
- Görüntü varyansı V_img: görüntü bootstrap'ı (B = 10.000; her tekrarda
  2.000 görüntü yerine koyarak **bir kez** çekilir ve aynı indeks vektörü tüm
  modellere uygulanır; "başlangıçta doğru" küme yeniden hesaplanır;
  modeller sabit) ile θ̂'nın varyansı.
- Aralık: θ̂ ± t_{1−α/2, ν} · sqrt(V_seed + V_img), ν = Welch–Satterthwaite
  serbestlik derecesi (yalnızca seed bileşeninden). V_img'nin eklenmesi, seed
  varyansındaki görüntü gürültüsünü kısmen iki kez sayar; bu muhafazakârdır.
- Doğrulayıcı aile: α = 0,05/3 (%98,33). İkincil: α = 0,05 (%95);
  istisna H3-logit: %98,33 (3.2).
- Görüntü bootstrap'ı sınıfa göre tabakalandırılmaz (alt küme sınıf başına
  200 olsa da); bu, aralığı biraz genişletir, yani muhafazakârdır.
- **Aynı yöntem** tüm ikincil karşıtlıklara uygulanır: H4, H5 (model içi
  eşleştirilmiş farklar: her model için hizalı − kaydırılmış farkı model
  değeri olarak alınır), H3-logit, literatür protokollerinin iki hücreli
  karşılaştırmaları, S1/S2 ve worst-of-k. Yalnızca GA düzeyi farklıdır.
- V_seed = 0 olursa (tüm seed'ler aynı değeri verirse) ν = min_c (S_c − 1)
  kullanılır.
- Rastgelelik tohumu: 20261110 (`configs/analysis.json`).

### 5.2 Duyarlılık (betimleyici)
İki aşamalı yüzdelik bootstrap (seed'ler hücre içinde, sonra görüntüler),
B = 10.000. Gerekçe (Faz B denetiminin önerisi; bizim beklentimiz, bu
proje için atıflı bir kaynağa dayanmıyor): yüzdelik bootstrap çok az sayıda
seed'le (3–5) aralığı dar tutma eğilimindedir. Bu proje içinde bunu gösteren
bir simülasyon çıktısı **saklanmadı**; gerekçe genel bir küçük örnek
sorunudur. Bu yüzden yöntem birincil değil, duyarlılık analizidir.

**Seçim modelleri hariç duyarlılık (betimleyici):** seçimde kullanılan seed 1
modelleri her hücreden çıkarılarak (S − 1 model) H1–H3 karşıtlıkları 5.1'deki
yöntemle yeniden hesaplanır. Karar etiketlerini değiştirmez (red team madde 7).

### 5.3 Raporlanacaklar
Her model için ASR, RA, temiz doğruluk; hücre başına ortalama ± seed SS;
her karşıtlık için θ̂, GA (%98,33 veya %95), ν ve karar etiketi.
Betimleyici ek tablo: H1–H3 etiketlerinin δ = 2 ve δ = 5 ile nasıl
değişeceği (red team madde 15); doğrulayıcı etiket δ = 3 ile verilir ve
değişmez.

### 5.4 Güç notu
Kaynak: `scripts/power_table.py` → `results/planning/power_table.csv`
(planlama tablosu, sonuç değil). Bu tablo görüntü varyansını içermez;
gerçek tespit edilebilir etkiler daha büyüktür. σ (seed'ler arası ASR
SS'si) **henüz ölçülmedi**. Faz 2'de attack-val'de, c*'de (kalibre edilmiş
saldırıyla) V-A'nın seed 1–3 modellerinin ASR'lerinin örneklem SS'si olarak
tahmin edilir ve tespit edilebilir etkiler Ek B'ye yazılır. Ek B
hipotezleri, eşikleri veya analizleri değiştirmez. Tablodan okunan iki
önemli sonuç (formülün sonucu, σ cinsinden):
etkileşim (H3) ana etkilerden yaklaşık iki kat daha az kesinlikle ölçülür;
H3 için "EŞDEĞER" etiketi ancak σ küçükse ulaşılabilirdir (tablodaki son
sütun). Son sütun θ̂ = 0 olan en iyi durumu varsayar; yani eşdeğerlik için
**gerekli** bir koşuldur, yeterli değildir.

## 6. Temiz doğruluk karıştırıcısı (önceden yazılmış plan)
- **Bayrak:** bir karşıtlığa giren hücrelerin ortalama temiz doğrulukları
  (test alt kümesi, Faz 4) arasındaki **en büyük ikili fark** > 3 puan.
  Faz 1'de val-clean ile ön tahmin yapılır (uyarı; karar değil).
- **Bayrak tetiklenirse:**
  1. Birincil sonuç ve karar etiketi ön kayıttaki gibi raporlanır; sonuç
     "temiz doğruluk bayraklı" olarak işaretlenir.
  2. **S1 (keşifsel; kullanıcı kararı: veto etmez):** **val-clean'e göre**
     en düşük ortalama doğruluklu hücre belirlenir ve onun ortalama
     val-clean doğruluğu hedef alınır; diğer hücrelerin her
     seed'i için val-clean doğruluğu hedefe **en yakın** kayıtlı checkpoint
     seçilir (yalnızca doğrulama kümesiyle); kalan doğruluk farkı raporlanır.
     Karşıtlık %95 GA ile yeniden hesaplanır. Ara checkpoint'ler cosine
     planının ortasında olduğu için eğitim aşaması ile doğruluk karışıktır;
     bu, yorumda yazılır.
  3. **S2 (ikincil):** karşıtlıktaki tüm modellerin doğru sınıfladığı
     görüntülerle sınırlandırılmış ASR, %95 GA.
  4. **Yorum:** S1 ve S2 birincil sonuçla birlikte raporlanır ve
     karıştırıcı tartışılır. Hiçbiri birincil karar etiketini değiştirmez
     veya veto etmez.

## 7. Dışlama kuralları (dondurulur)
- **Eğitim koşusu başarısız:** herhangi bir optimizer adımında eğitim
  kaybı (float32 değeri) NaN/sonsuz VEYA son epoch val-clean
  doğruluğu < %40. (GradScaler'ın sonsuz gradyan nedeniyle atladığı adımlar
  bu tanıma girmez; sayıları log'lanır ve raporlanır.) Yalnızca doğrulama verisiyle, saldırı sonucu
  görülmeden karar verilir. Bir sonraki önceden belirlenmiş seed ile
  yeniden koşulur. **Hücre başına en fazla 2 değiştirme;** üçüncü
  başarısızlıkta DUR ve kullanıcıya bildir. Tüm başarısız koşular
  raporlanır.
- **Görüntüler:** "başlangıçta doğru" tanımı dışında dışlama yok; aykırı
  değer temizliği yok.
- **Saldırı hataları:** Bölüm 4.2.

## 8. Hesaplama bütçesi (sayı değil, kural; kullanıcı kararı)
- **Faz 0 ölçümleri** (dizüstü fişe takılı, GPU sıcaklığı log'lanarak):
  (mimari, tarif) başına epoch süresi (1 ısınma + 3 ölçüm epoch'u, medyan,
  AMP açık); mimari başına saldırı adımı süresi (256'lık batch, AMP kapalı);
  tepe GPU belleği; 30 dakikalık yükte termal kısma.
- **Tahmini toplam süre formülü:**
  - Eğitim = Σ_hücre S × E × t_epoch + LR ızgarası (≤ 6 hücre × 4 nokta ×
    E/4 × t_epoch) + V-A-long (3 × 2E × t_epoch(V-A)).
  - Saldırı = Faz 2 kalibrasyonu + G3 kontrolü (2R restart) + (model
    sayısı × [5 yapılandırma + 1 literatür protokolü (Bai tarzı; Gu tarzı
    s4a koşularını yeniden kullanır) + 4 (worst-of-k, k = 4
    konum)] × N/256 × K × R × 2 kayıp × t_adım) + S1 checkpoint saldırıları
    (yalnızca bayrak tetiklenirse) + kontroller.
  - Faz 0'da K ve R bilinmediği için üst sınır (K = 1.000, R = 10) ile
    hesaplanır.
- **Karar:** E ∈ {100, 150, 200} için tahmin kullanıcıya sunulur; kullanıcı
  bir duvar saati tavanı (T_max) ve E'yi onaylar.
- **Geri çekilme sırası** (önceden yazılı; kullanıcı 2026-11-10'da bu
  sırayı koruma kararı verdi): (1) R-Bm ve V-Bm için S = 3; (2) tüm
  hücrelerde S = 3; (3) hâlâ sığmıyorsa DUR. Keşifsel V-A-long (S = 3)
  geri çekilmede korunur. Geri çekilme yalnızca S'yi değiştirir, E'yi
  değiştirmez.
- **Kilitleme zamanı (kullanıcı kararı, v0.4):** E, S (hücre başına, geri
  çekilme uygulandıktan sonra) ve T_max **Faz 0 sonunda, ilk eğitim
  koşusundan (Faz 1 LR pilotu dahil) önce** kilitlenir ve
  `configs/budget_lock.json` dosyasına yazılıp commit'lenir. Bundan sonraki
  her değişiklik bir sapmadır (`docs/deviations.md`) ve LR seçimi, tüm Faz 1
  modelleri ve tüm Faz 2 adımları baştan yeniden çalıştırılır.
- **T_max aşılırsa (Faz 1, 2, 3 ve 4):** koşular ve değerlendirmeler
  tamamlanır, aşım (gerçekleşen süre ve fark) raporlanır; erken kesme veya
  seed azaltma yapılmaz (kullanıcı kararı v0.4 Faz 3 için; v0.5'te diğer
  fazlara genişletildi).
- **Seed artırımı yok:** kilitlenen S'ye sonradan seed eklenmez.
- Gerçekleşen GPU saatleri `results/compute_log.csv` dosyasına yazılır.

## 9. Fazlar ve kapılar (gates)
- **Faz 0:** kurulum, bölünme indeksleri ve hash'leri, mimari boyut seçimi,
  bütçe ölçümü, birim testleri.
- **Faz 1:** LR seçimi (2.4); her hücrede seed 1 (tam eğitim); V-A'da seed 2–3.
  Kapılar: makul temiz doğruluk (bozuk koşu eşiği), belirlenimcilik, temiz
  doğruluk bayrağı ön tahmini.
- **Faz 2 (yalnızca attack-val):** kalibrasyon (4.4), yapılandırma seçimi
  (4.5), σ tahmini. Kapılar altı hücrenin seed 1 modelleriyle
  değerlendirilir (2.6); G2 kalibrasyonun K adımındaki koşuları, G3 2R
  restart'ı, diğerleri kalibre edilmiş saldırıyı kullanır. Eşikler: G1,
  G3, G5'in 1 puan eşiği ve G6 v0.2 denetiminden gelir ve kullanıcı
  tarafından onaylandı (2026-11-10, ikinci tur); G4'ün 5 puan koşulu, G5'in
  sorgu dağılımı ve G2'nin v0.4 tanımı kullanıcı tarafından onaylandı
  (2026-11-10, üçüncü tur).
  **Kapılar (herhangi biri başarısızsa DUR ve bildir; kullanıcı kararı):**
  - **G1 (boyut):** her hücrede hizalı ASR(4) ≤ ASR(8) + 1 ve
    ASR(8) ≤ ASR(12) + 1 (puan).
  - **G2 (adım; kullanıcı kararı, v0.4):** kalibrasyonun K adımındaki
    koşular (seçilen α, R = 1, ortak rastgele sayılar; 4.4) kullanılır. K
    dizisindeki her ardışık çift (K_i, K_{i+1}) ve her (hücre, yapılandırma)
    için: ASR(K_{i+1}) < ASR(K_i) − tol ise kapı başarısız;
    tol = max(0,5 puan; 2 × SE). SE = ASR(K_{i+1}) − ASR(K_i) farkının
    eşleştirilmiş görüntü bootstrap'ıyla standart hatası (aynı indeksler iki
    koşuya uygulanır; B = 2.000; tohum 20261110). Marj kaybının K ile
    değişimi kapı değildir; yalnızca betimleyici olarak raporlanır. K
    dizisinin **tamamı** (100 … 1.000), K seçildikten sonra da çalıştırılır.
    Not: yaklaşık 120 ayrı kontrol (4 ardışık çift × 30 çift) çoklu
    karşılaştırma düzeltmesi olmadan yapılır; bu, sahte DUR olasılığını
    artırır (red team madde 4).
  - **G3 (restart):** seçilen R'nin iki katıyla her (hücre, yapılandırma)
    ASR artışı < 1,0 puan. Not: restart'lar iç içe ve ortak rastgele
    sayılarla çekildiği için G3 büyük ölçüde R seçim kuralından türer (ör.
    R = 1 veya 5 seçilirse 2R'nin artışı zaten ölçülmüştür); bu yüzden
    makalede **bağımsız** bir yakınsama kanıtı olarak sunulmaz.
  - **G4 (gürültü):** her (hücre, yapılandırma) için optimize ASR >
    rastgele gürültü ASR'si (4.8); ayrıca c*'de her hücrede optimize ASR,
    gürültü ASR'sini en az 5 puan geçer. (Yineleme 0 rastgele başlangıç
    olduğu için ilk koşul neredeyse otomatiktir; asıl kontrol ikincisidir.)
  - **G5 (gradyansız kontrol):** her hücrede (seed 1), c*'de, attack-val'in
    ilk 200 görüntüsünde (her sınıftan, 2.5'teki permütasyon sırasıyla ilk
    20 görüntü) rastgele arama, görüntü başına 1.000 sorgu: önce
    500 tekdüze U[0,1] yama; sonra 500 yerel bozulma (en iyi yamaya piksel
    başına N(0; 0,1²) gürültü eklenir, [0,1]'e kırpılır; marj artarsa en iyi
    yama güncellenir). Kayıp: marj; herhangi bir sorguda yanlış sınıflama =
    başarı. Rastgele arama ASR'si, **aynı 200 görüntüdeki** PGD ASR'sini
    (kalibre edilmiş saldırı) > 1 puan geçerse kapı
    başarısız (gradyan maskeleme şüphesi). Bu yalnızca kendi modellerimizde
    bir doğrulama aracıdır; tehdit modeli değildir.
  - **G6 (yönsel tutarlılık, talimattaki "directional replication"):**
    attack-val'de iki kontrol: Gu tarzı protokolde V-B FR > R-B FR (Gu ve
    ark. yönü) ve Bai tarzı protokolde V-B RA > R-A RA (Bai ve ark. yönü).
    **Herhangi biri tutmazsa** kapı başarısızdır (kullanıcı kararı). Not:
    karşılaştırmalar tek seed'le ve toleranssız yapılır; neredeyse eşit
    değerlerde gürültü kapıyı çevirebilir (red team madde 13).
  - **Saldırı hatası:** 4.2'deki tek yeniden denemeden (tohum + 1000) sonra
    hâlâ NaN/sonsuz gradyan → kapı başarısız.
- **DUR sonrası prosedür (tüm kapılar; kullanıcı kararı, 2026-11-10):**
  1. Sabit hata kontrol listesi uygulanır ve sonucu raporlanır:
     (a) model `eval()` modunda mı; (b) normalizasyon model içinde ve girdi
     [0,1] mi; (c) yama maskesi ve konumu doğru mu (hizalı/kaydırılmış
     köşeler, s); (d) gradyan yamaya ulaşıyor mu (sıfır olmayan norm); (e)
     kayıp işareti (maksimizasyon) ve `clip` doğru mu; (f) başarı tanımı ve
     "başlangıçta doğru" kümesi doğru mu; (g) etiket–görüntü eşleşmesi;
     (h) float32/AMP kapalı mı; (i) tohumlar ve ortak rastgele sayılar
     doğru mu; (j) G6 için protokol tanımları (Gu: ortak doğru görüntülerde
     FR; Bai: 4 ayrık 5×5 yama, RA) doğru mu.
  2. Saldırı kodu **yalnızca bulunan bir hata için** değiştirilir; değişiklik
     `docs/deviations.md` dosyasına yazılır ve etkilenen Faz 2 adımları
     baştan yeniden çalıştırılır.
  3. Hata bulunmazsa kullanıcıya sorulur. Kullanıcı devam kararı verirse
     saldırı değiştirilmeden devam edilir ve kapı başarısızlığı (G6'da:
     literatür yönünün tekrarlanmaması) makalede açıkça raporlanır.
  4. Kullanıcı devam etmeme kararı verirse çalışma o noktada durur; o
     ana kadarki bütün sonuçlar (kapı başarısızlığı ve kontrol listesi
     sonucu dahil) raporlanır ve doğrulayıcı hipotezler test edilmemiş
     sayılır. Bu kural, Faz 1'deki DUR durumları (bozuk koşu sınırı,
     belirlenimcilik kapısı, LR ızgarası) için de geçerlidir.
- **Faz 3:** kalan seed'lerin eğitimi (arka planda, devam ettirilebilir).
- **Faz 4:** test alt kümesinde tam değerlendirme, bu ön kayda göre.

## 10. Kanıtlanmamış varsayımlar
1. ±%15 parametre eşleşmesi kabaca kapasiteyi eşler (FLOPs farklı olabilir).
2. Tarif A ve B, "CNN tarzı" ve "ViT tarzı" tariflerin temsilcisidir.
3. CIFAR-10'da sıfırdan eğitimdeki ilişkiler ImageNet ölçeğine taşınmayabilir.
4. Faz 2'de seçilen α, K, R test alt kümesinde de yakınsamış bir saldırı verir.
5. Pilot modellerle seçilen c*, tam modellerde de taban/tavan dışında kalır.
6. Güç notu seed varyansının hücrelerde benzer olduğunu varsayar (birincil
   aralık bunu varsaymaz).
7. B-mix, CutMix'e özgü etkiyi toplam karıştırmadan ayırır; mixup'ın
   kendine özgü etkisi kalır.
8. ASR, temiz doğruluk farkını tamamen ayıklamaz.
9. H2 ve H4'ün yönü, Bai ve ark.'nın ResNet-50 üzerindeki ekleme
   ablasyonundan iki mimariye genellemedir.
10. Literatür protokollerindeki eşlemeler (bir token = 4×4; 4 × 5×5 ≈ %10)
    bizim varsayımımızdır.

## 11. Sınırlılıklar
- Tek CNN ve tek ViT; küçük ölçek (CIFAR-10, 32×32).
- Yalnızca dijital beyaz kutu; kara kutu ve fiziksel saldırı yok.
- Eşit epoch ViT'i dezavantajlı bırakabilir; Tarif B, A'dan ~4 kat az
  optimizer adımı atar (batch farkı).
- Tarif B altı bileşenli bir pakettir; H2, tek bir bileşene atfedilemez
  (H4 yalnızca CutMix'i ayırır).
- ResNet-18'in 8 kat aşağı örneklemesi, 4 piksellik ızgaranın ResNet için
  nötr olmadığı anlamına gelir; Δ_align bu yüzden dikkatle yorumlanır.
- ≤ 5 seed; birincil t-aralığı bile yaklaşıktır; H3 en zayıf güçle ölçülür.
- ASR sınırlı bir orandır; yüzde puandaki etkileşim (H3) ölçeğe bağlı
  olabilir. Logit ölçeğindeki ikincil analiz (H3-logit, 3.2) bunu yalnızca
  kısmen ele alır.
- Seçim (c*, α, K, R) değerlendirilen pilot modellerle yapılır (test verisi
  değil).
- Literatür taraması eksik kaynaklarla yapıldı (Faz A).

## 12. Etik
Ayrıntı: `docs/ethics_statement.md`. Dijital, benchmark ölçeğinde,
savunma amaçlı değerlendirme. Optimize edilmiş yamalar ve saldırı
artefaktları yayımlanmaz.

---

## Ek A. v0.1 → v0.2 değişiklikleri

| Konu | v0.1 | v0.2 | Kaynak |
|---|---|---|---|
| Doğrulayıcı aile | H1–H5, %99 | H1–H3, %98,33; H4, H5 ikincil %95 | Kullanıcı |
| Karar kuralları | Bölgeler çakışıyordu | Sıralı tek bölümleme; %50 tavan notu | Denetim 1 |
| Birincil aralık | Yüzdelik iki aşamalı bootstrap | t-tabanlı (Welch) + görüntü bootstrap varyansı; yüzdelik bootstrap duyarlılık | Denetim 2 |
| Saldırı kalibrasyonu | K → R → α, ortalama ölçüt | α → K → R; tüm yapılandırmalar, iki kayıp; en büyük artış ölçütü; K dizisi açık | Denetim 3 |
| c* / c_4 | 6 hücre ortalaması bandda | Her hücre bandda | Denetim 6 |
| Pilot kullanımı | Belirsiz | Pilot seed 1 (ve V-A seed 2–3) final S'ye girer; σ Faz 2'de | Denetim 7 |
| LR ızgarası | Kenar/eşitlik kuralı yok | Kenar kuralı, 0,5 puan tolerans, warmup ölçekleme, NaN noktası kuralı | Kullanıcı + Denetim 8 |
| S1 | Veto edebiliyordu | Keşifsel, en yakın checkpoint, veto yok; bayrak = en büyük ikili fark | Kullanıcı + Denetim 9 |
| Saldırı tanımı | Eksikti | eval modu, başarı tanımı, konum aralıkları, eşleştirilmiş kaydırma, Bai tarzı örnekleme, hata kuralı, kapı eşikleri, G6 | Denetim 10 |
| Açık seçimler | T_max, eşik, seed artırımı, uzun ViT-A koşullu | Kural olarak dondurulur; uzun ViT-A koşulsuz keşifsel; seed artırımı yok | Kullanıcı + Denetim 11 |
| H4 ablasyonu | B − CutMix | B-mix (CutMix yerine mixup) | Kullanıcı + Denetim 12 |
| RandAugment | Yorum işaretsizdi | VERIFY + uygulama tanımı | Denetim 13 |
| Kaynaklar | Tarif bileşenleri atıfsızdı | Orijinal kaynaklar eklendi | Denetim 17 |

Bu tablodaki "Denetim" kaynaklı tasarım öğeleri (birincil aralık, kalibrasyon,
c* kuralı, kapı eşikleri) kullanıcı tarafından 2026-11-10'da açıkça onaylandı.

## Ek A2. v0.2 → v0.3 değişiklikleri (v0.2 denetimi + kullanıcı kararları, 2026-11-10)

"Denetim 2-n" = v0.2 denetiminin n numaralı bulgusu. Bu tablodaki "Denetim"
kaynaklı uygulama ayrıntılarının G2, G4 ve G5 ile ilgili olanları v0.4'te
kullanıcı tarafından onaylandı veya değiştirildi (Ek A3).

| Konu | v0.2 | v0.3 | Kaynak |
|---|---|---|---|
| G6 ve kapılar | G6 yalnızca iki kontrol birden tutmazsa DUR | Herhangi bir kapı başarısızsa DUR; sabit hata kontrol listesi; yalnızca bulunan hata düzeltilir; hata yoksa kullanıcıya sorulur (9) | Kullanıcı (denetim 2-1) |
| Denetim kaynaklı öğeler | Onay kaydı yoktu | D5, D8, 4.4, c* kuralı, G1–G6 açıkça onaylandı | Kullanıcı (denetim 2-2) |
| Seçim modelleri | Belirsiz | Yalnızca seed 1 (altı hücre); V-A seed 2–3 yalnızca σ (2.6) | Kullanıcı (denetim 2-3a) |
| α seçimi | "Çoğunluk" oyu | 30 çiftin ortalama ASR'si en yüksek; eşitlikte küçük α (4.4) | Kullanıcı (denetim 2-3b) |
| c*, c_4, kapılar | Saldırı ayarı belirtilmemişti | Kalibre edilmiş α, K, R ile (4.4, 4.5) | Kullanıcı (denetim 2-3c) |
| Restart tohumları | Belirtilmemişti | Ortak rastgele sayılar; R dizisi iç içe (4.2) | Kullanıcı (denetim 2-3d) |
| Ek B | "Kullanıcı onayıyla" | Değerler kuralın çıktısıdır; her değişiklik sapmadır (4.4) | Kullanıcı (denetim 2-3e) |
| Etkileşim ölçeği | Yoktu | H3-logit ikincil analiz, %95 GA (v0.4'te %98,33), yorum kuralı (3.2); sınırlılık (11) | Kullanıcı (denetim 2-4) |
| Geri çekilme sırası | — | Kullanıcı mevcut sırayı korudu; E önceliği yazıldı (8) | Kullanıcı (denetim 2-12) |
| Uygulama ayrıntıları | Eksikti | Sabit SHA256 tohum şeması ve tekdüze konum; Gu tarzı konum; gürültü çekiliş sayısı; G2 en iyi yineleme; G4 ek 5 puan koşulu; G5 sorgu dağılımı; test alt kümesi tohumu; eğitim AMP; belirlenimcilik kapısı başarısızlığı; epoch yuvarlama; warmup notu | Denetim 2-9, 2-10 |
| İstatistik ayrıntıları | Eksikti | Tabakalandırma notu; yöntemin ikincil analizlere uygulanması; V_seed = 0 durumu; saklanmayan simülasyon notu; eşdeğerlik sütununun "gerekli koşul" notu | Denetim 2-11, 2-16 |
| Bütçe formülü | worst-of-k tek yapılandırma; G3 yok | worst-of-k = 4 konum; G3 eklendi | Denetim 2-12 |
| Seçim modelleri hariç duyarlılık | Yalnızca red team'de vaat edilmişti | 5.2'ye eklendi (S − 1, betimleyici) | Denetim 2-13 |
| Atıf kapsamı | [jain2024aas] marj kaybını da destekliyor gibiydi | Yalnızca float32/AMP kapalı gerekçesi (4.2) | Denetim 2-8 |

## Ek A3. v0.3 → v0.4 değişiklikleri (v0.3 denetimi + kullanıcı kararları, 2026-11-10)

"Denetim 3-n" = v0.3 denetiminin n numaralı bulgusu.

| Konu | v0.3 | v0.4 | Kaynak |
|---|---|---|---|
| E, S, T_max kilidi | E Faz 3'ten önce değiştirilebiliyordu; S "Faz 3 başlamadan" sabitleniyordu | Üçü Faz 0 sonunda, ilk eğitim koşusundan önce kilitlenir; sonraki değişiklik sapma + LR seçimi, Faz 1, Faz 2 baştan; Faz 3'te T_max aşılırsa koşular tamamlanır, aşım raporlanır (8) | Kullanıcı (denetim 3-1) |
| G2 | Marj koşulu (0,01 logit, en iyi yineleme); 0,5 puan sabit tolerans; hangi R belirsiz | Marj betimleyici; tol = max(0,5; 2 × eşleştirilmiş bootstrap SE); K adımının R = 1 koşuları (9) | Kullanıcı (denetim 3-2) |
| G4, G5 | Onay kaydı yoktu | G4 +5 puan ve G5 500/500 sorgu onaylandı (9) | Kullanıcı (denetim 3-2) |
| İlk başarıdan sonra | Belirtilmemişti | Optimizasyon K adımın sonuna kadar sürer (4.2) | Kullanıcı (denetim 3-2) |
| H3-logit | %95 GA; yalnızca bir yorum kuralı | %98,33 GA; EŞDEĞER/SONUÇSUZ + logit işareti için betimleyici kural (3.2) | Kullanıcı (denetim 3-9) |
| Basit etkiler | Yalnızca H3 "ETKİ (+)/(−)" | "ETKİ VAR, KÜÇÜK" da dahil (3.3) | Kullanıcı (denetim 3-9) |
| Uygulama ayrıntıları | Eksikti | Tohum dizgeleri; bölünme çekimi; G5'in 200 görüntüsü ve aynı görüntülerde PGD; worst-of-k yerine koymadan; c_4 altı hücre; temiz değerlendirme float32; NaN tanımı; belirlenimcilik kapısının koşuları; gradyan biriktirme, BatchNorm ve karıştırma seçimi; Faz 0 test etiketi okuması; saldırı hatası yeniden denemesi (2.3, 2.5, 2.6, 4.2, 4.3, 4.5, 4.9, 7, 9) | Denetim 3-7, 3-8, 3-12 |
| Atıf kapsamı | "taşma/altına taşma" | "altına taşma" (C32 yalnızca bunu destekliyor) (4.2) | Denetim 3-6 |

## Ek A4. v0.4 → v0.5 değişiklikleri (v0.4 denetimi + kullanıcı kararları, 2026-11-10)

"Denetim 4-n" = v0.4 denetiminin n numaralı bulgusu. Kullanıcı ayrıca
v0.4'teki dört uygulama ayrıntısını açıkça onayladı: bölünme sırası
350/100/50 (2.5), G2 bootstrap B = 2.000 (9), belirlenimcilik kapısının
koşuları (2.6) ve mixup/CutMix seçiminin etkin batch başına yapılması (2.3).

| Konu | v0.4 | v0.5 | Kaynak |
|---|---|---|---|
| Belirlenimcilik kapısı | Belirlenimci yeniden deneme, belirlenimci olmayan orijinalle karşılaştırılıyordu; veri yükleyici ayarı yalnızca ilk denemede | Tüm eğitimler `num_workers=0` + sabit tohum; başarısızsa belirlenimci modda iki yeni koşu birbiriyle karşılaştırılır; geçerse sonraki tüm eğitimler ve LR pilotları bu modda; yine başarısızsa DUR (2.6) | Kullanıcı (denetim 4-1) |
| §0 farklar | D10, D11, D12 yoktu | G2 (ASR tabanlı), Faz 1'de V-A seed 2–3, belirlenimcilik toleransı eklendi | Denetim 4-4 |
| Etkileşim varken H1/H2 | Etiketlerin durumu belirsiz | Etiketler değişmeden raporlanır, "etkileşim var" işaretlenir (3.3) | Kullanıcı varsayılanı (denetim 4-5) |
| S1 hedef hücre | Ölçüt belirsiz | val-clean'e göre en düşük (6) | Denetim 4-6 |
| Gu tarzı protokol | Ayrı `gu4` saldırısı | s4a koşuları yeniden kullanılır; yalnızca ölçü değişir (4.7) | Kullanıcı varsayılanı (denetim 4-7) |
| Kodla dondurulan ayrıntılar | Belirtilmemişti | Weight decay kapsamı, augmentation sırası, ViT başlatma Faz 1'den önce commit'lenen kodla dondurulur; indeks sırası tanımlandı (2.3, 4.3) | Kullanıcı varsayılanı (denetim 4-9) |
| T_max aşımı ve devam etmeme | Yalnızca Faz 3; devam etmeme kuralı yoktu | Faz 1–4; devam edilmezse çalışma durur ve raporlanır (8, 9) | Kullanıcı varsayılanı (denetim 4-10) |
| Atıflar | DeiT anahtarı, özgün yama makalesi ve marj kaybı kaynağı eksikti | [touvron2021deit], [brown2017patch], [carlini2017cw] eklendi; bootstrap gerekçesi "bizim beklentimiz" olarak yazıldı (2.3, 4.1, 4.2, 5.2, D5) | Denetim 4-13 |
| Konum aralıkları | s = 4 için genel kural {0…28} izin veriyordu | Kullanılan aralıklar açıkça yazıldı (s4a/s4o {0…24}) (4.3); worst-of-k köşe kümesi tanımlandı (4.9) | Denetim 4-16 |
| G2, G3, G6 notları | Yoktu | G2'de K dizisinin tamamı ve çoklu kontrol notu; G3'ün R kuralından türediği; G6'nın tek seed gürültüsü (9) | Kullanıcı varsayılanı (denetim 4-2, 4-3, 4-17) |
| Ek betimleyici tablolar | Red team'de Holm/BH seçimi açıktı | İkincil karşıtlıklar için Holm tablosu (4.10); δ = 2 ve 5 ile etiket tablosu (5.3); ikisi de etiket değiştirmez | Kullanıcı varsayılanı (denetim 4-8, 4-18) |
| Bütçe formülü | 2 literatür protokolü | 1 (Gu tarzı s4a'yı yeniden kullanır) (8) | Denetim 4-7 sonucu |

## Ek B. Faz 2 sonrası eklenecekler (henüz boş)
α, K, R; c*, c_4; σ tahmini ve tespit edilebilir etkiler. Faz 3'ten önce
eklenir. Değerler 4.4–4.5 ve 5.4'teki kuralların çıktısıdır; kullanıcı
yalnızca kuralların doğru uygulandığını onaylar. Kuralın çıktısından her
değişiklik bir sapmadır ve `docs/deviations.md` dosyasına yazılır.
