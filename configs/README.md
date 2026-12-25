# configs

- `egitim_ortak.yaml`: Üç eğitimin ortak hiperparametreleri (tam hâlleri `experiments/*/args.yaml`).
- `inference_config.json`: Çıkarım ayarları (eşikler, NMS, ön işleme). Testten önce dondurulan özgün hâli: `results/inference_config.json`.
- Veri tanımı ve ayrım listeleri: `data_prep/splits/` (`acne.yaml`, train 936, val 229, test 292). Görüntü başına küme, grup ve etiket bilgisi: `results/meta.csv` (ayrım manifesti).
