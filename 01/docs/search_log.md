# Literatür Arama Günlüğü (search log)

Bu belge sistematik taramanın (systematic search) kaydıdır. Yenilik ifadesi
"bildiğimiz kadarıyla, taradığımız literatür içinde" (to our knowledge,
within the literature we searched) bu günlüğe dayanır. Sayılar elle
yazılmaz; otomatik bloklar `scripts/render_search_log.py` ile üretilir.

## 1. Protokol (Faz A, 2026-11-10)

**Araştırma sorusu.** ViT ile CNN arasındaki yama saldırısı (adversarial
patch) dayanıklılık farkını mimari ve eğitim tarifi (training recipe)
etkilerine ayıran bir çalışma — özellikle 2x2 (mimari × tarif) faktöriyel
tasarım — daha önce yapıldı mı?

**Kaynaklar (veri tabanları).**
| Kaynak | Erişim | Durum |
|---|---|---|
| arXiv | Resmî API (`export.arxiv.org/api/query`) | Kullanıldı |
| Semantic Scholar | Graph API, anahtarsız (hız sınırlı) | **Kısmen**: anahtarsız erişimde HTTP 429 (hız sınırı) nedeniyle 10 sorgudan yalnızca 2'si tamamlandı (Q01, Q05). İlk çalıştırmada 8 çağrı başarısız oldu; uzun geri çekilmeli yeniden deneme yalnızca Q02 için yapıldı ve o da başarısız oldu (çalıştırma durduruldu). Diğer başarısız çağrılar yeniden denenmedi. Hepsi tabloda "error" olarak duruyor. |
| OpenAlex | Resmî API (`api.openalex.org`), anahtarsız, e-posta gönderilmeden | **Eklendi (2026-11-10)**: Semantic Scholar ve DBLP eksiklerini kapatmak için aynı düz metin sorgularıyla (ilk 50 sonuç) ve kartopu taraması için kullanıldı. Bu, ilk Faz A planına göre bir süreç değişikliğidir (`docs/deviations.md`). |
| DBLP | Resmî arama API'si | **Erişilemedi**: dblp.org ve resmî yansıları (uni-trier, dagstuhl) otomatik istemcilere bot doğrulama sayfası (HTML) döndürdü (2026-11-10). Doğrulama aşılmaya çalışılmadı. Kullanıcı DBLP'yi tarayıcıdan elle kontrol edebilir (Bölüm 4). |
| Crossref | Resmî API | Yalnızca atıf doğrulamada (`verify_refs.py`) kullanıldı |
| Google Scholar | API yok; scraping yasak | Kullanıcı elle kontrol eder (Bölüm 4) |
| Web araması | Claude Code WebSearch aracı | Yeni (2024–2026) çalışmalar için tamamlayıcı (Bölüm 3) |

**Sorgular.** `configs/lit_search_queries.json` (Q01–Q10). Her sorgunun her
kaynak için ayrı metni vardır; metinler aşağıdaki otomatik tabloda birebir
görünür.

**Dahil etme ölçütleri (inclusion).** (i) Görüntü sınıflandırmada ViT
(veya Transformer tabanlı) ile CNN'i karşılaştırır VE (ii) yama saldırısı,
yama tabanlı bozulma (patch perturbation/occlusion) veya genel adversarial
dayanıklılık ölçer; YA DA (iii) eğitim tarifinin dayanıklılık üzerindeki
etkisini mimariden ayırmaya çalışır.

**Dışlama ölçütleri (exclusion).** Yalnızca NLP/ses; yalnızca nesne tespiti
veya segmentasyon (sınıflandırma karşılaştırması yoksa); yalnızca fiziksel
saldırı tasarımı; ViT–CNN karşılaştırması ve tarif analizi içermeyen saf
savunma (defense) önerileri (bunlar "bağlam" olarak işaretlenir).
**Alan kuralı (denetim sonrası açıkça yazıldı, 2026-11-10):** Uygulama alanı
makaleleri (tıp, tarım, sürüş vb.) EXCLUDE (E-DOM) edilir, çünkü modelleri,
verileri ve saldırıları kontrollü bir doğal-görüntü çalışmasıyla
karşılaştırılamaz. İSTİSNA: başlık veya özet ViT ile CNN'in adversarial/yama
dayanıklılığını karşılaştırdığını açıkça söylüyorsa RELATED (R-*-DOM) olarak
tutulur. Bu kural ilk turda örtük uygulanmıştı; ikinci turda yazılı hale
getirildi ve birkaç karar düzeltildi.

**Aşamalar.**
1. Aşama-1 (otomatik, anahtar kelime kuralı): başlık + özet üzerinde
   belgelenmiş düzenli ifade kuralı (aşağıdaki otomatik blokta birebir).
   DBLP kayıtlarında özet olmadığı için yalnızca başlık kullanılır.
   **Kural v2 (denetim sonrası):** v1 "Patched-based", "patch robustness",
   "WideResNet" gibi ifadeleri kaçırıyordu. v2 kuralı (`stage1_rule_v2`) ek
   adayları aşama-2'ye gönderdi; ayrıca ÖZETİ OLMAYAN her kayıt (yalnızca
   başlığı görülebilen) otomatik eleme yerine elle incelemeye gönderildi.
   v1 kaydı değiştirilmedi; her adayın hangi yoldan geldiği `origin`
   sütununda `[v1]`, `[v2]` veya `[noabs]` olarak görünür.
2. Aşama-2 (elle): Aşama-1'i geçen adaylar okunur; karar + gerekçe
   `docs/lit_screening.tsv` dosyasına yazılır (CORE = doğrudan örtüşen,
   RELATED = ilgili, CONTEXT = bağlam, EXCLUDE).
   **Gerçekte uygulanan (dürüst kayıt):** Birinci turda EXCLUDE kararlarının
   tamamı başlıktan verildi ("decided from title"); özet yalnızca başlık
   karar için yeterli olmadığında okundu. Dahil edilen (CORE/RELATED/CONTEXT)
   kararlarda özet, gerektiğinde tam metin okundu. Denetimde tartışmalı
   bulunan 7 dışlama kararı özetleri okunarak yeniden değerlendirildi
   (`scripts/screening_manual_v2_2026_11_10.py`, REVISE listesi).
   İkinci tur kararlar satır numarasıyla değil, anahtarla eşleştirildi.
3. Aşama-3 (tam metin): CORE adayların tam metni okunur
   (`scripts/fetch_fulltext.py`; yerel kopya, git'e girmez).
   **Sıra sapması:** Tohum makalelerin ve web aramasıyla bulunan bazı
   adayların tam metinleri, sistematik arama bitmeden ve eleme yapılmadan
   önce indirildi ve okundu. Yani CORE kümesi fiilen erken belirlendi
   (`docs/deviations.md`).
4. Kartopu (snowballing): tohum makalelerin atıf yaptığı ve onlara atıf
   yapan çalışmalar taranır. Semantic Scholar hız sınırı nedeniyle OpenAlex
   kullanıldı (`scripts/lit_snowball.py`). Tohumlar: 2111.10659 (Gu ve ark.),
   2203.08392 (Fu ve ark.), 2111.05464 (Bai ve ark.), 2209.06953 (Croce ve
   Hein). Pinto ve ark. tohum yapılmadı: yama saldırısı içermiyor.

**Sınırlılıklar.** Her motor kendi sıralamasıyla ilk N sonucu döndürür
(arXiv 100, Semantic Scholar 50, OpenAlex 50, DBLP 100); N'nin dışında
kalan ilgili çalışmalar kaçırılabilir. Semantic Scholar anahtarsız erişimde
hız sınırı uygular; başarısız çağrılar tabloda "error" olarak görünür (Faz A
sonunda yeniden denenmedi). Aşama-1 anahtar kelime kuralı farklı terim
kullanan çalışmaları kaçırabilir; kartopu taraması ve kural v2 bu riski
azaltmak içindir. Arama ve kartopu kayıtlarının bir kısmında özet yoktu
(OpenAlex/DBLP); bunlar v2 ile elle incelemeye gönderildi.
OpenAlex'in atıf kapsamı eksik olabilir. Örneğin Croce ve Hein için yalnızca
az sayıda atıf yapan çalışma döndü (otomatik tablo). Bu nedenle ileri
kartopu sonuçları tam liste sayılmamalıdır. Aşama-2 kararları YZ destekli
verildi ve proje sahibince gözden geçirilmelidir
(`scripts/screening_manual_2026_11_10.py`).

## 2. Çalıştırma kaydı: run 2026-11-10

Komutlar (sırayla, 2026-11-10):
1. `python scripts/lit_search.py --run-id 2026-11-10` (ilk çalıştırma; DBLP
   ayrıştırma hatasıyla durdu; o sırada `littools.py` farklıydı)
2. aynı komut (yeniden başlatma; S2/DBLP hataları kaydedildi)
3. aynı komut, OpenAlex eklendikten sonra (S2 Q02'de uzun bekleme; elle
   durduruldu)
4. `python scripts/lit_search.py --run-id 2026-11-10 --sources openalex`
5. `python scripts/restore_failed_rows.py --run-id 2026-11-10` (kesilen
   çalıştırmanın sildiği 15 hata satırı log'dan geri eklendi)
6. `python scripts/lit_snowball.py --run-id 2026-11-10 --seeds 2111.10659 2203.08392 2111.05464 2209.06953`
7. Eleme: `scripts/screening_manual_2026_11_10.py`,
   `scripts/screening_manual_v2_2026_11_10.py`, `scripts/build_screening.py`
Not: Bu çalıştırmalar komut satırı, başlangıç zamanı ve script sürümünü log'a
yazmıyordu (denetim bulgusu); sonraki çalıştırmalar için
`lit_search.py` bunları log'a yazacak şekilde güncellendi.
Ham kayıtlar: `results/lit_search/2026-11-10/raw/`

<!-- AUTO:BEGIN run=2026-11-10 -->
Kaynak dosya: `results/lit_search/2026-11-10/summary.csv` (otomatik).

| Sorgu | Kaynak | Zaman (UTC) | Toplam isabet | Alınan | Durum | Sorgu metni |
|---|---|---|---|---|---|---|
| Q01 | arxiv | 2026-11-10T02:53:33+00:00 | 22 | 22 | ok | `(all:"vision transformer" OR all:"vision transformers" OR all:ViT) AND (all:"adversarial patch" OR all:"patch attack" OR all:"patch attacks" OR all:"patch perturbation" OR all:"patch perturbations")` |
| Q01 | semantic_scholar | 2026-11-10T02:53:38+00:00 | 1282 | 50 | ok | `vision transformer adversarial patch attack robustness CNN` |
| Q01 | dblp | 2026-11-10T06:21:33+00:00 |  | 0 | error (dblp: non-JSON response (possibly bot challenge): '<!doctype) | `transformer adversarial patch` |
| Q01 | openalex | 2026-11-10T06:21:34+00:00 | 6530 | 50 | ok | `vision transformer adversarial patch attack robustness CNN` |
| Q02 | arxiv | 2026-11-10T02:54:47+00:00 | 52 | 52 | ok | `(all:transformer OR all:transformers OR all:ViT) AND (all:CNN OR all:CNNs OR all:ResNet OR all:convolutional) AND (all:robust OR all:robustness) AND (all:"training recipe" OR all:"training recipes" OR all:"training setting" OR all:"training settings" OR all:"fair comparison")` |
| Q02 | semantic_scholar | 2026-11-10T06:21:36+00:00 |  | 0 | error (failed after 6 attempts: https://api.semanticscholar.org/gra) | `transformers versus CNNs robustness training recipe fair comparison` |
| Q02 | dblp | 2026-11-10T06:26:54+00:00 |  | 0 | error (dblp: non-JSON response (possibly bot challenge): '<!doctype) | `transformer CNN robust` |
| Q02 | openalex | 2026-11-10T06:26:56+00:00 | 2811 | 50 | ok | `transformers versus CNNs robustness training recipe fair comparison` |
| Q03 | arxiv | 2026-11-10T02:56:30+00:00 | 25 | 25 | ok | `all:"more robust than" AND (all:transformer OR all:transformers OR all:ViT) AND (all:CNN OR all:CNNs OR all:convolutional)` |
| Q03 | semantic_scholar |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `are vision transformers more robust than CNNs` |
| Q03 | dblp |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `transformers more robust than CNNs` |
| Q03 | openalex | 2026-11-10T06:28:39+00:00 | 143649 | 50 | ok | `are vision transformers more robust than CNNs` |
| Q04 | arxiv | 2026-11-10T02:58:12+00:00 | 1 | 1 | ok | `(all:"vision transformer" OR all:ViT) AND all:CIFAR AND (all:"adversarial patch" OR all:"patch attack" OR all:"patch attacks" OR all:occlusion)` |
| Q04 | semantic_scholar |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `adversarial patch attack CIFAR-10 vision transformer ResNet` |
| Q04 | dblp |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `patch attack transformer CIFAR` |
| Q04 | openalex | 2026-11-10T06:28:41+00:00 | 1081 | 50 | ok | `adversarial patch attack CIFAR-10 vision transformer ResNet` |
| Q05 | arxiv | 2026-11-10T02:59:53+00:00 | 35 | 35 | ok | `(all:"vision transformer" OR all:"vision transformers" OR all:ViT) AND (all:CNN OR all:CNNs OR all:ResNet) AND (all:occlusion OR all:"patch drop" OR all:"patch removal")` |
| Q05 | semantic_scholar | 2026-11-10T02:59:58+00:00 | 3449 | 50 | ok | `occlusion robustness vision transformers versus convolutional networks` |
| Q05 | dblp |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `transformer occlusion robust` |
| Q05 | openalex | 2026-11-10T06:28:43+00:00 | 37436 | 50 | ok | `occlusion robustness vision transformers versus convolutional networks` |
| Q06 | arxiv | 2026-11-10T03:00:08+00:00 | 1 | 1 | ok | `(all:"vision transformer" OR all:ViT) AND (all:"patch attack" OR all:"adversarial patch" OR all:"patch attacks") AND (all:alignment OR all:aligned OR all:"patch grid" OR all:"patch location" OR all:"patch position")` |
| Q06 | semantic_scholar |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `adversarial patch location alignment token grid vision transformer` |
| Q06 | dblp |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `patch position attack transformer` |
| Q06 | openalex | 2026-11-10T06:28:44+00:00 | 1906 | 50 | ok | `adversarial patch location alignment token grid vision transformer` |
| Q07 | arxiv | 2026-11-10T03:01:54+00:00 | 6 | 6 | ok | `(all:architecture OR all:architectural) AND (all:"training recipe" OR all:"training procedure" OR all:"training recipes") AND all:"adversarial robustness"` |
| Q07 | semantic_scholar |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `disentangling architecture and training recipe effects on adversarial robustness` |
| Q07 | dblp |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `architecture training recipe robustness` |
| Q07 | openalex | 2026-11-10T06:28:46+00:00 | 1079 | 50 | ok | `disentangling architecture and training recipe effects on adversarial robustness` |
| Q08 | arxiv | 2026-11-10T03:03:36+00:00 | 5 | 5 | ok | `(all:CutMix OR all:mixup OR all:RandAugment OR all:"data augmentation") AND (all:"adversarial patch" OR all:"patch attack" OR all:"patch attacks")` |
| Q08 | semantic_scholar |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `data augmentation CutMix effect on adversarial patch robustness` |
| Q08 | dblp |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `augmentation adversarial patch` |
| Q08 | openalex | 2026-11-10T06:28:47+00:00 | 1121 | 50 | ok | `data augmentation CutMix effect on adversarial patch robustness` |
| Q09 | arxiv | 2026-11-10T03:05:18+00:00 | 12 | 12 | ok | `(all:"vision transformer" OR all:"vision transformers" OR all:ViT) AND (all:certified OR all:provable OR all:provably) AND all:patch` |
| Q09 | semantic_scholar |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `certified robustness adversarial patches vision transformer` |
| Q09 | dblp |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `certified patch transformer` |
| Q09 | openalex | 2026-11-10T06:28:49+00:00 | 1870 | 50 | ok | `certified robustness adversarial patches vision transformer` |
| Q10 | arxiv | 2026-11-10T03:07:00+00:00 | 21 | 21 | ok | `(all:"vision transformer" OR all:"vision transformers") AND (all:"convolutional neural network" OR all:"convolutional neural networks" OR all:CNN OR all:ResNet) AND all:"adversarial robustness"` |
| Q10 | semantic_scholar |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `adversarial robustness comparison vision transformers convolutional neural networks` |
| Q10 | dblp |  |  | 0 | error (restored from results/logs/lit_search_2026-11-10.log; origin) | `vision transformers adversarial robustness` |
| Q10 | openalex | 2026-11-10T06:28:50+00:00 | 68991 | 50 | ok | `adversarial robustness comparison vision transformers convolutional neural networks` |

| Ölçü | Değer |
|---|---|
| Başarılı çağrı | 22 |
| Başarısız çağrı | 18 |
| Tekil aday (de-duplicated) | 609 |
| Aşama-1 kuralını geçen | 255 |
| Kaynak: arxiv (tekil aday) | 166 |
| Kaynak: openalex (tekil aday) | 405 |
| Kaynak: semantic_scholar (tekil aday) | 100 |

Aşama-1 kuralı: `KEEP if text(title+abstract, lowercased) matches (TRANSFORMER and PATCH) or (TRANSFORMER and CNN and ROBUST). TRANSFORMER=\b(vision transformers?|vits?|deit|swin|transformers?)\b; CNN=\b(cnns?|convolutional|resnets?|convnets?|convnext)\b; PATCH=(adversarial patch|patch attack|patch-wise attack|patch perturbation|patch-fool|occlusion|occluded|universal patch|patch-based attack|localized attack|localized adversarial|adversarial sticker); ROBUST=(robust|adversarial)`

Kartopu taraması (OpenAlex; `results/lit_search/2026-11-10/snowball.json`):

| Tohum (arXiv) | OpenAlex ID | Atıf yapan (ileri) | Kaynakça (geri) |
|---|---|---|---|
| 2111.10659 | W3217804443 | 80 | 55 |
| 2203.08392 | W4221158218 | 49 | 51 |
| 2111.05464 | W3214243459 | 160 | 49 |
| 2209.06953 | W4297846898 | 7 | 7 |

Kartopu tekil çalışma: 404; aşama-1'i geçen: 87.

Aşama-2 eleme kararları (`docs/lit_screening.tsv`):

| Karar | Sayı |
|---|---|
| CONTEXT | 44 |
| CORE | 5 |
| EXCLUDE | 230 |
| RELATED | 25 |
<!-- AUTO:END run=2026-11-10 -->

## 3. Web araması (tamamlayıcı)

Araç: Claude Code WebSearch ("extended" mod). Tarih: 2026-11-10. Web
araması yalnızca aday bulmak içindir; arama motorunun özetleri kanıt
sayılmaz. Bulunan adaylar tam metinden veya API kaydından kontrol edildi.

| # | Sorgu | Yeni aday (sonradan kontrol edilen) |
|---|---|---|
| W1 | vision transformer vs CNN adversarial patch robustness training recipe controlled comparison | 2307.04066 (G-Patch), 2110.02797 (Benz ve ark.) |
| W2 | ViT ResNet same training recipe patch attack robustness CIFAR-10 from scratch 2024 2025 | 2204.12451 (FAN), 2103.15670 (Shao ve ark.), Guo ve ark. CVPR 2023 (RSPC; arXiv ID bulunamadı, VERIFY) |
| W3 | disentangling architecture and training effects adversarial robustness vision transformers convolutional networks factorial | 2209.06953 (Croce ve Hein), 2508.14079, 2210.07540, 2209.07399 |
| W4 | adversarial patch attack ViT token grid alignment offset patch position CIFAR-10 small vision transformer | 2209.06953, 2307.04066, 2603.12688 |
| W5 | "training recipe" ViT CNN robustness adversarial patch 2025 2026 arXiv | 2306.12610, 2303.01870, CVPR 2024 Jain ve Dutta |

Tam metni indirilen adaylar (yerel kopya `lit_cache/`, git dışı; arXiv sürüm
numarası kaydedilmedi, denetim bulgusu):
- İlgili bölümleri okunanlar (7): 2111.10659, 2203.08392, 2111.05464,
  2207.11347, 2209.06953, 2109.05211, 2306.17848.
- Yalnızca özet ve anahtar kelime taramasıyla incelenenler (5): 2307.04066,
  2508.14079, 2204.12451, 2103.15670 (ek: CIFAR ince ayar pasajı okundu),
  2110.02797.
Not: 2508.14079 (önceden eğitilmiş modellerin dayanıklı ince ayarı)
sistematik aramada hiç dönmedi; 2204.12451 (FAN; bozulmalar) döndü ama
aşama-1 kuralını geçmedi. İkisinde de anahtar kelime taramasında yama
saldırısı bulunmadı; 2508.14079 `related_work.tr.md`'de bağlam olarak anıldı.

Denetim sonrası ek web aramaları (2026-11-10):
| # | Sorgu | Sonuç |
|---|---|---|
| W6 | "Understanding and Defending Patched-based Adversarial Attacks for Vision Transformer" ICML 2023 abstract | PMLR v202 sayfası bulundu; arama özeti: yalnızca ViT, saldırı mekanizması + yama tespit savunması (CONTEXT; PMLR'de VERIFY) |
| W7 | "Benchmarking the spatial robustness of DNNs via natural and adversarial localized corruptions" abstract | arXiv 2504.01632; segmentasyon; RELATED (VERIFY) |

## 4. Kullanıcının elle yaptığı kontroller (Google Scholar, DBLP)

Kullanıcı bu tabloyu doldurur. Önerilen sorgular: Bölüm 2'deki
Semantic Scholar sorgu metinleri.

| Tarih | Veri tabanı | Sorgu | İlk kaç sonuç tarandı | Yeni ilgili çalışma (başlık / bağlantı) | Not |
|---|---|---|---|---|---|
| TODO | Google Scholar | | | | |
| TODO | DBLP (tarayıcı) | | | | |

## 5. Faz 4 scoop (yenilik) kontrolü — 2026-11-28

Araç: Claude Code WebSearch ("extended" mod). Faz 4 sonuçları commit'lendikten sonra (CLAUDE.md §4: literatür
taraması Faz 4 ve Faz 6 başında tekrarlanır). Arama motoru özetleri kanıt sayılmaz; yalnızca aday bulmak içindir.
Sorgularda kişisel bilgi yok.

| # | Sorgu | Yeni aday (2026-11-10'dan sonra görülen) | Karar |
|---|---|---|---|
| S1 | vision transformer vs CNN adversarial patch robustness same training recipe controlled comparison 2026 | yok (yalnızca bilinen adaylar: 2111.10659, 2109.05211, 2110.02797, 2307.04066) | scoop yok |
| S2 | "training recipe" disentangle architecture adversarial patch robustness ViT ResNet factorial arXiv 2025 2026 | 2603.20777 (OmniPatch; segmentasyonda ViT↔CNN aktarılan evrensel yama saldırısı); Kim ve ark. CVPR 2026 ("Towards Robust Vision Transformers: Path Dependency Analysis ..."; ViT adversarial eğitimi) | CONTEXT; tarif kontrollü yama karşılaştırması değil (yalnızca başlık/özet; VERIFY) |
| S3 | are vision transformers really more robust to adversarial patches CIFAR-10 from scratch CutMix mixup patch attack | yok (2210.07540, 2110.07719, 2104.02610 bilinen/bağlam) | scoop yok |
| S4 | 2026 arXiv adversarial patch robustness benchmark vision transformers convolutional networks training augmentation confound | 2602.16494 (nesne tespiti adversarial dayanıklılık benchmark'ı; yama değil) | ilgisiz/CONTEXT |
| S5 | "adversarial patch" ViT CNN "training recipe" OR "training procedure" fair comparison robustness 2026 | doi 10.3390/electronics13132534 (ViT ve CNN'de adversarial eğitim ve düzenlileştirme karşılaştırması) | CONTEXT (yama/tarif 2×2 değil; VERIFY) |

**Sonuç:** Bu beş sorguda, tarif × mimari 2×2 tasarımıyla adversarial yama dayanıklılığını çok seed ve aralıkla
ayıran bir çalışma bulunmadı. Yenilik ifadesi yine yalnızca "bildiğimiz kadarıyla, taradığımız literatür içinde".
Sınırlılık: yalnızca web araması; sistematik API taraması (bölüm 2) yeniden koşulmadı; Google Scholar/DBLP elle
kontrolü (bölüm 4) kullanıcıda bekliyor. Faz 6 başında tekrarlanır.

## 6. Faz 6 scoop kontrolü (2026-12-03)

Tarih: 2026-12-03. Amaç: gönderim öncesi yenilik (novelty) / scoop kontrolü (CLAUDE.md §4). Bölüm 5'teki beş web sorgusu (S1–S5) birebir yeniden koşuldu. Dört yeni web sorgusu (N1–N4) ve açık API taramaları eklendi. Arama motoru özetleri kanıt sayılmaz, yalnızca aday bulmak için kullanıldı. Yakın görünen her aday için en az özet okundu. Sorgularda kişisel bilgi yok. API'lere genel istemci adı (`User-Agent: generic-lit-check/1.0`) gönderildi. Tarama bir YZ alt ajanıyla yapıldı; aşağıdaki tablolar onun raporundan alındı, tek CLOSE aday ana oturumda PDF'ten ayrıca okundu.

### 6.1 Web araması (Claude Code WebSearch, "extended" mod)

| # | Sorgu (birebir) | Taranan sonuç | Yeni aday | Karar |
|---|---|---|---|---|
| S1 | vision transformer vs CNN adversarial patch robustness same training recipe controlled comparison 2026 | 9 | yok (2111.10659, 2307.04066, 2109.05211, 2110.02797 zaten biliniyor; 2505.20872 ve 2306.08565 konu dışı) | scoop yok |
| S2 | "training recipe" disentangle architecture adversarial patch robustness ViT ResNet factorial arXiv 2025 2026 | 10 | 2509.21084 (`lit_screening.tsv` içinde zaten CONTEXT); 2311.10177 (bozulmalar, yama değil) | scoop yok |
| S3 | are vision transformers really more robust to adversarial patches CIFAR-10 from scratch CutMix mixup patch attack | 9 | yok | scoop yok |
| S4 | 2026 arXiv adversarial patch robustness benchmark vision transformers convolutional networks training augmentation confound | 10 | yok (2602.16494 zaten CONTEXT) | scoop yok |
| S5 | "adversarial patch" ViT CNN "training recipe" OR "training procedure" fair comparison robustness 2026 | 10 | yok (10.3390/electronics13132534 ve 2509.21084 zaten biliniyor) | scoop yok |
| N1 | training recipe versus architecture confound ViT CNN adversarial patch robustness | 10 | yok (2210.07540, 2209.07399, 2204.12451, 2303.01870 zaten biliniyor; 2204.12143 bozulmalar) | scoop yok |
| N2 | controlled factorial comparison vision transformer convolutional network adversarial robustness architecture training disentangle 2026 | 9 | yok (Kim ve ark. CVPR 2026 bölüm 5'te var; iki 2026 dergi makalesi `lit_screening.tsv` içinde RELATED) | scoop yok |
| N3 | adversarial patch attack robustness ViT ResNet CIFAR-100 SVHN comparison | 9 | **Mu ve Wagner 2021**, CLOSE (6.4); 2108.09135 (PatchCleanser), CONTEXT, UNCHECKED | bkz. 6.4 |
| N4 | "fair comparison" transformers CNNs robustness training recipe | 10 | yok (2111.05464 = bai2021transformers zaten atıflı; 2301.10750 EXCLUDE) | scoop yok |

### 6.2 arXiv API (https://export.arxiv.org/api/query)

Pencere `submittedDate:[202610010000 TO 202612032359]`; tüm çağrılar HTTP 200.

| # | search_query (özet) | Dönen kayıt | Yakın aday |
|---|---|---|---|
| A1 | all:"adversarial patch" AND (all:transformer OR all:ViT) | 2 | yok (2612.01937: DETR'de saldırı tespiti; 2610.22434: fiziksel kızılötesi yama) |
| A2 | ("vision transformer" OR ViT) AND (CNN OR convolutional OR ResNet) AND robustness AND (recipe OR training) | 12 | yok |
| A3 | all:"training recipe" AND all:robustness | 12 | yok (LLM/robotik/üretici modeller) |
| A4 | patch AND attack AND (ViT OR transformer) AND (CIFAR OR SVHN) | 1 | yok (2611.09652: federe öğrenmede gradyan tersine çevirme) |
| A5 | "adversarial patch" OR "patch attack" OR "adversarial patches" | 19 | yok (2611.04939 özeti okundu: mimari karşılaştırması yok) |
| A6 | ("vision transformer" OR ViT) AND adversarial AND (CNN OR ResNet OR convolutional) | 7 | yok (2611.32585 özeti okundu: yama yok) |

### 6.3 OpenAlex (https://api.openalex.org/works, filtre `from_publication_date:2026-11-01`)

Tüm çağrılar HTTP 200. `search=` sorgularında ilk 50 sonuç başlıktan, `title_and_abstract.search` sorgularında tamamı tarandı.

| # | Sorgu | Toplam / taranan | Yakın aday |
|---|---|---|---|
| O1 | search=adversarial patch vision transformer CNN | 781 / 50 | yok |
| O2 | search=vision transformer CNN adversarial robustness training recipe | 144 / 50 | yok |
| O3 | search=adversarial patch robustness architecture training | 1771 / 50 | yok |
| O4 | search=ViT ResNet patch attack CIFAR | 31 / 31 | yok |
| O5 | title_and_abstract.search:"adversarial patch" AND (transformer OR ViT) | 1 / 1 | yok (2612.01937) |
| O6 | title_and_abstract.search:("vision transformer" OR ViT) AND (CNN OR ResNet) AND adversarial AND (recipe OR augmentation OR "training procedure") | 3 / 3 | yok |
| O7 | title_and_abstract.search:("patch attack" OR "adversarial patch") AND (CIFAR OR SVHN) | 2 / 2 | 10.21203/rs.3.rs-9807662/v1, NOT CLOSE |

### 6.4 Değerlendirilen adaylar

| Başlık | Yazarlar | Yıl | Venue / ID | URL | Karar | Gerekçe |
|---|---|---|---|---|---|---|
| Defending against Adversarial Patches with Robust Self-Attention | Norman Mu, David Wagner | 2021 | ICML 2021 Workshop on Uncertainty and Robustness in Deep Learning; arXiv/DOI bulunamadı | https://people.eecs.berkeley.edu/~daw/papers/patchsa-udl21.pdf | **CLOSE → atıflandı** (`mu2021robustselfattention`, C43) | PDF ana oturumda okundu (4 sayfa). ImageNet-100'de ImageNet'te önceden eğitilmiş ResNet-50 ve DeiT-small; yama karşıt eğitiminde SGD ve AdamW. Bölüm 6: ViT hem savunmasız hem yama-eğitimli durumda daha kırılgan; yazarlar yetersiz hiperparametre ayarını önemli bir olasılık olarak anıyor. Tarif kontrolsüz "ViT daha kırılgan" kanıtı. |
| Multi-Dataset Benchmarking, Novel Defense Mechanisms, and Mechanistic Analysis of Attention Collapse in Vision Transformers Under Adversarial Stress | Omprakash Yadav, Meera Narvekar, Kiran Bhowmick | 2026 (2026-12-02) | Research Square, doi 10.21203/rs.3.rs-9807662/v1 | https://doi.org/10.21203/rs.3.rs-9807662/v1 | NOT CLOSE | Özet okundu: tek mimari (ince ayarlı ViT-B/16), CNN ile tarif kontrollü karşılaştırma yok. |
| PatchCleanser | VERIFY | VERIFY | arXiv 2108.09135 | https://arxiv.org/abs/2108.09135 | CONTEXT, UNCHECKED | Yalnız arama özeti; sertifikalı savunma. Atıflanmadı. |
| Revisiting Adversarial Training for ImageNet | VERIFY | VERIFY | arXiv 2303.01870 | https://arxiv.org/abs/2303.01870 | CONTEXT, UNCHECKED | ℓp karşıt eğitimde mimari × eğitim; yama değil. Atıflanmadı. |
| Understanding The Robustness in Vision Transformers (FAN) | (bölüm 3) | 2022 | arXiv 2204.12451 | https://arxiv.org/abs/2204.12451 | NOT CLOSE | Bozulma dayanıklılığı; yama yok. |

Bölüm 5'teki CONTEXT adayları (2603.20777, Kim ve ark. CVPR 2026, 2602.16494, 10.3390/electronics13132534) yine döndü; kararlar değişmedi.

### 6.5 Hatalar ve sınırlılıklar

- Semantic Scholar bulk search: ana sorgu üç denemede HTTP 429 → **UNCHECKED**; diğer iki sorgu HTTP 200 (0 ve 1 ilgisiz sonuç).
- Web aramasının tarih filtresi yok; "son bir ay" kapsamı yalnızca arXiv ve OpenAlex ile sağlandı.
- arXiv `all:` anahtar kelime eşleşmesi kullanır; farklı terimlerle yazılmış bir çalışma kaçmış olabilir.
- Google Scholar ve DBLP elle kontrolü (bölüm 4) hâlâ kullanıcıda bekliyor.

**Sonuç:** scoop yok. Yakın ve eski bir çalışma (Mu ve Wagner 2021) ilgili çalışmalara eklendi. 2026-10-01 ile 2026-12-03 arasında mimari × eğitim tarifi tasarımıyla adversarial yama dayanıklılığını ayıran bir çalışma bulunmadı. Yenilik ifadesi değişmeden "bildiğimiz kadarıyla, taradığımız literatür içinde" olarak kalır.
