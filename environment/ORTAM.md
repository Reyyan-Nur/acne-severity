# Ortam bilgisi

| | Eğitim ve değerlendirme | Demo ve istatistik analizi |
| --- | --- | --- |
| Yer | Kaggle Notebooks (Linux) | Kişisel dizüstü (Windows) |
| GPU | NVIDIA Tesla T4, 15 GB (oturumda 2 adet; yalnızca `device=0` kullanıldı) | NVIDIA GeForce GTX 1650, 4 GB (kullanılmadı; PyTorch CPU sürümü kurulu, demo CPU'da çalışır) |
| Sürücü / CUDA | 580.178.04 / CUDA 13.0 | – (CPU) |
| Python | 3.13.16 | 3.14.3 |
| PyTorch | 2.11.0+cu130 | 2.16.0+cpu |
| Ultralytics | 8.4.227 | 8.4.227 |
| Paketler | `requirements_kaggle.txt` (pip freeze) | `requirements.txt` |

Diğer dosyalar: `kaggle_env.txt`, `nvidia_smi.txt` (ölçüm anındaki GPU çıktısı), `data_version.txt` (kullanılan ACNE04 zip'inin SHA256 değeri),
`weights_sha256.txt` (ön eğitim ve eğitilmiş ağırlıkların SHA256 değerleri).