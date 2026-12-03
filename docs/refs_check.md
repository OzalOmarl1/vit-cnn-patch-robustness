# Atıf Doğrulama Raporu (refs_check)

Üretildi: `scripts/verify_refs.py`, 2026-12-03T10:51:39+00:00 (UTC). Bu dosya elle düzenlenmez.
Kaynaklar: arXiv API, Semantic Scholar API, Crossref API, DBLP API, OpenAlex API.
Kurallar: başlık benzerliği MATCH için >= 0.95, bulundu sayılması için >= 0.85; ilk yazar soyadı eşit; yıl eşit (ön baskı (preprint) kaydında ±1).
Durumlar: MATCH / MISMATCH / NOT FOUND / UNCHECKED. NOT FOUND = 'bu aramayla eşleşmedi'; 'uydurma' anlamına GELMEZ (ör. Crossref arXiv ön baskılarını veya eski bildirileri çoğu zaman içermez). Başlık benzerliği < 0.95 VE ilk yazar farklıysa kayıt başka bir makale sayılır (NOT FOUND). MISMATCH olan girdiler otomatik düzeltilmez; kullanıcıya gösterilir.
Döngüsellik notu: `note` alanında 'Metadata from API records: X' yazan girdilerde, meta verinin alındığı X kaynağındaki MATCH bağımsız kanıt değildir; bağımsız kanıt diğer kaynaklardaki MATCH'tir. `Bağımsız` sütunu bunu gösterir (Evet/Hayır).
MATCH'in anlamı: bu başlık, ilk yazar ve yılla (ön baskıda ±1) bir kayıt var. Venue (yayın yeri) durum koduna dahil DEĞİLDİR; `Venue` sütunu ayrıca gösterir: agree = eşleşen yayın kaydında ortak venue kelimesi var; differs = yayın kaydı var ama venue uyuşmuyor; not available = yalnızca ön baskı kaydı veya venue yok.

## Özet

| Durum | Sayı |
|---|---|
| MATCH | 38 |
| MISMATCH | 8 |
| NOT FOUND | 1 |
| UNCHECKED | 0 |

| Anahtar | Genel | Bağımsız | Venue | arXiv | S2 | Crossref | DBLP | OpenAlex |
|---|---|---|---|---|---|---|---|---|
| `gu2022vitpatch` | **MATCH** | Evet | agree | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| `fu2022patchfool` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `bai2021transformers` | **MATCH** | Evet | agree | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `pinto2022impartial` | **MATCH** | Evet | agree | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| `he2016resnet` | **MISMATCH** | Evet | agree | MATCH | MISMATCH | MATCH | UNCHECKED | MATCH |
| `dosovitskiy2021vit` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `touvron2021deit` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `krizhevsky2009cifar` | **MATCH** | Evet | not available | NOT FOUND | MATCH | NOT FOUND | UNCHECKED | MATCH |
| `mu2021robustselfattention` | **NOT FOUND** | Hayır | not available | NOT FOUND | UNCHECKED | NOT FOUND | UNCHECKED | NOT FOUND |
| `netzer2011svhn` | **MATCH** | Evet | not available | NOT FOUND | MATCH | NOT FOUND | UNCHECKED | MATCH |
| `madry2018pgd` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `brown2017patch` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `karmon2018lavan` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `carlini2017cw` | **MATCH** | Evet | agree | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| `athalye2018obfuscated` | **MATCH** | Evet | agree | MATCH | MATCH | NOT FOUND | UNCHECKED | MATCH |
| `polyak1964momentum` | **MATCH** | Evet | agree | NOT FOUND | MATCH | MATCH | UNCHECKED | MATCH |
| `sutskever2013momentum` | **MATCH** | Evet | agree | NOT FOUND | MATCH | NOT FOUND | UNCHECKED | MATCH |
| `loshchilov2017sgdr` | **MISMATCH** | Evet | not available | MATCH | MISMATCH | NOT FOUND | UNCHECKED | MATCH |
| `krogh1991weightdecay` | **MISMATCH** | Evet | agree | NOT FOUND | MATCH | NOT FOUND | UNCHECKED | MISMATCH |
| `kingma2015adam` | **MATCH** | Evet | not available | MATCH | MATCH | NOT FOUND | UNCHECKED | MATCH |
| `loshchilov2019adamw` | **MISMATCH** | Hayır | not available | MISMATCH | NOT FOUND | NOT FOUND | UNCHECKED | MISMATCH |
| `goyal2017warmup` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `cubuk2020randaugment` | **MATCH** | Evet | agree | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| `zhang2018mixup` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `yun2019cutmix` | **MATCH** | Evet | agree | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| `szegedy2016labelsmoothing` | **MATCH** | Evet | agree | MATCH | MATCH | MATCH | UNCHECKED | MATCH |
| `efron1979bootstrap` | **MISMATCH** | Evet | agree | NOT FOUND | UNCHECKED | MISMATCH | UNCHECKED | MATCH |
| `croce2022interplay` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `tang2021robustart` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `lee2023patchmixing` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `shao2022vitadv` | **MATCH** | Evet | agree | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `mahmood2021vitadv` | **MATCH** | Evet | agree | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| `naseer2021intriguing` | **MATCH** | Evet | differs | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `paul2022robustlearners` | **MATCH** | Evet | agree | MATCH | MATCH | MATCH | UNCHECKED | MATCH |
| `bhojanapalli2021understanding` | **MATCH** | Evet | agree | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| `benz2021mixer` | **MATCH** | Evet | agree | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| `joshi2021token` | **MATCH** | Evet | not available | MATCH | MATCH | NOT FOUND | UNCHECKED | MATCH |
| `lovisotto2022attention` | **MATCH** | Evet | agree | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| `wang2022cnnsrobust` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `liu2023aresbench` | **MISMATCH** | Evet | agree | MATCH | MISMATCH | MISMATCH | UNCHECKED | MATCH |
| `shao2023gpatch` | **MATCH** | Evet | not available | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| `jain2024aas` | **MATCH** | Evet | agree | NOT FOUND | MATCH | MATCH | UNCHECKED | MATCH |
| `soniya2024vitpatch` | **MATCH** | Evet | agree | NOT FOUND | UNCHECKED | MATCH | UNCHECKED | MATCH |
| `tian2024vitdesign` | **MISMATCH** | Evet | agree | NOT FOUND | MATCH | MATCH | UNCHECKED | MISMATCH |
| `liu2023transformerrobust` | **MISMATCH** | Evet | agree | NOT FOUND | MISMATCH | MATCH | UNCHECKED | MISMATCH |
| `yang2020patchattack` | **MATCH** | Evet | agree | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| `mitchell2019modelcards` | **MATCH** | Evet | agree | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |

## Ayrıntılar (iddia edilen vs dönen)

### `gu2022vitpatch` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Are Vision Transformers Robust to Patch Perturbations? | Are Vision Transformers Robust to Patch Perturbations? | — | Are Vision Transformers Robust to Patch Perturbations? | — | Are Vision Transformers Robust to Patch Perturbations? |
| authors | Gu, Jindong; Tresp, Volker; Qin, Yao | Jindong Gu; Volker Tresp; Yao Qin | — | Jindong Gu; Volker Tresp; Yao Qin | — | Jindong Gu; Volker Tresp; Yao Qin |
| year | 2022 | 2021 | — | 2022 | — | 2022 |
| venue | Computer Vision – ECCV 2022 | European Conference on Computer Vision (ECCV) , 2022 | — | Lecture Notes in Computer Science | — | Lecture notes in computer science |
| id | arXiv:2111.10659 | arxiv:2111.10659 | — | doi:10.1007/978-3-031-19775-8_24 | — | doi:10.1007/978-3-031-19775-8_24, openalex:W3217804443 |
| status | | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2111.10659?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `fu2022patchfool` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Patch-Fool: Are Vision Transformers Always Robust Against Adversarial Perturbations? | Patch-Fool: Are Vision Transformers Always Robust Against Adversarial Perturbations? | — | — | — | Patch-Fool: Are Vision Transformers Always Robust Against Adversarial Perturbations? |
| authors | Fu, Yonggan; Zhang, Shunyao; Wu, Shang; … (+2) | Yonggan Fu; Shunyao Zhang; Shang Wu; … (+2) | — | — | — | Yonggan Fu; Shunyao Zhang; Wu, Shang; … (+2) |
| year | 2022 | 2022 | — | — | — | 2022 |
| venue | International Conference on Learning Representations (ICLR) | arXiv | — | — | — | arXiv |
| id | arXiv:2203.08392 | arxiv:2203.08392 | — | — | — | arxiv:2203.08392, doi:10.48550/arxiv.2203.08392, openalex:W4221158218 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2203.08392?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `bai2021transformers` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Are Transformers More Robust Than CNNs? | Are Transformers More Robust Than CNNs? | — | — | — | Are Transformers More Robust Than CNNs? |
| authors | Bai, Yutong; Mei, Jieru; Yuille, Alan; … (+1) | Yutong Bai; Jieru Mei; Alan Yuille; … (+1) | — | — | — | Yutong Bai; Jieru Mei; Alan Yuille; … (+1) |
| year | 2021 | 2021 | — | — | — | 2021 |
| venue | Advances in Neural Information Processing Systems (NeurIPS) | arXiv | — | — | — | neural information processing systems |
| id | arXiv:2111.05464 | arxiv:2111.05464 | — | — | — | arxiv:2111.05464, doi:10.48550/arxiv.2111.05464, openalex:W3214243459 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2111.05464?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `pinto2022impartial` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | An Impartial Take to the CNN vs Transformer Robustness Contest | An Impartial Take to the CNN vs Transformer Robustness Contest | — | An Impartial Take to the CNN vs Transformer Robustness Contest | — | An Impartial Take to the CNN vs Transformer Robustness Contest |
| authors | Pinto, Francesco; Torr, Philip H. S.; Dokania, Puneet K. | Francesco Pinto; Philip H. S. Torr; Puneet K. Dokania | — | Francesco Pinto; Philip H. S. Torr; Puneet K. Dokania | — | Francesco Pinto; Philip H. S. Torr; Puneet K. Dokania |
| year | 2022 | 2022 | — | 2022 | — | 2022 |
| venue | Computer Vision – ECCV 2022 | ECCV 2022 | — | Lecture Notes in Computer Science | — | Lecture notes in computer science |
| id | arXiv:2207.11347 | arxiv:2207.11347 | — | doi:10.1007/978-3-031-19778-9_27 | — | doi:10.1007/978-3-031-19778-9_27, openalex:W4312423415 |
| status | | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2207.11347?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `he2016resnet` — MISMATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Deep Residual Learning for Image Recognition | Deep Residual Learning for Image Recognition | Deep Residual Learning for Image Recognition | Deep Residual Learning for Image Recognition | — | Deep Residual Learning for Image Recognition |
| authors | He, Kaiming; Zhang, Xiangyu; Ren, Shaoqing; … (+1) | Kaiming He; Xiangyu Zhang; Shaoqing Ren; … (+1) | Kaiming He; X. Zhang; Shaoqing Ren; … (+1) | Kaiming He; Xiangyu Zhang; Shaoqing Ren; … (+1) | — | Kaiming He; Xiangyu Zhang; Shaoqing Ren; … (+1) |
| year | 2016 | 2015 | 2015 | 2016 | — | 2015 |
| venue | 2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR) | arXiv | Computer Vision and Pattern Recognition | 2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR) | — | arXiv |
| id | arXiv:1512.03385 | arxiv:1512.03385 | arxiv:1512.03385, doi:10.1109/cvpr.2016.90, dblp:conf/cvpr/HeZRS16, s2:2c03df8b48bf3fa39054345bafabfeff15bfd11d | doi:10.1109/cvpr.2016.90 | — | arxiv:1512.03385, doi:10.48550/arxiv.1512.03385, openalex:W2949650786 |
| status | | MATCH | MISMATCH | MATCH | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | year 2016 vs 2015 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | preprint year differs by 1 |

### `dosovitskiy2021vit` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale | An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale | — | — | — | An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale |
| authors | Dosovitskiy, Alexey; Beyer, Lucas; Kolesnikov, Alexander; … (+9) | Alexey Dosovitskiy; Lucas Beyer; Alexander Kolesnikov; … (+9) | — | — | — | Alexey Dosovitskiy; Lucas Beyer; Alexander Kolesnikov; … (+9) |
| year | 2021 | 2020 | — | — | — | 2020 |
| venue | International Conference on Learning Representations (ICLR) | arXiv | — | — | — | arXiv |
| id | arXiv:2010.11929 | arxiv:2010.11929 | — | — | — | arxiv:2010.11929, doi:10.48550/arxiv.2010.11929, openalex:W3094502228 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2010.11929?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | preprint year differs by 1 |

### `touvron2021deit` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Training Data-Efficient Image Transformers \& Distillation Through Attention | Training data-efficient image transformers & distillation through attention | — | — | — | Training data-efficient image transformers & distillation through attention |
| authors | Touvron, Hugo; Cord, Matthieu; Douze, Matthijs; … (+3) | Hugo Touvron; Matthieu Cord; Matthijs Douze; … (+3) | — | — | — | Hugo Touvron; Matthieu Cord; Matthijs Douze; … (+3) |
| year | 2021 | 2020 | — | — | — | 2020 |
| venue | International Conference on Machine Learning (ICML) | arXiv | — | — | — | arXiv |
| id | arXiv:2012.12877 | arxiv:2012.12877 | — | — | — | arxiv:2012.12877, doi:10.48550/arxiv.2012.12877, openalex:W3116489684 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2012.12877?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | preprint year differs by 1 |

### `krizhevsky2009cifar` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Learning Multiple Layers of Features from Tiny Images | — | Learning Multiple Layers of Features from Tiny Images | — | — | Learning Multiple Layers of Features from Tiny Images |
| authors | Krizhevsky, Alex | — | A. Krizhevsky | — | — | Alex Krizhevsky |
| year | 2009 | — | 2009 | — | — | 2009 |
| venue | University of Toronto | — |  | — | — |  |
| id |  | — | s2:5d90f06bb70a0a3dced62413346235c02b1aa086 | — | — | openalex:W3118608800 |
| status | | NOT FOUND | MATCH | NOT FOUND | UNCHECKED | MATCH |
| notes | |  |  |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `mu2021robustselfattention` — NOT FOUND

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Defending against Adversarial Patches with Robust Self-Attention | — | — | — | — | — |
| authors | Mu, Norman; Wagner, David | — | — | — | — | — |
| year | 2021 | — | — | — | — | — |
| venue | ICML 2021 Workshop on Uncertainty and Robustness in Deep Learning | — | — | — | — | — |
| id |  | — | — | — | — | — |
| status | | NOT FOUND | UNCHECKED | NOT FOUND | UNCHECKED | NOT FOUND |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/search/match?query=Defending+against+Adversarial |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `netzer2011svhn` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Reading Digits in Natural Images with Unsupervised Feature Learning | — | Reading Digits in Natural Images with Unsupervised Feature Learning | — | — | Reading Digits in Natural Images with Unsupervised Feature Learning |
| authors | Netzer, Yuval; Wang, Tao; Coates, Adam; … (+3) | — | Y. Netzer; Tao Wang; A. Coates; … (+3) | — | — | Yuval Netzer; Tao Wang; Adam Coates; … (+3) |
| year | 2011 | — | 2011 | — | — | 2011 |
| venue | NIPS Workshop on Deep Learning and Unsupervised Feature Learning | — |  | — | — |  |
| id |  | — | s2:02227c94dd41fe0b439e050d377b0beb5d427cda | — | — | openalex:W2335728318 |
| status | | NOT FOUND | MATCH | NOT FOUND | UNCHECKED | MATCH |
| notes | |  |  |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `madry2018pgd` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Towards Deep Learning Models Resistant to Adversarial Attacks | Towards Deep Learning Models Resistant to Adversarial Attacks | — | — | — | Towards Deep Learning Models Resistant to Adversarial Attacks |
| authors | Madry, Aleksander; Makelov, Aleksandar; Schmidt, Ludwig; … (+2) | Aleksander Madry; Aleksandar Makelov; Ludwig Schmidt; … (+2) | — | — | — | Aleksander Mądry; Aleksandar Makelov; Ludwig Schmidt; … (+2) |
| year | 2018 | 2017 | — | — | — | 2017 |
| venue | International Conference on Learning Representations (ICLR) | arXiv | — | — | — | arXiv |
| id | arXiv:1706.06083 | arxiv:1706.06083 | — | — | — | arxiv:1706.06083, doi:10.48550/arxiv.1706.06083, openalex:W2640329709 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/search/match?query=Towards+Deep+Learning+Models+ |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | preprint year differs by 1 |

### `brown2017patch` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Adversarial Patch | Adversarial Patch | — | — | — | Adversarial Patch |
| authors | Brown, Tom B.; Man{\'e}, Dandelion; Roy, Aurko; … (+2) | Tom B. Brown; Dandelion Mané; Aurko Roy; … (+2) | — | — | — | Brown, Tom B.; Dandelion Mané; Aurko Roy; … (+2) |
| year | 2017 | 2017 | — | — | — | 2017 |
| venue |  | arXiv | — | — | — | arXiv |
| id | arXiv:1712.09665 | arxiv:1712.09665 | — | — | — | arxiv:1712.09665, doi:10.48550/arxiv.1712.09665, openalex:W4294517337 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/search/match?query=Adversarial+Patch&fields=titl |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `karmon2018lavan` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | LaVAN: Localized and Visible Adversarial Noise | LaVAN: Localized and Visible Adversarial Noise | — | — | — | LaVAN: Localized and Visible Adversarial Noise |
| authors | Karmon, Danny; Zoran, Daniel; Goldberg, Yoav | Danny Karmon; Daniel Zoran; Yoav Goldberg | — | — | — | Danny Karmon; Daniel Zoran; Yoav Goldberg |
| year | 2018 | 2018 | — | — | — | 2018 |
| venue | International Conference on Machine Learning (ICML) | arXiv | — | — | — | arXiv |
| id | arXiv:1801.02608 | arxiv:1801.02608 | — | — | — | arxiv:1801.02608, doi:10.48550/arxiv.1801.02608, openalex:W2783237807 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/search/match?query=LaVAN%3A+Localized+and+Visibl |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `carlini2017cw` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Towards Evaluating the Robustness of Neural Networks | Towards Evaluating the Robustness of Neural Networks | — | Towards Evaluating the Robustness of Neural Networks | — | Towards Evaluating the Robustness of Neural Networks |
| authors | Carlini, Nicholas; Wagner, David | Nicholas Carlini; David Wagner | — | Nicholas Carlini; David Wagner | — | Nicholas Carlini; David Wagner |
| year | 2017 | 2016 | — | 2017 | — | 2017 |
| venue | 2017 IEEE Symposium on Security and Privacy (SP) | arXiv | — | 2017 IEEE Symposium on Security and Privacy (SP) | — | IEEE Symposium on Security and Privacy (S&P) |
| id | arXiv:1608.04644 | arxiv:1608.04644 | — | doi:10.1109/sp.2017.49 | — | doi:10.1109/sp.2017.49, openalex:W2516574342 |
| status | | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/search/match?query=Towards+Evaluating+the+Robust |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `athalye2018obfuscated` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Obfuscated Gradients Give a False Sense of Security: Circumventing Defenses to Adversarial Examples | Obfuscated Gradients Give a False Sense of Security: Circumventing Defenses to Adversarial Examples | Obfuscated Gradients Give a False Sense of Security: Circumventing Defenses to Adversarial Examples | — | — | Obfuscated Gradients Give a False Sense of Security: Circumventing Defenses to Adversarial Examples |
| authors | Athalye, Anish; Carlini, Nicholas; Wagner, David | Anish Athalye; Nicholas Carlini; David Wagner | Anish Athalye; Nicholas Carlini; D. Wagner | — | — | Anish Athalye; Nicholas Carlini; David Wagner |
| year | 2018 | 2018 | 2018 | — | — | 2018 |
| venue | International Conference on Machine Learning (ICML) | arXiv | International Conference on Machine Learning | — | — | International Conference on Machine Learning |
| id | arXiv:1802.00420 | arxiv:1802.00420 | arxiv:1802.00420, doi:10.48550/arXiv.1802.00420, dblp:conf/icml/AthalyeC018, s2:651adaa058f821a890f2c5d1053d69eb481a8352 | — | — | arxiv:1802.00420, doi:10.48550/arxiv.1802.00420, openalex:W2787708942 |
| status | | MATCH | MATCH | NOT FOUND | UNCHECKED | MATCH |
| notes | |  |  |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `polyak1964momentum` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Some Methods of Speeding Up the Convergence of Iteration Methods | — | Some methods of speeding up the convergence of iteration methods | Some methods of speeding up the convergence of iteration methods | — | Some methods of speeding up the convergence of iteration methods |
| authors | Polyak, Boris T. | — | Boris Polyak | B.T. Polyak | — | Boris T. Polyak |
| year | 1964 | — | 1964 | 1964 | — | 1964 |
| venue | USSR Computational Mathematics and Mathematical Physics | — |  | USSR Computational Mathematics and Mathematical Physics | — | USSR Computational Mathematics and Mathematical Physics |
| id | 10.1016/0041-5553(64)90137-5 | — | doi:10.1016/0041-5553(64)90137-5, s2:4b53e3f719ff983eef867c6d8deac5dbe38aecb4 | doi:10.1016/0041-5553(64)90137-5 | — | doi:10.1016/0041-5553(64)90137-5, openalex:W1988720110 |
| status | | NOT FOUND | MATCH | MATCH | UNCHECKED | MATCH |
| notes | |  |  |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `sutskever2013momentum` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | On the Importance of Initialization and Momentum in Deep Learning | — | On the importance of initialization and momentum in deep learning | — | — | On the importance of initialization and momentum in deep learning |
| authors | Sutskever, Ilya; Martens, James; Dahl, George; … (+1) | — | I. Sutskever; James Martens; G. Dahl; … (+1) | — | — | Ilya Sutskever; James Martens; George E. Dahl; … (+1) |
| year | 2013 | — | 2013 | — | — | 2013 |
| venue | International Conference on Machine Learning (ICML) | — | International Conference on Machine Learning | — | — | International Conference on Machine Learning |
| id |  | — | dblp:conf/icml/SutskeverMDH13, s2:aa7bfd2304201afbb19971ebde87b17e40242e91 | — | — | openalex:W104184427 |
| status | | NOT FOUND | MATCH | NOT FOUND | UNCHECKED | MATCH |
| notes | |  |  |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `loshchilov2017sgdr` — MISMATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | SGDR: Stochastic Gradient Descent with Warm Restarts | SGDR: Stochastic Gradient Descent with Warm Restarts | SGDR: Stochastic Gradient Descent with Warm Restarts | — | — | SGDR: Stochastic Gradient Descent with Warm Restarts |
| authors | Loshchilov, Ilya; Hutter, Frank | Ilya Loshchilov; Frank Hutter | Ilya Loshchilov; F. Hutter | — | — | Ilya Loshchilov; Frank Hutter |
| year | 2017 | 2016 | 2016 | — | — | 2016 |
| venue | International Conference on Learning Representations (ICLR) | arXiv | International Conference on Learning Representations | — | — | arXiv |
| id | arXiv:1608.03983 | arxiv:1608.03983 | arxiv:1608.03983, dblp:conf/iclr/LoshchilovH17, s2:b022f2a277a4bf5f42382e86e4380b96340b9e86 | — | — | arxiv:1608.03983, doi:10.48550/arxiv.1608.03983, openalex:W2518108298 |
| status | | MATCH | MISMATCH | NOT FOUND | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | year 2017 vs 2016 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | preprint year differs by 1 |

### `krogh1991weightdecay` — MISMATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | A Simple Weight Decay Can Improve Generalization | — | A Simple Weight Decay Can Improve Generalization | — | — | A Simple Weight Decay Can Improve Generalization |
| authors | Krogh, Anders; Hertz, John A. | — | A. Krogh; J. Hertz | — | — | Anders Krogh; John Hertz |
| year | 1991 | — | 1991 | — | — |  |
| venue | Advances in Neural Information Processing Systems (NIPS) | — | Neural Information Processing Systems | — | — |  |
| id |  | — | dblp:conf/nips/KroghH91, s2:48e1de7d085808004d5f0493d486669a3d2930b5 | — | — | openalex:W2144513243 |
| status | | NOT FOUND | MATCH | NOT FOUND | UNCHECKED | MISMATCH |
| notes | |  |  |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | year missing; year 1991 vs None |

### `kingma2015adam` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Adam: A Method for Stochastic Optimization | Adam: A Method for Stochastic Optimization | Adam: A Method for Stochastic Optimization | — | — | Adam: A Method for Stochastic Optimization |
| authors | Kingma, Diederik P.; Ba, Jimmy | Diederik P. Kingma; Jimmy Ba | Diederik P. Kingma; Jimmy Ba | — | — | D.P. Kingma; L.J. Ba |
| year | 2014 | 2014 | 2014 | — | — | 2015 |
| venue |  | arXiv | International Conference on Learning Representations | — | — | UvA-DARE (University of Amsterdam) |
| id | arXiv:1412.6980 | arxiv:1412.6980 | arxiv:1412.6980, doi:10.48550/arXiv.1412.6980, dblp:journals/corr/KingmaB14, s2:cf5cf758f1b00214d70e34f8a57813557dc03e17 | — | — | arxiv:1412.6980, doi:10.48550/arxiv.1412.6980, openalex:W2964121744 |
| status | | MATCH | MATCH | NOT FOUND | UNCHECKED | MATCH |
| notes | |  |  | closest record differs (title similarity 0.879, first author 'kingma' vs 'falbel') | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | preprint year differs by 1 |

### `loshchilov2019adamw` — MISMATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Decoupled Weight Decay Regularization | Decoupled Weight Decay Regularization | — | — | — | Decoupled Weight Decay Regularization |
| authors | Loshchilov, Ilya; Hutter, Frank | Ilya Loshchilov; Frank Hutter | — | — | — | Ilya Loshchilov; Frank Hutter |
| year | 2019 | 2017 | — | — | — | 2017 |
| venue | International Conference on Learning Representations (ICLR) | arXiv | — | — | — | arXiv |
| id | arXiv:1711.05101 | arxiv:1711.05101 | — | — | — | arxiv:1711.05101, doi:10.48550/arxiv.1711.05101, openalex:W2908510526 |
| status | | MISMATCH | NOT FOUND | NOT FOUND | UNCHECKED | MISMATCH |
| notes | | year 2019 vs 2017 |  |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | year 2019 vs 2017 |

### `goyal2017warmup` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Accurate, Large Minibatch SGD: Training ImageNet in 1 Hour | Accurate, Large Minibatch SGD: Training ImageNet in 1 Hour | — | — | — | Accurate, Large Minibatch SGD: Training ImageNet in 1 Hour |
| authors | Goyal, Priya; Doll{\'a}r, Piotr; Girshick, Ross; … (+6) | Priya Goyal; Piotr Dollár; Ross Girshick; … (+6) | — | — | — | Priya Goyal; Piotr Dollár; Ross Girshick; … (+6) |
| year | 2017 | 2017 | — | — | — | 2017 |
| venue |  | arXiv | — | — | — | arXiv |
| id | arXiv:1706.02677 | arxiv:1706.02677 | — | — | — | arxiv:1706.02677, doi:10.48550/arxiv.1706.02677, openalex:W2622263826 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:1706.02677?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `cubuk2020randaugment` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | RandAugment: Practical Automated Data Augmentation with a Reduced Search Space | RandAugment: Practical automated data augmentation with a reduced search space | — | Randaugment: Practical automated data augmentation with a reduced search space | — | Randaugment: Practical automated data augmentation with a reduced search space |
| authors | Cubuk, Ekin D.; Zoph, Barret; Shlens, Jonathon; … (+1) | Ekin D. Cubuk; Barret Zoph; Jonathon Shlens; … (+1) | — | Ekin D. Cubuk; Barret Zoph; Jonathon Shlens; … (+1) | — | Ekin D. Cubuk; Barret Zoph; Jonathon Shlens; … (+1) |
| year | 2020 | 2019 | — | 2020 | — | 2020 |
| venue | 2020 IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW) | arXiv | — | 2020 IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW) | — | IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW) |
| id | arXiv:1909.13719 | arxiv:1909.13719 | — | doi:10.1109/cvprw50498.2020.00359 | — | doi:10.1109/cvprw50498.2020.00359, openalex:W2993466051 |
| status | | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:1909.13719?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `zhang2018mixup` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | mixup: Beyond Empirical Risk Minimization | mixup: Beyond Empirical Risk Minimization | — | — | — | mixup: Beyond Empirical Risk Minimization |
| authors | Zhang, Hongyi; Cisse, Moustapha; Dauphin, Yann N.; … (+1) | Hongyi Zhang; Moustapha Cisse; Yann N. Dauphin; … (+1) | — | — | — | Hongyi Zhang; Moustapha Cissé; Yann Dauphin; … (+1) |
| year | 2018 | 2017 | — | — | — | 2017 |
| venue | International Conference on Learning Representations (ICLR) | arXiv | — | — | — | arXiv |
| id | arXiv:1710.09412 | arxiv:1710.09412 | — | — | — | arxiv:1710.09412, doi:10.48550/arxiv.1710.09412, openalex:W2765407302 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:1710.09412?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | preprint year differs by 1 |

### `yun2019cutmix` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | CutMix: Regularization Strategy to Train Strong Classifiers with Localizable Features | CutMix: Regularization Strategy to Train Strong Classifiers with Localizable Features | — | CutMix: Regularization Strategy to Train Strong Classifiers With Localizable Features | — | CutMix: Regularization Strategy to Train Strong Classifiers With Localizable Features |
| authors | Yun, Sangdoo; Han, Dongyoon; Oh, Seong Joon; … (+3) | Sangdoo Yun; Dongyoon Han; Seong Joon Oh; … (+3) | — | Sangdoo Yun; Dongyoon Han; Sanghyuk Chun; … (+3) | — | Sangdoo Yun; Dongyoon Han; Sanghyuk Chun; … (+3) |
| year | 2019 | 2019 | — | 2019 | — | 2019 |
| venue | 2019 IEEE/CVF International Conference on Computer Vision (ICCV) | arXiv | — | 2019 IEEE/CVF International Conference on Computer Vision (ICCV) | — | IEEE/CVF International Conference on Computer Vision (ICCV) |
| id | arXiv:1905.04899 | arxiv:1905.04899 | — | doi:10.1109/iccv.2019.00612 | — | doi:10.1109/iccv.2019.00612, openalex:W2992308087 |
| status | | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:1905.04899?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `szegedy2016labelsmoothing` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Rethinking the Inception Architecture for Computer Vision | Rethinking the Inception Architecture for Computer Vision | Rethinking the Inception Architecture for Computer Vision | Rethinking the Inception Architecture for Computer Vision | — | Rethinking the Inception Architecture for Computer Vision |
| authors | Szegedy, Christian; Vanhoucke, Vincent; Ioffe, Sergey; … (+2) | Christian Szegedy; Vincent Vanhoucke; Sergey Ioffe; … (+2) | C. Szegedy; Vincent Vanhoucke; S. Ioffe; … (+2) | Christian Szegedy; Vincent Vanhoucke; Sergey Ioffe; … (+2) | — | Christian Szegedy; Vincent Vanhoucke; Sergey Ioffe; … (+2) |
| year | 2016 | 2015 | 2015 | 2016 | — | 2015 |
| venue | 2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR) | arXiv | Computer Vision and Pattern Recognition | 2016 IEEE Conference on Computer Vision and Pattern Recognition (CVPR) | — | arXiv |
| id | arXiv:1512.00567 | arxiv:1512.00567 | arxiv:1512.00567, doi:10.48550/arXiv.1512.00567, dblp:journals/corr/SzegedyVISW15, s2:23ffaa0fe06eae05817f527a47ac3291077f9e58 | doi:10.1109/cvpr.2016.308 | — | arxiv:1512.00567, doi:10.48550/arxiv.1512.00567, openalex:W2949605076 |
| status | | MATCH | MATCH | MATCH | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | preprint year differs by 1 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | preprint year differs by 1 |

### `efron1979bootstrap` — MISMATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Bootstrap Methods: Another Look at the Jackknife | — | — | Bootstrap Methods: Another Look at the Jackknife | — | Bootstrap Methods: Another Look at the Jackknife |
| authors | Efron, Bradley | — | — | David Hinkley | — | Bradley Efron |
| year | 1979 | — | — | 2008 | — | 1979 |
| venue | The Annals of Statistics | — | — | Springer Series in Statistics | — | The Annals of Statistics |
| id | 10.1214/aos/1176344552 | — | — | doi:10.1007/978-0-387-75692-9_9 | — | doi:10.1214/aos/1176344552, openalex:W2117897510 |
| status | | NOT FOUND | UNCHECKED | MISMATCH | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/search/match?query=Bootstrap+Methods%3A+Another+ | first author 'efron' vs 'hinkley'; year 1979 vs 2008 | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `croce2022interplay` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | On the interplay of adversarial robustness and architecture components: patches, convolution and attention | On the interplay of adversarial robustness and architecture components: patches, convolution and attention | — | — | — | On the interplay of adversarial robustness and architecture components: patches, convolution and attention |
| authors | Francesco Croce; Matthias Hein | Francesco Croce; Matthias Hein | — | — | — | Francesco Croce; Matthias Hein |
| year | 2022 | 2022 | — | — | — | 2022 |
| venue |  | arXiv | — | — | — | arXiv |
| id | arXiv:2209.06953 | arxiv:2209.06953 | — | — | — | arxiv:2209.06953, doi:10.48550/arxiv.2209.06953, openalex:W4297846898 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2209.06953?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `tang2021robustart` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | RobustART: Benchmarking Robustness on Architecture Design and Training Techniques | RobustART: Benchmarking Robustness on Architecture Design and Training Techniques | — | — | — | RobustART: Benchmarking Robustness on Architecture Design and Training Techniques |
| authors | Shiyu Tang; Ruihao Gong; Yan Wang; … (+9) | Shiyu Tang; Ruihao Gong; Yan Wang; … (+9) | — | — | — | Shiyu Tang; Ruihao Gong; Yan Wang; … (+9) |
| year | 2021 | 2021 | — | — | — | 2021 |
| venue |  | arXiv | — | — | — | arXiv |
| id | arXiv:2109.05211 | arxiv:2109.05211 | — | — | — | arxiv:2109.05211, doi:10.48550/arxiv.2109.05211, openalex:W3200643978 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2109.05211?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `lee2023patchmixing` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Hardwiring ViT Patch Selectivity into CNNs using Patch Mixing | Hardwiring ViT Patch Selectivity into CNNs using Patch Mixing | — | — | — | Hardwiring ViT Patch Selectivity into CNNs using Patch Mixing |
| authors | Ariel N. Lee; Sarah Adel Bargal; Janavi Kasera; … (+3) | Ariel N. Lee; Sarah Adel Bargal; Janavi Kasera; … (+3) | — | — | — | Ariel N. Lee; Sarah Adel Bargal; Janavi Kasera; … (+3) |
| year | 2023 | 2023 | — | — | — | 2023 |
| venue |  | arXiv | — | — | — | arXiv |
| id | arXiv:2306.17848 | arxiv:2306.17848 | — | — | — | arxiv:2306.17848, doi:10.48550/arxiv.2306.17848, openalex:W4383048062 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2306.17848?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `shao2022vitadv` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | On the Adversarial Robustness of Vision Transformers | On the Adversarial Robustness of Vision Transformers | — | — | — | On the Adversarial Robustness of Vision Transformers |
| authors | Rulin Shao; Zhouxing Shi; Jinfeng Yi; … (+2) | Rulin Shao; Zhouxing Shi; Jinfeng Yi; … (+2) | — | — | — | Rulin Shao; Zhouxing Shi; Jinfeng Yi; … (+2) |
| year | 2022 | 2021 | — | — | — | 2022 |
| venue | Transactions on Machine Learning Research | arXiv | — | — | — | Transactions on machine learning research |
| id | arXiv:2103.15670 | arxiv:2103.15670 | — | — | — | arxiv:2103.15670, doi:10.48550/arxiv.2103.15670, openalex:W4308245819 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2103.15670?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `mahmood2021vitadv` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | On the Robustness of Vision Transformers to Adversarial Examples | On the Robustness of Vision Transformers to Adversarial Examples | — | On the Robustness of Vision Transformers to Adversarial Examples | — | On the Robustness of Vision Transformers to Adversarial Examples |
| authors | Kaleel Mahmood; Rigel Mahmood; Marten van Dijk | Kaleel Mahmood; Rigel Mahmood; Marten van Dijk | — | Kaleel Mahmood; Rigel Mahmood; Marten van Dijk | — | Kaleel Mahmood; Rigel Mahmood; Marten van Dijk |
| year | 2021 | 2021 | — | 2021 | — | 2021 |
| venue | 2021 IEEE/CVF International Conference on Computer Vision (ICCV) | arXiv | — | 2021 IEEE/CVF International Conference on Computer Vision (ICCV) | — | arXiv |
| id | arXiv:2104.02610 | arxiv:2104.02610 | — | doi:10.1109/iccv48922.2021.00774 | — | arxiv:2104.02610, doi:10.48550/arxiv.2104.02610, openalex:W3204214143 |
| status | | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2104.02610?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `naseer2021intriguing` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Intriguing Properties of Vision Transformers | Intriguing Properties of Vision Transformers | — | — | — | Intriguing Properties of Vision Transformers |
| authors | Muzammal Naseer; Kanchana Ranasinghe; Salman Khan; … (+3) | Muzammal Naseer; Kanchana Ranasinghe; Salman Khan; … (+3) | — | — | — | Muzammal Naseer; Kanchana Ranasinghe; Salman Hameed Khan; … (+3) |
| year | 2021 | 2021 | — | — | — | 2021 |
| venue | Advances in Neural Information Processing Systems (NeurIPS) | arXiv | — | — | — | Monash University Research Portal (Monash University) |
| id | arXiv:2105.10497 | arxiv:2105.10497 | — | — | — | arxiv:2105.10497, doi:10.48550/arxiv.2105.10497, openalex:W3164024107 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2105.10497?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `paul2022robustlearners` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Vision Transformers Are Robust Learners | Vision Transformers are Robust Learners | Vision Transformers are Robust Learners | Vision Transformers Are Robust Learners | — | Vision Transformers Are Robust Learners |
| authors | Paul, Sayak; Chen, Pin-Yu | Sayak Paul; Pin-Yu Chen | Sayak Paul; Pin-Yu Chen | Sayak Paul; Pin-Yu Chen | — | Sayak Paul; Pin‐Yu Chen |
| year | 2022 | 2021 | 2021 | 2022 | — | 2022 |
| venue | Proceedings of the AAAI Conference on Artificial Intelligence | arXiv | AAAI Conference on Artificial Intelligence | Proceedings of the AAAI Conference on Artificial Intelligence | — | Proceedings of the AAAI Conference on Artificial Intelligence |
| id | 10.1609/aaai.v36i2.20103 | arxiv:2105.07581 | arxiv:2105.07581, doi:10.48550/arXiv.2105.07581, dblp:journals/corr/abs-2105-07581, s2:5e4f03f68c6867d850f457dc5cc36738e5dff6c1 | doi:10.1609/aaai.v36i2.20103 | — | doi:10.1609/aaai.v36i2.20103, openalex:W3161120562 |
| status | | MATCH | MATCH | MATCH | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | preprint year differs by 1 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `bhojanapalli2021understanding` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Understanding Robustness of Transformers for Image Classification | Understanding Robustness of Transformers for Image Classification | — | Understanding Robustness of Transformers for Image Classification | — | Understanding Robustness of Transformers for Image Classification |
| authors | Srinadh Bhojanapalli; Ayan Chakrabarti; Daniel Gläsner; … (+3) | Srinadh Bhojanapalli; Ayan Chakrabarti; Daniel Glasner; … (+3) | — | Srinadh Bhojanapalli; Ayan Chakrabarti; Daniel Glasner; … (+3) | — | Srinadh Bhojanapalli; Ayan Chakrabarti; Daniel Gläsner; … (+3) |
| year | 2021 | 2021 | — | 2021 | — | 2021 |
| venue | 2021 IEEE/CVF International Conference on Computer Vision (ICCV) | arXiv | — | 2021 IEEE/CVF International Conference on Computer Vision (ICCV) | — | arXiv |
| id | arXiv:2103.14586 | arxiv:2103.14586 | — | doi:10.1109/iccv48922.2021.01007 | — | arxiv:2103.14586, doi:10.48550/arxiv.2103.14586, openalex:W3203875822 |
| status | | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/search/match?query=Understanding+Robustness+of+T |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `benz2021mixer` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Adversarial Robustness Comparison of Vision Transformer and MLP-Mixer to CNNs | Adversarial Robustness Comparison of Vision Transformer and MLP-Mixer to CNNs | — | Adversarial Robustness Comparison of Vision Transformer and MLP-Mixer to CNNs | — | Adversarial Robustness Comparison of Vision Transformer and MLP-Mixer to CNNs |
| authors | Philipp Benz; Soomin Ham; Chaoning Zhang; … (+2) | Philipp Benz; Soomin Ham; Chaoning Zhang; … (+2) | — | Philipp Benz; Soomin Ham; Chaoning Zhang; … (+2) | — | Philipp Benz; Soomin Ham; Chaoning Zhang; … (+2) |
| year | 2021 | 2021 | — | 2021 | — | 2021 |
| venue | Proceedings of the British Machine Vision Conference 2021 | arXiv | — | Proceedings of the British Machine Vision Conference 2021 | — | British Machine Vision Conference (BMVC) |
| id | arXiv:2110.02797 | arxiv:2110.02797 | — | doi:10.5244/c.35.68 | — | doi:10.5244/c.35.68, openalex:W3204773485 |
| status | | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2110.02797?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `joshi2021token` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Adversarial Token Attacks on Vision Transformers | Adversarial Token Attacks on Vision Transformers | Adversarial Token Attacks on Vision Transformers | — | — | Adversarial Token Attacks on Vision Transformers |
| authors | Ameya Joshi; Gauri Jagatap; Chinmay Hegde | Ameya Joshi; Gauri Jagatap; Chinmay Hegde | Ameya Joshi; Gauri Jagatap; C. Hegde | — | — | Ameya Joshi; Gauri Jagatap; Chinmay Hegde |
| year | 2021 | 2021 | 2021 | — | — | 2021 |
| venue |  | arXiv | arXiv.org | — | — | arXiv |
| id | arXiv:2110.04337 | arxiv:2110.04337 | arxiv:2110.04337, doi:10.48550/arXiv.2110.04337, dblp:journals/corr/abs-2110-04337, s2:0a4b92e6600daa7da521b30d750d221ffdaaa58c | — | — | arxiv:2110.04337, doi:10.48550/arxiv.2110.04337, openalex:W3207101810 |
| status | | MATCH | MATCH | NOT FOUND | UNCHECKED | MATCH |
| notes | |  |  |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `lovisotto2022attention` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Give Me Your Attention: Dot-Product Attention Considered Harmful for Adversarial Patch Robustness | Give Me Your Attention: Dot-Product Attention Considered Harmful for Adversarial Patch Robustness | — | Give Me Your Attention: Dot-Product Attention Considered Harmful for Adversarial Patch Robustness | — | Give Me Your Attention: Dot-Product Attention Considered Harmful for Adversarial Patch Robustness |
| authors | Giulio Lovisotto; Nicole Finnie; Mauricio Munoz; … (+2) | Giulio Lovisotto; Nicole Finnie; Mauricio Munoz; … (+2) | — | Giulio Lovisotto; Nicole Finnie; Mauricio Munoz; … (+2) | — | Giulio Lovisotto; Nicole Finnie; Mauricio Muñoz; … (+2) |
| year | 2022 | 2022 | — | 2022 | — | 2022 |
| venue | 2022 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) | arXiv | — | 2022 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) | — | IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings |
| id | arXiv:2203.13639 | arxiv:2203.13639 | — | doi:10.1109/cvpr52688.2022.01480 | — | doi:10.1109/cvpr52688.2022.01480, openalex:W4312755170 |
| status | | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2203.13639?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `wang2022cnnsrobust` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Can CNNs Be More Robust Than Transformers? | Can CNNs Be More Robust Than Transformers? | — | — | — | Can CNNs Be More Robust Than Transformers? |
| authors | Zeyu Wang; Yutong Bai; Yuyin Zhou; … (+1) | Zeyu Wang; Yutong Bai; Yuyin Zhou; … (+1) | — | — | — | Zeyu Wang; Yutong Bai; Yuyin Zhou; … (+1) |
| year | 2023 | 2022 | — | — | — | 2022 |
| venue | International Conference on Learning Representations (ICLR) | arXiv | — | — | — | arXiv |
| id | arXiv:2206.03452 | arxiv:2206.03452 | — | — | — | arxiv:2206.03452, doi:10.48550/arxiv.2206.03452, openalex:W4281712757 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2206.03452?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | preprint year differs by 1 |

### `liu2023aresbench` — MISMATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | A Comprehensive Study on Robustness of Image Classification Models: Benchmarking and Rethinking | A Comprehensive Study on Robustness of Image Classification Models: Benchmarking and Rethinking | A Comprehensive Study on Robustness of Image Classification Models: Benchmarking and Rethinking | A Comprehensive Study on Robustness of Image Classification Models: Benchmarking and Rethinking | — | A Comprehensive Study on Robustness of Image Classification Models: Benchmarking and Rethinking |
| authors | Liu, Chang; Dong, Yinpeng; Xiang, Wenzhao; … (+7) | Chang Liu; Yinpeng Dong; Wenzhao Xiang; … (+7) | Chang Liu; Yin-Peng Dong; Wen-Zhao Xiang; … (+7) | Chang Liu; Yinpeng Dong; Wenzhao Xiang; … (+7) | — | Chang Liu; Yinpeng Dong; Wenzhao Xiang; … (+7) |
| year | 2024 | 2023 | 2023 | 2025 | — | 2024 |
| venue | International Journal of Computer Vision | arXiv | International Journal of Computer Vision | International Journal of Computer Vision | — | International Journal of Computer Vision |
| id | 10.1007/s11263-024-02196-3 | arxiv:2302.14301 | arxiv:2302.14301, doi:10.1007/s11263-024-02196-3, dblp:journals/corr/abs-2302-14301, s2:a4ed522d3fcacdccc1f0c38a1109ca721fa4490b | doi:10.1007/s11263-024-02196-3 | — | doi:10.1007/s11263-024-02196-3, openalex:W4401450512 |
| status | | MATCH | MISMATCH | MISMATCH | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | year 2024 vs 2023 | year 2024 vs 2025 | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `shao2023gpatch` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Random Position Adversarial Patch for Vision Transformers | Random Position Adversarial Patch for Vision Transformers | — | — | — | Random Position Adversarial Patch for Vision Transformers |
| authors | Mingzhen Shao | Mingzhen Shao | — | — | — | Mingzhen Shao |
| year | 2023 | 2023 | — | — | — | 2023 |
| venue |  | arXiv | — | — | — | arXiv |
| id | arXiv:2307.04066 | arxiv:2307.04066 | — | — | — | arxiv:2307.04066, doi:10.48550/arxiv.2307.04066, openalex:W4383987910 |
| status | | MATCH | UNCHECKED | NOT FOUND | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:2307.04066?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `jain2024aas` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Towards Understanding and Improving Adversarial Robustness of Vision Transformers | — | Towards Understanding and Improving Adversarial Robustness of Vision Transformers | Towards Understanding and Improving Adversarial Robustness of Vision Transformers | — | Towards Understanding and Improving Adversarial Robustness of Vision Transformers |
| authors | Samyak Jain; Tanima Dutta | — | Samyak Jain; Tanima Dutta | Samyak Jain; Tanima Dutta | — | Samyak Jain; Tanima Dutta |
| year | 2024 | — | 2024 | 2024 | — | 2024 |
| venue | 2024 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) | — | Computer Vision and Pattern Recognition | 2024 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) | — | IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings - IEEE Computer Society Conference on Computer Vision and Pattern Recognition/Proceedings |
| id | 10.1109/cvpr52733.2024.02336 | — | doi:10.1109/CVPR52733.2024.02336, dblp:conf/cvpr/JainD24, s2:7433da608f60204cf0845fbd26cb83982e891875 | doi:10.1109/cvpr52733.2024.02336 | — | doi:10.1109/cvpr52733.2024.02336, openalex:W4402753640 |
| status | | NOT FOUND | MATCH | MATCH | UNCHECKED | MATCH |
| notes | |  |  |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `soniya2024vitpatch` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Are ViTs Weak Against Patch Attacks? | — | — | Are ViTs Weak Against Patch Attacks? | — | Are ViTs Weak Against Patch Attacks? |
| authors | Soniya; Munz, Phil; Narayan, Apurva | — | — | Soniya; Phil Munz; Apurva Narayan | — | Soniya Soniya; Phil Munz; Apurva Narayan |
| year | 2024 | — | — | 2024 | — | 2024 |
| venue | 2024 IEEE International Conference on Systems, Man, and Cybernetics (SMC) | — | — | 2024 IEEE International Conference on Systems, Man, and Cybernetics (SMC) | — | Conference proceedings/Conference proceedings - IEEE International Conference on Systems, Man, and Cybernetics |
| id | 10.1109/smc54092.2024.10831775 | — | — | doi:10.1109/smc54092.2024.10831775 | — | doi:10.1109/smc54092.2024.10831775, openalex:W4406612567 |
| status | | NOT FOUND | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/search/match?query=Are+ViTs+Weak+Against+Patch+A |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `tian2024vitdesign` — MISMATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | The Role of ViT Design and Training in Robustness to Common Corruptions | — | The Role of ViT Design and Training in Robustness to Common Corruptions | The Role of ViT Design and Training in Robustness to Common Corruptions | — | The Role of ViT Design and Training in Robustness to Common Corruptions |
| authors | Tian, Rui; Wu, Zuxuan; Dai, Qi; … (+3) | — | Rui Tian; Zu-Xuan Wu; Qi Dai; … (+3) | Rui Tian; Zuxuan Wu; Qi Dai; … (+3) | — | Rui Tian; Zuxuan Wu; Qi Dai; … (+3) |
| year | 2025 | — | 2025 | 2025 | — | 2024 |
| venue | IEEE Transactions on Multimedia | — | IEEE transactions on multimedia | IEEE Transactions on Multimedia | — | IEEE Transactions on Multimedia |
| id | 10.1109/tmm.2024.3521721 | — | doi:10.1109/TMM.2024.3521721, dblp:journals/tmm/TianWDGHJ25, s2:e92f18b199ff5087ffa62d8c29332e30b855f962 | doi:10.1109/tmm.2024.3521721 | — | doi:10.1109/tmm.2024.3521721, openalex:W4405717810 |
| status | | NOT FOUND | MATCH | MATCH | UNCHECKED | MISMATCH |
| notes | |  |  |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | year 2025 vs 2024 |

### `liu2023transformerrobust` — MISMATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Are transformer-based models more robust than CNN-based models? | — | Are transformer-based models more robust than CNN-based models? | Are transformer-based models more robust than CNN-based models? | — | Are transformer-based models more robust than CNN-based models? |
| authors | Liu, Zhendong; Qian, Shuwei; Xia, Changhong; … (+1) | — | Liu Zhendong; Shu-Wei Qian; Changhong Xia; … (+1) | Zhendong Liu; Shuwei Qian; Changhong Xia; … (+1) | — | Zhendong Liu; Shuwei Qian; Changhong Xia; … (+1) |
| year | 2024 | — | 2023 | 2024 | — | 2023 |
| venue | Neural Networks | — | Neural Networks | Neural Networks | — | Neural Networks |
| id | 10.1016/j.neunet.2023.12.045 | — | doi:10.1016/j.neunet.2023.12.045, dblp:journals/nn/LiuQXW24, s2:6f4378203020c2fbcea6eb5608b61c036f572703 | doi:10.1016/j.neunet.2023.12.045 | — | doi:10.1016/j.neunet.2023.12.045, openalex:W4390278061 |
| status | | NOT FOUND | MISMATCH | MATCH | UNCHECKED | MISMATCH |
| notes | |  | first author 'liu' vs 'zhendong'; year 2024 vs 2023 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no | year 2024 vs 2023 |

### `yang2020patchattack` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | PatchAttack: A Black-Box Texture-Based Attack with Reinforcement Learning | PatchAttack: A Black-box Texture-based Attack with Reinforcement Learning | — | PatchAttack: A Black-Box Texture-Based Attack with Reinforcement Learning | — | PatchAttack: A Black-Box Texture-Based Attack with Reinforcement Learning |
| authors | Chenglin Yang; Adam Kortylewski; Cihang Xie; … (+2) | Chenglin Yang; Adam Kortylewski; Cihang Xie; … (+2) | — | Chenglin Yang; Adam Kortylewski; Cihang Xie; … (+2) | — | Chenglin Yang; Adam Kortylewski; Cihang Xie; … (+2) |
| year | 2020 | 2020 | — | 2020 | — | 2020 |
| venue | Computer Vision – ECCV 2020 | arXiv | — | Lecture Notes in Computer Science | — | Lecture notes in computer science |
| id | 10.1007/978-3-030-58574-7_41 | arxiv:2004.05682 | — | doi:10.1007/978-3-030-58574-7_41 | — | doi:10.1007/978-3-030-58574-7_41, openalex:W3108072218 |
| status | | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | |  | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/search/match?query=PatchAttack%3A+A+Black-Box+Te |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

### `mitchell2019modelcards` — MATCH

| Alan | İddia edilen (bib) | arxiv | semantic_scholar | crossref | dblp | openalex |
|---|---|---|---|---|---|---|
| title | Model Cards for Model Reporting | Model Cards for Model Reporting | — | Model Cards for Model Reporting | — | Model Cards for Model Reporting |
| authors | Mitchell, Margaret; Wu, Simone; Zaldivar, Andrew; … (+6) | Margaret Mitchell; Simone Wu; Andrew Zaldivar; … (+6) | — | Margaret Mitchell; Simone Wu; Andrew Zaldivar; … (+6) | — | Margaret Mitchell; Simone Wu; Andrew Zaldivar; … (+6) |
| year | 2019 | 2018 | — | 2019 | — | 2019 |
| venue | Proceedings of the Conference on Fairness, Accountability, and Transparency (FAT* '19) | FAT* '19: Conference on Fairness, Accountability, and Transparency, January 29--31, 2019, Atlanta, GA, USA | — | Proceedings of the Conference on Fairness, Accountability, and Transparency | — | ACM Conference on Fairness, Accountability, and Transparency (FAccT) |
| id | arXiv:1810.03993 | arxiv:1810.03993, doi:10.1145/3287560.3287596 | — | doi:10.1145/3287560.3287596 | — | doi:10.1145/3287560.3287596, openalex:W2897042519 |
| status | | MATCH | UNCHECKED | MATCH | UNCHECKED | MATCH |
| notes | | preprint year differs by 1 | network: failed after 2 attempts: https://api.semanticscholar.org/graph/v1/paper/arXiv:1810.03993?fields=title%2Cauthors%2Cyear%2 |  | network: dblp: non-JSON response (possibly bot challenge): '<!doctype html><html lang="en"><head><title>Making sure you&#39;re no |  |

