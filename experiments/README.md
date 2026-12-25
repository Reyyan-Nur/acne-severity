# experiments

| Dosya | İçerik |
| --- | --- |
| `egitimler.csv` | E1–E3: model, ön eğitim, girdi boyutu, epoch, batch, seed, en iyi epoch, doğrulama metrikleri, süre, bellek |
| `degerlendirmeler.csv` | D1, D2, D3, A1, A2, H1: kullanılan ağırlık, eşik, NMS IoU, test sayım ve derece metrikleri (n = 292) |
| `E*/args.yaml` | Ultralytics'in kaydettiği tam eğitim yapılandırması |
| `E*/results.csv` | Epoch başına kayıp ve doğrulama metrikleri |
| `E*/results.png` | Eğitim ve doğrulama eğrileri |
| `egitim_log.txt` | Üç eğitimin Kaggle çıktı logu (süreler, bellek, optimizer seçimi) |

Veri ayrımı her deneyde aynıdır: `data_prep/splits/` ve `results/meta.csv`. Test mAP'i: `results/test_map.csv`.
