# ACNE04 – Akne lezyonu tespiti, sayımı ve şiddet derecelendirmesi

Reyyan Nur Doğan (231001080) · Düzce Üniversitesi Bilgisayar Mühendisliği · BM439 Bilgisayar Görmesi, 2026–2027 Güz
(Aynı model çıktıları BM492 Tıbbi İstatistik projesinde Bölüm B olarak istatistiksel açıdan değerlendirilmiştir.)

Yüz fotoğrafındaki akne lezyonları YOLO ile tespit edilip sayılır, sayıdan Hayashi ölçütüyle şiddet derecesi önerilir
(0–5 hafif, 6–20 orta, 21–50 şiddetli, 50 üzeri çok şiddetli). Üç eğitim (YOLO26s 640 px, YOLO12s 640 px, YOLO26s 1024 px)
ve altı değerlendirme satırı aynı veri ayrımında karşılaştırılmıştır. Güven eşiği yalnızca doğrulama kümesinde seçilmiş,
test kümesi (n = 292) en sonda bir kez kullanılmıştır.

## Hızlı başlangıç (çıkarım ve demo)

```
pip install -r environment/requirements.txt
copy weights\best_E3.pt demo\best_E3.pt      # demo modeli demo/ klasöründen yükler
python demo/app.py                              # gradio arayüzü: http://127.0.0.1:7860
```

Demo ana modeli (D3) kullanır: YOLO26s, 1024 px, güven eşiği 0,13, NMS IoU 0,5 (Ultralytics varsayılanı).
`demo/ornekler/levle1_461.jpg` yüklendiğinde 13 lezyon, Orta sonucu verir.

## Veri edinme

- **ACNE04** (Wu ve ark., ICCV 2019): https://github.com/xpwu95/LDL. 1457 yüz fotoğrafı, 18.983 lezyon kutusu (VOC XML), uzman derecesi.
  İndirme: 21.10.2026. Kullanılan zip'in SHA256 değeri `environment/data_version.txt` içindedir.
- Ham veri bu depoda yoktur: görüntüler tanınabilir yüz fotoğraflarıdır ve boyutu büyüktür (1,1 GB). Erişim için yukarıdaki bağlantı kullanılır.
- **Ayrım manifesti:** `results/meta.csv` (her görüntünün küme, benzerlik grubu, uzman derecesi, kutu sayısı, çakışma bilgisi)
  ve `data_prep/splits/` (train 936, val 229, test 292). Test kümesi veri setinin resmî 0 numaralı ayrımıdır (`NNEW_test_0.txt`).

## Yeniden üretme (Kaggle, GPU T4)

| Adım | Notebook | Girdi | Çıktı |
| --- | --- | --- | --- |
| 1 | `notebooks/01_veri_hazirlik.ipynb` | ACNE04 (Kaggle veri seti) | YOLO etiketleri, benzerlik taraması, kopyalar, gruplu train/val ayrımı, `meta.csv` |
| 2 | `notebooks/02_egitim.ipynb` | ACNE04 + `meta.csv` | E1, E2, E3 eğitimleri (`runs/*/weights/best.pt`) |
| 3 | `notebooks/03_degerlendirme.ipynb` | Adım 2'nin çıktısı + `meta.csv` | Eşik seçimi (val), test mAP, sayım/derece tabloları, alt gruplar, hata analizi, verimlilik |

Notebook'lar Kaggle'da çalışır; veri yolu `01_veri_hazirlik.ipynb` içindeki `DATA_ROOT` değişkenidir (kendi Kaggle veri setinizin yoluyla değiştirin). Her notebook temiz oturumda yukarıdan aşağı çalıştırılır.
Adım 2 arka planda ("Save & Run All") yaklaşık 2,6 saat sürer.

Yerel kontroller ve istatistik:

```
python data_prep/derece_ortusme.py <ACNE04_klasoru>   # uzman derecesi = kutu sayısı derecesi kontrolü
python data_prep/txt_kontrol.py                        # txt sayılarının tutarlılığı (data/raw/ACNE04 bekler)
python analysis/analiz.py results analysis/cikti       # Bland-Altman, CCC, kappa, ROC-AUC, Wilcoxon, McNemar
```

## Klasör düzeni

| Klasör | İçerik |
| --- | --- |
| `notebooks/` | Veri hazırlama, eğitim ve değerlendirme notebook'ları (kaynak kod) |
| `data_prep/` | Veri kontrol betikleri ve ayrım listeleri (`splits/`) |
| `analysis/` | BM492 istatistik analizi (`analiz.py`) ve çıktıları (`cikti/`) |
| `configs/` | Ortak eğitim ayarları ve çıkarım ayarları |
| `environment/` | `requirements.txt`, `requirements_kaggle.txt`, `ORTAM.md` (Python, PyTorch, CUDA, GPU), veri ve ağırlık hash'leri |
| `experiments/` | Deney kayıtları: `egitimler.csv`, `degerlendirmeler.csv`, her eğitimin `args.yaml`, `results.csv`, `results.png`, eğitim logu |
| `results/` | Tüm sonuç tabloları ve şekilleri; `hatalar/` (20 hata örneği) |
| `weights/` | Eğitilmiş ağırlıklar `best_E1.pt`, `best_E2.pt`, `best_E3.pt` |
| `demo/` | Gradio arayüzü (`app.py`), iki örnek görüntü |
| `report/` | Rapor (PDF + DOCX) ve sunum |
| `onkayit.md` | Test sonuçlarından önce yazılan ön-kayıt (commit tarihiyle) |

## Deneyler ve ana sonuçlar (test, n = 292)

| Satır | Ağırlık | Eşik | MAE (lezyon) ↓ | Derece doğruluğu ↑ | Ağırlıklı kappa ↑ |
| --- | --- | --- | --- | --- | --- |
| D1 Temel | E1 YOLO26s 640 | 0,25 | 7,47 | %53,1 | 0,50 |
| D2 Alternatif | E2 YOLO12s 640 | 0,25 | 9,09 | %44,2 | 0,33 |
| **D3 İyileştirme** | E3 YOLO26s 1024 | 0,13 (val) | **3,62** | **%77,1** | **0,84** |
| A1 Ablation: 640 px | E1 | 0,12 (val) | 3,56 | %77,4 | 0,85 |
| A2 Ablation: hazır eşik | E3 | 0,25 | 7,59 | %52,4 | 0,49 |
| H1 Eşit eşik protokolü | E2 | 0,11 (val) | 3,79 | %77,7 | 0,86 |

Test mAP50: E1 0,336 · E2 0,341 · E3 0,303. Sayım hatasını yarıya indiren bileşen güven eşiğinin doğrulama kümesinde seçilmesidir;
1024 px ve mimari değişikliği anlamlı fark yaratmamıştır. Tüm tablolar `results/` ve `experiments/` altındadır.

## Ön-kayıttan sapma

Ön-kayıtta YOLO26'nın NMS'siz (one-to-one) başlıkla çalışacağı yazılmıştı. Kullanılan Ultralytics 8.4.227'de YOLO26 tahmin ve
doğrulamada varsayılan olarak one-to-many başlığı ve NMS kullanır (8.4.142'den beri); tahmin için NMS IoU varsayılanı 0,5'tir
(8.4.208'den beri). Tüm YOLO26 sonuçları bu varsayılanlarla üretilmiştir. YOLO12 için doğrulamada seçilen NMS IoU da 0,5 olduğundan
eşit eşik protokolündeki karşılaştırmalar (A1, H1) aynı NMS ayarındadır. Yalnızca D2 satırı IoU 0,7 ile hesaplanmıştır.

## Kaynaklar ve katkı beyanı

- Veri: Wu ve ark. (2019), ACNE04. Model ve ön eğitim ağırlıkları: Ultralytics YOLO (YOLO26s, YOLO12s; COCO). Benzerlik taraması: DINOv2-small (Meta, Hugging Face).
- Proje bireyseldir; veri hazırlama, deneyler, analiz, rapor ve gösterim öğrenci tarafından yürütülmüştür.
- Yapay zekâ aracı (Claude, Anthropic) kod taslaklarının yazılmasında, hata ayıklamada, deney planlamasında ve rapor metninin
  düzenlenmesinde kullanılmıştır. Tüm kodlar öğrenci tarafından Kaggle'da ve yerelde çalıştırılmış, raporlanan bütün sayılar bu
  çalıştırmaların çıktı dosyalarından alınmış ve kontrol edilmiştir; hata analizindeki 20 görüntünün kategorileri öğrenci tarafından belirlenmiştir.
