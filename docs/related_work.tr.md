# İlgili Çalışmalar ve Boşluk Analizi (Faz A)

Durum: TASLAK, 2026-11-10 (denetim sonrası revizyon). Tüm atıflar
`references.bib` anahtarlarıdır (köşeli parantez içinde). Bir makaleye bulgu
atfeden her cümle `docs/claim_support.tsv` içinde bir satıra bağlıdır (HTML
yorumundaki `C..` kodları). Köşeli parantezli anahtarların yanındaki kısa konu
etiketleri (ör. "OOD", "bozulmalar") eleme gerekçesinden gelir; bulgu iddiası
değildir. Atıf doğrulama: `docs/refs_check.md`. Tarama: `docs/search_log.md`.
Eleme: `docs/lit_screening.tsv`.

Kanıt düzeyi işaretleri:
- **(TM)** tam metnin ilgili bölümleri okundu (arXiv HTML).
- **(Ö)** yalnızca özet okundu; iddia özetle sınırlıdır.

## 1. Temel soru ve literatürdeki çelişki

- **Bai ve ark.** [bai2021transformers] (TM): ImageNet'te standart CNN
  tarifiyle eğitilen ResNet-50 ile kısaltılmış bir DeiT tarifiyle (100
  epoch; bazı düzenlileştiriciler çıkarılmış) eğitilen DeiT-S benzer temiz
  doğruluğa ulaşıyor. <!-- C01, C24 --> Bu durumda DeiT-S, kara kutu bir doku
  yaması saldırısına (TPA [yang2020patchattack]) karşı çok daha dayanıklı.
  <!-- C01, C03 --> Yazarlar ResNet-50'yi DeiT'in augmentation'larıyla
  (RandAugment, Mixup, CutMix) yeniden eğitince fark kapanıyor, hatta
  tersine dönüyor; tek başına en büyük katkı CutMix'ten. <!-- C02 -->
  Sonuçları: CNN'ler Transformer augmentation'larını kullanınca
  Transformer'lar yama saldırılarına karşı daha dayanıklı değil. <!-- C05 -->
  TPA sonucu yalnızca ResNet-50 varyantları ve DeiT-S için var; CNN
  tarifiyle eğitilmiş bir DeiT için yok. <!-- C04 -->
  Not: Bai ve ark. eşit epoch ve kısmen birleştirilmiş bir düzen kullandı;
  bu bizim eşit-epoch tasarımımıza yakın. <!-- C24 -->
- **Gu ve ark.** [gu2022vitpatch] (TM): ResNet-50/18'i DeiT-small/tiny ile
  aynı ayarlarla eğitip model çiftleri kuruyor. <!-- C07 --> Bu çiftlerde DeiT
  doğal yama bozulmalarına daha dayanıklı, beyaz kutu adversarial yamalara
  karşı daha kırılgan. <!-- C06 --> Yazarlar, eğitim ayarları farklıysa
  dayanıklılık farkının yalnızca mimariye bağlanamayacağını belirtiyor.
  <!-- C08 --> Ekteki bir deneyde CIFAR-10'da ResNet18 için eğitim
  ayarlarının (Weight Standardization, Group Normalization) kandırma oranını
  belirgin değiştirdiğini gösteriyorlar. <!-- C29 --> Yamalar varsayılan
  olarak token ızgarasına hizalı; hizasız yerleşimde DeiT'in kandırma oranı
  düşüyor ama DeiT yine ResNet'ten kırılgan. <!-- C09 --> Ölçü: iki modelin de
  doğru sınıfladığı görüntülerde kandırma oranı. <!-- C37 -->
- **Fu ve ark.** [fu2022patchfool] (TM): Resmî önceden eğitilmiş modellerle
  (her mimari kendi varsayılan tarifiyle) Patch-Fool saldırısında DeiT
  modelleri benzer boyuttaki ResNet'lerden sürekli daha az dayanıklı.
  <!-- C11 --> Patch-Fool, ViT girdi yamalarını bütün olarak bozar; yani
  yapı gereği ızgaraya hizalıdır. <!-- C21 --> Yazarlar yama başına bozulma
  yoğunluğu ve gücünün sıralamayı etkilediğini öne sürüyor. <!-- C12 -->
- **Croce ve Hein** [croce2022interplay] (TM): Fu ve ark. ile Gu ve ark.'nın
  çoğunlukla hizalı yamalar kullandığını not edip hizalı ve hizasız
  konumları karşılaştırıyor. <!-- C13 --> Açgözlü (greedy) bir beyaz kutu
  saldırısı kullanıyorlar. <!-- C20 --> Bu saldırıyla hem ViT'ler hem ResNet,
  önceki çalışmaların bildirdiğinden daha az dayanıklı çıkıyor; doğal
  eğitilmiş DeiT-S iki yerleşimde de sıfır dayanıklı doğruluğa iniyor.
  <!-- C28 --> Doğal modellerde XCiT-S, DeiT-S ve ResNet-50'den daha
  dayanıklı; sonuçları "Transformer tabanlı modeller zorunlu olarak daha
  kırılgan değil". <!-- C14 --> Adversarial eğitimli modeller (Bai ve ark.'nın
  yayımladığı ResNet-50 ve DeiT-S) arasında en dayanıklısı DeiT-S.
  <!-- C25, C26 --> Bu iki model aynı PGD-1 adversarial eğitim adımını
  paylaşıyor, ama temel tarifleri farklı: DeiT-S güçlü augmentation'larını
  bir ısınma müfredatıyla koruyor; ResNet-50'de bu augmentation'lar
  kullanılamamış. <!-- C27 --> Yani bu karşılaştırma da tam tarif eşleşmesi
  değil.

**Gözlem (bizim çıkarımımız, kaynağa atfedilmez):** Bu çalışmalar birçok
noktada ayrılıyor: (i) saldırı türü ve gücü (kara kutu doku yaması, beyaz
kutu CE, açgözlü marj kaybı, dikkat odaklı Patch-Fool; Croce ve Hein'ın
sonuçları saldırı gücünün kendisinin bir karıştırıcı olduğunu gösteriyor),
(ii) yama bütçesi (yama sayısı ve alanı; ör. Bai'de 4 yama ve alanın en
fazla %10'u), (iii) ölçü (dayanıklı doğruluk ile ortak doğru görüntülerde
kandırma oranı), (iv) hangi tarifin eşitlendiği, (v) yama yerleşimi
(hizalı / hizasız), (vi) eğitim türü (doğal / adversarial). <!-- C03, C37 -->
Taradığımız literatürde 2x2'lik mimari × tarif tasarımının dört hücresini
aynı adversarial yama saldırısıyla ölçen bir çalışma bulamadık.

## 2. Doğal (adversarial olmayan) yamalar ve örtme (occlusion)

- **Lee ve ark.** [lee2023patchmixing] (TM): ConvNeXt ve Swin'i ImageNet'te
  Patch Mixing'li ve Patch Mixing'siz sıfırdan eğitiyor. Patch Mixing ile
  ConvNeXt, Swin'e benzer bir "yama seçiciliği" kazanıyor; Swin az şey
  kazanıyor. <!-- C17 --> Örtme dayanıklılığı CNN için artıyor, ViT için
  belirgin artmıyor. <!-- C18 --> Değerlendirme sabit ızgaralarda doğal yama
  değiştirmeyle yapılıyor; adversarial yama yok. <!-- C22 -->
- Gu ve ark. doğal yama bozulmalarında DeiT'i daha dayanıklı buluyor (C06).
- Segmentasyonda bölgesel doğal ve adversarial bozulmaları birlikte inceleyen
  bir 2025 çalışması (arXiv 2504.01632) eleme tablosunda RELATED; bulgusu
  yalnızca web arama özetinden biliniyor ve tam metin kontrol edilmeden
  kullanılmayacak (VERIFY).
- Diğer (RELATED, R-OCC; iddia-destek kontrolü bekliyor):
  [naseer2021intriguing], [paul2022robustlearners].

## 3. Tarifi veya eğitimi kontrol eden genel dayanıklılık karşılaştırmaları

- **Pinto ve ark.** [pinto2022impartial] (TM): ViT/Swin ile BiT/ConvNeXt'i
  tariflerini değiştirmeden karşılaştırıyor; OOD tespiti, kalibrasyon ve
  yanlılıklara odaklanıyor; adversarial yama saldırısı yok. <!-- C15 -->
- **RobustART** [tang2021robustart] (TM): ImageNet'te çok sayıda mimari ve
  eğitim tekniğini l_p adversarial, doğal ve sistem gürültülerine karşı
  ölçüyor; yama saldırısı yok. <!-- C16 --> Her eğitim tekniğini diğer
  ayarlar sabitken açıp kapatıyor; yani mimari × eğitim tekniği tasarımı
  genel olarak yeni değil. Hizalanmış ayarlarda Transformer'ları l_p
  saldırılarına karşı CNN'lerden daha dayanıklı buluyor. <!-- C30 -->
- Bai ve ark.'nın kontrollü eğitim çerçevesini kara kutu l_p saldırılarına
  uygulayan bir 2025 konferans makalesi (Ö). <!-- C36 --> Henüz
  `references.bib`'de yok.
- [tian2024vitdesign] (Ö): ViT tasarımı ve augmentation'ların bozulmalara
  dayanıklılığa etkisi. <!-- C35 -->
- Diğer (RELATED; iddia-destek kontrolü bekliyor): [wang2022cnnsrobust]
  (OOD), [liu2023aresbench] (benchmark).
- Bağlam (sistematik arama dışında, web aramasıyla bulundu): arXiv
  2508.14079 (önceden eğitilmiş modellerin dayanıklı ince ayarında mimari,
  ön eğitim ve optimizasyon etkileri; yama yok).

## 4. ViT ve CNN'in genel adversarial dayanıklılığı (l_p)

- [shao2022vitadv]: CIFAR-10 ViT'leri ImageNet'ten ince ayar ile elde
  ediliyor, sıfırdan eğitim değil. <!-- C31 -->
- RELATED, iddia-destek kontrolü bekliyor: [mahmood2021vitadv],
  [bhojanapalli2021understanding], [benz2021mixer],
  [liu2023transformerrobust] (özet yok; VERIFY).
- Bağlam (saldırı doğrulamamız için): [jain2024aas] (Ö) ViT dikkatindeki
  softmax'ın kayan nokta alt taşmasına (underflow) yol açarak gradyan
  maskeleme etkisi yaratabileceğini ve PGD gibi saldırıları
  zayıflatabileceğini öne sürüyor. <!-- C32 -->

## 5. ViT'e özgü yama/token saldırıları ve savunmalar (bağlam)

- [shao2023gpatch] (Ö): önceki ViT yama saldırılarının hizalama
  varsayımına dayandığını belirtip konumdan bağımsız bir yama üretici
  öneriyor; fiziksel boyutu bizim tehdit modelimizin dışında. <!-- C33 -->
- [soniya2024vitpatch] (Ö): CIFAR-10 dahil dört veri kümesinde tek ve
  çoklu yama saldırıları ve yama konumu; özette tarif kontrolünden söz
  edilmiyor; tam metne erişemedik. <!-- C34 -->
- Diğer: [joshi2021token], [lovisotto2022attention] (iddia-destek kontrolü
  bekliyor). Savunmalar ve sertifikalı savunmalar eleme tablosunda CONTEXT.

## 6. Boşluk analizi

### 6.1 Karşılaştırma matrisi (tam metni okunan CORE çalışmalar)

| Çalışma | Veri | Mimariler | Tarif kontrolü | Saldırı | Hizalama | Seed / belirsizlik |
|---|---|---|---|---|---|---|
| [bai2021transformers] | ImageNet | ResNet-50, DeiT-S | Kısmi: eşit epoch, kısaltılmış DeiT tarifi (C24); tek yönlü: ResNet-50 + DeiT augmentation'ları (C02, C04) | TPA, kara kutu doku yaması (C03) | İncelenmemiş (C23) | Bulunamadı (C19) |
| [gu2022vitpatch] | ImageNet (+ CIFAR-10'da yalnızca ResNet18, ek deney; C29) | DeiT-S/T, ResNet-50/18 | İki mimari de DeiT tarifiyle (C07) | Beyaz kutu, CE, çok adımlı (C10) | Hizalı ve hizasız (C09) | Bulunamadı (C19) |
| [fu2022patchfool] | ImageNet | DeiT ve ResNet aileleri | Yok: resmî modeller (C11) | Patch-Fool (dikkat odaklı) | ViT yamasına hizalı (C21) | Bulunamadı (C19) |
| [croce2022interplay] | ImageNet | DeiT-S, XCiT-S, ResNet-50 (doğal ve AT) | Doğal modellerde yok; AT modelleri aynı PGD-1 adımı, farklı temel tarifler (C25, C27) | Açgözlü APGD, marj kaybı (C20) | Hizalı ve hizasız (C13) | Bulunamadı (C19) |
| [lee2023patchmixing] | ImageNet | ConvNeXt, Swin | ± Patch Mixing (C17) | Doğal yama (adversarial değil) | Izgara yamaları (C22) | Bulunamadı (C19) |

2x2 hücreleri açısından (A = CNN tarzı tarif, B = ViT tarzı tarif):

| Karşılaştırma | Adversarial yama ile ölçen çalışma (taradığımız literatür) |
|---|---|
| ViT-B vs ResNet-A | Bai ve ark. (kara kutu; kısaltılmış DeiT tarifi), Fu ve ark. (Patch-Fool; resmî modeller), Croce ve Hein (doğal modeller) |
| ViT-B vs ResNet-B | Gu ve ark. (beyaz kutu); Bai ve ark. kısmen (yalnızca augmentation) |
| ResNet-A vs ResNet-B | Bai ve ark. (kara kutu; yalnızca augmentation) |
| ViT-A (CNN tarifiyle eğitilmiş ViT) | **Bulunamadı** |
| Dört hücre + aynı saldırı + birden çok seed | **Bulunamadı** |

### 6.2 Soruya açık cevap

**"2x2'lik mimari × tarif yama dayanıklılığı çalışması daha önce yapıldı
mı?"**

**Cevap: Tam olarak hayır, ama KISMEN / NEREDEYSE evet.** Bildiğimiz kadarıyla,
taradığımız literatür içinde dört hücrenin hepsini aynı adversarial yama
saldırısıyla ve birden çok eğitim seed'iyle ölçen bir çalışma bulamadık.
Ancak:
1. Ana soru ("ViT'in yama avantajı tarif kaynaklı mı?") Bai ve ark.
   tarafından ImageNet'te, eşit epoch'lu bir düzende ve tek yönlü tarif
   değişimiyle sorulmuş ve "büyük ölçüde evet" diye cevaplanmış (C01, C02,
   C05, C24).
2. Gu ve ark. ViT tarifinde eşleşmiş çiftlerde ters yönde bir sonuç bulmuş
   (C06, C07).
3. Mimari × eğitim tekniği tasarımı l_p saldırıları için RobustART'ta
   zaten var (C30); yani yöntemin kendisi yeni değil.
4. Saldırı gücü çalışmalar arasında farklı ve kendisi bir karıştırıcı (C28).

Bu yüzden özgün taslağın "tarif karıştırıcısını ayırma" fikri tek başına
yeni değil. Talimat gereği burada DURUYORUZ ve bir pivot öneriyoruz.

### 6.3 Pivot seçenekleri (kullanıcı kararı bekliyor)

- **P1 (öneri): Çelişkiyi çözme çalışması.** Bai ve ark. ile Gu ve ark.
  arasındaki farkı, aynı modeller üzerinde kontrollü olarak değiştirilen
  etkenlerle açıklamaya çalışmak: tam 2x2 + saldırı gücü/türü + yama
  bütçesi + hizalama, CIFAR ölçeğinde, birden çok seed ve güven aralığıyla.
  **Riskler ve koşullar:**
  - Kendi yazacağımız zayıf bir kara kutu saldırısı "kara kutu mu beyaz
    kutu mu" sorusunu "zayıf mı güçlü mü" sorusuyla karıştırır. Kara kutu
    kolu tutulursa yama alanı bütçesi eşlenmeli ve saldırı gücü teşhisleri
    raporlanmalı.
  - Kara kutu (sorgu tabanlı) saldırı eklemek, talimattaki "yalnızca beyaz
    kutu" tehdit modelini genişletir. Bu bir kapsam değişikliğidir:
    kullanıcı onayı, `docs/deviations.md` kaydı ve `docs/ethics_statement.md`
    (sorgu saldırıları gerçek API'lere karşı da çalışır) gerekir.
  - Kara kutu kol yerine yalnızca beyaz kutu saldırının gücünü (adım,
    restart, kayıp türü) sistematik değiştirmek daha güvenli bir
    alternatiftir.
- **P2: Tarif bileşeni ayrıştırması.** Bai ve ark. bunu yalnızca ResNet-50
  ve TPA için yaptı (C02). İki mimari için "B eksi CutMix" (ve gerekirse
  "A artı CutMix") hücreleriyle beyaz kutu saldırıda hangi bileşenin yama
  dayanıklılığını taşıdığını ölçmek. Maliyet: ek hücre başına seed sayısı
  kadar ek eğitim (ör. 2 ek hücre × 5 seed = 10 model).
- **P3: Doğal ve adversarial yama ayrışması (H3 odaklı).** Tarifin
  (özellikle CutMix'in) doğal ve adversarial yama dayanıklılığını aynı
  yönde mi değiştirdiğini sormak (Lee ve ark. ve Gu ve ark.'nı birleştirir).
- **P4: Kontrollü replikasyon olarak çerçeveleme.** Tasarımı değiştirmeden,
  katkıyı "CIFAR ölçeğinde, çoklu seed'li, ön kayıtlı replikasyon ve
  genişletme" olarak dürüstçe sunmak. En düşük yenilik, en düşük risk.

### 6.4 Açık riskler

- Erişemediğimiz tam metinler: [soniya2024vitpatch] ve
  [liu2023transformerrobust]. Kullanıcı kurum erişimiyle kontrol edebilir.
- Semantic Scholar ve DBLP taraması eksik; Google Scholar kontrolü
  kullanıcıda (`docs/search_log.md` Bölüm 4).
- Ölçek farkı: CORE çalışmalar çoğunlukla ImageNet ölçeğinde (Gu ve ark.'nın
  CIFAR-10 ek deneyi yalnızca ResNet18 içeriyor). CIFAR ölçeğindeki
  sonuçlar onlara doğrudan genellenemez.
- Taban/tavan etkisi: Croce ve Hein'ın güçlü saldırısında doğal modeller
  sıfıra yakın dayanıklılığa iniyor (C28). Bizim 32x32 görüntülerde 8–12
  piksellik sınırsız yamalarımız da tüm hücrelerde ASR'yi tavana
  taşıyabilir. Birincil yama boyutu, test sonuçlarına bakılmadan, doğrulama
  pilotu ile seçilmeli (Faz B).
