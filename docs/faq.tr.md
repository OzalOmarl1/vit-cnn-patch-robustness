# Olası Mülakat / Savunma Soruları (SSS)

Bu belge her fazda büyür. Cevaplar kısa ve dürüst tutulur.

## Faz A — Literatür ve yenilik

**S1. Bu çalışma yeni mi? Bai ve ark. aynı şeyi yapmadı mı?**
Kısmen yaptı. Bai ve ark. ImageNet'te ResNet-50'yi DeiT'in
augmentation'larıyla eğitip kara kutu bir yama saldırısında DeiT'in
avantajının kapandığını gösterdi. Ancak yalnızca bir yönde tarif
değiştirdiler (CNN'e ViT augmentation'ı), tek bir saldırı türü kullandılar
ve ana metinde birden çok eğitim seed'i veya belirsizlik aralığı
raporladıklarını görmedik (anahtar kelime aramasıyla; `claim_support` C19). Gu ve ark. ise iki mimariyi
ViT tarifinde eşleyip beyaz kutu saldırıda ters sonuç buldu. Biz bu
çelişkiyi tam 2x2 tasarım ve aynı saldırılarla test etmeyi öneriyoruz.
"İlk" demiyoruz; "taradığımız literatür içinde bulamadık" diyoruz ve
tarama günlüğümüz açık.

**S2. Literatürü nasıl taradınız? Bir şeyi kaçırmadığınızı nereden
biliyorsunuz?**
Bilemeyiz; bu yüzden yöntemi kayıt altına aldık: sorgular, tarihler,
veri tabanları, eleme kuralları ve her adayın kararı dosyalarda. arXiv ve
OpenAlex tam kullanıldı; Semantic Scholar hız sınırı nedeniyle kısmi
kaldı; DBLP otomatik erişime kapalıydı. Kartopu taraması tohum makalelerin
atıf ağını tarar. Google Scholar ve DBLP'nin elle kontrolü bana (proje sahibine)
bırakıldı; Faz A sonunda henüz yapılmadı. Tarama
Faz 4 ve Faz 6'da tekrarlanacak.

**S3. Neden CIFAR-10? Önceki çalışmalar ImageNet kullanıyor.**
Tek bir dizüstü GPU ile tam 2x2 tasarımı birden çok seed'le yalnızca küçük
ölçekte koşabiliriz. Bu bir takas: ölçeği kaybediyoruz, ama kontrol ve
belirsizlik ölçümü kazanıyoruz. Sonuçların ImageNet'e genellenemeyeceğini
sınırlılık olarak yazıyoruz.

**S4. Atıflarınızın doğru olduğundan nasıl emin oldunuz?**
Her kaynakça girdisi bir script ile başlık, ilk yazar ve yıl üzerinden API
kayıtlarına karşı kontrol edildi. Faz A/B'de yanıt veren kaynaklar arXiv ve Crossref oldu;
OpenAlex bir çalıştırmada yanıt verdi, son çalıştırmalarda ağ hatası verdi (5 denemede yanıt yok); Semantic Scholar hız sınırı nedeniyle atlandı,
DBLP bot doğrulaması nedeniyle erişilemedi. Bu yüzden kontrol kısmidir ve
tam çalıştırma bekliyor. "MATCH" yalnızca bu başlık-yazar-yıl ile bir
kayıt bulunduğunu gösterir; yayın yeri (venue) ayrıca işaretlenir.
Meta verisi bir API'den alınan girdilerde aynı API'deki eşleşme bağımsız
kanıt sayılmaz; rapor bunu ayrı bir sütunda gösterir. Uyuşmazlıklar
otomatik düzeltilmedi. Bir makaleye bulgu atfeden cümleler, makalenin hangi
bölümünde desteklendiğiyle birlikte bir tabloda (claim_support) duruyor;
yalnızca özetini okuduğumuz makaleler için iddiayı özetle sınırladık.

**S5. Yapay zekâ kullandınız mı?**
Evet. Kod, literatür taraması araçları ve belge taslakları bir YZ
asistanıyla (Claude Code) hazırlandı. Hangi işte nasıl kullanıldığı
`docs/ai_use_statement.md` dosyasında. Kararlar ve içerik sorumluluğu
bende. Literatür iddialarını kaynak metne karşı YZ asistanı kontrol etti;
bağımsız bir YZ denetim ajanı da tekrar kontrol etti. Benim kendi
okumam ve onayım ayrıca gerekiyor (PROGRESS.md yapılacaklar).

## Faz B — Ön kayıt

**S6. Neden ön kayıt yaptınız?**
Hipotezleri, karar kurallarını ve analizleri sonuçları görmeden yazıp
dondurmak için. Böylece "veriye bakıp hikâyeyi sonradan seçme" riski
azalır. Dondurulduktan sonraki her değişiklik tarihli ve gerekçeli olarak
sapma günlüğüne yazılır.

**S7. Neden p-değeri değil de güven aralığı ve üç bölgeli karar kuralı?**
Bir etkinin yalnızca "sıfırdan farklı" olup olmadığını değil, ne kadar
büyük olduğunu ve "anlamlı bir etki yok" denebilecek kadar küçük olup
olmadığını da söylemek istiyoruz. Bunun için en küçük ilgi çekici etki
(δ = 3 ASR puanı) tanımladık. Kurallar sırayla uygulanır: aralık tamamen
±δ içindeyse "eşdeğer (ihmal edilebilir)"; değilse ve aralık sıfırı
dışlıyorsa, nokta tahmini öngörülen yönde ve en az δ ise "destekleniyor",
δ'dan küçükse "yön destekleniyor, etki küçük", ters yöndeyse
"çürütüldü"; aksi halde "sonuçsuz". Sıralı olduğu için bir sonuç iki
etiket alamaz (v0.2; v0.1'deki çakışmayı denetim buldu).

**S8. Güven aralığını nasıl hesaplıyorsunuz? Neden iki aşamalı bootstrap birincil değil?**
Belirsizliğin iki kaynağı var: (1) hangi eğitim koşularını gördüğümüz (aynı
tarifle tekrar eğitince model değişir), (2) hangi test görüntülerini
kullandığımız. Birincil aralık ikisini toplar: seed'ler arası varyans
(t-dağılımı, Welch serbestlik derecesi) artı görüntü bootstrap'ından gelen
varyans (görüntüler tüm modellerde aynı indekslerle yeniden örneklenir).
Talimattaki iki aşamalı yüzdelik bootstrap'ı duyarlılık analizi olarak
tutuyoruz, çünkü yalnızca 3–5 seed varken yüzdelik bootstrap aralığı dar
tutma eğilimindedir. Bu değişikliği denetim önerdi, kullanıcı onayladı
(ön kayıt D5). Görüntü varyansını eklemek bir kısmı iki kez saymak
demektir; bu bilinçli olarak muhafazakâr bir seçimdir.

**S9. Neden Bonferroni? Çok muhafazakâr değil mi?**
Üç doğrulayıcı hipotezimiz var (mimari, tarif, etkileşim); her birini %95
ile test etseydik en az birinde şans eseri "bulgu" görme olasılığı
artardı. Bonferroni bunu basit ve şeffaf biçimde sınırlar (her biri için
%98,33 aralık). CutMix (H4) ve hizalama (H5) önceden belirlenmiş ikincil
analizlerdir ve %95 ile raporlanır, ama doğrulayıcı iddia sayılmaz. Bedeli
güç kaybıdır; özellikle etkileşim hipotezi (H3) için bunu önceden kabul
ettik.

**S10. ViT'i CNN tarifiyle eğitmek haksızlık değil mi?**
Amaç zaten bu: "ViT daha dayanıklı" iddiası çoğu zaman farklı tariflerle
eğitilmiş modellerden geliyor. Dört hücreyi de ölçünce mimari ve tarif
etkilerini ayırabiliyoruz. ViT'in CNN tarifinde temiz doğrulukta geride
kalması bekleniyor; bunun için önceden bir plan yazdık (doğrulukça
eşleştirilmiş checkpoint ve ortak doğru görüntüler) ve her hücreye aynı
öğrenme oranı ızgarasını uygulayacağız (ön kayıtta yazılı; henüz hiçbir
model eğitilmedi).

**S11. Birincil yama boyutunu neden sonradan seçiyorsunuz? Bu "p-hacking" değil mi?**
Seçim kuralı şimdiden yazılı (attack-val'de altı hücrenin **her birinin**
ASR'si %10–%90 arasında olan en büyük boyut) ve yalnızca eğitim
verisinden ayrılmış bir alt kümede, her hücrenin seed 1 modeliyle
uygulanıyor. Test kümesine hiç bakılmıyor; kuralın çıktısı Faz 3'ten önce
ön kayda ekleniyor ve bu çıktıdan her sapma kayda geçiyor. Amaç tavan veya
taban etkisi yüzünden farkların görünmez olmasını önlemek.

**S12. Etkileşim (H3) yalnızca ASR ölçeğinin bir ürünü olamaz mı?**
Olabilir; ASR sınırlı bir oran olduğu için tavana veya tabana yakın
hücrelerde aynı etki yüzde puanda farklı görünür. Bunu iki yolla ele
alıyoruz: birincil yama boyutu her hücreyi %10–%90 bandında tutacak şekilde
seçiliyor ve etkileşimi önceden belirlenmiş ikincil analiz olarak logit
ölçeğinde de, H3 ile aynı %98,33 düzeyinde hesaplıyoruz. Yüzde puanda
etkileşim görüp logit ölçeğinde görmezsek, makalede bunu "ölçeğe bağlı"
diye yazacağımızı önceden belirttik. Tersi olursa (yüzde puanda sonuçsuz,
logit ölçeğinde işaret var) bunu yalnızca betimleyici olarak raporluyoruz.

**S13. Bir kontrol kapısı başarısız olursa saldırıyı "tutana kadar" değiştirmiyor musunuz?**
Hayır. Herhangi bir kapı başarısız olursa duruyoruz ve önceden yazılmış
sabit bir hata kontrol listesini uyguluyoruz. Saldırıya yalnızca bulunan
somut bir hata için dokunuyoruz ve bunu sapma günlüğüne yazıyoruz. Hata
yoksa devam kararını proje sahibi veriyor ve başarısızlık (ör. literatür
yönünün tekrarlanmaması) makalede açıkça raporlanıyor.

**S14. ViT'i Tarif A ile kötü ayarlamış olabilir misiniz? Seçilen öğrenme oranı ızgaranın kenarında.**
Olabilir ve bunu sınırlılık olarak yazıyoruz (red team madde 19). Öğrenme
oranını sonuçları görmeden yazdığımız bir kuralla, yalnızca doğrulama
doğruluğuna bakarak seçtik; kural yalnızca bir adım uzantıya izin veriyordu.
Sonucu görünce kuralı değiştirmek, istenen sonucu aramak olurdu. Bu yüzden
ana analiz ön kayıttaki seçimle yapılıyor; daha düşük öğrenme oranlı bir
deneme yalnızca keşifsel ve ayrı raporlanıyor.

**S15. Eğitim birkaç kez kesildi ve farklı modlarda koştu. Sonuçlar bundan etkilendi mi?**
Kısmen biliyoruz. Ölçtüklerimiz: aynı koşu aynı ayarlarla iki kez
çalıştırıldığında bit düzeyinde aynı model çıktı, ve veri artırma çıktısı
CPU iş parçacığı sayısından bağımsızdı (ilk 10 yığın). Kısma (GPU'yu
dinlendirme) tasarım gereği yalnızca bekleme ekler; bunu ayrıca deneyle
test etmedik. Üç şeyi doğrulamadık: kısmalı bir koşunun kısmasız koşuyla
aynı olup olmadığı, aynı makinede çalışan oyunun ekran kartı belleği
baskısıyla hesaplamayı değiştirip değiştirmediği ve kesilip devam eden bir
koşunun kesintisiz koşuyla bit düzeyinde aynı olup olmadığı. Sonuncusunu tam
eğitimden önce test ediyoruz; bilinen her şeyi sapma günlüğünde (DV22)
listeliyoruz ve sınırlılık olarak raporluyoruz.

**S16. Faz 2'de iki kapı başarısız oldu. Yine de neden devam ettiniz?**
Ön kayıt, kapı başarısız olunca önce sabit bir hata kontrol listesi uygulanmasını, saldırının
yalnızca bir hata bulunursa değiştirilmesini ister. Liste hata bulmadı
(`docs/phase2_stop_checklist.tr.md`). G3 başarısızlığı, hesaplama nedeniyle restart dizisini
kısalttığımız için (DV25) beklenen bir durumdu: saldırı bir alt sınırdır. G6'nın Bai kolu ise
iki modeli de neredeyse tamamen kırdığı için yön hakkında bilgi vermedi. Devam kararı ve
etkiyi ölçen duyarlılık analizleri DV27'de yazılı. Bağımsız denetim bulguları birebir:
`results/logs/phase2_audit_2026-11-17.md`.
