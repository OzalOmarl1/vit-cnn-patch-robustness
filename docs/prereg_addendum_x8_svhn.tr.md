# Ön Kayıt Eki 2: X8, SVHN'de 2×2 tekrar (exploratory addendum v2)

**Sürüm:** v0.3 (2026-11-24; dondurulacak metin). v0.1 (commit 9efa288,
o sürümde adı "X7" idi) bağımsız denetimden "FREEZABLE WITH FIXES" aldı
(1 HIGH, 8 MEDIUM, 7 LOW; birebir rapor:
`results/logs/addendum_x7_audit_v0.1_2026-11-24.md`). v0.2 (136c50d) ikinci
bağımsız denetimden yine "FREEZABLE WITH FIXES" aldı (HIGH yok; 3 MEDIUM,
10 LOW; birebir rapor: `results/logs/addendum_x8_audit_v0.2_2026-11-24.md`).
v0.3 v0.2 denetiminin bütün bulgularını işler; **v0.3 ayrıca bağımsız
olarak yeniden denetlenmedi** (değişiklikler denetçinin önerdiği
düzeltmelerdir; değişiklik listesi: Ek Z). Dondurma durumunu git etiketi
`prereg-addendum-v2` belirler.

**Ad:** Birinci ekte "X7. Sınırlılıklar" adlı bir bölüm olduğu için bu
deneyin adı **X8**'dir (denetim 11). Dosya ve kod adlarında `x8` kullanılır.

**Bağlantı ve öncelik:** Ana ön kayıt `docs/preregistration.tr.md` v0.5
(`prereg-v1`), birinci ek `docs/prereg_addendum_exploratory.tr.md` v0.5
(`prereg-addendum-v1`) ve `docs/deviations.md` (DV1–DV28). **Öncelik
sırası (denetim 6): bu metin > birinci ek > ana ön kayıt.** Bu ek ana ön
kaydın hiçbir hipotezini, eşiğini, analizini, karar kuralını, hücresini
veya değerlendirme kapsamını değiştirmez. **Birinci eke etkileri (tam
liste; v0.2 B9):** (1) birinci ekin T_max,X tavanı X1 ve X8 için
ortaktır ve **X1 önceliklidir** (X8-S); toplamın "X1 + X8" olması, DV25
(d)'ye göre X2, X5 ve X6'nın koşulmaması ve DV28 ile X1'in geri
alınmasından gelir; (2) birinci ekin kesme sırası ("X2 → X1") X8'in
eklenmesiyle "X8 → X1" olur; X2 DV25 (d) gereği zaten koşulmaz;
(3) X-M'deki betimleyici Holm tablosuna X8 karşıtlıkları eklenir; bu,
X0–X6'nın Holm düzeltmeli p değerlerini değiştirir (yalnızca betimleyici;
p eşiğiyle karar verilmez); (4) X8-Y, X1 sonuçlarının genelleme cümlesi
kurallarını kısıtlar. X8'in bütün analizleri **keşifsel**
etiketlidir; makalede doğrulayıcı iddia olarak sunulmaz; özette ancak
"keşifsel" nitelemesiyle anılabilir. `docs/deviations.md`'ye "ekleme
(sapma değil)" olarak girilir (DV29).

**Devralınan kurallar (açık liste; denetim 6).** Aşağıda aksi yazılmadıkça
X8 şunlara tabidir:
- Birinci ekin **X-K** bölümü: ana ön kayıt 2.3, 2.4, 2.6, 2.7, 4.1–4.3,
  4.8, 5.1, 7 (X1'in %10 istisnası **hariç**; X8 için aşağıya bakın) ve
  oradaki DV listesi (DV4, DV9, DV10, DV13 (i)–(ii) her yerde, DV13 (iii)
  yalnızca test değerlendirmesinde, DV16 (a)–(c), DV17, DV18, DV19, DV22);
  **S1 (checkpoint eşleştirme) X8'de koşulmaz**; temiz doğruluk bayrağı ve
  S2 raporlanır; 5.2'deki seçim modelleri hariç duyarlılık (S = 2)
  betimleyici olarak koşulur; X test değerlendirmeleri Faz 4 için
  dondurulan değerlendirme ve analiz kodunu değiştirmeden kullanır; X
  model yükleyicisi `results/checkpoint_hashes.json` SHA256 doğrulamasını
  yapar; süre muhasebesi X-K'daki gibidir.
- Birinci ekin **X-T** tablosunun (i)–(iii) satırları; (iv) satırı için
  X8'in kendi alt kümesi (aşağıda).
- Birinci ekin **X-M** bölümü: X8 karşıtlıkları betimleyici Holm tablosuna
  eklenir (tablo "X0–X6 ve X8" olur; X1 zaten içindedir). **X8'in Holm
  üyeleri (tam liste):** c*_svhn hizalıda Δ_arch, Δ_rec, Δ_int ve
  Δ_int^logit (4 üye). Basit etkiler, S2, temiz doğruluk farkları, seçim
  modelleri hariç duyarlılık, c* betimlemesi ve uyum karşılaştırmaları
  Holm tablosuna girmez.
- Birinci ekin **X4** bölümünün kod kuralı (Faz 1/2 kod dondurmalarının
  kapsadığı dosyalara dokunulmaz; X kodu yeni modüllerde, kendi birim
  testleriyle) ve test erişimi kuralı.
- **Devralınmayanlar:** X1'in %10 bozuk koşu eşiği, X1'in X-T (iv) alt
  kümesi ("sınıf başına ilk 2"), birinci ekin kesme sırası ("X2 → X1");
  X8 bunların yerine kendi kurallarını kullanır.

**Gerekçe:** Kullanıcı (2026-11-24) bulguların başka veri kümelerinde de
sınanmasını istedi; YZ'nin önerdiği SVHN'yi kullanıcı onayladı ("SVHN'yi
de ekle, devam et"). Red team 10 (ölçek ve genellenebilirlik). SVHN,
CIFAR'dan farklı bir görüntü alanıdır (sokak fotoğraflarından kırpılmış ev
numarası rakamları; **VERIFY**, [netzer2011svhn]). Bu nedenle ana
karşıtlıkların yönünün görüntü alanı değişince de korunup korunmadığına
ek kanıt sağlar.

## Dondurma kuralı (denetim 16)

Bu ek `prereg-addendum-v2` etiketiyle şu koşulların **hepsi** sağlanırken
dondurulur: (a) `results/test_access_log.jsonl` yalnızca Faz 0 etiket okuma
kaydını içerir (Faz 4 test erişimi yok); (b) `results/phase4*` ve
`results/logs/phase4*` yok; (c) proje içinde (`.venv*` ve `.git` hariç)
hiçbir `*.mat` dosyası ve yol bileşenlerinden birinde `svhn` geçen veya adı
`x8_` ile başlayan hiçbir veri dosyası (`.npz`, `.npy`, `.pt` vb.) yok;
(d) bu metin ve denetim betiği commit'lenmiş ve değişikliksizdir. Koşullar
`scripts/addendum2_freeze_check.py` ile denetlenir; betik önce commit'lenir.
Betik şunları yazdırır: HEAD, test log'unun satır sayısı ve SHA256'sı, (b),
(c) ve (d)'nin sonucu, `results/phase3_runs.json`'daki biten koşu sayısı ve
bu metnin ham ve satır sonu normalize SHA256'sı. Etiket mesajına betiğin commit hash'i ve çıktısı yazılır.
Koşullardan biri sağlanamazsa ek "koşul (x) sağlanmadan donduruldu" diye
işaretlenir ve bu makalede söylenir. Kontrol yalnızca proje dizini
içindir; proje dışında SVHN olmadığı ayrıca beyan edilir (aşağıda madde 7).

## Zamanlama ve görülen bilgi beyanı (denetim 2)

Bu ek yazılırken (2026-11-24) yazarın (YZ ve depo) elinde şunlar vardı:
1. **Faz 2'nin tamamı** (`results/phase2/phase2_report.json`): CIFAR-10
   attack-val'de altı hücrenin seed 1 modellerinin bütün α, K, R ve
   yapılandırma ASR'leri, kapı sonuçları (G3 ve G6 başarısız), σ, seçimler
   (α = 0,05, K = 1.000, R = 3, c* = 4, c_4 = 4). Bu dosya görüldü. Gösterdiği
   desen (CIFAR-10 attack-val, seed 1, s4a, R = 3): V-A en kırılgan hücre;
   Tarif B iki mimaride de ASR'yi düşürüyor; aynı tarifte ViT'in ASR'si
   ResNet'ten yüksek. Yani CIFAR-10'daki **yön bilgisi** (attack-val'de,
   seed 1'de) bu ek yazılırken biliniyordu. Ayrıca X-R (i) tablosu
   (`results/phase2_xr/alpha_table.{json,csv}`; hücre × α ASR'leri).
2. **G3 duyarlılık analizi** (`results/phase2_xr/g3_sensitivity.json`) ve
   DV27.
3. **Planlama dosyaları:** `results/planning/detectable_effects.{json,md}`,
   `power_table.{csv,md}` (σ = 2,85 puan ve saptanabilir etkiler) ve bu ek
   için üretilen `results/planning/x8_power.{json,md}`. **S = 3, birinci
   ekin X1'inden devralındı;** bu planlama değerleri görülerek seçilmedi.
4. **Faz 1 ve Faz 3 val-clean doğrulukları** (Faz 3'te bu ek yazılırken
   25 koşudan 12'si bitmişti; `results/phase3_runs.json`).
5. **Yazılmış ama koşmamış betikler:** `scripts/phase4.py`,
   `scripts/phase4_analysis.py`, `scripts/phase4_sg3b.py`,
   `scripts/phase2_xalpha.py` (sonuç bilgisi taşımaz).
6. **Test verisi:** test görüntülerine hiç erişilmedi; Faz 4 başlamadı.
7. **SVHN:** bu proje kapsamında hiçbir SVHN dosyası indirilmedi veya
   okunmadı (proje dışı için yalnızca kullanıcı beyanı geçerlidir; YZ bunu
   doğrulayamaz, **VERIFY**); SVHN'de bu çalışmanın modelleriyle
   hiçbir koşu yapılmadı. YZ'nin SVHN hakkında literatürden gelen genel
   arka plan bilgisi vardır (ör. yaygın bir 32×32 rakam benchmark'ı
   olduğu; sınıfların dengesiz olduğu; görüntülerde komşu rakamlar
   bulunabildiği); bu bilgiler bu çalışmanın sonucu değildir ve aşağıda
   **VERIFY** ile işaretlidir.
8. **Veri kümesi seçimi:** YZ, CIFAR-100'e (X1) ek olarak bir veri kümesi
   önerirken şu adayları değerlendirdi: Tiny-ImageNet ve STL-10 (daha büyük
   görüntüler; bu dizüstünde süre olarak uygulanamaz), GTSRB (trafik
   işaretleri; fiziksel yama saldırısına yakın alan olduğu için etik
   kurallarımıza uygun değil) ve SVHN (aynı 32×32 boyut, farklı alan).
   SVHN'yi önerdi; kullanıcı onayladı. Bu seçimde hiçbir model sonucu
   kullanılmadı.

**Bu bilginin tasarıma etkisi:** X8'in analizi ve uyum etiketleri
simetriktir: CIFAR-10 yönünün tekrarlanması da tersine dönmesi de önceden
yazılmış aynı etiketlerle raporlanır. SVHN'de modellerin ne kadar dayanıklı
olacağı bilinmez; c*_svhn kuralı bunu veriye bırakır.

**Uygulama ayrıntıları neden şimdi sabitleniyor (denetim genel notu):**
SVHN veri hazırlığı adım 5'tedir; o adıma gelindiğinde CIFAR-10 Faz 4 test
sonuçları bilinir. Bu yüzden bölünme, dönüşüm, eğitim kodu ve analiz
ayrıntıları aşağıda tam olarak (gerekirse numpy çağrısıyla) yazılır.

---

## X8. SVHN'de 2×2 tekrar

**Soru:** Ana karşıtlıkların (Δ_arch, Δ_rec, Δ_int) yönü, görüntü alanı
(doğal nesneler → sokak fotoğraflarından rakamlar) değişince aynı kalıyor
mu?

### X8.1 Veri ve dönüşüm

- **Veri:** SVHN, kırpılmış rakamlar biçimi ("Format 2", 32×32 RGB; 
  **VERIFY**, [netzer2011svhn]), 10 sınıf. Yalnızca resmî `train_32x32.mat`
  ve `test_32x32.mat` kullanılır; `extra_32x32.mat` **kullanılmaz**.
  Dosyalar torchvision'ın `SVHN` sınıfındaki adreslerden indirilir (adres
  http'dir; bütünlük torchvision'daki MD5 değerleriyle doğrulanır, MD5
  tutmazsa DUR). SHA256'lar `results/x8_data_manifest.json`'a yazılır.
  **Lisans/kullanım koşulları: VERIFY** (SVHN sayfasındaki koşul
  `docs/licenses.md`'ye yazılır; yalnızca ticari olmayan akademik kullanım
  varsayılır; veri yeniden dağıtılmaz).
- **Dönüşüm ortamı:** `.mat` okumak için `scipy` gerekir. Eğitim ortamı
  `.venv`'e paket kurulmaz (kod dondurması paket listesini parmak izi
  olarak tutar). Dönüşüm proje içindeki araç ortamı `.venv-tools` ile
  yapılır (`numpy` ve `scipy` oraya kurulur; sürümleri ve `pip freeze`
  çıktısı manifeste, lisansları `docs/licenses.md`'ye yazılır).
- **Dönüşüm (tam tanım; denetim 4f, 5):** `scripts/x8_convert_svhn.py`
  (X kod dondurmasına girer), her dosya için:
  `m = scipy.io.loadmat(path)`; `x = np.ascontiguousarray(np.transpose(m["X"], (3, 0, 1, 2)))`
  (uint8, NHWC, N × 32 × 32 × 3); `y = m["y"].astype(np.int64).reshape(-1)`;
  `y[y == 10] = 0` (torchvision ile aynı eşleme; eşleme **dönüşümde**
  yapılır); `.npz` dosyasında indeks i, `.mat`'teki i. sütundur (sıra
  değişmez). Çıktı: `data/svhn/x8_train.npz`, `data/svhn/x8_test.npz`
  (`x`, `y` anahtarları). Bir birim testi, küçük bir sentetik `.mat`
  dosyasında dönüşümün torchvision'ın `np.transpose(X, (3, 2, 0, 1))` +
  10→0 eşlemesinin NHWC karşılığıyla aynı diziyi verdiğini doğrular.
- **Test verisinin dönüşümdeki durumu (dürüst tanım; denetim 5):**
  dönüşüm sırasında test görüntüleri ve etiketleri bellekte diziye
  çözülür, eksenleri değiştirilir ve etiketleri 10→0 eşlenir. Hiçbir
  istatistik hesaplanmaz, hiçbir model çalıştırılmaz, hiçbir şey
  görüntülenmez veya yazdırılmaz (yalnızca dizi biçimleri ve dosya
  SHA256'ları). Bu erişim `results/test_access_log.jsonl`'a
  `{"utc": …, "dataset": "svhn", "kind": "conversion", "purpose": …, "note": "images+labels decoded, not inspected"}`
  biçiminde yazılır (v0.2 B7). Bundan sonraki her SVHN test erişimi de
  log'a aynı alanlarla (`utc`, `dataset: "svhn"`, `kind`, `purpose`,
  `note`) yazılır. `dataset` alanı olmayan kayıtlar CIFAR-10 kaydıdır.
- **Test görüntüsü yükleyicisi:** SVHN test görüntülerini yükleyen tek
  fonksiyon (`src/vitcnn/x8_data.py: load_svhn_test_images(purpose, phase_x8_test=False)`)
  bayrak `True` değilse `PermissionError` verir ve her çağrıyı log'lar
  (ana 2.5'teki `load_test_images(phase4=True)` deseni). **Statik birim
  testi (v0.2 B5):** `test_32x32.mat`, `x8_test.npz`,
  `load_svhn_test_images` ve test etiketi okuyucusuna yalnızca şu izin
  listesi başvurabilir: `scripts/x8_convert_svhn.py` (dönüşüm),
  `scripts/x8_make_test_subset.py` (yalnızca etiket okuyan alt küme
  çekimi), `scripts/x8_eval_test.py` (X8 test değerlendirmesi) ve
  `src/vitcnn/x8_data.py` (fonksiyonların tanımı). Diğer bütün
  `scripts/x8_*.py` ve `src/vitcnn/x8_*.py` dosyalarının başvurması test
  tarafından yasaklanır.
- **Dönüşüm testi ve ortamı (v0.2 B6):** sentetik `.mat` dönüşüm testi
  `scipy` gerektirdiği için `.venv-tools` içinde ayrı bir pytest
  çağrısıyla koşulur; çıktısı faz raporuna yazılır. Dönüşüm betiği
  yalnızca dondurulmuş dosyaların hash'lerini doğrular ve `.venv-tools`'un
  `pip freeze` çıktısını kaydeder; `.venv` ortam karşılaştırmasını yapmaz
  (iki ortam farklıdır).

### X8.2 Bölünmeler (tam tanım; denetim 4)

Bütün etiketler 10→0 eşlemesinden **sonraki** değerlerdir (sınıflar 0–9).
- **Bölünme** (ana `data.make_split` ile aynı desen): tek
  `rng = np.random.default_rng(0)`; sınıflar c = 0, 1, …, 9 sırasıyla, her
  sınıf için `perm = rng.permutation(np.flatnonzero(y_train == c))`;
  `perm[:350]` val-clean, `perm[350:450]` attack-val, `perm[450:500]`
  occluder-pool (kullanılmaz), `perm[500:]` sınıfın eğitim havuzu.
  val-clean, attack-val ve occluder-pool listeleri **sınıf başına
  permütasyon sırasında**, sınıflar art arda eklenerek tutulur (ana
  çalışmadaki gibi).
- **Eğitim alt örneklemesi:** sınıf havuzları birleştirilip artan sıraya
  konur (`pool = np.sort(np.concatenate(havuzlar))`);
  `train = np.sort(np.random.default_rng(2).permutation(pool)[:45000])`.
  Eğitim kümesi ana çalışmayla aynı büyüklüktedir (aynı epoch maliyeti,
  aynı güncelleme sayısı) ve SVHN'nin doğal sınıf oranlarını yaklaşık
  korur. Sınıf başına eğitim sayıları kaydedilir ve raporlanır.
- **Korumalar:** herhangi bir sınıfın `train` sayısı < 500 veya
  `len(pool)` < 45.000 ise X8 başlamadan DUR (beklenmez; gerçek sayılar
  manifeste yazılır).
- **Test alt kümesi** (ana `data.make_test_subset` ile aynı desen): tek
  `rng = np.random.default_rng(1)`; c = 0…9 için
  `rng.permutation(np.flatnonzero(y_test == c))[:100]`; liste **sınıf başına
  permütasyon sırasında**, sınıflar art arda; toplam 1.000 (ana çalışmanın
  DV25 sonrası test büyüklüğü). Herhangi bir test sınıfında < 100 görüntü
  varsa DUR. Test etiketleri bu çekim için, X8 eğitimlerinden önce,
  yalnızca etiket okuyan ayrı bir fonksiyonla (`x8_test.npz`'den yalnızca
  `y`) okunur ve log'lanır (`kind: "labels"`). Not: test etiketleri
  dönüşümde de bellekte çözülmüştür (yukarıda); bu iki erişim de log'dadır.
- Bölünme ve test alt kümesi `configs/split_indices_x8.json` ve
  `configs/test_subset_indices_x8.json`'a yazılır; SHA256'ları
  (`canonical_sha256`) commit'lenir.
- **X-T (iv) alt kümesi:** attack-val'in her sınıfından permütasyon
  sırasındaki ilk 20 görüntü (200; ana `data.g5_subset` deseni).
- **Normalizasyon:** 45.000'lik X8 eğitim kümesinden, ana çalışmadaki
  yöntemle kanal ortalaması ve SS (`configs/normalization_x8.json`), model
  içinde.

### X8.3 Hücreler, tarifler ve eğitim kodu

- **Hücreler:** R-A, R-B, V-A, V-B (SVHN'de; metinde R-A_svhn vb.).
  Mimariler ana çalışmadakiyle birebir aynıdır (10 sınıf; parametre
  sayıları aynı).
- **Tarifler — tek fark: yatay çevirme yok.** Ana 2.3'teki A ve B tarifleri
  aynen uygulanır, tek istisna: veri artırmadaki yatay çevirme (horizontal
  flip) **dört hücrenin hepsinde** kapatılır. Gerekçe: bir rakamın aynası
  çoğu zaman geçerli bir rakam değildir ve etiketi bozabilir. Bu bir görüntü
  alanı uyarlamasıdır ve dört hücreye eşit uygulandığı için 2×2
  karşılaştırmayı bozmaz. Rastgele kırpma (32, sıfır dolgu 4), RandAugment
  (Tarif B), mixup/CutMix, label smoothing ve diğer her şey aynıdır.
  E = ana kilitli E (200).
- **Çevirmesiz dönüşüm:** `src/vitcnn/x8_data.py: TrainTransformNoFlip`.
  Dondurulmuş `recipes.TrainTransform` ile aynıdır; tek fark, çevirme
  kararı için `torch.rand(())` **yine çekilir ama uygulanmaz**. Böylece
  rastgele sayı akışı dondurulmuş zincirle aynı kalır. Birim testi (denetim
  10): aynı tohumla, Tarif A ve Tarif B için, "çevirme yok" çıkan
  örneklerde çıktı dondurulmuş zincirle bit düzeyinde aynıdır, her
  çağrıdan sonra torch RNG durumu aynıdır. Bu eşitlik yalnızca uygulamanın
  doğruluğunu gösterir; çıkarımsal bir anlamı yoktur (SVHN koşularının
  eşleşmiş bir CIFAR koşusu yoktur).
- **Eğitim kodu (denetim 3; v0.2 B3):** dondurulmuş `src/vitcnn/train.py`
  değiştirilmez ve kopyalanmaz. `TrainTransformNoFlip(randaugment, flip=False)`
  bir `flip` bağımsız değişkeni alır (`flip=True` iken dondurulmuş
  `TrainTransform` ile aynı davranır). X8 giriş betiği
  (`scripts/x8_train_one.py`) `vitcnn.train` modülündeki `TrainTransform`
  adını, bir bağlam yöneticisi içinde (try/finally; çıkışta eski ad geri
  konur) `flip=False` sabitli `TrainTransformNoFlip`'e bağlar, eğitimden
  önce `vitcnn.train.TrainTransform`'un bu sınıf olduğunu `assert` ile
  denetler, veri dizilerini X8'den verir ve dondurulmuş `train_run`'ı
  değiştirmeden çağırır. `train_run`'ın `provenance` bağımsız değişkeniyle
  (sonuç JSON'unda `code_freeze` olarak saklanır) her koşuya
  `"augmentation": "no_flip"` ve `src/vitcnn/x8_data.py`'nin SHA256'sı
  yazılır. **Birim testleri:** (i) `flip=True` ile yeniden bağlanmış
  `train_run`, küçük bir CIFAR-10 alt kümesinde 1 epoch sonunda (kayıp ve
  ağırlıklar) bağlanmamış çağrıyla bit düzeyinde aynıdır (yeniden
  bağlama düzeneğinin kendisinin etkisiz olduğunu gösterir); (ii)
  `flip=False` ile bir casus (spy), `train_run`'ın `TrainTransformNoFlip`
  kurduğunu ve hiçbir görüntüyü çevirmediğini doğrular; (iii) bağlam
  yöneticisinden çıkınca `vitcnn.train.TrainTransform` yeniden dondurulmuş
  sınıftır.
- **Ad alanı (v0.2 B4):** X8 `run_id`'leri ve checkpoint hash anahtarları
  `x8/train/{hücre}/s{i}`, `x8/lr/{hücre}/x{çarpan}` (çarpan biçimi ana
  çalışmadaki gibi, ör. `x1.0`, `x0.5`) ve belirlenimcilik yeniden koşusu
  için `x8/detgate/R-A/x1.0_rerun` biçimindedir; ana çalışmanın
  anahtarlarıyla çakışmaz. Checkpoint'ler `checkpoints/x8/...` altında.
- **Seed'ler:** S = 3. Tohum = SHA256("seed|x8|{hücre}|{i}") özetinin ilk 4
  baytı (büyük uçlu; ana `seeding.run_seed` ile aynı türetim); hücre adları
  `R-A`, `R-B`, `V-A`, `V-B` (ASCII); i = 1…3; yedekler i = 4, 5 (gerekirse
  6, 7, …; DV16b). `configs/seeds_x.json`'a eklenir. Görüntü başına tohum
  dizgeleri (konum, başlangıç, gürültü), dondurulmuş değerlendirme
  kodunun dizge biçimi değişmeden, bölüm adı alanıyla ayrılır:
  `x8|attackval` ve `x8|test`; {indeks} SVHN `train`/`test` dosyalarındaki
  (dönüşüm sonrası, aynı) indekstir. Bölüm adı dosya yollarında
  kullanılmaz; önbellek yolları ayrı, yol için güvenli adlarla kurulur
  (`x8_attackval`, `x8_test`).
- **LR:** ana 2.4 kuralı (DV9, DV16c, DV17 dahil), SVHN val-clean'de,
  ⌊E/4⌋ epoch'luk pilotlarla **yeniden** uygulanır (CIFAR-10 LR'leri
  aktarılmaz).
- **Belirlenimcilik:** R-A_svhn'nin 1× pilotu aynı tohumla bir kez
  yeniden koşulur; ölçüt ana 2.6 (≤ 0,1 puan). Başarısızsa mod
  değiştirilmez; X8 için tekrarlanabilirlik "doğrulanmadı" diye raporlanır.
- **Dışlama:** ana 7 aynen; bozuk koşu eşiği **son epoch val-clean < %40**
  (ana eşik; X1'in %10 istisnası uygulanmaz). Gerekçe (v0.2 B12):
  val-clean sınıf dengelidir (sınıf başına 350); her zaman tek bir sınıfı
  tahmin eden bir model orada %10 alır; %40 bu yüzden anlamlı bir eşiktir.
  Sınıf başına eğitim oranları yalnızca betimleyici olarak manifeste
  yazılır.

### X8.4 Saldırı ve değerlendirme kapsamı (denetim 15)

- α, K, R Faz 2'de seçilenlerdir (yeniden kalibrasyon yok). Saldırılar ana
  4.2'deki iki kayıpla yapılır (attack-val'de de testte de).
- DV13 (iii) (ilk başarıda bırakma) yalnızca test değerlendirmesinde
  uygulanır; attack-val kontrollerinde uygulanmaz.
- **c*_svhn:** ana 4.5 kuralıyla (DV17c dahil), SVHN attack-val'de, **dört
  hücrenin** seed 1 modelleriyle, {4, 8, 12} hizalı boyutlar arasından
  seçilir (X1'deki c*₁₀₀ kuralının aynısı). **X8'in birincil
  yapılandırması c*_svhn hizalıdır.**
- **Saldırı doğrulaması** (betimleyici; DUR yok): X-T (i)–(iii) ve X8'in
  (iv) alt kümesi, SVHN attack-val'de, seed 1 modelleriyle, c*_svhn'de.
- **SVHN test alt kümesinde koşulanlar (tam liste):** (1) temiz doğruluk
  (12 model; ayrıca tam test kümesinde temiz doğruluk); (2) c*_svhn
  hizalı, iki kayıp; (3) c*_svhn ≠ c* (= 4) ise c* hizalı da (yalnızca
  betimleyici); (4) rastgele gürültü kontrolü (ana 4.8), c*_svhn hizalı,
  2R çekiliş (yalnızca betimleyici). **Başka yapılandırma koşulmaz**
  (kaydırılmış konum, H4, H5, worst-of-k, Bai/Gu tarzı protokoller yok).

### X8.5 Analiz (denetim 7, 8)

- **Karşıtlıklar:** Δ_arch, Δ_rec, Δ_int (ana 5.1 yöntemi, **%95 GA**),
  c*_svhn hizalı. Δ_int^logit (H3-logit tanımı, **%95 GA**).
- **Etiketler:** üç karşıtlığın **hepsi için ana 3.3'teki yönsüz etiket
  kümesi** ("EŞDEĞER", "ETKİ (+)/(−)", "ETKİ VAR, KÜÇÜK", "SONUÇSUZ"),
  "keşifsel" işaretiyle. Ana H2'nin öngördüğü yön (Δ_rec < 0) yalnızca
  betimleyici olarak anılır; yönlü etiket kümesi X8'de kullanılmaz.
  Δ_int^logit için yalnızca "GA 0'ı içermiyor (+/−)" veya "GA 0'ı
  içeriyor". Ana 3.2'deki H3-logit yorum kuralları (i) ve (ii), "H3"
  yerine X8'in Δ_int etiketiyle aynen uygulanır (yalnızca X8 içi
  betimleme).
- Etkileşim varken ana etkilerin yorumu: ana 3.3'teki kural (dört basit
  etki, %95 GA, betimleyici) X8 içinde aynen uygulanır.
- Temiz doğruluk bayrağı ve S2 (%95); seçim modelleri hariç duyarlılık
  (S = 2), betimleyici.
- **Güç notu (betikle üretilir; denetim 12):** `scripts/x8_power_note.py`
  → `results/planning/x8_power.{json,md}`: CIFAR-10 σ'sı ile, görüntü
  varyansı yok sayılarak, S = 3'te %95 GA yarı genişliği ana etkiler için
  yaklaşık 3,8, etkileşim için yaklaşık 7,6 puandır; δ = 3 ile "EŞDEĞER"
  ve "ikisi de eşdeğer" etiketlerine ulaşılamaz; "aynı yön" Δ_int için
  büyük bir etki gerektirir. σ'nın SVHN'ye aktarılıp aktarılmadığı
  bilinmez.

### X8.6 CIFAR-10 ve X1 ile uyum (betimleyici; denetim 8, 9)

- **Yalnızca birincil yapılandırmalar:** CIFAR-10'da c*, SVHN'de c*_svhn
  (X1'de c*₁₀₀). Uyum etiketleri ve X8-Y'deki her cümle **yalnızca** bu
  birincil karşılaştırmayla belirlenir. c*_svhn ≠ c* ise aynı boyuttaki
  (c* ile c*) karşılaştırma yan yana verilir; yalnızca betimleyicidir ve
  hiçbir cümleyi ne tetikler ne engeller.
- **Δ_arch, Δ_rec, Δ_int için:** CIFAR-10 (%95 GA) ile SVHN (%95 GA)
  karşılaştırılır ve birinci ekin X0'daki 1–5 etiketlerinden birini alır
  ("ikisi de eşdeğer", "aynı yön", "zıt yön", "uyumsuz", "belirlenemedi";
  δ = 3,0; sırayla, ilk sağlanan). X1 koşulduysa aynı karşılaştırma
  CIFAR-100 ile SVHN arasında da yapılır.
- **Δ_int^logit için** (δ logit ölçeğinde tanımlı değil): yalnızca işaret
  etiketleri: "aynı işaret" (iki GA da 0'ı aynı tarafta dışlıyor), "zıt
  işaret" (iki GA da 0'ı dışlıyor, işaretler zıt), "belirlenemedi"
  (diğer durumlar).
- **Yalnızca karşıtlıkların yönü karşılaştırılır; ASR düzeyleri veri
  kümeleri arasında karşılaştırılmaz** (yama bir rakamın anlamını
  değiştirebilir; X8-Z).

## X8-Y. Ana metin cümleleri (aşırı genellemeye karşı; denetim 9)

- **Üç veri kümesi cümlesi** ("mimari/tarif etkisi test edilen üç 32×32
  veri kümesinde aynı yöndedir"): yalnızca ilgili karşıtlık CIFAR-10 ile
  hem X1 hem X8 karşılaştırmasında "aynı yön" etiketini alırsa yazılabilir.
- **İki veri kümesi cümlesi** (X1 koşulmadıysa veya kesildiyse): yalnızca
  CIFAR-10 ile X8 karşılaştırması "aynı yön" ise, "test edilen iki 32×32
  veri kümesinde" ifadesiyle yazılabilir. X1 koşulduysa iki veri kümesi
  cümlesi yazılmaz (üç veri kümesi kuralı geçerlidir; tek bir karşılaştırma
  seçilmez).
- **Simetri (denetim v0.2 B2):** X8 tamamlandıysa CIFAR-10 + CIFAR-100
  iki veri kümesi cümlesi de yazılmaz; veri kümesi düzeyinde genelleme
  cümlesi yalnızca üç veri kümesi kuralıyla yazılır. Bu kural, öncelik
  sırası gereği birinci ekin X1 raporlamasını bilinçli olarak kısıtlar
  (birinci ekte X1 için genelleme cümlesi kuralı yoktu). X8.6'daki
  CIFAR-100 ile SVHN karşılaştırması yalnızca betimleyicidir ve hiçbir
  cümleyi tetiklemez.
- Her iki cümle de "keşifsel" ve "SVHN'de yatay çevirmesiz tariflerle"
  nitelemelerini taşır; "genel olarak" veya "her veri kümesinde"
  ifadelerini içermez.
- Bir karşılaştırma "zıt yön" veya "uyumsuz" etiketini alırsa bu,
  Tartışma ve Sınırlılıklar bölümlerinde açıkça yazılır ("etki veri
  kümesine bağlı olabilir"); hiçbir karşılaştırma sonucu gizlenmez veya
  yalnızca ekte bırakılmaz.
- "belirlenemedi" etiketleri "tekrarlanmadı" diye değil, "S = 3 ile
  belirlenemedi" diye yazılır.
- X8 sonuçları H1–H3 etiketlerini ve Sonuçlar bölümündeki doğrulayıcı
  cümleleri değiştirmez.
- Üç veri kümesinin birleştirildiği bir meta-analiz veya havuzlanmış test
  **yapılmaz** (önceden tanımlanmadı); yalnızca yan yana tablo verilir.

## X8-S. Sıra, bütçe ve kesme kuralı (denetim 1)

- **Sıra** (birinci ekin X4 sırası; X8 her adımda X1'den sonra):
  (1) Faz 3; (2) Faz 4 ve doğrulayıcı analizin commit'lenmesi;
  (3) X3, X0; (4) X kod dondurması (X8 modülleri dahil) ve
  `results/planning/x_budget.json` (X8 satırları ayrı);
  (5) X8 veri hazırlığı (indirme, MD5, dönüşüm, bölünme, test etiket
  okuması), LR pilotları, belirlenimcilik yeniden koşusu, eğitimler;
  (6) c*_svhn seçimi ve X-T kontrolleri; (7) X8 test değerlendirmesi ve
  analizi. **"X8 aşaması"** bu metinde adım 5, 6 veya 7 demektir.
- **Adım 4'te bilinenler:** bu noktada CIFAR-10 doğrulayıcı test sonuçları
  (Faz 4) bilinir; X1 ve X8 sonuçları henüz yoktur.
- **Adım 4 kesme kuralı (mekanik):** `x_budget.json`'daki X1 + X8 tahmini
  T_max,X'i (300 saat, kısılmamış süre tahmini) aşarsa X8 çıkarılır; başka
  hiçbir şey değişmez. Aşmazsa X8 koşulur. Bu karar yalnızca süre
  tahminine bağlıdır.
- **Tahmin yöntemi (v0.2 B13):** eğitim satırları, DV22 muhasebesindeki
  gibi her (mimari, tarif) için Faz 3'te ölçülen epoch sürelerinin %10'luk
  dilimiyle; LR pilotları aynı sürelerle (hücre başına en fazla 4 nokta ×
  ⌊E/4⌋ epoch); saldırı satırları Faz 4'te ölçülen saldırı hızıyla
  (görüntü başına ortalama süre, hücre ve yapılandırma bazında; Faz 4
  hızı yoksa Faz 2 hızı). **T_max,X'e sayılanlar:** X3 ve X0 (yalnızca
  analiz; ≈ 0), X1 ve X8'in bütün adımları ve X-α. Ana çalışmanın Faz 4'ü
  ve S-G3b (DV27, ana bütçe) sayılmaz.
- **Adım 4'ten sonra kesme (ör. kullanıcının hesaplama kısıtı):** X8 ya
  **tamamen** koşulur ya **tamamen** çıkarılır; kısmen koşulmaz (seed,
  hücre veya yapılandırma azaltılmaz). Karar ana, X1 veya X8 sonuçlarına
  dayandırılamaz; yalnızca kalan süre tahmini ve kullanıcının süre kısıtı
  kullanılır. Karar tarihle `docs/deviations.md`'ye yazılır ve o anda
  hangi sonuçların bilindiği (ana, X1 attack-val/test, X8 aşamaları)
  açıkça listelenir. Makalede "kayıtlı; ana/X1 sonuçları bilindikten sonra
  hesaplama nedeniyle kesildi" diye yazılır.
- **Geri dönüşsüz nokta (denetim v0.2 B1):** **adım 6 başladıysa X8, adım
  7 dahil tamamlanır** (SVHN attack-val ASR'leri oluştuktan sonra kesme
  sonuca bağlı bir seçim olabileceği için kesme yasaktır). Adım 6'dan önce
  (adım 5 sırasında veya sonunda) kesilirse X8 tamamen çıkarılır:
  eğitilmiş X8 modelleri hiçbir saldırıyla değerlendirilmez, yalnızca
  val-clean doğrulukları "kesildi" notuyla raporlanır.
- **Çıkarma sırası:** X8 önce, sonra X1 (X1 önceliklidir).
- **Kaba süre tahmini (elle hesaplandı; sonuç değil; adım 4'te
  `x_budget.json` ile betikle yeniden hesaplanır):** Faz 3'te ölçülen
  CIFAR-10 epoch süreleriyle (aynı görüntü boyutu ve eğitim kümesi
  büyüklüğü) eğitim ≈ 21 saat (4 hücre × 3 seed × 200 epoch), LR pilotları
  ≈ 7 saat, c*_svhn seçimi + X-T + test saldırıları ≈ 25–35 saat; toplam ≈
  55–65 GPU saati. (Birinci ekteki X1 ≈ 30 saatlik eğitim tahmini Faz 0'ın
  yavaş mod epoch sürelerine dayanıyordu; bu tahmin Faz 3'te ölçülen
  sürelere dayanır.)

## X8-E. Etik

Tehdit modeli ana çalışmadakiyle aynıdır: dijital, beyaz kutu, yalnızca
benchmark. SVHN gerçek sokak fotoğraflarından kırpılmış rakamlar içerir
(**VERIFY**); bu çalışma hiçbir gerçek adres okuma veya harita sistemini
hedeflemez, fiziksel yama üretmez, optimize edilmiş yamaları yayımlamaz.
`docs/ethics_statement.md` ve `docs/licenses.md` X8 için güncellenir.
Kişisel veri işlenmez (yalnızca kırpılmış rakam görüntüleri).

## X8-C. Atıf ve iddia desteği (denetim 13)

- `netzer2011svhn` `references.bib`'e eklendi (2026-11-24); durumu yalnızca
  `scripts/verify_refs.py` çıktısından (`docs/refs_check.md`) gelir. MATCH
  olmadan makalede atıf yapılmaz.
- Bu ekte **VERIFY** işaretli veri kümesi ifadeleri ("Format 2, 32×32
  RGB", "sokak fotoğraflarından kırpılmış ev numarası rakamları", "sınıf
  dengesiz", "komşu rakamlar") makaleye girmeden önce kaynağın ilgili
  yeri okunur ve `docs/claim_support.tsv`'ye satır olarak yazılır; veriden
  ölçülebilenler (sınıf sayıları) manifestten verilir.
- CIFAR-10 ile CIFAR-100'ün kaynağı hakkında bu ekte iddia yoktur.

## X8-Z. Bilinen sınırlılıklar (önceden yazılır; denetim 14)

- S = 3: GA'lar ana çalışmadan geniş; "belirlenemedi" olasılığı yüksek
  (`x8_power.md`).
- Tarif farkı: SVHN'de yatay çevirme yok.
- Eğitim kümesi sınıf dengeli değildir; val-clean, attack-val ve test alt
  kümesi sınıf dengelidir.
- **Kaynak görüntü düzeyinde bağımlılık (VERIFY):** "Format 2" kırpmaları
  komşu rakamları da içerebilir ve bir kaynak fotoğraftan birden fazla
  rakam çıkabilir. Bu yüzden val-clean ve attack-val görüntüleri eğitim
  görüntüleriyle kaynak fotoğraf düzeyinde ilişkili olabilir. `.mat`
  dosyalarında kaynak fotoğraf kimliği büyük olasılıkla yoktur (VERIFY);
  gruplama yapılamaz. Bu, temiz doğruluğu iyimser yapabilir; dört hücreyi
  eşit etkiler.
- **Yama anlamı değiştirebilir:** bir rakamın üzerine yama, gerçek bir
  çizgi ekleyerek rakamın anlamını değiştirebilir; bazı "başarılar"
  gerçek etiket değişikliği olabilir. Dört hücreyi eşit etkiler, ancak ASR
  düzeylerini veri kümeleri arasında karşılaştırılamaz kılar. Bu yüzden
  veri kümeleri arasında yalnızca karşıtlık yönleri karşılaştırılır;
  gürültü kontrolü (X8.4 (4)) bu yorumu destekleyen betimleyici bir
  referanstır.
- c*_svhn, c*'den farklı olabilir; birincil karşılaştırma farklı yama
  boyutlarında yapılır (X8.6).
- **Saldırıdan devralınan sınırlılıklar (v0.2 B10):** α, K ve R CIFAR-10
  attack-val'de kalibre edildi; SVHN için yeniden kalibre edilmez. Faz 2'de
  G3 başarısız oldu; ASR bir **alt sınırdır** (DV25, DV27). DV27 (g)(iii):
  α ızgara kenarındadır ve ViT hücrelerinde ASR adım boyuyla sınırlıdır;
  ViT ASR'si daha gevşek bir alt sınırdır. Bu yanlılık iki veri kümesinde
  de Δ_arch'ı aynı (bilinen) yönde etkileyebilir; bu yüzden Δ_arch için
  veri kümeleri arası "aynı yön" kısmen ortak bir saldırı artefaktını
  yansıtabilir. Bu cümle, Δ_arch için "aynı yön" yazıldığında aynı
  paragrafta yazılır ve SVHN X-T (i)/(ii) sonuçları uyum etiketlerinin
  yanında raporlanır.
- Hepsi 32×32 veri kümeleridir; daha büyük çözünürlüğe genelleme yok.

## Ek Z. v0.1 → v0.2 değişiklikleri (denetim bulguları)

1 (HIGH) kesme kuralı: X8-S yeniden yazıldı (adım 4'te bilinenler, mekanik
kural, adım 4 sonrası tamamen koş / tamamen çıkar, "aşama" tanımı, DV ve
makale ifadesi). 2 bilgi beyanı: madde 1, 3, 5, 7, 8 eklendi; S = 3
devralındı. 3 eğitim kodu: X8.3 (çalışma anında yeniden bağlama, eşdeğerlik
testi, ad alanı). 4 bölünme: X8.2 (numpy çağrıları, sıra, korumalar) ve
X8.1 dönüşüm eksenleri. 5 test dönüşümü: X8.1 (dürüst tanım, log biçimi,
bayraklı yükleyici, statik test). 6 devralma: açık liste ve öncelik sırası.
7 etiket kümesi: X8.5. 8 logit uyum: X8.6. 9 cümle kuralları: X8.6 ve X8-Y.
10 birim testi: X8.3. 11 ad: X7 → X8; X-M tablosu. 12 güç: betik ve
`x8_power`; saat tahmini "kaba" işaretlendi. 13 atıf/lisans: X8-C, X8.1.
14 sınırlılıklar: X8-Z. 15 test kapsamı: X8.4. 16 dondurma: betik ve
"X1 öncelikli" ifadesi.

**v0.2 → v0.3 (ikinci denetim):** B1 geri dönüşsüz nokta = adım 6 (X8-S);
B2 CIFAR-10 + CIFAR-100 cümlesi için simetri kuralı (X8-Y); B3 `flip`
bağımsız değişkeni, bağlam yöneticisi, `assert`, koşu başına
`augmentation: no_flip` kaydı, üç birim testi (X8.3); B4 `x8/detgate/...`
ad alanı ve çarpan biçimi; B5 statik test izin listesi; B6 dönüşüm
testinin `.venv-tools`'ta ayrı koşulması; B7 log kaydı alanları; B8
dondurma betiği (yol bileşenlerinde "svhn"/"x8_", HEAD ve git durumu);
B9 birinci eke etkilerin tam listesi ve Holm üyeleri; B10 saldırıdan
devralınan sınırlılıklar (X8-Z); B11 proje dışı beyanı; B12 %40
eşiğinin gerekçesi; B13 bütçe tahmin yöntemi ve T_max,X kalemleri.
