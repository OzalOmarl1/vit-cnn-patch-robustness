# Ön Kayıt Eki — Keşifsel Genişletmeler (exploratory addendum)

**Sürüm:** v0.5 (2026-11-14; dondurulacak metin). v0.1 (commit
a272353), v0.2 (9106f9e), v0.3 (54ffd89) ve v0.4 (9f0353a) bağımsız
denetimlerden "FREEZABLE WITH FIXES" aldı; v0.4 denetiminde HIGH bulgu
yoktu (birebir raporlar: `results/logs/addendum_audit_v0.{1,2,3,4}_2026-11-14.md`).
v0.5 v0.4 denetiminin bütün bulgularını işler; **v0.5 ayrıca bağımsız
olarak yeniden denetlenmedi** (değişiklikler denetçinin önerdiği
düzeltmelerdir) (değişiklik listesi: Ek Z). **Çelişki olursa bu ek,
`docs/publication_plan.tr.md`'den önce gelir** (denetim N9).

**Dondurma kuralı (denetim F2, N1, P10):** Bu ek `prereg-addendum-v1`
etiketiyle şu koşulların **hepsi** sağlanırken dondurulur:
(a) Faz 2'nin hiçbir toplu çıktısı yazılmamış ve okunmamış:
`results/phase2/phase2_report.json`, `results/logs/phase2_2026-11-13.log`
içindeki son özet satırı (`scripts/phase2.py` bitince α, K, R, seçim ve
`all_pass` yazdırır) ve ön kayıt Ek B; (b) hiçbir R aşaması npz dosyası
(`_r1` veya üstü) yok; böylece seçilen K dosya adlarından çıkarılamaz.
Etiket mesajına dondurma anındaki manifest yazılır: `results/phase2/raw/`
altındaki her npz için `results/phase2/raw/`'a göre göreli POSIX yolu ve
SHA256, satır biçimi `"<yol>  <sha256>\n"`, yollar bayt sırasına göre
sıralı, UTF-8; mesaja dosya sayısı ve bu metnin SHA256'sı yazılır.
Manifest hesaplanırken dosyalar yalnızca bayt olarak okunur (içerik
çözülmez). İş çalışırken yarım yazılmış bir dosya yakalanmasın diye
manifest en az 60 sn arayla iki kez hesaplanır; yalnızca iki hesapta da
aynı olan dosyalar manifeste girer, farklı olanlar etiket mesajında
adlarıyla listelenir. Manifest `scripts/addendum_freeze_manifest.py` ile hesaplanır; betik
koşulları (Ek B'nin boş olması dahil) denetler ve önce commit'lenir; etiket
mesajına betiğin commit hash'i, manifest özeti, dosya sayısı ve dışarıda
kalan dosyalar yazılır (denetim v0.4 N8). Koşullar sağlanamazsa ek "Faz 2
sonuçları yazıldıktan sonra donduruldu" diye işaretlenir ve bu, makalede
söylenir.

**Bağlantı:** Ana ön kayıt `docs/preregistration.tr.md` v0.5 (`prereg-v1`)
ve `docs/deviations.md` (DV1–DV23). Bu ek ana ön kaydın **hiçbir**
hipotezini, eşiğini, analizini, karar kuralını, hücresini, değerlendirme
kapsamını veya bütçesini değiştirmez. Ana ön kayıttaki doğrulayıcı aile
(H1–H3) ve ikincil analizler aynen kalır. Bu ekteki her analiz
**keşifsel** etiketlidir; makalede doğrulayıcı iddia olarak sunulmaz;
özette (abstract) ancak "keşifsel" nitelemesiyle anılabilir.
`docs/deviations.md`'ye "ekleme (sapma değil)" olarak girilir.

## Zamanlama ve görülen bilgi beyanı (denetim F1)

Bu ek yazılırken (2026-11-14) yazarın (YZ ve depo) elinde şunlar vardı:
1. **Faz 2 smoke testi** (`results/phase2_smoke/phase2_report.json`,
   commit 298eb84): Faz 1 seed 1 modelleriyle, **64 eğitim görüntüsünde**
   hücre ve yapılandırma başına ASR'ler. Bu dosya oluşturulduğu oturumda
   görüldü. Gösterdiği desen (eğitim görüntülerinde): V-A en kırılgan
   hücre; Tarif B iki mimaride de ASR'yi düşürüyor. Bu bilgi X tasarımları
   yazılırken mevcuttu.
2. **Faz 1 sonuçları:** val-clean doğrulukları ve LR seçimleri
   (`results/phase1_summary.json`, `results/lr_selection.json`): V-A
   0,25× (2× NaN), R-B ve R-Bm 4× (ızgara uzantısı).
3. **Faz 2'den:** (i) seçilen α (= 0,05; ilk K koşusunun dosya adından
   çıkarıldı); (ii) süre tahmini için hesaplanan, altı hücre ve beş
   yapılandırma birleştirilmiş tek oran: α = 0,05, K = 200, r0, iki kaybın
   birleşimi; saldırılan 27.530 görüntüden 7.755'i kırılmadı (0,282).
   Komut: `python scripts/planning_pooled_unsolved.py` → 
   `results/planning/pooled_unsolved_k200.json` (yalnızca α aşaması
   dosyalarını okur). (iii) **K aşaması npz dosyaları yazılıyordu**
   (`a0.05_K{100,400,800,1000}_r0.npz`; v0.3 yazılırken 75 dosya; sayısı
   dondurma manifestinde). Bunların içerikleri okunmadı; yalnızca bir kez
   `R-A_s1/s4a/ce/` altındaki dosyaların **anahtar adları** (`success`,
   `first_iter`, `best_margin`, `error`, `ran`) listelendi, değerleri
   okunmadı; dosya adları ve sayıları süre izleme için listelendi.
   Attack-val üzerinde hücre bazlı hiçbir ASR okunmadı; R aşaması ve kapı
   çıktıları yazılmadı.
4. **Test verisi:** test görüntülerine hiç erişilmedi.
   `results/test_access_log.jsonl`'daki tek kayıt, ana ön kayıt 2.5'te izin
   verilen Faz 0 etiket okumasıdır; ayrıca DV15'te kaydedilen, bir birim
   testinin log'lanmamış en az 4 etiket okuması vardır (etiketler hiçbir
   yerde kullanılmadı).
5. X0'daki V-A-long hücresi ana ön kayıtta zaten vardı; yalnızca analizi
   burada tanımlanıyor.

## Gerekçe ve kapsam (denetim F14)
`docs/publication_plan.tr.md`; red team 10 (yalnızca CIFAR-10), 12
(mimari başına tek örnek), 11 (ölçek) ve 3 (temiz doğruluk karıştırıcısı;
X0 yalnızca V-A'nın **eğitim süresi** yönünü ele alır), 19 (V-A'nın LR
ayarı; X5) ve 20 (H1–H3'te R-B'nin temiz doğruluk eşleşmesi; X6). X5 ve
X6, red team 19 ve 20'deki "ek deney" vaatlerinin tek geçerli
tanımlarıdır (denetim N3).

## X-K. Ana ön kayıttan devralınan kurallar (denetim F3)
Aksi yazılmadıkça X koşuları ve değerlendirmeleri şunlara tabidir:
ana ön kayıt 2.3 (tarifler ve kodla dondurma ilkesi), 2.4 (LR kuralı;
X2 istisnası aşağıda), 2.6 (seed tanımı, `num_workers=0`, tohumlu
üreteçler, AMP float16 eğitimi, float32 saldırı), 2.7 (⌊E/4⌋, ⌊E/2⌋,
⌊3E/4⌋, E checkpoint'leri; SHA256 → `results/checkpoint_hashes.json`;
dondurulmuş checkpoint'in üzerine yazılmaz; ana analizde son epoch),
4.1–4.3 ve 4.8 (tehdit modeli, PGD, iki kayıp, konum tanımları, gürültü
kontrolü), 5.1 (aralık yöntemi; eşit olmayan S), 7 (dışlama; X1 istisnası
aşağıda), ve şu DV'ler: DV4 (TF32 kapalı; R iç içe), DV9 ve DV17 (LR uç
durumları ve beraberlikler; c* beraberliği), DV10 (tohum türetimi; ad
alanı aşağıda), DV13 (i)–(ii) her yerde; **DV13 (iii) (ilk başarıda
bırakma) yalnızca X test değerlendirmelerinde** uygulanır, X attack-val
kontrollerinde uygulanmaz; DV16 (a)–(c) (DUR yerine devam yolları; bozuk
koşuda yedek seed ve S_c azalması), DV18 (kod dondurma ilkesi), DV19 ve
DV22 (görev oranı; süre muhasebesi kısılmamış süre tahminiyle).
**S1 (checkpoint eşleştirme) X1 ve X2'de koşulmaz** (bütçe; keşifsel).
Temiz doğruluk bayrağı ve S2 (ortak doğru görüntüler) raporlanır.
**5.2'deki seçim modelleri hariç duyarlılık:** X1'de (c*₁₀₀ seed 1
modelleriyle seçildiği için) betimleyici olarak koşulur (S = 2). X0, X2,
X5 ve X6'da karşıtlıklara giren ana hücrelerin seed 1 modelleri (c*'yi
seçen modeller) çıkarılarak (ana hücreler S = 4) betimleyici olarak
koşulur; X hücrelerinin seed'lerinin hepsi kalır (denetim N8c).
**Değerlendirme kodu (denetim N8d):** X test değerlendirmeleri, Faz 4
için dondurulan değerlendirme ve analiz kodunu değiştirmeden kullanır
(hash'i X kod dondurmasına yazılır); yalnızca veri yükleyici ve model
kurucu yeni modüllerden gelir; X model yükleyicisi, dondurulmuş
`load_model` ile aynı SHA256 kayıt doğrulamasını
(`results/checkpoint_hashes.json`) yapar (denetim v0.4 N7).
**Süre muhasebesi (denetim N5):** DV22'nin kısılmamış süre tahmininde X
hücreleri için başvuru, o hücrenin kendi tamamlanmış epoch sürelerinin %10'luk
dilimidir.

---

## X0. V-A-long analizi

Ana ön kayıt V-A-long'u tanımlar (2.1: V-A, Tarif A, 2E epoch, S = 3; LR =
V-A'nın seçtiği LR) ve değerlendirmesini Faz 4'e ve ana bütçeye koyar.
**V-A-long, ana ön kayıt ve DV14'ün belirlediği gibi (yapılandırmalar,
Faz 4, ana bütçe) değerlendirilir; X0 yalnızca analizi ekler**
(denetim F10). Analiz, doğrulayıcı analiz commit'lendikten sonra
hesaplanır.

- **Ölçüler:** test alt kümesinde (2.000) temiz doğruluk ve ASR; c*, hizalı.
- **Karşıtlıklar** (5.1 yöntemi, **%95 GA**, eşit olmayan S):
  - L1: V-A-long − V-A.
  - L2: Δ_arch^long = ½[(V-A-long − R-A) + (V-B − R-B)].
  - L3: Δ_rec^long = ½[(R-B − R-A) + (V-B − V-A-long)].
  - L4: Δ_int^long = (V-B − R-B) − (V-A-long − R-A).
- **Karşılaştırma ölçeği (denetim F4):** L2–L4, ana karşıtlıkların
  (Δ_arch, Δ_rec, Δ_int) **%95 GA**'larıyla karşılaştırılır (aynı yöntemle
  hesaplanan, betimleyici; doğrulayıcı etiketler %98,33 ile verilir ve
  değişmez).
- **Özdeşlik (denetim N2):** her L karşıtlığı, ana karşıtlığıyla dört
  hücreden üçünü paylaşır: L2 − Δ_arch = ½·L1, L3 − Δ_rec = −½·L1,
  L4 − Δ_int = −L1. Yani ana karşıtlıktan sapmanın tek kaynağı L1'dir.
- **L1'in etiketi:** ana 3.3'teki yönsüz etiketler, %95 GA ile
  ("keşifsel").
- **Ana metindeki uyarı cümlesi yalnızca L1'e bağlıdır:** L1'in %95 GA'sı
  0'ı dışlıyor ve |L̂1| ≥ δ ise, ana metinde "V-A'nın eğitim süresi V-A'nın
  ASR'sini δ'dan fazla değiştirdi; Δ_arch, Δ_rec ve Δ_int bu yüzden V-A'nın
  eğitim süresine duyarlıdır (Δ_int için etki L1'in tamamı, ana etkiler
  için yarısı kadardır)" yazılır. Aksi halde yalnızca betimlenir.
- **Çift etiketleri (yalnızca betimleyici;** her L2–L4 ve karşılık gelen ana
  karşıtlık; sırayla, ilk sağlanan):
  1. **ikisi de eşdeğer:** iki GA da (−δ, δ) içinde (δ = 3,0).
  2. **aynı yön:** iki GA da 0'ı aynı tarafta dışlıyor.
  3. **zıt yön:** iki GA da 0'ı dışlıyor, işaretler zıt.
  4. **uyumsuz:** biri (−δ, δ) içinde, diğeri 0'ı dışlıyor.
  5. **belirlenemedi:** diğer durumlar.
  Her satırda iki karşıtlığın en büyük ikili temiz doğruluk farkı yan yana
  raporlanır. Çift etiketleri hiçbir ana metin cümlesini tetiklemez
  (S farkı nedeniyle GA genişlikleri farklıdır).

## X1. CIFAR-100'de 2×2 tekrar

**Soru:** Ana karşıtlıkların yönü, sınıf sayısı ve görev zorluğu değişince
aynı kalıyor mu?

- **Veri:** CIFAR-100, 100 **ince (fine)** etiket. Kaynak:
  [krizhevsky2009cifar] (**VERIFY:** bu anahtar `docs/refs_check.md`'de
  NOT FOUND; CIFAR-100'ün aynı teknik raporda tanıtıldığı doğrulanmadı).
  Resmî arşiv ve MD5 (torchvision kaydı) Faz 0'daki gibi doğrulanır.
  Lisans: CIFAR-10 ile aynı durum (**VERIFY**; veri yeniden dağıtılmaz;
  `docs/licenses.md`).
- **Bölünme (sabit, tohum 0):** her sınıfın 500 eğitim indeksi (dosyadaki
  artan sırayla) `numpy.random.default_rng(0)` ile sınıf sırasına göre
  (0–99) permüte edilir; ilk 35 val-clean (3.500), sonraki 10 attack-val
  (1.000), sonraki 5 occluder-pool (500; kullanılmaz), kalan 450 eğitim
  (45.000). Bölünme SHA256'sı commit'lenir.
- **Test alt kümesi ve test erişimi (denetim F5):** sınıf başına 20,
  toplam 2.000; `default_rng(1)` ile sınıf başına yerine koymadan. Bunun
  için CIFAR-100 test **etiketleri** bir kez, X1 eğitimlerinden önce,
  yalnızca etiket okuyan ayrı bir fonksiyonla okunur ve
  `results/test_access_log.jsonl`'a yazılır (ana 2.5'teki istisnanın
  aynısı). Test görüntüleri yalnızca X1 test değerlendirmesinde (X4
  sırasına göre) okunur ve log'lanır.
- **Normalizasyon:** CIFAR-100'ün 45.000'lik eğitim bölümünden, ana
  çalışmadaki yöntemle hesaplanan kanal ortalaması ve SS'si
  (`configs/normalization_x1.json`), model içinde.
- **Hücreler:** R-A₁₀₀, R-B₁₀₀, V-A₁₀₀, V-B₁₀₀. Mimariler ana çalışmadakiyle
  aynı; tek fark 100 sınıflı çıkış (ResNet-18'e 46.170, ViT'e 28.890 ek
  parametre). Parametre eşleme yeniden yapılmaz.
- **Tarifler ve E:** ana 2.3 aynen; E = ana kilitli E.
- **Seed'ler:** S = 3. Tohum = SHA256("seed|x1|{hücre}|{i}") özetinin ilk 4
  baytı (büyük uçlu); i = 1…3; yedekler i = 4, 5 (ve DV16b'deki gibi
  gerekirse 6, 7, …). `configs/seeds_x.json`. Görüntü başına tohum
  dizgeleri (konum, başlangıç, gürültü), dondurulmuş değerlendirme
  kodunun dizge biçimi değişmeden, **bölüm (split) adı** alanıyla ayrılır:
  bölüm adları `x1|attackval` ve `x1|test` (ör. `loc|x1|test|{indeks}|…`);
  {indeks} CIFAR-100 `train`/`test` dosyalarındaki indekstir (denetim P9).
  Bölüm adı ("|" içerdiği için) **dosya yollarında kullanılmaz**; önbellek
  yolları ayrı, yol için güvenli adlarla kurulur (denetim v0.4 N7).
- **LR:** ana 2.4 kuralı (DV9, DV16c, DV17 dahil), CIFAR-100 val-clean'de,
  ⌊E/4⌋ epoch'luk pilotlarla **yeniden** uygulanır (aktarım yok).
- **Belirlenimcilik (denetim F7):** R-A₁₀₀'ün 1× pilotu aynı tohumla bir
  kez yeniden koşulur; ölçüt ana 2.6 (≤ 0,1 puan). Başarısızsa mod
  değiştirilmez; X1 için tekrarlanabilirlik "doğrulanmadı" diye raporlanır.
- **Dışlama:** ana 7 aynen; tek fark "bozuk koşu" eşiği son epoch val-clean
  < %10 (CIFAR-100'de şans %1; %40 bu görev için anlamlı değil).
- **Saldırı:** α, K, R Faz 2'de seçilenler (yeniden kalibrasyon yok).
  **c*₁₀₀** ana 4.5 kuralıyla (DV17c dahil) CIFAR-100 attack-val'de, dört
  hücrenin seed 1 modelleriyle, {4, 8, 12} hizalı boyutlar arasından
  seçilir. **X1'in birincil yapılandırması c*₁₀₀'dür** (analiz ve uyum
  ölçütü). c* (CIFAR-10) farklıysa X1 modelleri onda da ölçülür
  (yalnızca betimleyici).
- **Saldırı doğrulaması** (betimleyici; DUR yok; bkz. X-T tablosu),
  CIFAR-100 attack-val'de seed 1 modelleriyle, c*₁₀₀'de.
- **Analiz:** Δ_arch, Δ_rec, Δ_int (5.1 yöntemi, **%95 GA**) ve
  Δ_int^logit (H3-logit tanımıyla, **%95 GA**); temiz doğruluk bayrağı ve S2
  (%95). Ana 3.3 etiketleri "keşifsel" işaretiyle.
- **Ana çalışmayla uyum:** her karşıtlık için CIFAR-10 (c*, %95 GA,
  betimleyici) ile CIFAR-100 (c*₁₀₀, %95 GA) karşılaştırılır; etiketler
  X0'daki 1–5 ile aynı ("ikisi de eşdeğer", "aynı yön", "zıt yön",
  "uyumsuz", "belirlenemedi"). S = 3 ile GA'ların geniş olması beklenir.

## X2. ConvNeXt tarzı bir CNN, CIFAR-10

**Soru:** Tarif etkisi ve ViT–CNN farkı, farklı tasarım seçimleri taşıyan
üçüncü bir mimaride nasıl görünür? "ConvNeXt tarzı" adı yalnızca
esinlenmeyi belirtir; ConvNeXt'in tasarım ayrıntılarına ve iddialarına
dair her ifade **VERIFY** durumundadır ve `liu2022convnext` (henüz
`references.bib`'de yok) doğrulanıp `docs/claim_support.tsv` satırı
yazılmadan makaleye girmez. Aşağıdaki mimari bizim tanımımızdır;
ConvNeXt'in birebir kopyası olduğu iddia edilmez.

- **Mimari (kendi kodumuz; başka bir depodan kod alınmaz; önceden
  eğitilmiş ağırlık yok):** giriş 3×3 evrişim (adım 1, bias'lı) +
  LayerNorm; 4 aşama, aşama genişlikleri taban × {1, 2, 4, 8}; aşamalar
  arasında LayerNorm + 2×2 evrişim (adım 2) ile aşağı örnekleme (toplam 8
  kat, ResNet-18 CIFAR varyantıyla aynı). Blok: 7×7 derinlemesine
  (depthwise) evrişim → LayerNorm → 1×1 (4× genişletme) → GELU → 1×1 →
  artık bağlantı. **Layer scale yok** (denetim F7: 1e-6 başlangıçlı layer
  scale'in SGD ile etkileşimi Tarif A'yı mimariye özgü bir nedenle
  zayıflatabilirdi). Stochastic depth yok. Global ortalama havuzlama +
  LayerNorm + doğrusal sınıflandırıcı. **Her LayerNorm kanallar-sonda
  (channels-last), yalnızca C boyutu üzerinde** normalleştirir. Tüm
  evrişimler bias'lı. Weight decay'in hangi parametrelere uygulandığı ana
  çalışmadaki tarif koduyla aynı kuralı izler (kodla dondurulur).
- **Boyut seçim kuralı (yalnızca parametre sayısı):** derinlik
  {[2, 2, 6, 2], [3, 3, 9, 3]} × taban genişlik {48, 56, 64, 72, 80, 96};
  ResNet-18 parametre sayısına (11.173.962) en yakın; ±%15 içinde olmalı;
  eşitlikte daha sığ olan; hiçbiri yoksa DUR ve kayıt. **Beklenen seçim
  (analitik hesap, bu tanımla, layer scale yok):** [2, 2, 6, 2], taban 72,
  ≈ 10.775.242 parametre (≈ −%3,6). Diğer ±%15 adayları: [3, 3, 9, 3],
  taban 56 (≈ 9.561.618; −%14,4) ve [3, 3, 9, 3], taban 64 (≈ 12.451.274;
  +%11,4) (denetim N4). Kesin sayı ve FLOPs X kod dondurmasında
  `torch.utils.flop_counter` ve parametre sayımıyla yazılır; seçim o
  sayıyla yapılır.
- **Hücreler:** C-A, C-B (Tarif A ve B, ana 2.3 aynen; B-mix yok). S = 3. E
  = ana E. Tohum = SHA256("seed|x2|{hücre}|{i}") ilk 4 bayt; i = 1…3;
  yedekler DV16b'deki gibi. **Görüntü başına tohum dizgeleri** (konum,
  başlangıç, gürültü) ana çalışmadakilerle **aynıdır** (önek yok); böylece C
  hücreleri R ve V hücreleriyle aynı konum ve başlangıçlarla eşleşir
  (denetim N8b).
- **LR (ana 2.4'ten bilinçli istisna, denetim F7):** LayerNorm'lu ağlarda
  SGD'nin 0,1 temel LR'de kararsızlığı ana çalışmada görüldü (V-A: 2× NaN;
  red team 19). Bu yüzden X2'de ızgara her iki hücrede {0,125×, 0,25×,
  0,5×, 1×, 2×} temel LR'dir; eşitlik toleransı (1×'e göre ≤ 0,5 puan) ve
  kenar kuralı (en iyi nokta kenardaysa bir uzatma: 0,0625× veya 4×) ana
  2.4 ve DV9/DV17 ile aynı. Pilotlar ⌊E/4⌋ epoch, seed 1.
- **Belirlenimcilik:** C-A'nın 1× pilotu (NaN ise seçilen LR'deki pilotu)
  aynı tohumla bir kez yeniden koşulur; ölçüt ana 2.6. Başarısızsa X2 için
  tekrarlanabilirlik "doğrulanmadı" diye raporlanır.
- **Dışlama:** ana 7 aynen (%40 eşiği).
- **Saldırı:** α, K, R ve c* (CIFAR-10, Faz 2) aynen; hizalı. C-A ve C-B'nin
  attack-val ASR'si c*'de [10, 90] bandına göre raporlanır (c* C
  hücreleriyle seçilmedi). Saldırı doğrulaması X-T tablosuyla, CIFAR-10
  attack-val'de, C-A ve C-B seed 1 modelleriyle.
- **Karşıtlıklar** (5.1 yöntemi, %95 GA; R/V hücreleri S = 5, C hücreleri
  S = 3; c*, hizalı):
  - Δ_rec^C = C-B − C-A ve Δ_rec^R = R-B − R-A, Δ_rec^V = V-B − V-A
    (karşılaştırma için; ikincisi ve üçüncüsü ana verilerden).
  - Tarif içi: C-x − R-x ve C-x − V-x (x ∈ {A, B}).
  - Δ_int^{V,C} = (V-B − C-B) − (V-A − C-A); Δ_int^{R,C} = (R-B − C-B) −
    (R-A − C-A).
  - Temiz doğruluklar ve S2 aynı tanımla.
- **Fark etiketleri (denetim N8a):** her karşıtlık ana 3.3'teki yönsüz
  etiketleri %95 GA ile alır ve "keşifsel" diye işaretlenir.
- **Benzerlik dili (denetim F8):** Her benzerlik ifadesi yalnızca
  eşdeğerlikle kurulur: bir farkın %95 GA'sı (−δ, δ) içindeyse "bu düzende
  C-x ile V-x (veya R-x) ASR'si ±δ içinde kaldı" yazılır. Bu kural
  simetriktir (C–V ve C–R için, her tarifte; Δ_rec^C ile Δ_rec^R ve
  Δ_rec^V arasındaki farklar için de). GA 0'ı içerse bile (−δ, δ) dışına
  taşıyorsa "belirlenemedi" denir. "Modern CNN'ler ViT gibi / ResNet gibi
  davranır" türü aile düzeyinde genelleme **yazılmaz** (tek mimari, tek
  boyut).

## X-T. Saldırı doğrulama eşikleri (X1 ve X2; betimleyici; denetim F6)

Seçilen α, K, R ile; seed 1 modelleri; ilgili attack-val; c*₁₀₀ (X1) veya
c* (X2); iki kayıp; DV13 (iii) uygulanmaz.

| Kontrol | Tanım | "Yakınsamamış olabilir" notu koşulu |
|---|---|---|
| (i) restart | R yerine 2R iç içe restart (ortak rastgele sayılar) | ASR artışı ≥ 1,0 puan |
| (ii) adım | K yerine K dizisinde bir sonraki K, seçilen R ile; K = 1.000 seçildiyse 800 → 1.000 artışı (seçilen R ile) | ASR artışı ≥ 0,5 puan |
| (iii) gürültü | ana 4.8 / G4 (2R gürültü çekilişi) | optimize ASR ≤ gürültü ASR'si veya fark < 5 puan |
| (iv) gradyansız | ana G5 tanımı (1.000 sorgu); X1'de attack-val'in sınıf başına ilk 2 görüntüsü (200), X2'de ana G5'teki 200 görüntü | rastgele arama ASR'si PGD ASR'sini > 1 puan geçer |

Herhangi biri tetiklenirse ilgili X sonuçları bu notla raporlanır;
hiçbir şey yeniden koşulmaz veya değiştirilmez.

## X3. Ek eğitim gerektirmeyen analizler (ana çalışma verisi; denetim F12)

Hücreler: altı ana hücre ve V-A-long (c*, hizalı, test alt kümesi).
- **X3a — Görüntü düzeyinde örtüşme:** her model için "kırılan görüntü
  kümesi" = modelin başlangıçta doğru sınıflayıp saldırı sonrası yanlış
  sınıfladığı görüntüler. İki model arasındaki Jaccard, **ikisinin de
  başlangıçta doğru sınıfladığı** görüntülerle sınırlanarak hesaplanır.
  Hücre çifti değeri = farklı hücrelerdeki tüm model çiftlerinin Jaccard
  ortalaması; hücre içi referans = aynı hücredeki tüm farklı seed
  çiftlerinin ortalaması (her iki tarafta da tek model kümeleri). %95 GA:
  görüntü bootstrap'ı (B = 10.000, tohum 20261110; aynı indeks vektörü tüm
  modellere).
- **X3b — Konuma göre başarı:** uzaklık = yama merkezinin görüntü
  merkezine (16, 16) Öklid uzaklığı (piksel). Bölmeler: c* hizalı
  yapılandırmasının **izin verilen tüm köşeleri** üzerinden hesaplanan
  uzaklık dağılımının çeyrekliklerine göre sabit 4 bölme; çeyreklikler
  `numpy.quantile(..., method="linear")` ile; sınırdaki değerler alt
  bölmeye; kesim noktaları X kod dondurmasına yazılır (denetim N7). Bölme
  sayıları eşit olmayabilir; raporlanır. Model başına bölme ASR'si; hücre değeri = seed
  ortalaması; %95 GA 5.1 yöntemiyle. Yalnızca toplu oranlar raporlanır.
- **X3c — Ölçek duyarlılığı:** Δ_int probit ölçeğinde (H3-logit'teki 0,5
  düzeltmesi ve yöntemle), %95 GA (tek düzey kuralı; denetim N6);
  H3-logit'in yanında betimleyici (red team 11).

## X5. V-A için daha düşük LR (red team 19)

- **Pilotlar (denetim P3, P4):** V-A, **ana çalışmanın V-A 1. sıra
  tohumu** (`configs/seeds.json`; Faz 1'in 0,25× pilotuyla aynı başlatma ve
  veri sırası), ⌊E/4⌋ epoch, ana 2.4'teki pilot planı, LR ∈ {0,25×,
  0,125×, 0,0625×} temel LR. **0,25× pilotu X5 oturumunda yeniden koşulur**
  ve karşılaştırma noktası odur; Faz 1'deki 0,25× değeri
  (`results/lr_selection.json`) ve aradaki fark (sürüklenme) raporlanır.
  Ölçüt: son epoch val-clean. Belirlenimcilik ana çalışmadaki moddadır.
- **Karar kuralı:** 0,125× ve 0,0625×'ün en iyisi, yeniden koşulan 0,25×
  pilotunu **> 0,5 puan** geçerse tam eğitim yapılır. İkisi de geçerse
  0,125× seçilir, ancak 0,0625× ondan > 0,5 puan iyiyse 0,0625× seçilir;
  tam eşitlikte 0,125× (denetim P5). NaN olan nokta "başarısız" sayılır
  (2.4). Seçilen LR ile **V-A-lowLR** hücresi tam E epoch, S = 3 eğitilir
  (tohum SHA256("seed|x5|V-A-lowLR|{i}"), i = 1…3; yedekler DV16b gibi;
  2.7 checkpoint'leri ve hash'leri). Geçmezse tam eğitim yapılmaz ve
  "0,25×, denenen düşük LR'ler arasında 0,5 puan içinde en iyi" diye
  raporlanır. Ek uzatma yok.
- **Saldırı doğrulaması (denetim P6):** V-A-lowLR seed 1 modeliyle,
  CIFAR-10 attack-val'de, c*'de X-T (i)–(iii) ve [10, 90] bandına göre
  ASR raporu (betimleyici).
- **Değerlendirme:** test alt kümesinde temiz doğruluk ve ASR; c*, hizalı;
  ana çalışmanın görüntü başına tohum dizgeleri.
- **Karşıtlıklar:** M1 = V-A-lowLR − V-A (yönsüz 3.3 etiketleri, %95);
  M2–M4 = Δ_arch, Δ_rec, Δ_int'in V-A yerine V-A-lowLR'li karşılıkları.
  **Özdeşlik (denetim P7):** M2 − Δ_arch = ½·M1, M3 − Δ_rec = −½·M1,
  M4 − Δ_int = −M1. Çift etiketleri (X0'daki 1–5) yalnızca betimleyici.

## X6. H1–H3'te R-B için doğruluk eşlemesi: kısa eğitilmiş R-B (red team 20)

- **Hedef doğruluk (denetim P1, v0.4 N4):** ana S1'in H1–H3 ailesi
  hedefiyle aynı sayı: V-A'nın Faz 3 sonundaki **geçerli son modellerinin**
  val-clean ortalaması (yalnızca val). Faz 1'deki ön değer (seed 1–3
  ortalaması 79,81; `results/phase1_summary.json`) bu ek yazılırken
  biliniyordu; hedef o değildir.
- **Pilotlar (denetim P2, P3):** R-B, Tarif B, R-B'nin seçilen LR'si
  (`results/lr_selection.json`), tohum SHA256("seed|x6|R-B-short|1")
  (ASCII bayt dizgesi; "R-B-kısa" yalnızca metindeki addır; denetim v0.4
  N6); E' ∈
  {10, 20, 30, 40} epoch. Plan: E' uzunluğunda cosine; warmup =
  ⌈5 · E'/E⌉ = 1 epoch (dört E' için de 1; yani warmup oranı E' = 10'da
  %10, E' = 40'ta %2,5: plan şekli tam korunmaz, raporlanır). Her pilot
  tam bir 2.7 koşusudur (⌊E'/4⌋, ⌊E'/2⌋, ⌊3E'/4⌋ ve E' checkpoint'leri ve
  hash'leri). Ölçüt: son epoch val-clean. NaN kayıp veya son epoch
  val-clean < %40 olan pilot "başarısız" sayılır (2.4, 7).
- **Seçim:** geçerli pilotlar arasında |val-clean − hedef| en küçük olan
  E'; eşitlikte büyük E'. **Tolerans:** fark ≤ 3 puan ise "eşleşti".
  Hiçbir nokta tolerans içinde değilse tek bir uzatma: hedef bütün
  pilotlardan düşükse E' = 5 (warmup 1 epoch), bütün pilotlardan
  yüksekse E' = 60 (warmup ⌈1,5⌉ = 2 epoch); diğer durumlarda (hedef
  pilotların arasında ama hiçbiri 3 puan içinde değil) uzatma yoktur.
  Sonra en yakın olan seçilir; tolerans dışında kalırsa X6 "eşleşme
  sağlanamadı (fark = x puan)" etiketiyle sürer (denetim v0.4 N5). Seçilen uzunluktaki
  pilot R-B-kısa'nın 1. üyesidir; 2. ve 3. üyeler tohum i = 2, 3 ile aynı
  uzunlukta eğitilir (tohum SHA256("seed|x6|R-B-short|{i}"); bozuk koşu:
  DV16b, yedek tohum). Seçimde yalnızca
  val-clean kullanılır.
- **Kazananın laneti (denetim P3):** 1. üye hedefe yakınlığı için seçildiği
  için R-B-kısa'nın temiz doğruluğu ayrıca yalnızca 2. ve 3. üyelerden de
  raporlanır.
- **Saldırı doğrulaması (denetim P6):** R-B-kısa 1. üyesiyle CIFAR-10
  attack-val'de, c*'de X-T (i)–(iii) ve [10, 90] bandına göre ASR raporu
  (betimleyici).
- **Değerlendirme:** test alt kümesinde temiz doğruluk ve ASR; c*, hizalı;
  ana çalışmanın görüntü başına tohum dizgeleri.
- **Birincil X6 karşıtlıkları, S1-k (doğruluk eşlemeli; denetim P1):**
  V-A son modeller; R-A ve V-B, ana ön kayıt 6 ve DV23'ün aile başına,
  yalnızca val'e dayanan kuralıyla seçilen S1 checkpoint'lerinde; R-B
  yerine R-B-kısa son modeller.
  Δ_arch^{S1k} = ½[(V-A − R-A^{S1}) + (V-B^{S1} − R-B-kısa)],
  Δ_rec^{S1k} = ½[(R-B-kısa − R-A^{S1}) + (V-B^{S1} − V-A)],
  Δ_int^{S1k} = (V-B^{S1} − R-B-kısa) − (V-A − R-A^{S1});
  %95 GA (5.1), yönsüz 3.3 etiketleri ("keşifsel"); dört hücrenin en büyük
  ikili temiz doğruluk farkı (test) yan yana. **Checkpoint seçimi
  (denetim v0.4 N3):** R-A^{S1} ve V-B^{S1}, ana ön kayıt 6'daki seed
  başına, yalnızca val'e dayanan "hedefe en yakın kayıtlı checkpoint"
  kuralıyla ve **H1–H3 ailesi hedefiyle** seçilir; bu seçim temiz doğruluk
  bayrağı tetiklense de tetiklenmese de yapılır. Bu checkpoint'lerin
  saldırıları Faz 4'te herhangi bir nedenle (bayrak tetiklenmedi, DV14)
  koşulmamışsa X bütçesinden, yalnızca c* hizalı için koşulur. Ana S1, X
  bütçesiyle koşulan saldırılarla **tamamlanmaz**; DV14'ün veya bayrağın
  bıraktığı hâliyle raporlanır.
- **Ek karşıtlıklar:** Q1 = R-B-kısa − R-B (yönsüz 3.3, %95). Δ^k
  (R-A ve V-B **son** modellerle: Δ_arch^k = ½[(V-A − R-A) + (V-B −
  R-B-kısa)], Δ_rec^k = ½[(R-B-kısa − R-A) + (V-B − V-A)], Δ_int^k =
  (V-B − R-B-kısa) − (V-A − R-A)) doğruluk eşlemeli **değildir** ve
  yalnızca betimleyicidir. Özdeşlik: Δ_arch^k − Δ_arch = −½·Q1,
  Δ_rec^k − Δ_rec = ½·Q1, Δ_int^k − Δ_int = −Q1.
- **Karıştırıcı:** R-B-kısa doğrulukla birlikte **eğitim aşamasını** da
  değiştirir (kısa planın sonunda, LR sıfıra inmiş bir model); S1
  checkpoint'leri ise uzun planın ortasındadır. Bu metinde yazılır.

## X-Y. Ana metin uyarıları (X0, X5, X6; denetim N2, P7)

- Uyarılar yalnızca önceden belirlenmiş tek karşıtlıklara bağlıdır: X0'da
  L1, X5'te M1, X6'da Q1 ve S1-k karşıtlıkları.
- **Duyarlılık cümlesi:** L1, M1 veya Q1'in %95 GA'sı 0'ı dışlıyor ve
  |θ̂| ≥ δ ise, ilgili ana karşıtlıkların V-A'nın eğitim süresine (L1),
  V-A'nın LR ayarına (M1) veya R-B'nin doğruluğuna ve eğitim uzunluğuna
  (Q1) duyarlı olduğu yazılır; etki Δ_int için θ̂'nın tamamı, ana etkiler
  için yarısı kadardır (özdeşlikler).
- **Duyarsızlık cümlesi** ("ana sonuç ... ile değişmedi") yalnızca L1, M1
  veya Q1 "EŞDEĞER" etiketini alırsa yazılabilir; diğer durumlarda
  "belirlenemedi" yazılır.
- **S1-k (denetim v0.4 N1):** her S1-k karşıtlığı, ana karşıtlığın
  **%95 GA** ile (5.1 yöntemi, betimleyici) yeniden hesaplanmış hâliyle
  karşılaştırılır ve X0'daki çift etiketlerinden (1–5) birini alır. Ana
  doğrulayıcı etiketlerle (%98,33; H2'de yönlü etiket kümesi)
  karşılaştırılmaz. Tartışma'daki karıştırıcı cümlesi yalnızca "zıt yön"
  veya "uyumsuz" etiketinde yazılır. "Aynı yön" veya "ikisi de eşdeğer"
  yalnızca "S1-k ile tutarlı" diye yazılabilir, asla "karıştırıcı
  dışlandı" diye yazılmaz; aynı cümlede eğitim aşaması karıştırıcısı da
  anılır.
- Uyarılar **Tartışma veya Sınırlılıklar** bölümünde yer alır, "keşifsel"
  diye işaretlenir; H1–H3 etiketlerini ve Sonuçlar bölümündeki doğrulayıcı
  cümleleri değiştirmez.

## X-R. Faz 2 raporlama ekleri (red team 13 ve 17; denetim P11)

Yalnızca raporlama: (i) α taramasının hücre × yapılandırma bazında ASR
tablosu: seed 1 modelleri, α aşaması dosyaları `a{α}_K200_r0`, iki kaybın
birleşimi (ce ∪ margin; `scripts/phase2.py`'deki başarı tanımı), her
modelin başlangıçta doğru kümesi; attack-val; betimleyici. (ii) Ana ön
kayıt 9'daki DUR sonrası kontrol listesi, kapı sonucundan bağımsız olarak
her durumda uygulanır ve sonucu Faz 2 raporunda yazılır. Bu ekler hiçbir
seçim veya kapı kararını değiştirmez; **ancak kontrol listesi bir hata
bulursa ana ön kayıt 9 madde 2 ve DV6 aynen uygulanır** (denetim v0.4 N2).

## X-M. Çoklu karşılaştırma (denetim F11)
X0–X6'daki aralıklar için aile bazlı hata kontrolü **yoktur**. Ana
4.10/DV8'deki gibi, X karşıtlıklarının tamamı için betimleyici Holm
düzeltmeli bir tablo (p değeri DV8 tanımıyla) raporlanır; p eşiğiyle
karar verilmez. Etiketler keşifseldir ve şans eseri "etki" çıkabileceği
metinde yazılır.

## X4. Sıra, test erişimi, kod ve bütçe (denetim F9, F13)

- **Sıra:**
  1. Faz 3 ana eğitimleri (V-A-long dahil).
  2. Faz 4 ana değerlendirme (V-A-long dahil, ana ön kayıt ve DV14'e göre)
     ve **doğrulayıcı analizin `results/` altına yazılıp commit'lenmesi**;
     Faz 4 analiz kodu bir kod dondurma kaydıyla bundan önce dondurulur.
  3. X3 ve X0 analizleri (ek hesap: yalnızca analiz).
  4. X kod dondurması (`results/code_freeze_x.json`), X2 epoch süresi
     ölçümü, `results/planning/x_budget.json`.
  5. X5 ve X6 pilotları ve (kurala göre) eğitimleri; X1 ve X2: LR
     pilotları, belirlenimcilik yeniden koşuları, eğitimler.
  6. X1 c*₁₀₀ seçimi ve X-T kontrolleri (attack-val; X1, X2, X5, X6).
  7. X5, X6, X1 ve X2 test değerlendirmeleri ve analizleri.
- **Kod:** Faz 1/2 kod dondurmalarının kapsadığı dosyalara X çalışması
  boyunca hiç dokunulmaz (bu ekin kendi kuralı; DV18c'nin "Faz 3 bitene
  kadar" kuralından daha sıkı; denetim P11). X kodu yeni modüllerde (ör. `src/vitcnn/x_data.py`,
  `src/vitcnn/x_models.py`, `scripts/x_*.py`), kendi birim testleriyle.
- **Bütçe:** ayrı tavan T_max,X = 300 saat **kısılmamış süre tahmini**
  (DV19/DV22 muhasebesi). Kaba planlama (Faz 0 yavaş mod epoch süreleri,
  `results/phase0/budget_estimate.json`): X1 eğitimi ≈ 30 saat, X1 LR
  ızgarası ≈ 10 saat (hücre başına 4 nokta varsayımı); X5 ve X6 pilot,
  eğitim ve saldırı süreleri `x_budget.json`'a ayrı satır olarak yazılır
  (denetim P6); X2 epoch süresi
  ölçülmedi (adım 4'te ölçülür); saldırı süresi Faz 2'nin K ve R'sine
  bağlı. **Kesme kuralı:** adım 4'teki tahmin T_max,X'i aşarsa, kesme kararı
  **o anda, hiçbir X attack-val veya test sonucu yokken**, yalnızca süre
  tahminine göre verilir, tarihle `docs/deviations.md`'ye yazılır;
  çıkarma sırası: X2 → X1 (X0 ve X3 ana çalışma verisini kullanır; X5 ve
  X6 ucuzdur ve ana çalışmanın en önemli iki zayıflığını hedefler;
  kesilmez).
  Karar verildikten sonra başlanan X deneyleri sonuna kadar koşulur ve
  aşım raporlanır; seed azaltılmaz.
- **Etik:** ana ön kayıt 12 ve `docs/ethics_statement.md` aynen; yama,
  konum listesi veya görüntü başına saldırı artefaktı yayımlanmaz;
  yalnızca toplu oranlar. Bütün X modelleri için model kartları
  `docs/model_cards/` altında oluşturulacak (klasör ve ana modellerin
  kartları henüz yok); izlenen şablon, CLAUDE.md §5 gereği doğrulanmadan
  atıflanmaz (denetim N10).

## X7. Sınırlılıklar (şimdiden bilinen)
- S = 3 ile X1 ve X2 aralıkları geniş olacaktır; "belirlenemedi" olası ve
  bilgilendirici bir sonuçtur.
- X1'de saldırı CIFAR-100 için yeniden kalibre edilmez; yalnızca
  betimleyici yakınsama kontrolleri vardır. c*₁₀₀, sonra değerlendirilen
  seed 1 modelleriyle seçilir (ana çalışmadaki gibi).
- X2'de tek bir mimari ve tek boyut; LR ızgarası ana kuraldan geniştir
  (yöntem farkı, raporlanır). Parametre eşleşmesi ViT'inkinden gevşektir.
- X1'de LR ana kuralla seçilir; ViT-A'nın yetersiz ayarlanmış olma riski
  (red team 19) CIFAR-100'de de geçerlidir.
- X5 ve X6'nın hedeflediği zayıflıklar Faz 1 val sonuçlarından biliniyordu;
  karar kuralları yalnızca val verisine dayanır.
- X6'da kısa eğitim, doğrulukla birlikte eğitim aşamasını da değiştirir.
- Ek, zamanlama beyanındaki bilgiler mevcutken yazıldı.

## Ek Z. Değişiklikler

### v0.4 → v0.5 (2026-11-14; aynı bilgi durumu)

| Bulgu | Değişiklik |
|---|---|
| N1 (v0.4) | S1-k, ana karşıtlığın %95 hâliyle ve X0 çift etiketleriyle karşılaştırılır; cümle kuralları. |
| N2 (v0.4) | X-R: hata bulunursa ana 9.2 ve DV6; α tablosunun girdi tanımı. |
| N3 (v0.4) | S1-k checkpoint seçimi H1–H3 hedefiyle, bayraktan bağımsız; saldırı sahipliği; ana S1 tamamlanmaz. |
| N4 (v0.4) | Hedef: V-A'nın geçerli son modelleri. |
| N5 (v0.4) | Ara durumda uzatma yok; E' = 5 ve 60 warmup değerleri. |
| N6 (v0.4) | ASCII tohum dizgeleri (`R-B-short`). |
| N7 (v0.4) | Bölüm adı yollarda yok; X yükleyicisi hash doğrular. |
| N8 (v0.4) | Manifest betiği Ek B'yi denetler, önce commit'lenir; etiket mesajı içeriği. |

### v0.3 → v0.4 (2026-11-14; aynı bilgi durumu: K aşaması npz'leri yazılırken, içerikleri okunmadan; R aşaması ve toplu çıktılar yokken)

| Bulgu | Değişiklik |
|---|---|
| P1 | X6'nın birincil karşıtlıkları S1-k (R-A ve V-B S1 checkpoint'lerinde); hedef = V-A'nın S = 5 val ortalaması; Δ^k yalnızca betimleyici. |
| P2 | Tolerans 3 puan; tek uzatma (5 veya 60 epoch); NaN veya < %40 pilot başarısız; warmup = 1 epoch ve şekil uyarısı. |
| P3 | X5 pilotları ana V-A 1. sıra tohumuyla; X6 pilotları x6 i = 1 tohumuyla ve tam 2.7 koşuları; R-B-kısa doğruluğu 2.–3. üyelerden de. |
| P4 | 0,25× pilotu X5 oturumunda yeniden koşulur; sürüklenme raporlanır. |
| P5 | X5 beraberlik kuralı. |
| P6 | X5/X6 için X-T (i)–(iii) ve bant raporu; bütçe satırları. |
| P7 | X-Y bölümü: duyarlılık ve duyarsızlık cümlesi kuralları, özdeşlikler, yer. |
| P8 | Holm kapsamı X0–X6; X6 karşıtlığının adı Q1. |
| P9 | X1 tohum ad alanı bölüm adıyla (`x1|test`, `x1|attackval`). |
| P10 | Manifest iki kez, en az 60 sn arayla. |
| P11 | Kod kuralı ekin kendi kuralı; X-R (red team 13, 17); plan ve red team başlığı güncellendi. |

### v0.2 → v0.3 (2026-11-14; K aşaması npz'leri yazılırken, içerikleri okunmadan; R aşaması ve toplu çıktılar yokken)

| Bulgu | Değişiklik |
|---|---|
| N1 | Dondurma kuralı: toplu çıktılar (rapor, log özet satırı, Ek B) ve R aşaması npz'leri; manifest biçimi tanımlandı; zamanlama beyanı 3: K npz'leri yazılıyordu, açılmadı; birleşik oranın değeri ve komutu. |
| N2 | L1 özdeşliği; ana metin uyarısı yalnızca L1'e bağlı; çift etiketleri betimleyici; L1'e 3.3 etiketleri. |
| N3 | X5 (V-A düşük LR) ve X6 (kısa R-B) kurallarla eklendi; red team 19/20 bunlara bağlandı. |
| N4 | ConvNeXt tarzı ağ için iki aday daha listelendi. |
| N5 | X hücreleri için DV22 başvurusu tanımlandı. |
| N6 | X3c %95. |
| N7 | X3b çeyreklik yöntemi `linear`; kesim noktaları kod dondurmasında. |
| N8 | X2 fark etiketleri; görüntü tohumları ana çalışmayla aynı; seçim modelleri hariç duyarlılık X0/X2/X5/X6'da; dondurulmuş değerlendirme kodu. |
| N9 | Ek, yayın planından önce gelir; plan hizalandı. |
| N10 | Model kartı şablonu ifadesi düzeltildi. |

### v0.1 → v0.2
Tümü 2026-11-14'te, zamanlama beyanındaki bilgiyle (K aşaması npz'leri
yazılırken, içerikleri okunmadan; R aşaması ve toplu çıktılar yokken)
yapıldı.

| Bulgu | Değişiklik |
|---|---|
| F1 | Zamanlama beyanı yeniden yazıldı (smoke test, Faz 1, α, birleşik oran, DV15). |
| F2 | Dondurma kuralı Faz 2 çıktılarına bağlandı; npz manifest özeti etikete. |
| F3 | X-K devralma paragrafı; DV13 (iii) yalnızca X test; S1 yok; 5.2 X1'de. |
| F4 | X0 etiketleri 1–5; temiz doğruluk koşulu etiketten çıktı; tüm karşılaştırmalar %95; X1 logit %95. |
| F5 | Normalizasyon, ince etiketler, tohum dizgesi, "x1|" öneki, test etiketi okuma kuralı, c*₁₀₀ birincil. |
| F6 | X-T eşik tablosu; C hücreleri [10, 90] bandına göre raporlanır. |
| F7 | Layer scale çıkarıldı; X2 LR ızgarası genişletildi; LN tanımı; belirlenimcilik yeniden koşuları; genişlik ızgarası {48, 56, 64, 72, 80, 96}, beklenen seçim yazıldı. |
| F8 | Simetrik eşdeğerlik dili; aile düzeyinde genelleme yasak. |
| F9 | Kısılmamış süre; kesme yalnızca adım 4'te ve X sonucu yokken; LR ızgarası ≈ 10 saat; sıra yayın planıyla uyumlu (X, Faz 4'ten sonra). |
| F10 | V-A-long ana ön kayıt/DV14'e göre değerlendirilir; X0 yalnızca analiz. |
| F11 | X-M: Holm tablosu; özet kuralı. |
| F12 | X3a/X3b tanımları. |
| F13 | Faz 4 analiz kodu X attack-val'den önce dondurulur (sıra 2). |
| F14 | VERIFY işaretleri; gerekçe daraltıldı (red team 19/20 kapsam dışı). |
| F15 | Lisans VERIFY; model kartları; dış kod yok; yalnızca toplu oranlar. |
