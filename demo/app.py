import tempfile
from pathlib import Path

import gradio as gr
from PIL import Image
from ultralytics import YOLO

AGIRLIK = Path(__file__).parent / "best_E3.pt"
ESIK = 0.13  # doğrulama kümesinde seçilen eşik (results/inference_config.json)
DERECELER = ["Hafif (0–5)", "Orta (6–20)", "Şiddetli (21–50)", "Çok şiddetli (>50)"]

model = YOLO(AGIRLIK)


def hayashi(n):
    if n <= 5:
        return 0
    if n <= 20:
        return 1
    if n <= 50:
        return 2
    return 3


def analiz(goruntu):
    goruntu = goruntu.convert("RGB")
    goruntu.thumbnail((1024, 1024), Image.LANCZOS)  # eğitimdeki ön işlemin aynısı
    with tempfile.TemporaryDirectory() as klasor:
        yol = Path(klasor) / "girdi.jpg"
        goruntu.save(yol, quality=95)  # değerlendirmedeki gibi jpeg olarak kaydet
        r = model.predict(str(yol), imgsz=1024, conf=ESIK, max_det=300, verbose=False)[0]
    n = len(r.boxes)
    cizili = Image.fromarray(r.plot(labels=False, conf=False)[..., ::-1])  # bgr -> rgb
    return cizili, f"{n} lezyon", DERECELER[hayashi(n)]


demo = gr.Interface(
    fn=analiz,
    inputs=gr.Image(type="pil", label="Yüz fotoğrafı"),
    outputs=[
        gr.Image(label="Tespit edilen lezyonlar"),
        gr.Textbox(label="Lezyon sayısı"),
        gr.Textbox(label="Önerilen şiddet derecesi (Hayashi)"),
    ],
    title="Akne lezyonu tespiti, sayımı ve şiddet derecelendirmesi",
    description="YOLO26s, 1024 px, güven eşiği 0,13 (doğrulama kümesinde seçildi). "
                "Araştırma prototipidir, tıbbi tanı aracı değildir.",
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.launch()