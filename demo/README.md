# demo

```
copy weights\best_E3.pt demo\best_E3.pt   # app.py modeli bu klasörden yükler
python demo/app.py                        # gradio arayüzü: http://127.0.0.1:7860
```

`ornekler/` klasöründe ACNE04 test kümesinden iki görüntü vardır:

| Görüntü | Uzman | Model (D3) | Durum |
| --- | --- | --- | --- |
| `levle1_461.jpg` | 13 lezyon, orta | 13 lezyon, orta | Başarılı |
| `levle3_53.jpg` | 59 lezyon, çok şiddetli | 14 lezyon, orta | Başarısız (yoğun yüzde eksik sayım) |

Gösterim videosu: (bağlantı)
