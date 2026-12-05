# Ön-kayıt

Bu dosya test sonuçları görülmeden yazılmıştır; tarihi commit geçmişindedir.

## Veri
- Resmi ayrım 0: `NNEW_trainval_0.txt` / `NNEW_test_0.txt` (görüntü adı ve uzman derecesi bu dosyalardan).
- Referans lezyon sayısı: XML kutu sayısı. (txt'deki sayılar 114 görüntüde ayrım dosyaları arasında farklı.)
- Doğrulama kümesi: trainval'in %20'si; benzerlik gruplarına göre bölünmeden, dereceye göre tabakalı, seed 0.
- Test kümesi yalnızca son değerlendirmede kullanılır.

## Derecelendirme
- Hayashi: 0–5 hafif, 6–20 orta, 21–50 şiddetli, >50 çok şiddetli.
- Model hiç lezyon bulamazsa (0) derece: hafif. Test kümesinde kaç kez olduğu raporlanır.

## Eğitim
- E1: YOLO26s 640 px · E2: YOLO12s 640 px · E3: YOLO26s 1024 px
- 100 epoch, seed 0, deterministic, Ultralytics varsayılan hiperparametreleri, aynı GPU türü.

## Değerlendirme
- mAP: test kümesinde, Ultralytics varsayılan conf ve IoU ile, her model kendi eğitim çözünürlüğünde.
- Güven eşiği (sayım/derece için): yalnızca doğrulama kümesinde, 0,05–0,80 arası 0,01 adımla; doğrulama MAE'sini en aza indiren eşik. Eşitlikte küçük olan.
- YOLO12 NMS IoU: {0,5; 0,6; 0,7} eşikle birlikte taranır. YOLO26 NMS'siz. max_det = 300.
- Birincil sonuçlar: test sayım MAE'si ve kuadratik ağırlıklı Cohen's kappa.

## Zorlu koşul alt grupları
- Küçük lezyonlu görüntü: kutu alanlarının görüntü alanına oranının ortancası, eğitim kümesindeki görüntülerin alt %25 değerinin altında.
- Yoğun lezyonlu görüntü: XML kutu sayısı, eğitim kümesindeki görüntülerin üst %25 değerinin üstünde.
- Sayısal eşikler eğitim kümesinden hesaplanıp test değerlendirmesinden önce eklendi:
  - küçük eşiği: 0,001379 (görüntünün ortanca kutu alanı / görüntü alanı < 0,001379)
  - yoğun eşiği: 13 (XML kutu sayısı > 13)

## Train–test çakışması
- Benzerlik taramasında eğitim görüntüsüyle çakışan test görüntüleri çıkarılarak test metrikleri yeniden hesaplanır; iki sonuç yan yana raporlanır.

## Hata analizi
- D3'ün test sonuçlarında, sayım farkı en büyük ve derecesi yanlış olan en az 20 görüntü.

## Tıbbi İstatistik
- Bland–Altman, Lin CCC, kappa için bootstrap %95 GA (2.000 tekrar).
- D3 ve H1 karşılaştırması: mutlak sayım hatası için Wilcoxon, derece doğru/yanlış için McNemar. α = 0,05.

## Benzerlik taraması (yapıldı, test değerlendirmesinden önce)
- DINOv2-small gömmeleri, kosinüs benzerliği >= 0,965 olan görüntüler aynı kişi kabul edildi (eşik: en benzer 200 çiftin görsel incelemesi).
- 38 birebir kopya çifti (md5 ile doğrulandı); 12'si train–test arasında. 27 çiftte kutu sayısı, 8 çiftte derece farklı.
- Test kümesinde trainval ile çakışan görüntü: 32 (12'si birebir kopya). Çakışma analizi bu 32 görüntü çıkarılarak yapılır.
- Kopya çiftlerinde etiket sayısı farkı ortalama 3,08 (ortanca 2); model MAE'si bununla kıyaslanacak.