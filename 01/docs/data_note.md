# Veri Notu (data note) — CIFAR-10

Tarih: 2026-11-10 (Faz 0). Sayılar ve hash'ler bu metne elle yazılmadı;
kaynakları aşağıdaki dosyalardır.

## Kaynak
- CIFAR-10 [krizhevsky2009cifar], python sürümü, resmî adres
  (`src/vitcnn/data.py` → `CIFAR_URL`). İndirme genel bir User-Agent ile
  yapıldı; kişisel bilgi gönderilmedi.
- Bütünlük: arşivin MD5'i, torchvision'ın `CIFAR10.tgz_md5` kaydıyla
  karşılaştırıldı (eşleşmezse script durur). Arşiv ve tek tek dosyaların
  SHA256'ları: `results/phase0/data_provenance.json`.
- Lisans/kullanım koşulu: `docs/licenses.md` (açık lisans metni yok;
  VERIFY). Veri yeniden dağıtılmaz (`data/` `.gitignore`'da).

## İndeks düzeni ve bölünmeler (ön kayıt 2.5, 4.3)
- Eğitim indeksleri 0–49.999: `data_batch_1` … `data_batch_5` sırasıyla;
  test indeksleri 0–9.999: `test_batch` sırasıyla.
- Sabit bölünme (tüm seed'lerde aynı): `configs/split_indices.json`
  (train / val_clean / attack_val / occluder_pool). Kural: her sınıfın
  indeksleri `default_rng(0)` ile permüte edilir; sınıf başına
  350 / 100 / 50 ayrılır, kalan eğitimdir. Listeler sınıf içi permütasyon
  sırasını korur (G5'in "ilk 200" görüntüsü buna göre seçilir).
- Test değerlendirme alt kümesi (sınıf başına 200): `configs/test_subset_indices.json`;
  `default_rng(1)`. Çekim için test **etiketleri** bir kez okundu ve
  `results/test_access_log.jsonl` dosyasına yazıldı. Ayrıca bir birim testi
  etiketleri log'suz olarak en az 4 kez daha okudu (`docs/deviations.md` DV15;
  düzeltildi; görüntü okunmadı). Test **görüntüleri**
  Faz 4'e kadar yüklenmez (`load_test_images` `phase4=True` ister).
- Boyutlar, sınıf sayımları ve kanonik SHA256'lar:
  `results/phase0/data_provenance.json`.

## Normalizasyon
Kanal ortalaması ve standart sapması yalnızca 45.000 görüntülük eğitim
bölümünden hesaplandı (`configs/normalization.json`); modellerin içinde
uygulanır. Literatürdeki sabit değerler kullanılmadı.

## Bilinen sınırlılıklar
- 32×32 piksel, 10 sınıf; sonuçlar bu veri kümesiyle sınırlıdır.
- Görüntüler internetten toplanmıştır; içerik ve etiket yanlılıkları ve
  az sayıda etiket hatası olabilir (bu çalışmada ayrıca incelenmedi).
- Test alt kümesi 2.000 görüntüdür; görüntü örneklemesinden gelen
  belirsizlik birincil aralığa görüntü bootstrap'ıyla katılır (ön kayıt 5.1).

## Ek (2026-12-03): keşifsel tekrar veri kümeleri

- **CIFAR-100 (X1):** aynı resmî kaynak ve teknik rapor (`krizhevsky2009cifar`); MD5 kontrolü `scripts/x1_setup_data.py`; bölünme, 2.000 görüntülük test alt kümesi ve kaynak bilgisi `results/x1/data_provenance.json`, `configs/test_subset_indices_x1.json`.
- **SVHN (X8):** `train_32x32.mat`, `test_32x32.mat` ("extra" kullanılmadı); resmî sayfa yalnızca ticari olmayan kullanım belirtir (`docs/licenses.md`). MD5 kontrolü ve dönüşüm `scripts/x8_convert_svhn.py`; 1.000 görüntülük test alt kümesi ve kaynak bilgisi `results/x8/data_provenance.json`, `configs/test_subset_indices_x8.json`. SVHN tariflerinde yatay çevirme yoktur (ek v2).
- Kişisel veri: CIFAR görüntüleri küçük nesne görüntüleridir; SVHN, Google Street View'dan kırpılmış ev numaralarıdır (32×32). Bu çalışma kişi veya adres düzeyinde hiçbir çıkarım yapmaz.
