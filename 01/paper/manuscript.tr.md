<!--
manuscript.tr.md — düz metin makale (Türkçe). Eşi: manuscript.en.md (aynı
bölüm, tablo ve şekil kimlikleri). Durum: yalnızca sonuçtan bağımsız
bölümlerin TASLAĞI (2026-11-14). Hiçbir sonuç elle yazılmadı.

Kurallar
- Atıflar: [@anahtar] = references.bib'de olan ve docs/refs_check.md'de MATCH
  durumundaki anahtar. [VERIFY-CITE: anahtar — neden] = gerekli ama atıf
  kontrolü MATCH olmayan kaynak; gönderimden önce çözülmeli.
- <!-- Cnn --> = cümleyi destekleyen docs/claim_support.tsv satırı.
- {{dosya.anahtar}} = results/ altından bir betikle doldurulacak değer (asla elle).
- [RESULT: ...] = sonuca bağlı metin; yalnızca ilgili faz bitince yazılır.
- [PENDING: ...] = sonuçtan bağımsız ama henüz yazılmamış veya üretilmemiş içerik.
- <!-- src: ... --> = metinde geçen dondurulmuş tasarım sabitinin kaynağı.
- Çift kör: yazar adı, kurum veya yazarı belli eden bağlantı yok.
-->

# ViT Adversarial Yamalara Karşı CNN'lerden Gerçekten Daha mı Dayanıklı? Eğitim Tarifi Kontrollü Bir Çalışma {#sec:title}

**Anonim yazarlar** (çift kör gönderim)

## Özet {#sec:abstract}

[PENDING: son özet, Faz 4'ten sonra yazılır. Sabit yapı:]
1. Problem: görüntü dönüştürücülerinin (vision transformer, ViT)
   adversarial yamalara (adversarial patch) karşı evrişimli ağlardan
   (convolutional neural network, CNN) daha dayanıklı olup olmadığı
   konusunda yayımlanmış karşılaştırmalar çelişiyor; karşılaştırılan modeller
   çoğu zaman farklı tariflerle eğitilmişti.
2. Tasarım: CIFAR-10'da ön kayıtlı (pre-registered) 2 × 2 faktöriyel
   tasarım (factorial design): ResNet-18 ve parametre sayısı eşlenmiş küçük
   bir ViT × CNN tarzı ve ViT tarzı eğitim tarifi (training recipe); hücre
   başına {{budget_lock.S}} bağımsız eğitilmiş model; önceden belirlenmiş
   geçerlilik kapıları (validity gates) olan, kalibre edilmiş bir beyaz kutu
   (white-box) yama saldırısı.
3. Ana sonuç: [RESULT: H1 (mimari), H2 (tarif), H3 (etkileşim) için karar
   etiketleri ve tahminler, %98,33 güven aralıklarıyla].
4. İkincil ve keşifsel sonuçlar: [RESULT: CutMix ablasyonu, hizalama,
   literatüre eşlenmiş protokoller, temiz doğruluk karıştırıcısı analizi].
5. Kanıtın kapsamı içinde kalan çıkarım: [RESULT].

## 1 Giriş {#sec:intro}

Adversarial yamalar, görüntünün küçük ve bitişik bir bölgesindeki bütün
pikselleri değiştirir [@brown2017patch]. Bir sınıflandırıcının yerel kanıta
ne kadar bağlı olduğunu sınamanın yaygın bir yoludur. Görüntü
dönüştürücüleri [@dosovitskiy2021vit] ResNet [@he2016resnet] gibi CNN'lerle
yarışır hale geldiğinden beri birçok çalışma, bu yamalara karşı hangi
ailenin daha dayanıklı olduğunu sordu. Cevaplar birbiriyle çelişiyor.

Bai ve ark., ImageNet'te bir ResNet-50'yi standart bir CNN tarifiyle, bir
DeiT-S'yi ise kısaltılmış bir DeiT tarifiyle (100 epoch, bazı
düzenlileştiriciler çıkarılmış) eğitip benzer temiz doğruluğa (clean
accuracy) ulaştırdı. Kara kutu (black-box) bir doku yaması saldırısına
(TPA [@yang2020patchattack]) karşı DeiT-S çok daha dayanıklıydı
[@bai2021transformers]. <!-- C01, C03, C24 --> ResNet-50'nin tarifine DeiT
tarzı veri artırmaları (augmentation) eklediklerinde fark kapandı, sonra
tersine döndü; tek başına en büyük katkı CutMix'ten geldi. <!-- C02 -->
Vardıkları sonuç şu: CNN'ler dönüştürücü artırmalarını kullanınca
dönüştürücüler yama saldırılarına karşı daha dayanıklı değil. <!-- C05 -->
Gu ve ark. ise ResNet'leri DeiT ile aynı ayarlarla eğitti
[@gu2022vitpatch]. <!-- C07 --> Beyaz kutu bir yama saldırısı altında DeiT
modelleri ResNet'lerden daha kırılgandı; doğal olarak bozulmuş yamalara
karşı ise daha dayanıklıydı. <!-- C06 --> Fu ve ark., her biri kendi
varsayılan tarifiyle eğitilmiş resmî modelleri karşılaştırdı ve DeiT
modellerini Patch-Fool saldırılarına karşı sürekli daha az dayanıklı buldu
[@fu2022patchfool]. <!-- C11 --> Croce ve Hein daha güçlü, açgözlü (greedy)
bir beyaz kutu saldırısı kullandı. Hem ViT'ler hem ResNet'ler önceki
raporlardan daha az dayanıklı çıktı; yazarlar dönüştürücü tabanlı
modellerin adversarial yamalara karşı zorunlu olarak daha kırılgan olmadığı
sonucuna vardı [@croce2022interplay]. <!-- C14, C20, C28 -->

Bu çalışmalar aynı anda birden çok etkende ayrılıyor: saldırı (kara ya da
beyaz kutu, kayıp fonksiyonu, güç), yama bütçesi, ölçü (dayanıklı doğruluk
ya da ortak doğru görüntülerde kandırma oranı), yamanın token ızgarasına
(token grid) göre yerleşimi ve eğitim tarifi. <!-- C03, C09, C13, C37 -->
Gu ve ark., farklı ayarlarla eğitilmiş modeller arasındaki dayanıklılık
farkının yalnızca mimariye bağlanamayacağını belirtiyor. <!-- C08 --> Tarif
bu yüzden çelişkinin olası bir açıklamasıdır. Ancak bulduğumuz hiçbir
çalışma mimariyi ve tarifi tek bir yama saldırısı altında birbirinden
bağımsız olarak değiştirmiyor. Bai ve ark. tarifi yalnızca tek yönde
değiştirdi (bir CNN dönüştürücü artırmalarını aldı) ve CNN tarzı bir
tarifle eğitilmiş bir ViT'i değerlendirmedi. <!-- C02, C04 --> En yakından
incelediğimiz beş çalışmanın (yukarıdaki dört çalışma ve Lee ve ark.
[@lee2023patchmixing]) ana metninde, ana yama karşılaştırması için birden
çok bağımsız eğitilmiş model üzerinden sonuç veya belirsizlik aralığı
bulamadık. <!-- C19 -->

Bu soruyu 2 × 2 faktöriyel bir tasarımla inceliyoruz. İki etken şunlardır:
mimari (architecture; ResNet-18 ile parametre sayısı eşlenmiş küçük bir
ViT) ve eğitim tarifi (CNN tarzı tarif A ile ViT tarzı tarif B). Dört
hücrenin hepsi CIFAR-10'da [VERIFY-CITE: krizhevsky2009cifar — teknik
rapor, API kontrolünde NOT FOUND, kullanıcı kararıyla tutuldu] sıfırdan,
aynı epoch sayısıyla ve birden çok eğitim seed'iyle (seed) eğitilir ve tek
bir kalibre edilmiş beyaz kutu yama saldırısıyla değerlendirilir. Faktöriyel
tasarım, mimari ana etkisini (main effect), tarif ana etkisini ve ikisinin
etkileşimini (interaction) birbirinden ayırır. Yukarıdaki çelişkiye
doğrudan cevap veren büyüklük etkileşimdir. Analiz planı, karar kuralları
ve saldırı kalibrasyon kuralları, hiçbir model eğitilmeden önce ön kayda
alındı ve donduruldu (Bölüm [@sec:setup]).

Katkılar. Bildiğimiz kadarıyla, taradığımız literatür içinde (Bölüm
[@sec:related]):

1. Adversarial yama dayanıklılığı için bir mimari × tarif tasarımının dört
   hücresini, tek bir beyaz kutu saldırısı altında, hücre başına
   {{budget_lock.S}} eğitim seed'iyle ve aralık tahminleriyle ölçüyoruz.
   Buna CNN tarzı tarifle eğitilmiş bir ViT de dahildir; bu hücre için yama
   sonucu bulamadık.
2. Üç doğrulayıcı (confirmatory) hipotezi (mimari, tarif, etkileşim), en
   küçük ilgi çekici etki (smallest effect size of interest) ile ve
   eşdeğerlik (equivalence) ve sonuçsuz (inconclusive) seçeneklerini de
   içeren karar etiketleriyle ön kayda alıyor ve etiketlendikleri gibi
   raporluyoruz.
3. Saldırıyı (adım boyu, adım sayısı, yeniden başlatma) ayrılmış bir
   bölünmede önceden yazılmış kurallarla kalibre ediyor ve önceden yazılmış
   kapılarla denetliyoruz (yama boyutuyla artış, adım ve yeniden başlatma
   doygunluğu, rastgele gürültü kontrolü ve gradyansız arama).
4. İkincil analizler, tarif B içinde CutMix'in katkısını ayırır, ızgara
   hizalamasının etkisini sınar ve yayımlanmış iki protokolü modellerimize
   eşler.
5. Eğitim kodunu ve değerlendirme düzeneğini (evaluation harness)
   yayımlıyoruz; optimize edilmiş yamaları ve eğitilmiş ağırlıkları
   yayımlamıyoruz (Bölüm [@sec:ethics]).

İddialar, CIFAR ölçeğindeki iki somut modelle sınırlıdır (Bölüm
[@sec:limitations]). Ana soruyu Bai ve ark. ImageNet'te zaten sordu;
çalışmamız onun yerine geçmez, daha küçük ölçekte kontrollü ve çok seed'li
bir tamamlayıcıdır. <!-- C01, C02, C05, C24 -->

## 2 İlgili Çalışmalar {#sec:related}

**Adversarial yamalar altında ViT ve CNN.** Bizim çalışmamıza en yakın dört
çalışma var. Bai ve ark., ResNet-50 ile DeiT-S'yi ImageNet'te eşit epoch'lu,
kısmen birleştirilmiş bir düzende ve kara kutu bir doku yaması saldırısıyla
karşılaştırdı [@bai2021transformers]. <!-- C01, C03, C24 --> Gu ve ark.,
DeiT ayarlarıyla eğitilmiş ResNet/DeiT çiftleri kurdu ve yama piksellerini
değiştiren, çok adımlı, çapraz entropili (cross-entropy) bir beyaz kutu
saldırısı kullandı [@gu2022vitpatch]. <!-- C07, C10 --> Yamaları varsayılan
olarak DeiT'in girdi yamalarına hizalıydı; hizasız bir yerleşim DeiT'in
kandırma oranını (fooling rate) düşürdü, ama DeiT yine ResNet'ten daha
kırılgan kaldı. <!-- C09 --> Bir ekte, eğitim ayarlarının (ağırlık
standardizasyonu, grup normalizasyonu) bir CIFAR-10 ResNet-18'inin kandırma
oranını belirgin biçimde değiştirdiğini gösteriyorlar. <!-- C29 --> Fu ve
ark., ViT girdi yamalarını bütün olarak bozan, dolayısıyla yapı gereği token
ızgarasına hizalı olan Patch-Fool saldırısını önerdi ve resmî önceden
eğitilmiş modelleri karşılaştırdı [@fu2022patchfool]. <!-- C11, C21 --> Yama
başına bozulma yoğunluğunun ve gücünün sıralamayı etkilediğini öne
sürüyorlar (özet düzeyinde bir ifade). <!-- C12 --> Croce ve Hein, önceki ViT
değerlendirmelerinin çoğunlukla hizalı yamalar kullandığını belirtti, hizalı
ve hizasız konumları karşılaştırdı ve marj kaybı (margin loss) üzerinde
açgözlü bir APGD saldırısı kullandı [@croce2022interplay]. <!-- C13, C20 -->
Bu saldırıyla doğal eğitilmiş DeiT-S iki yerleşimde de sıfır dayanıklı
doğruluğa (robust accuracy) indi. <!-- C28 --> Değerlendirdikleri adversarial
eğitimli modeller (Bai ve ark.'nın yayımladığı modeller) arasında en
dayanıklısı DeiT-S'ydi; bu iki model adversarial eğitim adımını paylaşıyor,
temel tarifi paylaşmıyor. <!-- C25, C26, C27 --> Ölçüler de farklı: Gu ve
ark. iki modelin de doğru sınıfladığı görüntülerde kandırma oranını, Bai ve
ark. ile Fu ve ark. ise dayanıklı doğruluğu raporluyor. <!-- C37 --> Başka
çalışmalar ViT'e özgü yama saldırılarını inceliyor: Shao, önceki ViT yama
saldırılarının girdi yamalarıyla hizalanmayı varsaydığını belirtiyor ve
konumdan bağımsız bir yama üreticisi öneriyor (yalnızca özet)
[@shao2023gpatch]. <!-- C33 --> Soniya ve ark., CIFAR-10 dahil birkaç veri
kümesinde ViT'lere karşı tek ve çoklu yama saldırılarını inceliyor; özetleri
tarif kontrolünden söz etmiyor (tam metne erişemedik)
[@soniya2024vitpatch]. <!-- C34 --> Daha önceki yama saldırılarından biri
LaVAN'dır [@karmon2018lavan]. <!-- VERIFY: yalnızca konu anılıyor; iddia-destek satırı yok -->

**Tarifi veya eğitimi kontrol eden dayanıklılık karşılaştırmaları.**
RobustART, ImageNet'te birçok mimariyi ve eğitim tekniğini l_p adversarial,
doğal ve sistem gürültüsüne karşı ölçüyor; yama saldırısı içermiyor
[@tang2021robustart]. <!-- C16 --> Her eğitim tekniğini diğer ayarlar sabitken
açıp kapatıyor ve hizalanmış ayarlarda dönüştürücüleri l_p gürültüsüne karşı
CNN'lerden daha dayanıklı buluyor. <!-- C30 --> Yani mimari × eğitim tekniği
tasarımı genel olarak yeni değil; bildiğimiz kadarıyla dört hücrenin hepsiyle
adversarial yamalara uygulanmadı. Pinto ve ark., ViT/Swin ile BiT/ConvNeXt'i
tariflerini değiştirmeden karşılaştırıyor ve dağılım dışı (out-of-distribution)
tespit, kalibrasyon ve yanlılıklara odaklanıyor; yama saldırısı yok
[@pinto2022impartial]. <!-- C15 --> Tian ve ark., hangi ViT tasarımlarının ve
artırmaların yaygın bozulmalara (common corruptions) karşı dayanıklılığı
artırdığını inceliyor (yalnızca özet) [@tian2024vitdesign]. <!-- C35 --> 2025
tarihli bir konferans makalesi, Bai ve ark.'nın kontrollü eğitim çerçevesini
sorgu sınırlı kara kutu saldırılara uyguluyor (yalnızca özet) [VERIFY-CITE:
C36 — henüz BibTeX anahtarı yok]. <!-- C36 -->

**Doğal yamalar ve örtme (occlusion).** Lee ve ark., ConvNeXt ve Swin'i
Patch Mixing ile ve onsuz eğitiyor; bu artırma ConvNeXt'e Swin'e benzer bir
yama seçiciliği kazandırıyor ve örtme dayanıklılığını CNN'lerde artırıyor,
ViT'lerde belirgin artırmıyor [@lee2023patchmixing]. <!-- C17, C18 -->
Değerlendirmeleri sabit ızgaralarda doğal yama değiştirmeye dayanıyor;
adversarial optimizasyon yok. <!-- C22 --> Gu ve ark., doğal olarak bozulmuş
yamalara karşı DeiT'i ResNet'ten daha dayanıklı buluyor. <!-- C06 --> Bizim
doğal örtme kontrolümüz keşifseldir (exploratory; Bölüm
[@sec:method-controls]).

**ViT'lerin genel adversarial dayanıklılığı ve saldırı değerlendirmesi.**
Birçok çalışma ViT'lerin ve CNN'lerin l_p dayanıklılığını karşılaştırıyor
[@mahmood2021vitadv; @bhojanapalli2021understanding; @naseer2021intriguing;
@paul2022robustlearners; @benz2021mixer]. <!-- VERIFY: yalnızca konu
anılıyor; iddia-destek satırları bekliyor; bulgu atfedilmez --> Shao ve
ark.'nın CIFAR-10 ViT'leri sıfırdan eğitilmedi, ImageNet'ten ince ayarla
elde edildi [VERIFY-CITE: shao2022vitadv — API kontrolünde NOT FOUND].
<!-- C31 --> Saldırımız işaret gradyanlı (signed gradient) izdüşümlü gradyan
yükselişini [@madry2018pgd] izler ve bir logit marj kaybı ekler
[@carlini2017cw]. Zayıf veya maskelenmiş gradyanlar savunmaları olduğundan
güçlü gösterebilir [@athalye2018obfuscated]; <!-- VERIFY: bu atıf için
iddia-destek satırı gerekli --> ViT'ler için Jain ve Dutta, dikkat
(attention) softmax'ındaki kayan nokta altına taşmasının (underflow) gradyan
maskeleme (gradient masking) gibi davranabileceğini öne sürüyor (yalnızca
özet) [@jain2024aas]. <!-- C32 --> Bu kaygılar float32 saldırımızın ve
geçerlilik kapılarımızın gerekçesidir (Bölüm [@sec:method-gates]).

[PENDING: Faz 4 başında yinelenen literatür taraması (öncelik kaybı / scoop
kontrolü; docs/search_log.md); gerekirse bu bölüm ve yenilik ifadesi
güncellenir.]

## 3 Yöntem {#sec:method}

### 3.1 Faktöriyel tasarım {#sec:method-design}

Hücreler Tablo [@tab:cells]'de. Doğrulayıcı hücreler 2 × 2 bir tasarım
oluşturur. İki ikincil hücre, tarif B'de CutMix'in yerine mixup kullanır
(B-mix). Bir keşifsel hücre, ViT'i tarif A ile iki kat epoch boyunca eğitir.

Tablo {#tab:cells}: Tasarımın hücreleri.
<!-- src: docs/preregistration.tr.md §2.1; configs/budget_lock.json (S) -->

| Hücre | Mimari | Tarif | Rol | Seed sayısı |
|---|---|---|---|---|
| R-A | ResNet-18 (CIFAR varyantı) | A | doğrulayıcı | {{budget_lock.S.R-A}} |
| R-B | ResNet-18 | B | doğrulayıcı | {{budget_lock.S.R-B}} |
| V-A | küçük ViT | A | doğrulayıcı | {{budget_lock.S.V-A}} |
| V-B | küçük ViT | B | doğrulayıcı | {{budget_lock.S.V-B}} |
| R-Bm | ResNet-18 | B-mix | ikincil (H4) | {{budget_lock.S.R-Bm}} |
| V-Bm | küçük ViT | B-mix | ikincil (H4) | {{budget_lock.S.V-Bm}} |
| V-A-long | küçük ViT | A, 2E epoch | keşifsel | {{budget_lock.S.V-A-long}} |

[PENDING: Şekil {#fig:design} — 2 × 2 tasarımın ve karşıtlıkların şeması;
betikle --lang {en,tr} ile üretilir.]

### 3.2 Mimariler {#sec:method-arch}

CNN, ResNet-18'in [@he2016resnet] yaygın CIFAR varyantıdır: adımı 1 olan
3 × 3 giriş evrişimi, max pooling yok, 64, 128, 256 ve 512 kanallı dört
aşama (aşama 2–4'te adım 2). Toplam aşağı örnekleme katsayısı 8'dir. Bu
uyarlama yaygın uygulamadır; belirli bir makaleye atfetmiyoruz.

ViT [@dosovitskiy2021vit], 4 × 4 piksellik yamalar (8 × 8 token ızgarası)
ve bir sınıf token'ı, öğrenilen konum gömmeleri, ön normalizasyonlu
(pre-norm) bloklar, GELU, 4 MLP oranı, baş başına 64 boyut kullanır ve
dropout içermez. Derinliği ve genişliği Faz 0'da yalnızca parametre
sayısına bakan bir kuralla seçildi: derinlik ∈ {6, 7, 8, 9, 10, 12} ×
genişlik ∈ {256, 320, 384} içinden, ResNet-18'in parametre sayısına en yakın
ve ±%15 içinde kalan yapılandırma; eşitlikte daha sığ olan.
<!-- src: docs/preregistration.tr.md §2.2 --> Kural derinlik 9 ve genişlik
320'yi seçti. <!-- src: configs/models.json --> Parametre sayıları:
ResNet-18 {{phase0.arch_selection.resnet18_params}}, ViT
{{phase0.arch_selection.vit_selected_params}}; FLOPs {{phase0.flops}}
[PENDING: ekte FLOPs tablosu].

### 3.3 Eğitim tarifleri {#sec:method-recipes}

Tarifler mimariden bağımsız, sabit paketlerdir; tek istisna öğrenme oranı
(learning rate, LR) ızgarasıdır (Bölüm [@sec:method-lr]). Tarif B'nin
hiperparametreleri DeiT'in varsayılan tarifinden alınmıştır
[@touvron2021deit]. <!-- C38 --> Tablo [@tab:recipes]'de yazılı olmayan
uygulama ayrıntıları (ör. hangi parametrelerin weight decay dışında
tutulduğu, kırpma/çevirme ile RandAugment'in sırası ve ViT ağırlık
başlatması), ilk eğitim koşusundan önce eğitim kodu commit'lenerek
donduruldu; commit hash'i `results/code_freeze_phase1_training.json`
dosyasında.

Tablo {#tab:recipes}: Eğitim tarifleri. <!-- src: docs/preregistration.tr.md §2.3 -->

| Bileşen | Tarif A (CNN tarzı) | Tarif B (ViT tarzı) | B-mix |
|---|---|---|---|
| Optimizer | SGD, momentum 0,9 [@polyak1964momentum; VERIFY-CITE: sutskever2013momentum — API kontrolünde NOT FOUND, DBLP kaydıyla elle doğrulandı] | AdamW (β = 0,9/0,999) [VERIFY-CITE: loshchilov2019adamw — MISMATCH (arXiv 2017 / ICLR 2019), venue elle doğrulandı] | = B |
| Temel LR | 0,1 | 5 × 10⁻⁴ (DeiT ölçekleme kuralı, 0,0005 × 512/512) <!-- C38 --> | = B |
| Batch boyutu | 128 | 512 | = B |
| LR planı | cosine [@loshchilov2017sgdr], warmup yok | 5 epoch doğrusal warmup [@goyal2017warmup] + cosine <!-- C38 --> | = B |
| Weight decay | 5 × 10⁻⁴ | 0,05 <!-- C38 --> | = B |
| Temel artırma | rastgele kırpma (32, 4 piksel sıfır dolgu) + yatay çevirme | aynısı + RandAugment [@cubuk2020randaugment] | = B |
| Karıştırma | yok | batch başına: 0,5 olasılıkla mixup [@zhang2018mixup] (α = 0,8), aksi halde CutMix [@yun2019cutmix] (α = 1,0) | her batch mixup (α = 0,8); CutMix yok |
| Label smoothing | yok | 0,1 [@szegedy2016labelsmoothing] <!-- C38 --> | = B |
| Stochastic depth, random erasing, repeated aug. | yok | yok | yok |
| Epoch | E | E | E |

Tüm doğrulayıcı ve ikincil hücrelerde E = {{budget_lock.E}}; V-A-long 2E
kullanır. <!-- src: configs/budget_lock.json -->

Notlar. (i) RandAugment: DeiT tablosu "9/0.5" yazıyor; bunu büyüklük 9 ve
büyüklük standart sapması 0,5 olarak okuyoruz. Bu okuma bizimdir.
<!-- C38 --> torchvision RandAugment işlem kümesini, görüntü başına iki
işlem ve 11 büyüklük aralığıyla kullanıyoruz; her görüntü için büyüklük
N(9; 0,5²) dağılımından çekilir, [0, 10] aralığına kırpılır ve
yuvarlanır. torchvision ve timm işlem kümeleri birebir aynı değildir; bu
yüzden DeiT tarifini birebir kopyaladığımızı iddia etmiyoruz. (ii) DeiT
tablosu mixup ve CutMix değerlerini olasılık diye etiketliyor; bunları Beta
dağılımı parametresi olarak okumak bizim yorumumuzdur; 0,5 geçiş olasılığı
bizim seçimimizdir. <!-- C38 --> (iii) B-mix, her CutMix batch'ini bir mixup
batch'iyle değiştirir; böylece karıştırılan batch oranı (%100) B ile
aynıdır. Bu, CutMix'e özgü etkiyi toplam karıştırma miktarından ayırır.
(iv) Eşit epoch'ta tarif B, büyük batch'i nedeniyle tarif A'dan yaklaşık
dört kat az optimizer adımı atar; bu, tarif paketinin parçasıdır (Bölüm
[@sec:limitations]). (v) Tarif B için gradyan biriktirme (gradient
accumulation): {{budget_lock.micro_batch_recipe_B}} [PENDING: mikro-batch
kullanılıp kullanılmadığı yazılacak; kullanıldıysa karıştırma çekimi etkin
batch başına bir kez yapılır]. (vi) Tüm hücreler aynı karma hassasiyetle
(mixed precision; float16 autocast ve gradyan ölçekleyici) eğitilir; tüm
saldırılar float32'de koşar (Bölüm [@sec:method-attack]).

### 3.4 Öğrenme oranı seçimi {#sec:method-lr}

Her doğrulayıcı ve ikincil hücre LR'sini, tarifinin temel LR'sinin
{0,5×, 1×, 2×} katları arasından, yalnızca temiz doğrulama doğruluğuyla ve
hiçbir saldırı koşulmadan önce seçer. <!-- src: docs/preregistration.tr.md §2.4 -->
Pilotlar seed 1 ile ve aynı plan şeklinde, ⌊E/4⌋ epoch'luk kısaltılmış bir
planla koşar (tarif B pilotlarında warmup 2 epoch). Ölçüt, val-clean
bölünmesinde (3.500 görüntü) son epoch doğruluğudur. En iyi LR, 1×'ten en
fazla 0,5 puan iyiyse 1× seçilir. En iyi LR ızgaranın kenarındaysa ve 1×'ten
0,5 puandan fazla iyiyse bir nokta daha (0,25× veya 4×) denenir; en fazla
bir uzatma yapılır. Ek eşitlik ve başarısızlık kuralları sapma günlüğünde
(DV9, DV16c, DV17). V-A-long, V-A için seçilen LR'yi kullanır. Seçilen
katsayılar: {{lr_selection.cells.*.selected}} [RESULT: ekte tablo]. Kural
bazı hücrelerde uzatma noktasında durdu; bu Bölüm [@sec:limitations]'da
tartışılıyor.

### 3.5 Veri ve bölünmeler {#sec:method-data}

CIFAR-10 kullanıyoruz [VERIFY-CITE: krizhevsky2009cifar]. Bölünme tüm
seed'lerde aynıdır (üreteç tohumu 0): 45.000 eğitim görüntüsü ve sınıf
dengeli (class-stratified) 5.000 görüntülük ayrılmış bir havuz. Havuz üç
parçaya bölünür: val-clean (3.500; temiz doğruluk, LR seçimi, checkpoint
eşleme), attack-val (1.000; saldırı kalibrasyonu, yapılandırma seçimi,
kapılar, seed varyansı tahmini) ve occluder-pool (500; doğal örtücülerin
kaynağı). <!-- src: docs/preregistration.tr.md §2.5; configs/split_indices.json -->
Test değerlendirme alt kümesi (evaluation subset) sınıf başına 200, toplam
2.000 test görüntüsü içerir; Faz 0'da ayrı bir üreteç tohumuyla bir kez
çekildi ve SHA256'sı commit'lendi.
<!-- src: configs/test_subset_indices.json --> Test görüntüleri yalnızca
Faz 4'te, açık bir bayrak isteyen ve her erişimi kaydeden tek bir
fonksiyonla okunur. Birim testleri, eğitim ve seçim kodunun test
indekslerine erişmediğini denetler. Bir açıklama: bu kural tam olarak
uygulanmadan önce bir birim testi test etiketlerini (görüntüleri değil) en
az dört kez okudu; etiketler kullanılmadı ve saklanmadı (DV15).

### 3.6 Seed'ler, checkpoint'ler ve dışlama kuralları {#sec:method-seeds}

Bir seed; model başlatmayı, veri sırasını ve artırma rastgeleliğini
belirler. Seed'ler SHA256("seed|{hücre}|{i}") özetinin ilk dört baytından
türetilir ve eğitimden önce commit'lendi (DV10). Tüm eğitimler tek bir veri
yükleyici süreciyle ve tohumlu üreteçlerle koşar. Her hücrenin Faz 1'de
seçilen LR ile eğitilen seed 1 modeli, final kümenin ilk üyesidir; V-A'da
seed varyansını tahmin etmek için seed 2 ve 3 de Faz 1'de eğitildi.
Checkpoint'ler ⌊E/4⌋, ⌊E/2⌋, ⌊3E/4⌋ ve E epoch'larında kaydedilir; ana
analizler yalnızca son epoch'u kullanır (erken durdurma / early stopping
yok); ara checkpoint'ler yalnızca temiz doğruluk duyarlılık analizi S1
içindir (Bölüm [@sec:stats-confound]). Herhangi bir optimizer adımında
eğitim kaybı sonlu değilse veya son epoch val-clean doğruluğu %40'ın
altındaysa koşu dışlanır ve önceden belirlenmiş bir sonraki seed ile
değiştirilir (hücre başına en fazla iki değiştirme). Bu karar yalnızca
doğrulama verisini kullanır. <!-- src: docs/preregistration.tr.md §2.6, §2.7, §7 -->

**Belirlenimcilik kapısı (determinism gate).** Ana eğitimden önce R-A ve
V-B'nin 1× LR pilotları aynı seed ile yeniden koşuldu. Önceden belirlenen
tolerans, son epoch val-clean farkının en fazla 0,1 puan olmasıydı
(başarısızlıkta belirlenimci moda geçiş). Sonuç:
{{determinism_gate.status}}, mod {{determinism_gate.mode}} [RESULT:
ölçülen fark ve ağırlıkların L∞ farkı raporlanacak].

### 3.7 Tehdit modeli {#sec:method-threat}

Tehdit modeli (threat model) dijital, beyaz kutu ve hedefsizdir
(untargeted). Saldırgan s × s'lik bir karenin bütün piksellerini [0, 1]
aralığında istediği değerlerle değiştirir [@brown2017patch]. Girdi
normalizasyonu modelin parçasıdır. Konumu saldırgan seçmez: her görüntüye
tohumlu rastgele bir konum atanır ve bu konum bütün modellerde aynıdır
(worst-of-k analizi hariç). Fiziksel dünya (yazdırma, dönüşümlere
dayanıklılık) kapsam dışıdır.

### 3.8 Saldırı optimizasyonu {#sec:method-attack}

Modeller değerlendirme modunda (batch-norm koşu istatistikleriyle)
saldırıya uğrar; gradyan yalnızca girdiye göre alınır; hesap float32'dir,
karma hassasiyet ve TF32 kapalıdır (DV4). İki kayıp ayrı ayrı maksimize
edilir: çapraz entropi ve logit marjı max_{j≠y} z_j − z_y [@carlini2017cw].
float32 seçimi, ViT dikkatindeki softmax altına taşmasının gradyanları
maskeleme riskine karşıdır (özet düzeyinde destek). <!-- C32 --> Her yeniden
başlatma (restart) yamayı U[0, 1]'den başlatır. Başlangıçlar ortak rastgele
sayılardır (common random numbers): restart r'nin tohumu (görüntü, boyut,
yerleşim, kayıp, r) üzerinden türetilir; böylece aynı restart her
kalibrasyon adımında, her kapıda ve her hücrede aynı başlangıcı kullanır ve
restart kümeleri iç içedir. Güncelleme işaret gradyanı adımıdır:
p ← clip(p + α · sign(∇_p L), 0, 1) [@madry2018pgd]; ilk ⌈K/2⌉ adımda
adım boyu (step size) α, sonrasında α/2'dir.

Bir görüntü, herhangi bir (kayıp, restart) çalıştırmasının herhangi bir
yinelemesinde (iterate) yanlış sınıflanırsa başarıyla saldırıya uğramış
sayılır. Yalnızca modelin saldırıdan önce doğru sınıfladığı görüntülere
saldırılır; aynı kayıpla daha önceki bir restart'ta kırılmış görüntüler için
sonraki restart koşulmaz (DV13 i–ii). Faz 2'de her çalıştırma K adımın
sonuna kadar sürer; Faz 4'te bir görüntü başarıya ulaşınca o çalıştırmada
bırakılır (DV13 iii). Bu verimlilik kuralları kesin aritmetikte başarı
bayraklarını değiştirmez (CPU'da birim testi); GPU'da batch bileşimi kayan
nokta yolunu değiştirdiği için tek tek görüntülerde küçük farklar olabilir.
Sonlu olmayan bir gradyan, farklı bir restart tohumuyla bir yeniden denemeyi
tetikler; ikinci hata Faz 2'de bir kapı başarısızlığıdır, Faz 4'te ise
başarılı saldırı sayılır; böylece sayısal sorunlar hiçbir modeli dayanıklı
göstermez.

### 3.9 Yapılandırmalar ve konumlar {#sec:method-configs}

Yama boyutları s ∈ {4, 8, 12} pikseldir. *Hizalı* (aligned) bir yamanın sol
üst köşesi 4 piksellik ViT token ızgarası üzerindedir; *kaydırılmış*
(offset) bir yama, hizalı bir köşeden (+2, +2) piksel kaydırılır. Hizalı ve
kaydırılmış yamalar eşleştirilmiş bir tasarım kullanır: her görüntü için iki
yerleşime de uyan bir hizalı köşe çekilir; kaydırılmış yama bunun iki piksel
aşağısına ve sağına konur. 12 boyutu yalnızca hizalı kullanılır. Böylece beş
yapılandırma elde edilir: s4a, s4o, s8a, s8o ve s12a.
<!-- src: docs/preregistration.tr.md §4.3 --> Köşeler, izin verilen köşeler
arasından, bir SHA256 özetinden türetilen görüntü başına tohumla tekdüze
çekilir; Python'un tuzlu `hash()` fonksiyonu kullanılmaz. ResNet-18 için
"hizalı" ViT ızgarasına göredir; ResNet 8 kat aşağı örneklediği için bu ızgara
CNN için nötr değildir (Bölüm [@sec:limitations]).

[PENDING: Şekil {#fig:configs} — beş yapılandırmanın boş bir 32 × 32 tuval
üzerinde gösterimi (optimize edilmiş yama içeriği gösterilmez).]

### 3.10 Saldırı kalibrasyonu ve yapılandırma seçimi {#sec:method-calibration}

Kalibrasyon attack-val'i ve altı doğrulayıcı/ikincil hücrenin seed 1
modellerini (30 hücre–yapılandırma çifti) kullanır; her zaman beş
yapılandırmanın hepsi, iki kayıp ve görüntü başına en güçlü sonuç alınır.
Sıra: adım boyu → K → R. <!-- src: docs/preregistration.tr.md §4.4 -->

1. Adım boyu: K₀ = 200 ve R = 1 ile α ∈ {0,05; 0,1; 0,2}; 30 çiftin
   ortalama ASR'sini en yüksek yapan α seçilir (eşitlikte küçük α).
2. Adım sayısı: bu α ve R = 1 ile K ∈ {100, 200, 400, 800, 1000}; bir
   sonraki K'ye geçişte 30 çiftin hepsindeki en büyük ASR artışının 0,5
   puanın altında kaldığı ilk K seçilir (yoksa K = 1000).
3. Yeniden başlatma: bu α ve K ile R ∈ {1, 3, 5, 10}, aynı kuralla (yoksa
   R = 10).

Birincil yapılandırma c* (H1–H4), altı hücrenin her birinde attack-val
ASR'sinin [10, 90] aralığında olduğu, {4, 8, 12} içindeki en büyük hizalı
boyuttur. Hiçbiri uymazsa aralık dışında en az hücre bırakan boyut seçilir
(eşitlikte ortalama ASR'si 50'ye en yakın, sonra büyük boyut; DV17).
Hizalama yapılandırması c₄ (H5), altı hücrenin hepsinde hem hizalı hem
kaydırılmış ASR'sinin [10, 90] aralığında olduğu {4, 8} içindeki en küçük
boyuttur (yoksa 4). <!-- src: docs/preregistration.tr.md §4.5 --> Seçilen
değerler: α = {{attack_calibration.alpha}}, K = {{attack_calibration.K}},
R = {{attack_calibration.R}}, c* = {{attack_calibration.c_star}}, c₄ =
{{attack_calibration.c_4}} [RESULT]. Seçim, sonradan (test görüntülerinde)
değerlendirilecek modellerle yapılır; bu modelleri dışarıda bırakan bir
duyarlılık analizi raporluyoruz (Bölüm [@sec:stats-sensitivity]).

### 3.11 Geçerlilik kapıları {#sec:method-gates}

Hiçbir test görüntüsü okunmadan önce, kalibre edilmiş saldırının attack-val
üzerinde ve seed 1 modelleriyle altı kapıyı (gate) geçmesi gerekir.
<!-- src: docs/preregistration.tr.md §9 -->

Tablo {#tab:gates}: Ön kayıtlı saldırı geçerlilik kapıları.

| Kapı | Kontrol | Başarısız olur, eğer |
|---|---|---|
| G1 (boyut) | ASR yama boyutuyla artar (hizalı) | herhangi bir hücrede ASR(4) > ASR(8) + 1 veya ASR(8) > ASR(12) + 1 |
| G2 (adım) | ASR adım sayısı arttıkça düşmez | herhangi bir ardışık çift ve hücre–yapılandırma çiftinde ASR(K_{i+1}) < ASR(K_i) − max(0,5; 2·SE) (eşleştirilmiş görüntü bootstrap'ıyla SE, B = 2.000) |
| G3 (restart) | R'yi iki katına çıkarmak az şey ekler | herhangi bir çiftte 2R'deki ASR artışı ≥ 1,0 puan |
| G4 (gürültü) | optimizasyon rastgele gürültüyü geçer | herhangi bir çiftte optimize ASR ≤ gürültü ASR'si veya herhangi bir hücrede c*'deki optimize ASR gürültü ASR'sini 5 puandan az geçiyor |
| G5 (gradyansız) | gradyan maskeleme işareti yok | herhangi bir hücrede rastgele arama (görüntü başına 1.000 sorgu, 200 görüntü) PGD'yi 1 puandan fazla geçiyor |
| G6 (yönsel tutarlılık) | literatürdeki yönler modellerimizde tutar | Gu tarzı kandırma oranında V-B ≤ R-B veya Bai tarzı dayanıklı doğrulukta V-B ≤ R-A |
| Saldırı hataları | sayısal sorunlar | yeniden denemeden sonra herhangi bir sonlu olmayan gradyan |

Restart'lar iç içe ve başlangıçlar ortak olduğu için G2 ve G3 büyük ölçüde
kalibrasyon kurallarından türer; bu yüzden onları bağımsız bir yakınsama
kanıtı olarak sunmuyoruz (DV2). Asıl kontroller K ve R kuralları, G4'ün 5
puan koşulu ve G5'tir. G6 tek seed ile ve toleranssız yapılır; değerler
birbirine yakınsa gürültü sonucu çevirebilir. Bir kapı başarısız olursa
sabit bir hata kontrol listesi (bug checklist) uygulanır; saldırı kodu
yalnızca bulunan bir hata için değiştirilir, değişiklik kaydedilir ve
etkilenen adımlar yeniden koşulur. Hata bulunmazsa çalışma saldırı
değiştirilmeden sürer ve başarısızlık raporlanır (DV1, DV6). Sonuç:
[RESULT: Tablo {#tab:gate-results}].

### 3.12 Literatüre eşlenmiş protokoller ve kontroller {#sec:method-controls}

**Gu tarzı protokol.** Tek bir hizalı 4 × 4 yama (ViT'imizin bir token'ı;
bunun 16 × 16'lık bir DeiT token'ına karşılık geldiği bizim varsayımımız).
Ayrı saldırı koşulmaz: s4a koşuları yeniden kullanılır ve ölçü,
karşılaştırılan iki hücredeki bütün modellerin doğru sınıfladığı
görüntülerdeki kandırma oranıdır. <!-- C37 --> Karşılaştırmalar: V-B ile
R-B ve V-B ile R-A.

**Bai tarzı protokol.** Dört ayrık 5 × 5 yama (100 piksel, görüntünün
yaklaşık %9,8'i); Bai ve ark.'nın "dört yama, alanın en fazla %10'u"
bütçesine eşlenir. <!-- C03 --> Konumlar sırayla çekilir ve çakışan adaylar
reddedilir; dört yama aynı saldırıyla birlikte optimize edilir; ölçü, 2.000
görüntünün hepsinde dayanıklı doğruluktur. Karşılaştırmalar: V-B ile R-A,
R-B ile R-A, V-B ile R-B. İki protokol de replikasyon değildir: TPA kara
kutu bir saldırıdır, bizimki beyaz kutudur. <!-- C03 -->

**Rastgele gürültü kontrolü.** Beş yapılandırmanın hepsinde saldırı
konumlarında U[0, 1] yamalar; görüntü başına 2R bağımsız çekiliş; herhangi
bir çekiliş yanlış sınıflamaya yol açarsa başarı. G4'te kullanılır ve ikincil
olarak raporlanır.

**Doğal örtme (keşifsel).** Farklı sınıftan bir occluder-pool görüntüsünden
alınan s × s'lik bir kırpıntı, aynı konumlarda.

**En kötü k konum (worst-of-k locations; ikincil).** c*'de görüntü başına
yerine koymadan çekilen k = 4 tohumlu hizalı konum; herhangi bir konumda
başarı yeterlidir.

### 3.13 Ölçüler {#sec:method-measures}

Birincil ölçü, model m'nin c yapılandırmasındaki saldırı başarı oranıdır
(attack success rate, ASR): 2.000 görüntülük test alt kümesinde, başlangıçta
doğru sınıflanan görüntülerden saldırıdan sonra yanlış sınıflananların
oranı, yüzde puan olarak. Pozitif ASR farkı *daha kırılgan* demektir. İkincil
ölçüler dayanıklı doğruluk (RA; saldırıdan sonra doğru / 2.000) ve temiz
doğruluktur. ASR ve RA zıt yön gösterirse doğrulayıcı karar ASR'ye göre
verilir ve çelişki tartışılır.

## 4 İstatistiksel Analiz {#sec:stats}

### 4.1 Karşıtlıklar ve hipotezler {#sec:stats-hyp}

Ȳ_c, c hücresinin seed'leri üzerinden ortalama ASR'si olsun. Karşıtlıklar
(contrasts):

- Δ_arch = ½[(V-A − R-A) + (V-B − R-B)] (mimari ana etkisi),
- Δ_rec = ½[(R-B − R-A) + (V-B − V-A)] (tarif ana etkisi),
- Δ_int = (V-B − R-B) − (V-A − R-A) (etkileşim),
- Δ_cm = ½[(R-Bm − R-B) + (V-Bm − V-B)] (CutMix'e özgü, ikincil),
- Δ_align = ½ Σ_{r∈{A,B}} [(V-r^hizalı − V-r^kaydırılmış) − (R-r^hizalı − R-r^kaydırılmış)] (hizalama, ikincil).

Tablo {#tab:hypotheses}: Ön kayıtlı hipotezler. <!-- src: docs/preregistration.tr.md §3 -->

| H | Soru | Karşıtlık | Öngörü | Yapılandırma | Aile |
|---|---|---|---|---|---|
| H1 | mimari ana etkisi | Δ_arch | yönsüz | c*, hizalı | doğrulayıcı (%98,33 GA) |
| H2 | tarif ana etkisi | Δ_rec | Δ_rec < 0 (tarif B ASR'yi düşürür) | c*, hizalı | doğrulayıcı (%98,33 GA) |
| H3 | mimari × tarif etkileşimi | Δ_int | yönsüz | c*, hizalı | doğrulayıcı (%98,33 GA) |
| H4 | CutMix'e özgü katkı | Δ_cm | Δ_cm > 0 | c*, hizalı | ikincil (%95 GA) |
| H5 | hizalama ViT'te daha etkili | Δ_align | Δ_align > 0 | c₄ | ikincil (%95 GA) |
| H3-logit | H3'ün ölçek duyarlılığı | logit ölçeğinde Δ_int | — | c*, hizalı | ikincil (%98,33 GA) |

H2'nin yönü, Bai ve ark.'nın yalnızca ResNet-50 üzerinde artırma
ekleyerek yaptığı ablasyonu iki mimariye ve tarifin bütününe genelleştirir;
bu bir varsayımdır. <!-- C02, C05 --> Literatür çelişkili olduğu için H1 ve
H3 yönsüzdür. H3-logit için her modelin ASR'si
ℓ_m = logit((k_m + 0,5)/(n_m + 1)) ile dönüştürülür; k_m başarılı saldırı
sayısı, n_m başlangıçta doğru sınıflanan görüntü sayısıdır.

### 4.2 Aralık tahmini {#sec:stats-interval}

θ = Σ_c w_c Ȳ_c karşıtlığı için tahmin θ̂ = Σ_c w_c Ȳ_c'dir. Seed varyansı
V_seed = Σ_c w_c² s_c² / S_c'dir; s_c², c hücresindeki seed'ler arası
örneklem varyansıdır. Görüntü varyansı V_img, θ̂'nın bir görüntü
bootstrap'ı (B = 10.000) altındaki varyansıdır: her tekrarda 2.000
görüntülük tek bir indeks vektörü yerine koyarak çekilir ve bütün modellere
uygulanır; başlangıçta doğru küme yeniden hesaplanır, modeller sabit tutulur.
Aralık θ̂ ± t_{1−α/2, ν} √(V_seed + V_img)'dir; ν, seed bileşeninin
Welch–Satterthwaite serbestlik derecesidir (V_seed = 0 ise
ν = min_c(S_c − 1)). V_img'yi eklemek, s_c²'de zaten bulunan görüntü
gürültüsünü kısmen iki kez sayar; bu aralığı muhafazakâr yapar. Bootstrap
sınıfa göre tabakalandırılmaz; bu da aralığı genişletir. Doğrulayıcı aile
α = 0,05/3 kullanır (%98,33 aralık, Bonferroni); ikincil karşıtlıklar %95
aralık kullanır, H3-logit hariç (%98,33). Aynı yöntem bütün ikincil
karşıtlıklara uygulanır. Analizin rastgelelik tohumu sabittir.
<!-- src: docs/preregistration.tr.md §5.1; configs/analysis.json -->

### 4.3 Karar kuralları {#sec:stats-decision}

En küçük ilgi çekici etki δ = 3 ASR puanıdır. Kurallar sırayla uygulanır;
sağlanan ilk kural etiketi verir. Yönlü hipotezler (H2; ikincil H4, H5)
için: (1) EŞDEĞER, eğer −δ < L ve U < δ; (2) DESTEKLENDİ, eğer GA 0'ı
içermiyor, θ̂ öngörülen tarafta ve |θ̂| ≥ δ; (3) YÖN DESTEKLENDİ, ETKİ KÜÇÜK,
eğer GA 0'ı içermiyor, θ̂ öngörülen tarafta ve |θ̂| < δ; (4) TERS YÖNDE ETKİ,
eğer GA 0'ı içermiyor ve θ̂ öbür tarafta; (5) aksi halde SONUÇSUZ. Yönsüz
hipotezler (H1, H3) için: (1) EŞDEĞER; (2) ETKİ (+/−), eğer GA 0'ı içermiyor
ve |θ̂| ≥ δ; (3) ETKİ VAR, KÜÇÜK, eğer GA 0'ı içermiyor ve |θ̂| < δ; (4)
SONUÇSUZ. |θ̂| ≥ δ koşulu yüzünden, gerçek etki tam δ'ya eşitse
DESTEKLENDİ/ETKİ etiketini alma olasılığı, seed sayısından bağımsız olarak,
en fazla yaklaşık %50'dir.

H3 ETKİ veya ETKİ VAR, KÜÇÜK etiketini alırsa H1 ve H2'nin etiketleri
değişmeden raporlanır ve "etkileşim var" diye işaretlenir; yorum dört basit
etki (simple effects; V-A − R-A, V-B − R-B, R-B − R-A, V-B − V-A) ve %95
GA'ları ile yapılır. H3-logit için yalnızca "GA 0'ı içermiyor (+/−)" veya
"GA 0'ı içeriyor" raporlanır; H3 bir etki gösterip H3-logit göstermezse (veya
ters işaretliyse) etkileşim "ölçeğe bağlı" diye nitelenir; H3'ün etiketi
değişmez.

### 4.4 Duyarlılık ve ikincil raporlama {#sec:stats-sensitivity}

(i) İki aşamalı yüzdelik bootstrap (önce hücre içinde seed'ler, sonra
görüntüler; B = 10.000) duyarlılık analizi (sensitivity analysis) olarak
raporlanır; üç ila beş seed'le fazla dar kalmasını beklediğimiz için birincil
değildir. (ii) H1–H3, kalibrasyonda kullanılan seed 1 modelleri çıkarılarak
(hücre başına S − 1 model) yeniden hesaplanır. (iii) Bir tablo, H1–H3
etiketlerinin δ = 2 ve δ = 5 ile nasıl değişeceğini gösterir. (iv) Bütün
ikincil karşıtlıklar (her yapılandırmada, her kayıpta ve RA için Δ_arch,
Δ_rec, Δ_int; worst-of-k; literatür protokolleri; H4; H5) %95 GA ile ve
betimleyici olarak Holm düzeltmeli (Holm correction) p değerleriyle
raporlanır (DV8). Bu analizlerin hiçbiri doğrulayıcı bir etiketi
değiştirmez.

### 4.5 Temiz doğruluk karıştırıcısı {#sec:stats-confound}

Bir karşıtlığa giren hücrelerin ortalama temiz doğrulukları (test alt
kümesi) arasındaki en büyük ikili fark 3 puanı aşarsa karşıtlık bayraklanır.
Faz 1'de val-clean ile ön bir bayrak hesaplanır (uyarıdır, karar değildir).
<!-- src: docs/preregistration.tr.md §6 --> Bayrak kalkarsa birincil sonuç ve
etiket ön kayıttaki gibi raporlanır ve "temiz doğruluk bayraklı" diye
işaretlenir; iki analiz eklenir. S1 (keşifsel): bayraklanan karşıtlık
ailesinde ortalama val-clean doğruluğu en düşük hücre hedefi belirler; diğer
her hücrenin her seed'i için val-clean doğruluğu hedefe en yakın kayıtlı
checkpoint seçilir (yalnızca doğrulama verisi); kalan doğruluk farkı
raporlanır ve karşıtlık %95 GA ile yeniden hesaplanır. Aile başına okuma
(H1–H3 ailesi: R-A, R-B, V-A, V-B; H4 ailesi: R-B, V-B, R-Bm, V-Bm)
birincildir; genel okuma (hedef = bütün hücrelerin en düşüğü) duyarlılık
analizi olarak raporlanır. Aile başına okuma, Faz 1 doğrulama doğrulukları
görüldükten sonra yazıya geçirildi (DV23). Ara checkpoint'ler cosine
planının ortasından geldiği için S1'de eğitim aşaması ile doğruluk iç
içedir. S2 (ikincil): karşıtlıktaki bütün modellerin doğru sınıfladığı
görüntülerle sınırlandırılmış ASR, %95 GA ile. S1 de S2 de doğrulayıcı bir
etiketi değiştirmez veya veto etmez. Ön bayrak:
{{phase1_summary.clean_accuracy_flag_preliminary}} [RESULT].

### 4.6 Keşifsel: tarif A ile daha uzun ViT eğitimi {#sec:stats-valong}

V-A-long, ViT'i tarif A ile 2E epoch boyunca
({{budget_lock.S.V-A-long}} seed) ve V-A için seçilen LR ile eğitir. Hiçbir
seçimde kullanılmaz; eşit epoch bütçesinin tarif A altındaki ViT'i sınırlayıp
sınırlamadığına işaret etmek için betimleyici olarak raporlanır. [PENDING:
betimleyici karşılaştırmanın tam tanımı, Faz 4'ten önce sabitlenecek.]

### 4.7 Güç {#sec:stats-power}

Bir planlama tablosu (`results/planning/power_table.csv`), tespit
edilebilir etkileri seed standart sapması σ cinsinden verir; görüntü
varyansını içermediği için gerçek tespit edilebilir etkiler daha büyüktür.
Etkileşim, bir ana etkinin yaklaşık yarı kesinliğiyle tahmin edilir; bu
yüzden en düşük güç H3'tedir ve H3 için EŞDEĞER etiketine ancak σ küçükse
ulaşılabilir. σ, Faz 2'de attack-val üzerinde c*'de V-A'nın seed 1–3
modellerinden tahmin edilir; bu tahminin iki serbestlik derecesi vardır, tek
bir hücreden gelir ve hücrelerde eşit σ varsayar (DV11). Tahmin edilen σ:
{{phase2_report.sigma.sd}} [RESULT].

## 5 Deney Düzeni, Ön Kayıt ve Hesaplama {#sec:setup}

**Ön kayıt.** Çalışma tasarımı, hipotezler, karar kuralları, kalibrasyon
kuralları, kapılar ve dışlama kuralları, hiçbir model eğitilmeden önce
donduruldu (git etiketi `prereg-v1`; belgenin SHA256'sı
`docs/deviations.md`'de). Bütçe (E, S ve bir duvar saati tavanı T_max),
Faz 0 sonunda ve ilk eğitim koşusundan önce kilitlendi: E =
{{budget_lock.E}}, S = {{budget_lock.S}}, T_max =
{{budget_lock.T_max_hours}} saat. <!-- src: configs/budget_lock.json -->
Saldırı kodu ilk attack-val koşusundan önce donduruldu ve etiketlendi;
yalnızca eğitim görüntüleriyle geliştirildi ve hata ayıklandı (DV7). Eğitim
ve saldırı dondurmaları yazılım ortamını da kaydeder ve her koşuda
doğrulanır (DV18). Dondurmadan sonraki her sapma veya netleştirme, tarih ve
gerekçesiyle `docs/deviations.md`'ye yazılır (Ek [PENDING]). İki kayıt
analizle değil süreçle ilgilidir: ön kayıtta yazılı bütçe kuralı yazıldığı
gibi uygulanmadı ve maliyeti eğitim değil saldırı değerlendirmesi
belirlediği için E = 200, S = 5 korundu (DV13); ön kayıtta yazarlara verilen
onay adımları, bu projede kullanılan YZ asistanına devredildi ve asistan
önceden yazılmış varsayılan kuralları uyguladı (DV1; bkz. YZ kullanım
beyanı). Fazlar şunlardı: 0 (kurulum ve bütçe), 1 (LR seçimi, seed 1
modelleri, belirlenimcilik kapısı), 2 (attack-val'de saldırı kalibrasyonu ve
kapılar), 3 (kalan seed'ler), 4 (test alt kümesinde değerlendirme). Her faz,
çalışma notlarını görmemiş ayrı bir YZ ajanı örneğinin yaptığı bağımsız ve
salt okunur bir denetimle (audit) bitti (bkz. YZ kullanım beyanı); denetim
raporları `results/logs/` altında birebir saklanır.

**Donanım ve yazılım.** Bütün deneyler tek bir dizüstü GPU'sunda koşar
(NVIDIA GeForce RTX 4050 Laptop, 6 GB). <!-- src: PROGRESS.md (ortam
kontrolü, 2026-11-10) --> Yazılım: Python 3.12, PyTorch 2.15.0,
torchvision 0.29.2, NumPy 2.5.4, CUDA 13.2. <!-- src:
results/code_freeze_phase2_attack.json --> GPU işlerinin bir kısmı, yalnızca
boşta bekleme ekleyen bir görev oranı kısıcısıyla (duty-cycle throttle)
koşturuldu (DV19–21). Bu, tasarım gereği hiçbir hesabı değiştirmez; kısma
altında bit düzeyinde aynılık yalnızca kısmasız koşan belirlenimcilik kapısı
koşularında doğrulandı (DV22).

**Hesaplama.** [RESULT: `results/compute_log.csv` ve
`results/phase1_report.json` dosyalarından faz başına GPU saatleri; duvar
saati (üst sınır) ve kısılmamış süre tahmini ayrı raporlanır (DV22). Faz 0
bütçe tahminleri: merkezi
{{budget_estimate.table.E200_full.central_info_only.total_hours}} saat, üst
sınır {{budget_estimate.table.E200_full.upper.total_hours}} saat.]

## 6 Sonuçlar {#sec:results}

### 6.1 Temiz doğruluk ve eğitim {#sec:results-clean}
[RESULT: Tablo {#tab:clean} — hücre başına temiz doğruluk (test alt kümesi,
ortalama ± seed SS), dışlanan koşular, belirlenimcilik kapısı.]

### 6.2 Saldırı kalibrasyonu ve geçerlilik kapıları {#sec:results-gates}
[RESULT: Tablo {#tab:gate-results}; Şekil {#fig:calibration} — attack-val'de
K'ye ve R'ye göre ASR; seçilen α, K, R, c*, c₄; σ tahmini.]

### 6.3 Doğrulayıcı hipotezler H1–H3 {#sec:results-confirmatory}
[RESULT: Tablo {#tab:confirmatory} — θ̂, %98,33 GA, ν, etiket, temiz
doğruluk bayrağı; Şekil {#fig:cells} — seed düzeyinde noktalarla hücre
ortalamaları.]

### 6.4 İkincil analizler {#sec:results-secondary}
[RESULT: H4, H5, H3-logit; bütün yapılandırmalar; kayıp başına; RA;
worst-of-k; Holm tablosu; δ = 2/5 etiket tablosu; seed 1 modelleri hariç
duyarlılık.]

### 6.5 Literatüre eşlenmiş protokoller {#sec:results-literature}
[RESULT: Gu tarzı kandırma oranları ve Bai tarzı dayanıklı doğruluklar.]

### 6.6 Temiz doğruluk karıştırıcısı {#sec:results-confound}
[RESULT: S1 (aile başına ve genel okumalar, kalan doğruluk farkları) ve S2.]

### 6.7 Keşifsel analizler {#sec:results-exploratory}
[RESULT: V-A-long; doğal örtme; gürültü kontrolü.]

## 7 Tartışma {#sec:discussion}
[PENDING: Faz 4'ten sonra, kanıtın kapsamı içinde yazılır; önceden
hazırlanmış sonuca özel iskeletler bir hikâye seçmek için kullanılmaz.]

## 8 Sınırlılıklar {#sec:limitations}

Aşağıdaki sınırlılıklar sonuçlardan önce biliniyor; sonuca bağlı
sınırlılıklar Faz 4'ten sonra eklenecek.

- **Ölçek ve genellenebilirlik.** Bir CNN ve bir ViT, 32 × 32'lik CIFAR-10
  görüntülerinde sıfırdan eğitildi. Sonuçlar bu iki model hakkındadır;
  ImageNet ölçeğindeki modellere veya iki ailenin başka üyelerine
  taşınmayabilir.
- **Tehdit modeli.** Yalnızca dijital ve beyaz kutu; kara kutu veya fiziksel
  saldırı yok. Konumlar optimize edilmez, rastgeledir (worst-of-k bunu
  yalnızca kısmen ele alır); bu yüzden başarı oranları, konumu da seçen bir
  saldırgan için alt sınırdır.
- **Tarifler.** Tarif A ve B, geniş bir uzayın iki noktasıdır. Tarif B birkaç
  bileşenden oluşan bir pakettir; H2 tek bir bileşene atfedilemez; H4
  yalnızca CutMix'i (mixup'a göre) ayırır. Eşit epoch'ta tarif B, A'dan
  yaklaşık dört kat az optimizer adımı atar ve eşit epoch ViT'i dezavantajlı
  bırakabilir (V-A-long bunu yalnızca kısmen ele alır).
- **Öğrenme oranı ızgarası.** V-A'da pilot doğruluğu LR düştükçe tekdüze
  arttı ve kural izin verilen tek uzatmada (0,25×) durdu; R-B ve R-Bm de
  uzatma kenarında seçildi. Bu yüzden V-A'nın en iyi LR'si büyük olasılıkla
  ızgaramızın altında; V-A ile diğer hücreler arasındaki temiz doğruluk
  farkının, dolayısıyla Δ_arch ve Δ_int'in bir kısmı ayar kaynaklı olabilir.
  <!-- src: results/lr_selection.json; red team madde 19 -->
- **Temiz doğruluk karıştırıcısı.** Ön doğrulama bayrağı iki karşıtlık
  ailesinde de kalkıyor. H1–H3 ailesinde R-B'nin en yakın kayıtlı checkpoint'i
  bile V-A hedefinin çok üstünde kalıyor; bu yüzden S1, H1–H3'ün hiçbirinde
  temiz doğruluk karıştırıcısını ortadan kaldıramaz. S2 ve ASR'nin
  "başlangıçta doğru" tanımı onu azaltır ama tamamen gidermez (ön izleme
  değerleri: {{phase1_report.s1_preview_val_only}}).
  <!-- src: red team madde 20; DV23 -->
- **Izgara nötr değil.** ResNet-18 8 kat aşağı örnekler; bu yüzden 4
  piksellik ViT ızgarası CNN için nötr değildir; Δ_align dikkatle
  yorumlanmalıdır.
- **Seed'ler ve aralıklar.** Hücre başına en fazla beş seed; t tabanlı
  aralık yaklaşıktır ve en düşük güç H3'tedir.
- **Etkileşimin ölçeği.** ASR sınırlı bir orandır; yüzde puandaki bir
  etkileşim ölçeğe bağlı olabilir. H3-logit bunu yalnızca kısmen ele alır.
- **Değerlendirilen modellerle seçim.** α, K, R, c* ve c₄, sonradan test
  görüntülerinde değerlendirilecek seed 1 modelleriyle seçilir (test
  verisiyle değil); bir duyarlılık analizi bu modelleri dışarıda bırakır.
- **Önceki protokollere eşleme.** "Bir token = 4 × 4 piksel" ve "4 × 5 × 5 ≈
  alanın %10'u" bizim eşlemelerimizdir; replikasyon değildir.
- **Literatür taraması.** Semantic Scholar ve DBLP kapsamı eksik kaldı ve
  ilgili iki makalenin tam metni okunamadı.
- **Kesintili koşuların tekrarlanabilirliği.** Faz 1'de çalışma modları
  (kısma, iş parçacığı sayısı, eşzamanlı yük) koşu başına kaydedilmedi;
  varsayılan modda kesintili ve kesintisiz koşuların bit düzeyinde aynılığı
  ancak Faz 3'ten önce denetlenecek (DV22).

## 9 Geniş Etki ve Etik Beyanı {#sec:ethics}
[PENDING: docs/ethics_statement.md'den özetlenecek — savunma amacı;
standart saldırı; dijital, benchmark ölçeğinde tehdit modeli; optimize
edilmiş yamalar, saldırı uygulanmış görüntüler ve eğitilmiş ağırlıklar
yayımlanmaz; değerlendirme düzeneği ve eğitim kodu, tehdit modelini
açıklayan bir başlıkla yayımlanır; lisanslar (docs/licenses.md).]

## 10 Tekrarlanabilirlik Beyanı {#sec:repro}
[PENDING: kod, yapılandırma ve seed yayımı; checkpoint SHA256 hash'leri;
her faz için `results/`'tan bütün tablo ve şekilleri yeniden üreten tek
komutlu `reproduce.md`; beklenen süreler; YZ kullanım beyanı
(docs/ai_use_statement.md).]

## Ek (iskelet) {#sec:appendix}
- A. Tarif ve uygulama ayrıntılarının tamamı; LR pilot sonuçları. [RESULT]
- B. Saldırı kalibrasyon değerleri (ön kayıt Ek B). [RESULT]
- C. Sapma günlüğü (`docs/deviations.md`, çevrilmiş). [PENDING]
- D. İkincil tabloların tamamı. [RESULT]
- E. Model kartları ve veri notu. [PENDING]
- F. Hesaplama raporu. [RESULT]
