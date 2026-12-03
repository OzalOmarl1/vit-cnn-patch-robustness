# Etik Beyanı (Ethics Statement) — TASLAK v0.2

Tarih: 2026-11-10 (Faz B). v0.2: eğitilmiş ağırlıkların yayımlanmaması
(kullanıcı kararı) ve bütçe kuralı ifadesi. Ön kayıtla birlikte
dondurulacak; sonraki değişiklikler tarihli olarak eklenir.

## 1. Çalışmanın amacı
Bu çalışma, görüntü sınıflandırıcılarının adversarial yama saldırılarına
karşı dayanıklılığını **ölçmek** ve dayanıklılık farklarının nedenlerini
(mimari mi, eğitim tarifi mi) **anlamak** için yapılan savunma amaçlı bir
değerlendirmedir. Yeni bir saldırı yöntemi geliştirmek amaç değildir.

## 2. Çift kullanım (dual-use) riski
- Yama saldırıları kötüye kullanılabilir: gerçek dünyada bir nesneye
  yapıştırılan desenler bazı sistemleri yanıltabilir.
- Bizim saldırımız standart bir yöntemdir: yama pikselleri üzerinde PGD
  [madry2018pgd]. Yeni bir yetenek eklemez. Yama yalnızca dijital olarak ve
  32×32 piksellik CIFAR-10 görüntülerinde optimize edilir.
- Görüntü başına optimize edilen yamaların bu küçük modellere ve
  görüntülere özgü olmasını bekliyoruz; bu beklenti bizim modellerimizde
  test edilmedi. Gu ve ark. yamaların görüntüler ve modeller arasında zor
  aktarıldığını bildiriyor [gu2022vitpatch] (C39; ImageNet modelleri için; bizim
  modellerimiz için ayrıca test edilmedi).

## 3. Önlemler
1. **Tehdit modeli dijital ve benchmark ölçeğinde.** Fiziksel dünya yama
   tasarımı, yazdırma rehberi, dönüşüm dayanıklılığı (EOT) veya gerçek
   konuşlu bir sistemi hedefleme YOKTUR.
2. **Yalnızca beyaz kutu.** Sorgu tabanlı (kara kutu) saldırılar bir
   tehdit modeli olarak kapsam dışı bırakıldı. Faz 2'deki gradyansız
   rastgele arama kontrolü yalnızca kendi modellerimizde saldırı gücünü
   sınamak için kullanılan bir doğrulama aracıdır; ayrı bir tehdit modeli
   olarak raporlanmaz. Kara kutu saldırılar Faz A pivot kararıyla
   (2026-11-10) çıkarıldı. Bu tür saldırılar gerçek
   API'lere karşı da çalışabildiği için ayrı bir etik değerlendirme
   gerektirirdi.
3. **Yayımlanmayacaklar:** optimize edilmiş yamalar, yama veri kümeleri,
   saldırı uygulanmış görüntüler ve "kullanıma hazır saldırı kiti".
   `.gitignore` optimize edilmiş yama dosyalarını hariç tutar
   (`artifacts_private/`, `*.patch.pt`).
4. **Yayımlanacaklar:** eğitim kodu, değerlendirme düzeneği (evaluation
   harness), yapılandırmalar, sonuç tabloları (sayısal), model kartları.
   Değerlendirme düzeneği zorunlu olarak bir saldırı uygulaması içerir. Bu
   uygulama literatürde zaten yaygın olan standart bir yöntemdir
   [madry2018pgd, brown2017patch]; bu yüzden ek risk düşüktür. Kod,
   tehdit modelini ve amacını açıklayan bir başlıkla yayımlanır.
5. **Eğitilmiş ağırlıklar YAYIMLANMAZ** (kullanıcı kararı, 2026-11-10;
   talimatla uyumlu: yalnızca değerlendirme düzeneği ve eğitim kodu).
   Tekrarlanabilirlik, eğitim kodu, yapılandırmalar, tohumlar ve
   checkpoint SHA256 hash'leri (`results/checkpoint_hashes.json`) ile
   sağlanır.

## 4. Kim yararlanır?
- Model seçen uygulayıcılar: "ViT doğası gereği daha dayanıklıdır" gibi
  genellemelerin eğitim tarifine ne kadar bağlı olduğunu görür.
- Araştırmacılar: adil karşılaştırma için tarif kontrolünün ve belirsizlik
  raporlamasının önemine dair bir örnek.
- Savunma geliştirenler: hangi eğitim bileşenlerinin (ör. CutMix) yama
  dayanıklılığına katkı verdiğine dair kontrollü kanıt.

## 5. Veri, gizlilik, lisans
- Yalnızca CIFAR-10 kullanılır. Kişisel veri yok, yeni veri toplama yok,
  scraping yok. Lisans ve kullanım koşulları: `docs/licenses.md`.
- CIFAR-10 görüntüleri internetten toplanmış küçük görüntülerdir; içerik
  yanlılıkları olabilir. Bu çalışmanın sonuçları yalnızca bu veri kümesi
  için geçerlidir.

## 6. Hesaplama ve çevre
Tek bir dizüstü GPU kullanılır. Gerçekleşen GPU saatleri kaydedilir ve
makalede raporlanır (`results/compute_log.csv`). Bütçe bir sayı değil,
bir kuraldır: Faz 0 ölçümünden sonra kullanıcı bir duvar saati tavanı onaylar
(ön kayıt Bölüm 8).

## 7. YZ kullanımı ve sorumluluk
YZ araçlarının kullanımı `docs/ai_use_statement.md` dosyasında belgelenir.
İçerikten ve kararlardan proje sahibi sorumludur. Her gönderimden önce
üniversitenin ve hedef venue'nun YZ politikaları kontrol edilmelidir
(hatırlatma `PROGRESS.md` içindedir).

## 8. Yazarlık
Danışman, kurum veya fon bilgisi uydurulmaz. Bunlar yalnızca TODO işaretli
yer tutuculardır.

## 9. Ek (2026-12-03): keşifsel tekrarlar ve yayın kapsamı

- CIFAR-100 (X1) ve SVHN (X8) aynı dijital, beyaz kutu tehdit modeliyle ve aynı önlemlerle kullanıldı. SVHN resmî sayfası yalnızca ticari olmayan kullanım belirtir; bu çalışma ticari değildir. Lisans ve atıf: `docs/licenses.md`.
- **Yayın kararı (X denetimi bulgu 19):** X ve ana çalışmanın görüntü başına saldırı kayıtları (`results/**/raw/**/*.npz`: başarı bayrakları, ilk başarı adımı, en iyi marj, görüntü indeksleri) yama veya konum içermez. Yine de ek v1 X4 yalnızca toplu oranların yayımlanmasına izin verdiği için bu dosyalar **herkese açık yayın paketine konmaz**; yalnızca toplu sonuç JSON'ları, tablolar, değerlendirme düzeneği ve eğitim kodu yayımlanır. Ham kayıtlar özel git deposunda denetim izi olarak kalır ve gerekirse hakemlere istek üzerine verilir.
