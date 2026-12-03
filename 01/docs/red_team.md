# Red Team — v2.0 (2026-11-28, Faz 4 sonrası; v1.7 maddeleri aşağıda korunuyor, v2 bölümü sonda)

Tarih: 2026-11-10. v1.1: v0.1 denetiminin (bulgu 16) önerdiği itirazlar
eklendi, örtüşen maddeler birleştirildi. v1.2: v0.2 denetiminin önerdiği üç
itiraz (11–13) eklendi; madde 4 ve 7 güncellendi. v1.3: v0.3 denetimi
sonrası kullanıcı kararıyla madde 14 eklendi, madde 2'ye Bai ve ark.'nın
notu eklendi, madde 6'dan "daha fazla seed" önerisi silindi. v1.4: v0.4
denetimi sonrası madde 15–16 eklendi; madde 4, 13 ve 14 güncellendi. v1.5 (dondurma
sonrası): v0.5 denetimi LOW-10 ile madde 17–18 eklendi; madde 4'e G2'nin
düşük gücü eklendi (DV2). v1.6 (2026-11-13, Faz 1 sonrası): Faz 1
denetiminin bulgu 3–4'ü ile madde 19–20 eklendi.
Rol: sert ama adil hakem. Her itiraz için: Yapıldı / Sınırlılık / Ek deney.

**Ek deneylerin bağlayıcılığı (2026-11-14, ön kayıt eki denetimi N3):**
"Ek deney" satırları yalnızca **olası** cevaplardır. Bu çalışmada yalnızca
ana ön kayıtta (`prereg-v1`) veya ön kayıt ekinde (`prereg-addendum-v1`,
X0–X6) kurala bağlanmış olanlar koşulur. Diğer bütün "ek deney" önerileri
bu çalışmada **koşulmaz** ve makalede "gelecek çalışma" veya sınırlılık
olarak geçer; sonuçlar görüldükten sonra seçilip eklenmez.
v2 Faz 4'ten sonra. Bölüm numaraları `docs/preregistration.tr.md` v0.5'e
aittir.

---

### 1. "Bu zaten yapıldı; katkı artımsal."
Bai ve ark. tarif etkisini gösterdi; RobustART mimari × eğitim tekniği
tasarımını kullandı.
- **Yapıldı:** Faz A taraması; boşluk "kısmen yapılmış" diye yazıldı; katkı
  "aynı beyaz kutu saldırısıyla dört hücre (CNN tarifli ViT dahil), çoklu seed,
  literatüre eşlenmiş protokoller" olarak çerçevelendi.
- **Sınırlılık:** Katkı bir kontrollü doğrulama ve uzlaştırmadır; Semantic
  Scholar ve DBLP taraması eksik.
- **Ek iş:** Faz 4 ve 6'da tarama tekrarı; kullanıcının Scholar/DBLP kontrolü.

### 2. "Tarifler keyfi; ViT-A kötü ayarlanmış; B 4 kat az adım atıyor; B bir paket."
- **Yapıldı:** Simetrik LR ızgarası + kenar kuralı, yalnızca doğrulama
  doğruluğuyla (2.4); Tarif B hiperparametreleri DeiT tablosundan (C38);
  4 kat adım farkı ve paket yapısı sınırlılıkta yazılı (11).
- **Sınırlılık:** H2 "Tarif B paketinin" etkisidir; hangi bileşenden geldiği
  (H4 dışında) ayrıştırılamaz. Eşit epoch ViT'i dezavantajlı bırakabilir.
  Ters yönde de bir risk var: Bai ve ark., DeiT-S tarifini ResNet-50'ye
  tamamen uygulamanın eğitimi "aşırı düzenlileştirebileceğini" (overly
  regularize) ve performansı düşürebileceğini çekinceyle belirtiyor
  [bai2021transformers] (C40; Bölüm 5.1, dağılım dışı dayanıklılık
  bağlamında, yama saldırısı için değil). Yani Tarif B, R-B hücresini
  dezavantajlı bırakabilir.
- **Ek deney:** Keşifsel V-A-long (2E epoch); eşit optimizer adımlı
  karşılaştırma (keşifsel, bütçeye bağlı).

### 3. "Temiz doğruluk farkı sonucu açıklıyor."
- **Yapıldı:** Birincil ölçü başlangıçta doğru sınıflananlarda ASR; bayrak
  (en büyük ikili fark > 3 puan); S1 (keşifsel, en yakın checkpoint) ve S2
  (ortak doğru) (6).
- **Sınırlılık:** S1 kullanıcı kararıyla veto edemez; ara checkpoint'ler
  tam eğitilmiş değildir.
- **Ek deney:** Doğruluğu eşlemek için ayrı kısa eğitimler (keşifsel). **Güncel (2026-11-14):** ön kayıt ekindeki X6 (kısa R-B) ve X0 (V-A-long analizi).
- **Güncel (2026-11-26, Faz 3 denetimi bulgu 1; DV31 (d)):** DV25 ile S1 checkpoint saldırıları, X5 ve X6
  koşulmaz. Ön kayıtlı tek temiz doğruluk kontrolü S2'dir (ortak doğru sınıflanan görüntüler) ve birincil
  ölçünün "başlangıçta doğru" tanımıdır. Faz 3 val sonuçlarında ön bayrak iki ailede de yandı
  (`results/phase3_report.json` → `val_clean.preliminary_clean_flag`). V-A-long (2E) eğitim kaybını belirgin
  düşürür ama val-clean'i yalnızca az artırır (`val_clean_v_a_long` ile `val_clean.cells.V-A` karşılaştırması):
  V-A'nın açığı eğitim süresinden çok genelleme kaynaklıdır. Faz 4'te test alt kümesinde bayrak yanarsa her H1–H4
  etiketi "temiz doğruluk bayraklı" işaretiyle raporlanır; makalenin sınırlılık bölümü bunu açıkça yazar.

### 4. "Saldırı zayıf veya gradyan maskeleme var."
- **Yapıldı:** CE + marj, AMP kapalı, float32; α → K → R kalibrasyonu (α
  ortalama ASR'ye göre; K ve R en çok artan çifte göre; ortak rastgele
  sayılar); G2, G3, G4, G5 kapıları; herhangi bir yinelemede başarı;
  saldırı hatası = kapı başarısızlığı; herhangi bir kapı başarısızsa DUR
  ve sabit hata kontrol listesi (4.2, 4.4, 9).
  G2, yaklaşık 120 kontrolü çoklu karşılaştırma düzeltmesi olmadan yapar;
  sahte DUR riski kabul edildi (9); ortak rastgele sayılar nedeniyle G2'nin
  gücü de çok düşüktür ve yakınsama kanıtı olarak sunulmaz (DV2). G3 büyük ölçüde R seçim kuralından
  türediği için bağımsız kanıt olarak sunulmaz (9).
- **Sınırlılık:** PGD yama saldırısı dikkat odaklı saldırılardan
  (Patch-Fool [fu2022patchfool]) zayıf olabilir; saldırı gücünün sonucu
  değiştirebildiğini Croce ve Hein'ın bulguları düşündürüyor (C28; bu
  çıkarım bizim).
- **Ek deney:** ViT için dikkat odaklı ek kayıpla ikincil saldırı (keşifsel).

### 5. "Yama boyutu keyfi; tavan/taban etkisi."
- **Yapıldı:** c*, her hücrenin attack-val ASR'si [10, 90] bandında olacak
  şekilde seçilir (4.5); tüm boyutlar ikincil raporlanır (4.10).
- **Sınırlılık:** Pilot (1 seed) ile tam modeller farklı olabilir.
- **Ek deney:** Boyut–ASR eğrisinin tamamı (zaten ikincil).

### 6. "5 seed ile aralıklar güvenilmez; H3 hiç sonuçlanmaz."
- **Yapıldı:** Birincil aralık t-tabanlı (Welch) + görüntü varyansı;
  yüzdelik bootstrap yalnızca duyarlılık (5). Güç tablosu σ cinsinden (5.4).
- **Sınırlılık:** σ henüz ölçülmedi. H3 için "EŞDEĞER" yalnızca σ küçükse
  ulaşılabilir; H3 büyük olasılıkla "SONUÇSUZ" çıkabilir ve öyle raporlanır.
  "|θ̂| ≥ δ" şartı yüzünden gerçek etki δ iken destek olasılığı ≤ %50.
- **Ek deney:** Yok. S, Faz 0 sonunda kilitlenir ve sonradan seed
  eklenmez (8); daha fazla seed ancak ayrı, yeni bir çalışmada mümkündür.

### 7. "Seçim ve değerlendirme aynı modellerde: çatallanan yollar."
c*, α, K, R her hücrenin seed 1 modeliyle seçiliyor ve bu modeller final
S'ye giriyor.
- **Yapıldı:** Seçim yalnızca attack-val'de, test verisi olmadan, önceden
  yazılı kurallarla, yalnızca seed 1 modelleriyle; Ek B değerleri kuralın
  çıktısıdır ve Faz 3'ten önce eklenir (2.6, 4.4, 4.5). Seed 1 hariç
  (S − 1 model) duyarlılık analizi önceden belirlendi (5.2, betimleyici).
- **Sınırlılık:** Test verisi kullanılmasa da seçimin aynı modellerde
  yapılması küçük bir iyimserlik yanlılığı yaratabilir.
- **Ek deney:** Seçim için ayrı modeller eğitmek (bütçe nedeniyle yapılmıyor).

### 8. "B-mix de temiz bir ablasyon değil."
- **Yapıldı:** Toplam karıştırma oranı sabit tutuldu (kullanıcı kararı;
  2.3).
- **Sınırlılık:** "CutMix yok" ile "mixup daha fazla" birbirinden
  ayrılamaz; H4 ikincildir.
- **Ek deney:** "B, CutMix kaldırılmış" hücresi (keşifsel).

### 9. "Hizalama ResNet için nötr değil."
ResNet-18-CIFAR'ın 8 kat aşağı örneklemesi 4 piksellik ızgarayla etkileşir.
- **Yapıldı:** Sınırlılık yazıldı; H5 ikincil (3.2, 11).
- **Sınırlılık:** Δ_align bir "ViT'e özgü hizalama etkisi" olarak
  yorumlanamayabilir.
- **Ek deney:** ResNet için 8 piksellik ızgaraya göre hizalı/kaydırılmış
  ek analiz (keşifsel).

### 10. "Tehdit modeli gerçekçi değil; CIFAR ölçeği küçük."
- **Yapıldı:** Worst-of-k (ikincil); tehdit modeli açıkça dijital (4.1);
  ölçek sınırlılığı yazılı.
- **Sınırlılık:** Gerçek saldırgan konumu optimize eder; sonuçlar alt
  sınırdır. ImageNet sonuçlarına doğrudan genelleme yok.
- **Ek deney:** Daha büyük k veya açgözlü konum araması; 64×64 alt küme
  (Faz 5, bütçeye bağlı). **Güncel (2026-11-14):** ön kayıt ekinde X1
  (CIFAR-100'de 2×2) kayıtlı; 64×64 alt küme ve açgözlü konum araması
  kayıtlı değil ve bu çalışmada koşulmayacak.
  **Güncel (2026-11-24, DV28):** X1 geri alındı; Faz 4 doğrulayıcı
  analizinden sonra, dondurulmuş tanımıyla koşulacak (sonuç ne olursa olsun raporlanır).

### 11. "Etkileşim ASR ölçeğinin bir ürünü olabilir."
ASR sınırlı bir orandır; tavan veya tabana yakın hücrelerde aynı "gerçek"
etki yüzde puanda farklı görünür.
- **Yapıldı:** c*, her hücrenin ASR'si [10, 90] bandında olacak şekilde
  seçilir (4.5); Δ_int logit ölçeğinde de önceden belirlenmiş ikincil analiz
  olarak hesaplanır, yorum kuralı yazılı (3.2, H3-logit); sınırlılık (11).
- **Sınırlılık:** Hiçbir ölçek "doğru" ölçek değildir; logit de bir
  seçimdir. Ölçeğe bağlı bir etkileşim, makalede öyle nitelenir.
- **Ek deney (probit kısmı ön kayıt ekinde X3c olarak kayıtlı; lojistik karma model koşulmaz):** Diğer dönüşümler (ör. probit) veya model düzeyinde lojistik
  karma model (keşifsel).

### 12. "Mimari başına tek örnek; sonuç 'ViT' ve 'CNN' geneline taşınamaz."
Yalnızca bir ResNet-18 ve bir küçük ViT yapılandırması var.
- **Yapıldı:** Sınırlılık açıkça yazılı (11); iddialar "bu iki mimari"
  ile sınırlı.
- **Sınırlılık:** H1, "ViT ve CNN aileleri" hakkında değil, bu iki model
  hakkında bir sonuçtur.
- **Ek deney:** İkinci bir CNN (ör. farklı derinlik) ve ikinci bir ViT
  boyutu (keşifsel, Faz 5, bütçeye bağlı). **Güncel (2026-11-14):** ön
  kayıt ekinde X2 (ConvNeXt tarzı CNN) kayıtlı; ikinci ViT boyutu kayıtlı
  değil ve bu çalışmada koşulmayacak.

### 13. "G6, ilerlemeyi literatürle uyuşmaya bağlıyor."
Yönsel tutarlılık kapısı, literatür yönü görülmezse DUR diyor; bu, saldırıyı
literatüre uyana kadar ayarlama yanlılığı yaratabilir.
- **Yapıldı:** DUR sonrası prosedür önceden yazılı: sabit hata kontrol
  listesi; saldırıya yalnızca bulunan bir hata için dokunulur ve bu
  `deviations.md`'ye yazılır; hata yoksa kullanıcıya sorulur ve devam
  edilirse tekrarlanmama açıkça raporlanır (9).
- **Sınırlılık:** G6 karşılaştırmaları tek seed'le ve toleranssız yapılır;
  neredeyse eşit değerlerde gürültü kapıyı çevirebilir. Hata arama çabası, sonuç literatüre uymadığında daha
  yoğun olabilir (asimetrik inceleme); kontrol listesinin sabit olması bunu
  azaltır ama sıfırlamaz.
- **Ek deney:** Kontrol listesinin G6 sonucundan bağımsız olarak her durumda
  uygulanması (Faz 2 raporunda). **Kayıtlı (2026-11-14):** ön kayıt eki X-R.

### 14. "Çok sayıda ikincil %95 aralık var; çoklu karşılaştırma düzeltmesi yok."
H4, H5, literatür protokolleri, worst-of-k, her kayıp ayrı, tüm
yapılandırmalar, S1/S2: onlarca %95 aralık. Bunların birkaçı şans eseri 0'ı
dışlayabilir ve hikâye bunlardan seçilebilir.
- **Yapıldı:** Doğrulayıcı iddialar yalnızca H1–H3'ten çıkar (Bonferroni,
  %98,33); ikincil analizlerin tam listesi önceden yazılı (4.10) ve hepsi
  "ikincil" etiketiyle raporlanır, yalnızca seçilenler değil (3.2).
- **Sınırlılık:** İkincil aralıklar için aile düzeyinde hata kontrolü yok;
  tek tek yorumlanmaları yanıltıcı olabilir.
- **Ek deney:** İkincil analizler için Holm
  düzeltmeli ek bir tablo (önceden belirlendi, ön kayıt 4.10: yöntem Holm; betimleyici; Faz 4).

### 15. "Neden δ = 3 ASR puanı? Bu eşik keyfi."
- **Yapıldı:** δ, sonuçlar görülmeden kullanıcı tarafından seçildi ve
  dondurulur (D6); temiz doğruluk bayrağıyla aynı ölçektedir; güce göre
  ayarlanmadı (3.3).
- **Sınırlılık:** δ bir yargıdır; literatürde yama ASR'si için kabul
  görmüş bir "en küçük anlamlı etki" bulamadık. Başka bir δ ile etiketler
  değişebilir.
- **Ek deney:** Tüm GA'lar raporlandığı için okuyucu başka bir δ ile
  yeniden etiketleyebilir; δ = 2 ve 5 için etiketler önceden belirlenmiş
  betimleyici bir tabloda verilir (ön kayıt 5.3; Faz 4).

### 16. "ViT'i fp16 karma hassasiyetle eğitmek sonucu etkileyebilir."
- **Yapıldı:** Tüm hücrelerde aynı AMP (float16 autocast + GradScaler);
  saldırı ve temiz değerlendirme float32 (2.6, 4.2); NaN kayıp = bozuk
  koşu, atlanan GradScaler adımları log'lanır (7).
- **Sınırlılık:** Karma hassasiyet, mimarilere farklı etki edebilir
  (ör. ViT'in dikkat softmax'ı); bunu ayrıca test etmiyoruz.
- **Ek deney:** Bir hücre çifti için float32 eğitimle karşılaştırma
  (keşifsel, bütçeye bağlı).

### 17. "α tüm hücreler için tek seçiliyor; bir mimariye karşı saldırı görece zayıf kalabilir."
α, 30 (hücre, yapılandırma) çiftinin ortalama ASR'sine göre tek değer
olarak seçilir. En iyi α mimariye göre farklıysa saldırı bir mimaride
görece zayıf kalır ve Δ_arch yanlı olur.
- **Yapıldı:** K ve R, en çok artan çifte göre seçilir (her hücre
  yakınsamalı); G5 gradyansız arama her hücrede ayrı kontrol eder (4.4, 9).
- **Sınırlılık:** α için hücre başına seçim yapılmadı; kalan yanlılık
  ölçülmedi.
- **Ek deney:** Faz 2'deki α taramasının hücre bazında raporlanması
  (betimleyici; veri zaten üretiliyor). **Kayıtlı (2026-11-14):** ön kayıt eki X-R.

### 18. "LR kısa pilotta (⌊E/4⌋ epoch) seçiliyor; tam eğitime taşınmayabilir."
- **Yapıldı:** Aynı plan şekli (warmup + cosine) kısaltılarak kullanılır;
  ızgara tüm hücrelere simetrik uygulanır; kenar kuralı var (2.4).
- **Sınırlılık:** Kısa ve uzun eğitimde en iyi LR farklı olabilir; bu,
  hücreleri farklı ölçüde etkileyebilir.
- **Ek deney:** Bir hücre çiftinde seçilen LR'nin komşu noktalarıyla tam
  E eğitimi (keşifsel, bütçeye bağlı).

### 19. "ViT-A yetersiz ayarlanmış: seçilen LR ızgaranın kenarında ve doğruluk hâlâ artıyor." (v1.6, Faz 1)
Kaynak: `results/lr_selection.json` (Faz 1 denetimi bulgu 3). V-A'da pilot
val-clean doğruluğu LR düştükçe tekdüze artıyor; kural izin verilen tek
uzantıda (0,25×) durdu. R-B ve R-Bm de uzantı kenarında seçildi (R-Bm'de
4× ile 2× arasındaki fark 3.500 görüntüde 2 görüntü).
- **Yapıldı:** Seçim ön kayıttaki kurala birebir uygun (denetimde elle
  yeniden hesaplandı); değiştirilmedi. Kural sonuçlar görülmeden yazılmıştı.
- **Sınırlılık:** V-A'nın en iyi LR'si büyük olasılıkla ızgaranın altında.
  V-A ile diğer hücreler arasındaki temiz doğruluk farkının, dolayısıyla
  mimari etkisi (Δ_arch) ve etkileşim (Δ_int) tahminlerinin bir kısmı
  ayar kaynaklı olabilir. Bu, makalede sınırlılık olarak açıkça yazılır.
- **Ek deney:** ~~Daha düşük LR'lerle (ör. 0,125×) V-A pilotu ve gerekirse
  tam eğitim (bütçeye bağlı; DV14 kesme sırasına tabi).~~ **Güncel
  (2026-11-14):** tek geçerli tanım ön kayıt ekindeki X5'tir
  (`docs/prereg_addendum_exploratory.tr.md`; 0,125× ve 0,0625× pilotları,
  > 0,5 puan kuralıyla S = 3 tam eğitim); keşifsel, doğrulayıcı analize
  girmez. **Güncel (2026-11-26, DV31 (d)):** X5 DV25 ile koşulmaz; bu
  itiraz için ek deney yoktur, yalnızca sınırlılık olarak raporlanır.

### 20. "S1 checkpoint eşleştirmesi H1–H3'te R-B hücresi için farkı kapatamıyor." (v1.6, Faz 1)
Kaynak: `results/phase1_report.json` → `s1_preview_val_only` (Faz 1
denetimi bulgu 4; yeniden denetim bulgu 3). Ön temiz doğruluk bayrağı iki
karşıtlık ailesinde de > 3 puan. S1 karşıtlık ailesi başına okunur (DV23).
H1/H2/H3 ailesinde hedef V-A ortalamasıdır; R-B'nin dondurulmuş
checkpoint'lerinin (ep 50/100/150/200) en yakını bile hedefin ≈ 10 puan
üstünde (R-A ve V-B için kalan fark birkaç puan). H4 ailesinde hedef V-B'dir
ve en yakın checkpoint'ler hedefe 2 puandan yakındır. Aile başına okuma Faz 1
val sonuçları görüldükten sonra yazıya geçirildi; genel okumada (hedef V-A)
H4 ailesinde de kalan farklar büyüktür (R-Bm ≈ 10 puan; DV23,
`s1_preview_val_only_global_reading`). Faz 4'te iki okuma da raporlanır.
- **Yapıldı:** Bayrak ön kayıttaki tanımla hesaplandı ve "ön, yalnızca
  val" olarak etiketlendi; S1 ve S2 ön kayıtta tanımlı, değiştirilmedi;
  S1'in karşıtlık ailesi başına okunuşu DV23'te yazıldı.
- **Sınırlılık:** S1, H1–H3 ailesinde R-B hücresinin doğruluğunu
  eşleyemez. R-B üç karşıtlığın (H1, H2, H3) hepsine girdiği için bu
  karşıtlıklarda temiz doğruluk karıştırıcısı S1 ile dışlanamaz. S2 (ortak doğru
  sınıflanan görüntüler) ve birincil ölçünün "başlangıçta doğru" tanımı
  kalan araçlardır; ikisi de farkı tamamen gidermez.
- **Ek deney:** Doğruluğu eşlemek için ayrı kısa eğitilmiş ResNet-B
  (keşifsel). **Güncel (2026-11-14):** tek geçerli tanım ön kayıt ekindeki
  X6'dır (E' ∈ {10, 20, 30, 40} pilotları, val-clean'e göre V-A hedefine en
  yakın, S = 3).

---

## Red team v2 için Faz 2 notları (2026-11-17; v2 Faz 4'te yazılır)

Kaynaklar: `results/phase2/phase2_report.json`, `results/phase2_xr/*.json`,
bağımsız Faz 2 denetimi (birebir) `results/logs/phase2_audit_2026-11-17.md`,
DV25 ve DV27. Sayılar bu dosyalardan okunur; burada yalnızca alan adı verilir.

- **N1 — Saldırı ViT'lerde daha gevşek bir alt sınır (denetim bulgu 1; madde
  17'nin güncellenmesi).** α ızgaranın en küçük değeri; ViT çiftlerinin hepsi en
  iyi sonucu bu α'da veriyor ve ASR α büyüdükçe düşüyor
  (`alpha_table.json` → `n_pairs_best_at_alpha`, satırlar). V-A s4a'da K aşaması
  düz: adım yarıya inene kadar yeni başarı yok; yani G2 ViT'ler için yakınsama
  kanıtı değil, iki seviyeli adım planının ürünü. G3 kazancı ViT'lerde ResNet'lerden
  büyük (`gates.G3.increase_at_2R`). Δ_arch ve daha az ölçüde Δ_int saldırı
  hiperparametrelerine bağlı. **Yapılan:** DV27 S-G3b (Faz 4'te doğrulayıcı
  hücrelerde 2R duyarlılığı), X-α keşifsel kontrolü (α = 0,025; DV27 (g)). **Yön
  notu:** yetersiz saldırı ViT'leri olduğundan dayanıklı gösterir; ön sinyalde ViT'ler
  zaten daha kırılgan, bu yüzden Δ_arch'ın işareti bu yanlılığa karşı muhafazakârdır,
  büyüklüğü değil.
- **N2 — G3 başarısız; ASR alt sınır (DV25).** R dizisi {1, 3}'e daraltıldığı için
  R = 3 geri dönüş değeri; 2R ile birçok çiftte artış ≥ 1 puan. Birincil etiketler
  R = 3'ten; 2R sonuçları duyarlılık olarak verilir.
- **N3 — K geri dönüş değeri (K = 1.000).** K kuralı hiçbir adımda durmadı
  (`K.asr`); saldırı adım sayısında da doymamış olabilir.
- **N4 — G6 Bai tarzı test edilemez (denetim bulgu 8).** İki model de tabanda
  (`gates.G6.bai_RA`); toleranssız kapıyı tek görüntü belirledi (madde 13'ün
  öngördüğü durum). Bai ve ark.'nın yönüne karşı kanıt değildir. Gu tarzı yön tekrarlandı.
- **N5 — DV27 kuralı sonuca kör değildi (denetim bulgu 2).** Kural sonucundan önce
  commit'lendi ama sonucu önceden görülen G3 değerlerinden hesaplanabiliyordu;
  seçilen kol daha sıkı olanı.
- **N6 — Süreç (denetim bulgu 6).** Faz 3, bağımsız Faz 2 denetiminden önce başladı;
  `--deviation DV27` dondurulmuş `phase3.py`'de "üçüncü bozuk koşuda DUR" kuralını
  da kapatıyor (DV27 (f)).
- **N7 — Eşdeğerlik ulaşılamaz (denetim bulgu 4).** σ'nın nokta tahminiyle
  H1–H3 için δ = 3'te EŞDEĞER etiketi en iyi durumda bile ulaşılamaz; σ tek
  hücreden ve df = 2 ile tahmin edildi (`results/planning/detectable_effects.json`).
- **N8 — Ön sinyal (yalnızca attack-val, seed 1; karar değil):** c*'de
  karşıtlıklar `results/phase2_xr/g3_sensitivity.json` → `contrasts.s4a`.
  Temiz doğruluk farkı (V-A ≈ %80) H1–H3'te ana karıştırıcı adayı (madde 20).

---

## Red team v2 (2026-11-28, Faz 4 sonrası)

Kaynaklar: `results/phase4_analysis.json` (dondurulmuş doğrulayıcı analiz, commit `7749305`),
`results/phase4_report_layer.json` (bayraklı etiket tablosu, DV8 Holm; DV32 c–d), `results/x0_x3_analysis.json`
(keşifsel), bağımsız Faz 4 denetimi (birebir) `results/logs/phase4_audit_2026-11-28.md`, DV25, DV27, DV31, DV32.
Sayılar bu dosyalardan okunur; burada yalnızca alan adı verilir. Bekleyen kollar: S-G3b
(`results/phase4_sg3b_analysis.json`), X-α s4a ve s4o (`results/phase2_xr/x_alpha.json`, `x_alpha_s4o.json`),
tam test temiz doğruluğu (`results/phase4_fulltest_clean.json`). Bunlar gelince ilgili maddeye "Güncel" satırı eklenir (2026-11-29'da dördü de tamamlandı, commit `2a9a2af`; satırlar v2-1..v2-5'te);
hiçbiri doğrulayıcı etiketi değiştirmez. Ön sinyalin özü: tarif eşlenince ViT daha kırılgan (H1), tarif etkisi büyük (H2);
tarif eşlenmeyen karşılaştırma (`secondary.gu_style_FR` → "V-B vs R-A") ise Bai ve ark.'nın tarif eşlenmemiş
karşılaştırmasındaki "ViT daha dayanıklı" yönünü verir (`docs/claim_support.tsv` C01). Tarif eşlenmiş yön Gu ve ark.'nın
(ImageNet, yalnızca DeiT tarzı tarif) yönüyle aynıdır (C06, C07). En güçlü 10 itiraz:

### v2-1. "ViT daha kırılgan çıktı çünkü V-A zayıf bir sınıflandırıcı (temiz doğruluk karıştırıcısı)."
- **Yapıldı:** Bayrak iki ailede de yandı (`clean_accuracy.flags`). H1–H4 etiketleri programla "clean-accuracy flagged"
  işaretli (`phase4_report_layer.json` → `hypotheses.*.label_display`). S2 (ortak doğru görüntüler) her etiketin yanında.
  Tarif B içindeki basit etki (`secondary.simple_effects_c_star` → "V-B - R-B") temiz doğruluk farkı daha küçük olan
  çiftte de aynı yönü verir. X0 L1 (V-A-long − V-A, `x0_x3_analysis.json` → `X0.L1`): eğitimi iki katına çıkarmak
  V-A'nın ASR'sini belirgin değiştirmiyor.
- **Güncel (2026-11-29, commit `2a9a2af`):** Bayrak 10.000 görüntülük tam test kümesinde de yanıyor (`results/phase4_fulltest_clean.json` → `families.*.over_3pt` iki ailede true; hücre ortalamaları `cells.*.mean_pt`). Bayrak 1.000'lik alt kümenin seçiminden kaynaklanmıyor.
- **Sınırlılık:** S1, X5, X6 koşulmadı (DV25, DV31 d). S2 karıştırıcıyı ortadan kaldırmaz; yalnızca görüntü kümesini
  eşler. Mimari etkisinin bir kısmı genelleme farkından gelebilir.
- **Ek deney (koşulmaz):** temiz doğruluğu eşlenmiş eğitimler (örn. erken durdurulan ResNet'ler).

### v2-2. "Saldırı ViT'lerde adım boyuyla sınırlı; ViT'in ASR'si eksik ölçülüyor." (denetim bulgu 1; N1)
- **Yapıldı:** Yön notu: eksik saldırı ViT'i olduğundan *dayanıklı* gösterir; H1'in işareti bu yanlılığa karşı
  muhafazakârdır, büyüklüğü değil. X-α (α = 0,025) hem s4a (DV27 g iii) hem s4o (DV32 a, post hoc) için koşulur.
- **Güncel (2026-11-29, commit `2a9a2af`):** X-α s4a (`results/phase2_xr/x_alpha.json`): α yarıya inince ViT hücrelerinde ASR artıyor, ResNet hücrelerinde 1 puandan az değişiyor (iki yönde de) (`rows.*.diff_new_minus_ref_pt`, `only_ref`/`only_new`). `contrast_shift.d_arch` δ = 3'ü aşıyor ve yönü H1 ile aynı (ViT daha kırılgan). N1'in öngördüğü yanlılık gerçek: ViT ASR'leri alt sınır, Δ_arch'ın büyüklüğü muhtemelen düşük tahmin ediliyor, işareti değil. X-α s4o (`x_alpha_s4o.json` → `contrast_shift`) kaymaları δ'nın altında. Attack-val, seed 1, betimsel; etiket değişmez.
- **Sınırlılık:** Yanlılık hizalı/kaydırılmış yerleşim ve hücre arasında eşit değil; H5 ve H3'ün yönü bundan etkilenebilir.
  X-α yalnızca attack-val ve seed 1 üzerinde; Faz 4 karşıtlıklarının tahmini değil.
- **Ek deney (koşulmaz):** üçüncü adım seviyesi veya adım planı taraması tüm seed'lerde.

### v2-3. "Restart'lar doymamış (G3 başarısız); ASR yalnızca alt sınır."
- **Yapıldı:** DV25 ile ASR "alt sınır" olarak yorumlanır. S-G3b (DV27 c) dört doğrulayıcı hücrede 2R ile H1–H3'ü aynı
  bootstrap çekimleriyle yeniden verir; kayma raporlanır.
- **Güncel (2026-11-29, commit `2a9a2af`):** S-G3b tamamlandı (`results/phase4_sg3b_analysis.json` → `hypotheses.*.shift_theta_pt`, `label_changes`): 2R ile H1–H3'ün hiçbir etiketi değişmedi; kaymalar 1 puanın altında. Restart sayısı pratikte doymuş; adım boyu (v2-2) daha önemli sınırlılık.
- **Sınırlılık:** Etiketler R = 3'ten; 2R de doymayı garanti etmez (`r2`'de hâlâ yeni başarı var, denetim bulgu 8).
- **Ek deney (koşulmaz):** daha çok restart, AutoAttack tarzı topluluk saldırısı.

### v2-4. "H3 sınırda INCONCLUSIVE; ikincil analizler negatif etkileşim gösteriyor, seçmece riski."
- **Yapıldı:** DV32 (b): doğrulayıcı ifade yalnızca "H3 INCONCLUSIVE". Sıfırı dışlayan ikincil/duyarlılık sonuçları
  betimleyici. Kural S-G3b sonucu görülmeden konuldu. H3-logit (`secondary.H3-logit`) sıfırı içeriyor: etkileşim ölçeğe
  bağımlı olabilir (madde 11).
- **Güncel (2026-11-29, commit `2a9a2af`):** 2R'de H3 yine INCONCLUSIVE (`phase4_sg3b_analysis.json` → `hypotheses.H3.2R`); aralığın üst ucu sıfıra yakın kalıyor. X-α'da `contrast_shift.d_int` iki yerleşimde farklı işaretli ve δ'nın altında; adım boyu H3'ün yönü hakkında tutarlı bir yanlılık göstermiyor. Doğrulayıcı ifade değişmez (DV32 b).
- **Sınırlılık:** S = 5 ile H3'ün gücü düşük (madde 6, N7).
- **Ek deney (koşulmaz):** daha çok seed.

### v2-5. "H5 'reddedildi' bir saldırı artefaktı olabilir."
- **Yapıldı:** Makale dili "bu saldırı altında reddedildi" (DV32 a). Hizalı ViT yamasının en az yakınsayan yapılandırma
  olduğu açıkça yazılır; X-α s4o yan yana raporlanır.
- **Güncel (2026-11-29, commit `2a9a2af`):** X-α'da α yarıya inince V-A'nın ASR kazancı hizalı yerleşimde (s4a, `x_alpha.json` → `rows.V-A`) kaydırılmış yerleşimdekinden (s4o, `x_alpha_s4o.json` → `rows.V-A`) belirgin büyük; V-B ve V-Bm'de iki yerleşimin kazancı benzer. Yani hizalı yerleşim V-A'da daha eksik ölçülüyor; bu, H5'in öngördüğü yöne karşı çalışan bir yanlılık. H5 dili "bu saldırı altında reddedildi" kalır ve bu asimetri yanında yazılır.
- **Sınırlılık:** H5 tek yama boyutunda (c_4) ve tek saldırı ailesinde test edildi.
- **Ek deney (koşulmaz):** hizalı/kaydırılmış için ayrı ayrı kalibre edilmiş adım boyu.

### v2-6. "Tek ViT ve tek CNN, CIFAR-10 ölçeği; genelleme yok." (madde 10, 12)
- **Yapıldı:** Kapsam başlıkta ve sonuç cümlelerinde dar tutulur ("bu iki mimari ve bu iki tarif için"). Ön kayıt
  ekindeki X1 (CIFAR-100) ve X8 (SVHN) tekrarları koşulacak (keşifsel, X-Holm tablosu).
- **Sınırlılık:** ImageNet ölçeği ve önceden eğitilmiş modeller yok.
- **Ek deney (koşulmaz):** başka mimari çiftleri (ConvNeXt, DeiT), daha büyük çözünürlük.

### v2-7. "Tarif B bir paket; H4 bile bayraklı."
- **Yapıldı:** H4 yalnızca CutMix ↔ mixup farkını ayırır (B-mix). Etiket SUPPORTED ama bayraklı (H4 ailesi).
- **Sınırlılık:** B'nin diğer bileşenleri (RandAugment, label smoothing, AdamW, LR planı) ayrıştırılmadı (madde 2, 8).
- **Ek deney (koşulmaz):** bileşen bazlı ablasyon.

### v2-8. "DV25 kapsamı daralttı: 1.000 görüntü, worst-of-k, Bai protokolü, doğal örtme yok."
- **Yapıldı:** Koşulmayanlar `phase4_analysis.json` → `not_run_DV25` içinde listeli; tam test temiz doğruluğu ayrıca
  ölçülüyor (DV32 e). Kesinti hesaplama bütçesi kararıydı ve sonuçlardan önce alındı (DV25).
- **Sınırlılık:** Görüntü sayısı V_img'i büyütür; worst-of-k olmadan tehdit modeli daha dar.
- **Ek deney (koşulmaz):** DV25'te kesilen kollar.

### v2-9. "Sonuçlar görüldükten sonra katmanlar eklendi (raporlama katmanı, X-α s4o): çatallanan yollar."
- **Yapıldı:** Doğrulayıcı dosya dondurulmuş ve değişmedi. Raporlama katmanı etiketleri kopyalar, yeniden hesaplamaz.
  X-α s4o "post hoc, keşifsel" işaretli. DV8 Holm tablosu betimleyici; p eşiğiyle karar yok. Hepsi DV32'de tarihli.
- **Sınırlılık:** Post hoc kolların seçimi denetim bulgusuyla tetiklendi; sonuçlara bağlı değil ama kör de değil.

### v2-10. "Sonuç yeni değil (Gu ve ark. zaten ViT'i yamaya karşı daha kırılgan buldu) ya da Bai ve ark. ile çelişiyor."
- **Yapıldı:** Gu ve ark. iki mimariyi yalnızca DeiT tarzı tarifle eğitip ViT'i adversarial yamaya karşı daha kırılgan
  buldu (`docs/claim_support.tsv` C06, C07). Bai ve ark.'nın "ViT daha dayanıklı" sonucu tarif eşlenmemiş bir
  karşılaştırmadan geliyor ve ResNet DeiT artırımlarını alınca fark kapanıyor (C01, C02, C05). Bizim katkımız iki
  yönü aynı beyaz kutu saldırısıyla, tam 2×2 tasarımda, çok seed ve belirsizlik aralıklarıyla birlikte göstermek
  (C19): tarif eşlenince yön Gu ile aynı (`confirmatory.H1`, `secondary.simple_effects_c_star`), tarif eşlenmeyince
  Bai'nin eşlenmemiş karşılaştırmasıyla aynı (`secondary.gu_style_FR` → "V-B vs R-A"). Tarifin büyük etkisi (H2) ve
  CutMix'in katkısı (H4, bayraklı) Bai'nin artırım gözlemiyle (C02) uyumlu. Yenilik ifadesi yalnızca "bildiğimiz
  kadarıyla, taradığımız literatür içinde"; scoop kontrolü `docs/search_log.md` bölüm 5.
- **Sınırlılık:** Ölçek (CIFAR-10, küçük modeller), saldırı (Bai: kara kutu TPA, C03) ve ölçü (Gu: ortak doğru
  görüntülerde fooling rate, C37) farklı; birebir tekrar değil.
- **Ek deney (koşulmaz):** aynı 2×2 kontrolünü ImageNet ölçeğinde ve TPA ile yapmak.

---

## Red team v3 (2026-12-03, Faz 6: X1 ve X8 sonrası)

Bütün GPU işi bittikten ve son X denetimi (`results/logs/x_final_audit_2026-12-03.md`, DV34) işlendikten sonra
yazıldı. Sayılar yalnızca `results/x1/analysis.json`, `results/x8/analysis.json`, `results/x_holm_table.json` ve
`results/phase4_analysis.json` dosyalarındadır; burada sayı yazılmaz, yol verilir.

### v3-1. "SVHN tekrarı hiçbir şeyi desteklemiyor; desen tek bir bozuk hücreden geliyor."
- **Yapıldı:** Makale bunu açıkça söyler: SVHN'deki üç karşıtlık da A tarifli ViT'ten gelir (`x8 ... simple_effects`,
  `clean_accuracy.cell_mean_pt`), B tarifinde ViT−ResNet farkı saptanamaz ve bu eşdeğerlik değil kanıt yokluğudur;
  seed 1'siz etiketler INCONCLUSIVE (`sensitivity_without_seed1`). SVHN bir doğrulama olarak değil, istisna olarak
  sunulur (DV34 a).
- **Sınırlılık:** V-A SVHN'de iyi eğitilemedi (LR pilotları kararsız; `results/x8/lr_selection.json`).
- **Ek deney (koşulmaz):** SVHN'de V-A için daha geniş LR/ısınma taraması ve S = 5.

### v3-2. "Veri kümeleri arası 'aynı yön' cümlesi bir süsleme (spin)."
- **Yapıldı:** Cümle yalnızca ek v2 X8-Y kuralı izin verdiği için yazıldı (`X8-Y_sentence_eligibility`), zorunlu
  nitelemeleri taşır (keşifsel; SVHN'de yatay çevirme yok; etkileşim %95 ve ASR ölçeğinde) ve aynı paragrafta ortak
  saldırı artefaktı cümlesi (X8-Z) ile SVHN çekinceleri vardır. İki sonuç açıkça "tekrarlanmadı" diye yazılır.
- **Sınırlılık:** Yön uyumu düzey uyumu değildir; S = 3.

### v3-3. "X1'de etkileşim sıfırı dışlıyor; H3'ü neden 'etkileşim var' diye yazmıyorsunuz?"
- **Yapıldı:** H3 doğrulayıcı etiketi yalnızca CIFAR-10'dan gelir ve INCONCLUSIVE kalır (DV32 b). X1 keşifseldir;
  Holm düzeltmeli p'ler betimleyicidir. SVHN'de logit etkileşimi sıfırı içerir (ölçeğe bağlı, ön kayıtlı kural).
- **Ek deney:** Etkileşim için ayrı, önceden kaydedilmiş, yeterli güçte bir doğrulayıcı çalışma.

### v3-4. "Temiz doğruluk karıştırıcısı X veri kümelerinde daha da büyük."
- **Yapıldı:** Bayraklar ve S2 (ortak doğru görüntüler) iki veri kümesinde de raporlandı; işaretler korunuyor.
- **Sınırlılık:** S2 seçilmiş bir alt kümedir; kontrol noktası eşleştirme (S1) koşulmadı.

### v3-5. "Saldırı yalnızca CIFAR-10'da kalibre edildi; diğer veri kümelerinde zayıf olabilir."
- **Yapıldı:** X-T kontrolleri (restart, adım, gürültü, rastgele arama) her veri kümesinde koşuldu ve makalede
  etiketlerin yanında verildi; gradyan maskeleme işareti yok (denetim V6). ASR'ler alt sınırdır ve yanlılık ViT için
  daha büyüktür; bu H1'e karşı çalışır.
- **Ek deney:** Her veri kümesinde ayrı kalibrasyon ve daha çok restart.

### v3-6. "S = 3 çok az; bazı GA'lar olası aralığın dışına taşıyor."
- **Yapıldı:** Makalede yazıldı; seed 1'siz duyarlılık raporlandı; güç kaybı açıkça belirtildi.
- **Sınırlılık:** Hesaplama bütçesi (kullanıcı kararı, ≈ 1 hafta GPU).

### v3-7. "'Tarif etkisi mimari etkisinden büyük' iddianız tekrarlanmıyor."
- **Yapıldı:** Bu sıralamanın yalnızca CIFAR-10'da geçerli olduğu özet dışındaki bütün ilgili yerlerde yazıldı
  (DV34 a). Ana iddia (tarif eşlenince yön, eşlenmeyince ters yön) CIFAR-10'a dayanır.

### v3-8. "Bazı koşular duraklatmadan sonra belirlenimci olmayan kipte sürdü."
- **Yapıldı:** Sınırlılıklarda ve DV34 (f)'de açıklandı. c* her iki veri kümesinde ön kayıtlı geri dönüş kuralıyla
  4'e düştü (`selection.c_star`); tek bir modelin küçük farkı bu sonucu değiştirmez.
- **Sınırlılık:** Devam eşdeğerliği yalnızca belirlenimci kipte test edildi.

### v3-9. "SVHN eki CIFAR-10 attack-val yönleri bilinirken eklendi; çatallanan yollar."
- **Yapıldı:** Ek v2 bunu açıkça belirtir; ek herhangi bir test görüntüsü okunmadan dondu; test erişim sırası
  denetimle doğrulandı (V1); cümle kuralları (X8-Y) seçmeceyi sınırlar. Makale dondurma zamanlarını doğru yazar.
- **Sınırlılık:** Veri kümesi ekleme kararı kullanıcınındır ve sonuçlardan tamamen kör değildir.

### v3-10. "Bu makale büyük ölçüde YZ ile yazılmış."
- **Yapıldı:** `docs/ai_use_statement.md` hangi işlerin YZ ile yapıldığını faz faz yazar; her sayı betikten gelir;
  bağımsız YZ denetimleri birebir kayıtlıdır.
- **Sınırlılık:** Metni sahiplenmek, okumak ve kendi cümleleriyle gözden geçirmek kullanıcının işidir; TMLR ve
  üniversite politikaları gönderimden önce kontrol edilmelidir.

---

## Ek gözlemler
- **ASR ve RA zıt yön gösterebilir:** her model kendi "başlangıçta doğru"
  kümesinde değerlendirilir. Kural: doğrulayıcı karar ASR'ye göre; çelişki
  tartışılır (4.6).
- **Parametre eşleşmesi ≠ hesaplama eşleşmesi:** FLOPs ve süre raporlanır.
- **Test sızıntısı:** test erişimi tek fonksiyon ve log ile sınırlı; birim
  testleri Faz 0'da.
- **YZ desteği:** tarama, eleme, iddia kontrolleri ve ön kayıt taslağını YZ
  hazırladı; proje sahibinin okuması bekleniyor (`docs/ai_use_statement.md`).
