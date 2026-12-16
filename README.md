# ACNE04 – Akne lezyonu sayımı ve şiddet derecelendirmesi

Reyyan Nur Doğan (231001080) · Düzce Üniversitesi Bilgisayar Mühendisliği
BM492 Tıbbi İstatistik ve Tıp Bilişimine Giriş (Bölüm B) ve BM439 Bilgisayar Görmesi, 2026–2027 Güz

YOLO tabanlı bir modelle yüz fotoğraflarındaki akne lezyonları tespit edilip sayılmış, sayıdan Hayashi ölçütüyle şiddet derecesi
önerilmiş ve model çıktıları ACNE04 test kümesinde (n = 292) uzman değerlendirmesiyle istatistiksel olarak karşılaştırılmıştır.

## Veri

- **Kaynak:** ACNE04 (Wu ve ark., 2019), https://github.com/xpwu95/LDL. 1457 yüz fotoğrafı, 18.983 lezyon kutusu, uzman derecesi.
- **Ham veri bu depoda yoktur.** Görüntüler yüz fotoğrafı olduğu ve boyutu büyük olduğu için (1,1 GB) yüklenmemiştir; özel bir Kaggle
  veri setinde tutulmuştur. Kullanılan zip dosyasının SHA256 değeri `env/data_version.txt` içindedir.
- **Depodaki türetilmiş veriler:** `results/meta.csv` (görüntü başına küme, uzman derecesi, lezyon sayısı) ve
  `results/test_predictions.csv` (test görüntüsü başına model tahmini; tüm istatistikler bu dosyadan hesaplanır).

## Klasörler

| Klasör / dosya | İçerik |
| --- | --- |
| `onkayit.md` | Test sonuçlarından önce yazılan ön-kayıt (eşik protokolü, alt grup ölçütleri, sıfır sayım kuralı) |
| `data_prep/` | Derece–sayım örtüşme kontrolü, txt tutarlılık kontrolü, train/val/test liste dosyaları |
| `notebooks/01_veri_hazirlik.ipynb` | YOLO formatına çevirme, benzerlik taraması, kopya tespiti, gruplu train/val ayrımı (Kaggle) |
| `notebooks/02_egitim.ipynb` | E1 YOLO26s 640 px, E2 YOLO12s 640 px, E3 YOLO26s 1024 px eğitimleri (Kaggle, Tesla T4) |
| `notebooks/03_degerlendirme.ipynb` | Doğrulama kümesinde eşik seçimi, test mAP, sayım/derece tabloları, alt gruplar, hata analizi, verimlilik |
| `analysis/analiz.py` | BM492 istatistik analizleri (Bland-Altman, CCC, kappa, ROC-AUC, Wilcoxon, McNemar, bootstrap GA) |
| `results/` | Tüm sonuç tabloları ve şekilleri; `hatalar/` hata analizi görselleri, `hata_analizi.csv`. Eğitim kayıtları (`runs/`) ve model ağırlıkları boyut nedeniyle depoya eklenmemiştir. |
| `env/` | Ortam bilgileri (Ultralytics 8.4.227, PyTorch, GPU), paket listesi, ağırlık ve veri hash değerleri |

## Yeniden üretme

1. ACNE04'ü indirip Kaggle'a veri seti olarak yükleyin; `notebooks/` altındaki notebook'ları sırayla (01 → 02 → 03) çalıştırın.
2. İstatistik analizleri (Python 3, pandas, SciPy, statsmodels, scikit-learn, matplotlib):

   ```
   pip install pandas scipy statsmodels scikit-learn matplotlib
   python analysis/analiz.py results analysis/cikti
   ```

   Çıktılar: `istatistik_sonuclari.json`, `tablo1_tanimlayici.csv`, `d3_derece_raporu.csv` ve dört şekil.

## Ana sonuçlar (test kümesi, n = 292)

| | YOLO26s, seçilen eşik (0,13) | YOLO26s, hazır eşik (0,25) |
| --- | --- | --- |
| Ortalama mutlak hata (lezyon) | 3,62 | 7,59 |
| Lin CCC | 0,90 | 0,42 |
| Ağırlıklı kappa | 0,84 | 0,49 |
| ROC-AUC, şiddetli ve üzeri | 0,99 | 0,94 |

Aynı fotoğrafın iki ayrı etiketlemesi arasındaki uyum: CCC 0,85, ortalama fark 3,08 lezyon (38 kopya çifti).
