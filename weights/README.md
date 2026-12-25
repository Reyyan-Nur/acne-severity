# weights

| Dosya | Deney | Model | Girdi | Kullanıldığı satırlar |
| --- | --- | --- | --- | --- |
| `best_E1.pt` | E1 | YOLO26s | 640 px | D1, A1 |
| `best_E2.pt` | E2 | YOLO12s | 640 px | D2, H1 |
| `best_E3.pt` | E3 | YOLO26s | 1024 px | D3 (ana model), A2, demo |

Her dosya, ilgili eğitimin doğrulama kümesinde en yüksek fitness değerine ulaştığı epoch'taki ağırlıktır
(Ultralytics `best.pt`; E1 epoch 83, E2 epoch 100, E3 epoch 94). SHA256 değerleri: `environment/weights_sha256.txt`.
Ön eğitim ağırlıkları (COCO) Ultralytics tarafından ilk çalıştırmada otomatik indirilir.
