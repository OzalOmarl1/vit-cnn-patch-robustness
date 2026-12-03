# Yapay Zekâ Kullanım Beyanı (AI-use statement)

Son güncelleme: 2026-11-10 (Faz A ve Faz B)

Bu belge, projenin hangi kısımlarında yapay zekâ (YZ) aracı kullanıldığını
açıkça kaydeder. Proje sahibi tüm içerikten sorumludur. YZ çıktıları proje
sahibi tarafından okunur, sorgulanır ve onaylanır.

## Kullanılan araç
- Claude Code (Anthropic), model: Claude Opus 5.5 (`claude-opus-5-5`),
  komut satırı arayüzü (CLI). Kullanım dönemi: 2026-11-10'dan itibaren.

## YZ desteğiyle yapılan işler (faz faz)

| Faz | İş | YZ'nin rolü | İnsan rolü |
|---|---|---|---|
| Başlangıç | `CLAUDE.md`, `PROGRESS.md`, git ve exFAT yardımcıları | Taslak ve kod yazımı | Kurallar, kararlar ve onay (kullanıcı) |
| A | Arama protokolü, sorgu listesi (`configs/lit_search_queries.json`) | Taslak | Gözden geçirme ve onay (bekliyor) |
| A | Literatür araçları (`scripts/littools.py`, `lit_search.py`, `lit_snowball.py`, `fetch_fulltext.py`, `verify_refs.py`, `render_search_log.py`, `build_screening.py`, `bib_from_records.py`, `restore_failed_rows.py`, `screening_manual_2026_11_10.py`, `screening_manual_v2_2026_11_10.py`) ve testleri | Kod yazımı | Gözden geçirme (bekliyor) |
| A | Web araması (Claude Code WebSearch aracı) | Aday bulma; arama motoru özetleri kanıt sayılmadı | — |
| A | Aday eleme (screening) kararları, tam metin okuma, `claim_support.tsv` | Okuma, özetleme ve elemeyi YZ yaptı; iddiaları kaynak metne karşı YZ kontrol etti | Kararların ve iddiaların kullanıcı tarafından doğrulanması (bekliyor) |
| A | Bağımsız denetim (audit) | Ayrı bir YZ alt ajanı, salt okunur denetim yaptı; bulguları birebir raporlandı | Bulguların değerlendirilmesi |
| A | `references.bib` ilk taslağı | Yöntem kaynakları hafızadan taslak; ilgili çalışmalar API kayıtlarından üretildi; tümü API ile kontrol edilir | Uyuşmazlıkların incelenmesi |
| A | `related_work.tr.md`, makale taslağı, glossary, SSS | Metin taslağı | Okuma, düzeltme, onay |
| A→B | Atıf düzeltme önerisi (`propose_bib_fixes.py`), doğrulama aracı kural değişikliği | Kod ve öneri; uygulanmadan önce diff kullanıcıya gösterildi | Kural ve diff onayı (kullanıcı) |
| B | Ön kayıt v0.1–v0.5, etik beyanı, lisans tablosu (`collect_licenses.py`), red team v1–v1.4, karar belgesi (`phaseB_decisions.tr.md`), güç tablosu (`power_table.py`, `stats_utils.py`), SSS S6–S13, yıl kuralı uygulaması (`apply_year_rule.py`), bağımsız Faz B denetimleri (v0.1–v0.5 denetimleri; her biri ayrı, salt okunur YZ alt ajanı) | Taslak, kod ve öneriler. Bazı tasarım öğeleri (birincil aralık yöntemi D5, yama boyutu kuralı D8, saldırı kalibrasyonu, kapı eşikleri G1–G6, G2/G4/G5 ayrıntıları, belirlenimcilik kapısı prosedürü) YZ denetim ajanının veya YZ'nin önerisidir | Kullanıcı kararları 2026-11-10'da dört turda verildi; denetimden ve YZ'den gelen tasarım öğeleri ikinci, üçüncü ve dördüncü turda açıkça onaylandı veya değiştirildi (`PROGRESS.md` Kararlar günlüğü). Diğer uygulama ayrıntıları (tohum dizgeleri, bölünme çekimi, kontrol listesi maddeleri gibi) YZ tarafından yazıldı ve bağımsız YZ denetimine sunuldu; kullanıcının ayrıca okuması önerilir. Dondurma kullanıcı talimatına bağlı |

| B→0 | Dondurma sonrası netleştirmeler (`docs/deviations.md` DV2–DV11), red team v1.5 | Kullanıcı 2026-11-10'da tüm onayları YZ'ye devretti (DV1): bundan sonra faz geçişleri ve ön kayıttaki onay adımları YZ'nin önerisiyle yürütülür ve kaydedilir | Kullanıcı, kayıtları sonradan okuyup onaylamaktan sorumludur |

- **X hattı (CIFAR-100, SVHN; 2026-11-24 – 2026-12-03):** ek ön kayıtların taslakları, X kodu, kuyruk betikleri, analizler ve makaledeki X paragrafları YZ asistanıyla yazıldı; iki bağımsız YZ denetimi (kod: 2026-11-25, 2026-11-28; sonuç ve metin: 2026-12-03, birebir `results/logs/x_final_audit_2026-12-03.md`) yapıldı. Veri kümesi ekleme kararları kullanıcınındır.

## Kullanılan önlemler (prosedür; söz değil)
- Atıflar script ile API kayıtlarına karşı kontrol edilir (`docs/refs_check.md`);
  bağımsızlık ve venue ayrı sütunlarda gösterilir; uyuşmazlıklar otomatik
  düzeltilmez.
- Bir makaleye bulgu atfeden her cümle `docs/claim_support.tsv` satırına
  bağlanır; kısa alıntılar yerel tam metinde birebir aranarak kontrol edildi.
- Her fazdan önce bağımsız bir YZ denetim ajanı çalışır.
- Araştırma kararları (hipotezler, eşikler, pivot) kullanıcı onayına
  sunulur.
- Bu önlemler hatayı azaltır ama sıfırlamaz: YZ'nin yaptığı okuma ve
  elemeyi kullanıcının ayrıca kontrol etmesi gerekir.

## Hatırlatma (her gönderimden önce)
- [ ] Kullanıcı, üniversitesinin YZ kullanım politikasını kontrol etti mi?
- [ ] Hedef venue'nun (konferans/dergi) YZ politikası kontrol edildi mi?
- [ ] Doktora başvurusunda yazı örneği (writing sample) olarak kullanılacaksa
      programın YZ politikası kontrol edildi mi?
