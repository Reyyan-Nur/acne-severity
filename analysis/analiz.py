"""BM492 - ACNE04 model-uzman uyumu istatistik analizleri.

Kullanım: python analiz.py <girdi_klasoru> <cikti_klasoru>
Girdi: test_predictions.csv, meta.csv, kopyalar.csv
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import (classification_report, cohen_kappa_score,
                             confusion_matrix, roc_auc_score, roc_curve)
from statsmodels.stats.contingency_tables import mcnemar

GIRDI, CIKTI = Path(sys.argv[1]), Path(sys.argv[2])
CIKTI.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(0)
B = 2000
DERECE = ["Hafif", "Orta", "Şiddetli", "Çok şiddetli"]

tp = pd.read_csv(GIRDI / "test_predictions.csv")
meta = pd.read_csv(GIRDI / "meta.csv")
kopya = pd.read_csv(GIRDI / "kopyalar.csv")
sonuc = {}


def ccc(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    sxy = np.mean((x - x.mean()) * (y - y.mean()))
    return 2 * sxy / (x.var() + y.var() + (x.mean() - y.mean()) ** 2)


def boot(fn, *diziler):
    n = len(diziler[0])
    degerler = []
    for _ in range(B):
        i = RNG.integers(0, n, n)
        degerler.append(fn(*[np.asarray(d)[i] for d in diziler]))
    return [float(np.percentile(degerler, 2.5)), float(np.percentile(degerler, 97.5))]


def r(v, k=3):
    return round(float(v), k)


# tanımlayıcı istatistikler 
tanim = []
for b in ["train", "val", "test"]:
    m = meta[meta.bolum == b]
    q1, med, q3 = m.yolo_sayi.quantile([0.25, 0.5, 0.75])
    satir = dict(kume=b, n=len(m), lezyon_ortanca=med, Q1=q1, Q3=q3,
                 lezyon_min=int(m.yolo_sayi.min()), lezyon_max=int(m.yolo_sayi.max()))
    for d in range(4):
        satir[DERECE[d]] = int((m.uzman_derece == d).sum())
    tanim.append(satir)
tanim = pd.DataFrame(tanim)
tanim.to_csv(CIKTI / "tablo1_tanimlayici.csv", index=False)
sonuc["tanimlayici"] = tanim.to_dict("records")

# Kümeler arası lezyon sayısı ve derece dağılımı farkı (ayrımın dengesini sınamak için)
kw = stats.kruskal(*[meta[meta.bolum == b].yolo_sayi for b in ["train", "val", "test"]])
ki = stats.chi2_contingency(pd.crosstab(meta.bolum, meta.uzman_derece))
sonuc["kume_denge"] = dict(kruskal_H=r(kw.statistic), kruskal_p=r(kw.pvalue, 4),
                           ki_kare=r(ki.statistic), ki_kare_p=r(ki.pvalue, 4), sd=int(ki.dof))


# sayım ve derece uyumu (D3 ana, H1 ve diğerleri)
def uyum(d):
    g, p = d.gercek_sayi.values, d.tahmin_sayi.values
    fark = p - g
    ort = (p + g) / 2
    sd = fark.std(ddof=1)
    egim = stats.linregress(ort, fark)
    u, t = d.uzman_derece.values, d.tahmin_derece.values
    return dict(
        n=len(d),
        MAE=r(np.abs(fark).mean()), MAE_GA=[r(v) for v in boot(lambda a, b: np.abs(b - a).mean(), g, p)],
        RMSE=r(np.sqrt((fark ** 2).mean())),
        spearman=r(stats.spearmanr(g, p).statistic),
        CCC=r(ccc(g, p)), CCC_GA=[r(v) for v in boot(ccc, g, p)],
        BA_ort_fark=r(fark.mean()), BA_alt=r(fark.mean() - 1.96 * sd), BA_ust=r(fark.mean() + 1.96 * sd),
        BA_oransal_egim=r(egim.slope), BA_oransal_p=r(egim.pvalue, 4),
        dogruluk=r((u == t).mean()),
        kappa=r(cohen_kappa_score(u, t, weights="quadratic")),
        kappa_GA=[r(v) for v in boot(lambda a, b: cohen_kappa_score(a, b, weights="quadratic", labels=[0, 1, 2, 3]), u, t)],
        AUC_orta_ve_ustu=r(roc_auc_score(u >= 1, p)),
        AUC_orta_GA=[r(v) for v in boot(lambda a, b: roc_auc_score(a >= 1, b) if 0 < (a >= 1).mean() < 1 else np.nan, u, p)],
        AUC_siddetli_ve_ustu=r(roc_auc_score(u >= 2, p)),
        AUC_siddetli_GA=[r(v) for v in boot(lambda a, b: roc_auc_score(a >= 2, b) if 0 < (a >= 2).mean() < 1 else np.nan, u, p)],
        sifir_sayim=int((p == 0).sum()),
    )


sonuc["uyum"] = {s: uyum(d) for s, d in tp.groupby("satir")}

d3 = tp[tp.satir == "D3"].set_index("goruntu").sort_index()
h1 = tp[tp.satir == "H1"].set_index("goruntu").sort_index()
rapor = classification_report(d3.uzman_derece, d3.tahmin_derece, labels=[0, 1, 2, 3],
                              target_names=DERECE, output_dict=True, zero_division=0)
pd.DataFrame(rapor).T.round(3).to_csv(CIKTI / "d3_derece_raporu.csv")
sonuc["d3_derece_raporu"] = {k: {kk: r(vv) for kk, vv in v.items()} if isinstance(v, dict) else r(v)
                             for k, v in rapor.items()}

# Hata dağılımı normal mi? (parametrik olmayan test seçiminin gerekçesi)
sonuc["normallik_D3_fark"] = r(stats.shapiro(d3.tahmin_sayi - d3.gercek_sayi).pvalue, 6)


# eşleştirilmiş karşılaştırmalar 
def karsilastir(a_ad, b_ad):
    a = tp[tp.satir == a_ad].set_index("goruntu").sort_index()
    b = tp[tp.satir == b_ad].set_index("goruntu").sort_index()
    ea, eb = (a.tahmin_sayi - a.gercek_sayi).abs(), (b.tahmin_sayi - b.gercek_sayi).abs()
    w = stats.wilcoxon(ea, eb, zero_method="wilcox")
    da, db = a.tahmin_derece == a.uzman_derece, b.tahmin_derece == b.uzman_derece
    tablo = [[int((da & db).sum()), int((da & ~db).sum())], [int((~da & db).sum()), int((~da & ~db).sum())]]
    mc = mcnemar(tablo, exact=True)
    return dict(MAE_a=r(ea.mean()), MAE_b=r(eb.mean()), wilcoxon_W=r(w.statistic), wilcoxon_p=r(w.pvalue, 4),
                dogru_a=int(da.sum()), dogru_b=int(db.sum()),
                yalniz_a_dogru=tablo[0][1], yalniz_b_dogru=tablo[1][0], mcnemar_p=r(mc.pvalue, 4))


sonuc["karsilastirma"] = {
    "D3_vs_H1 (mimari)": karsilastir("D3", "H1"),
    "D3_vs_A2 (eşik)": karsilastir("D3", "A2"),
    "D3_vs_A1 (çözünürlük)": karsilastir("D3", "A1"),
}
sonuc["bonferroni_alfa"] = r(0.05 / 3, 4)

# insan etiketleme tekrarlanabilirliği 
hf = (kopya.a_sayi - kopya.b_sayi).abs()
sonuc["insan"] = dict(n_cift=len(kopya), ort_fark=r(hf.mean()), ortanca=float(hf.median()),
                      GA=[r(v) for v in boot(lambda x: x.mean(), hf.values)],
                      CCC=r(ccc(kopya.a_sayi, kopya.b_sayi)),
                      derece_uyumu=r((kopya.a_derece == kopya.b_derece).mean()))

(CIKTI / "istatistik_sonuclari.json").write_text(json.dumps(sonuc, indent=2, ensure_ascii=False), encoding="utf-8")
# şekiller 
plt.rcParams.update({"font.size": 10})
g, p = d3.gercek_sayi.values, d3.tahmin_sayi.values
u3 = sonuc["uyum"]["D3"]

# Bland-Altman
fig, ax = plt.subplots(figsize=(6.5, 4.2))
ort, fark = (p + g) / 2, p - g
ax.scatter(ort, fark, s=12, alpha=0.6, color="#2b6cb0")
for y, ls, lab in [(u3["BA_ort_fark"], "-", f"Ortalama fark {u3['BA_ort_fark']:.2f}"),
                   (u3["BA_alt"], "--", f"Alt sınır {u3['BA_alt']:.1f}"),
                   (u3["BA_ust"], "--", f"Üst sınır {u3['BA_ust']:.1f}")]:
    ax.axhline(y, ls=ls, color="#c53030", lw=1)
    ax.text(ort.max(), y, " " + lab, va="bottom", ha="right", fontsize=8, color="#c53030")
ax.set_xlabel("Ortalama lezyon sayısı ((model + uzman) / 2)")
ax.set_ylabel("Fark (model − uzman)")
ax.set_title("Bland–Altman: YOLO26s (D3), test kümesi, n = 292")
plt.tight_layout(); plt.savefig(CIKTI / "sekil_bland_altman.png", dpi=200); plt.close()

# saçılım
fig, ax = plt.subplots(figsize=(4.6, 4.4))
ax.scatter(g, p, s=12, alpha=0.6, color="#2b6cb0")
mx = max(g.max(), p.max()) + 3
ax.plot([0, mx], [0, mx], color="gray", lw=1, ls="--")
for s in (5.5, 20.5, 50.5):
    ax.axvline(s, color="#ddd", lw=0.8); ax.axhline(s, color="#ddd", lw=0.8)
ax.set_xlabel("Uzman lezyon sayısı"); ax.set_ylabel("Model lezyon sayısı")
ax.set_title(f"CCC = {u3['CCC']:.2f}, Spearman ρ = {u3['spearman']:.2f}")
plt.tight_layout(); plt.savefig(CIKTI / "sekil_sacilim.png", dpi=200); plt.close()

# karışıklık matrisi
cm = confusion_matrix(d3.uzman_derece, d3.tahmin_derece, labels=[0, 1, 2, 3])
fig, ax = plt.subplots(figsize=(4.8, 4.2))
ax.imshow(cm, cmap="Blues")
for i in range(4):
    for j in range(4):
        ax.text(j, i, cm[i, j], ha="center", va="center", color="white" if cm[i, j] > cm.max() / 2 else "black")
ax.set_xticks(range(4), DERECE, rotation=20); ax.set_yticks(range(4), DERECE)
ax.set_xlabel("Model derecesi"); ax.set_ylabel("Uzman derecesi")
ax.set_title(f"Doğruluk {u3['dogruluk']:.2f}, ağırlıklı κ {u3['kappa']:.2f}")
plt.tight_layout(); plt.savefig(CIKTI / "sekil_karisiklik.png", dpi=200); plt.close()

# ROC
fig, ax = plt.subplots(figsize=(4.6, 4.4))
for esik, ad, renk in [(1, "Orta ve üzeri", "#2b6cb0"), (2, "Şiddetli ve üzeri", "#c05621")]:
    fpr, tpr, _ = roc_curve(d3.uzman_derece >= esik, p)
    auc = roc_auc_score(d3.uzman_derece >= esik, p)
    ax.plot(fpr, tpr, color=renk, label=f"{ad} (AUC {auc:.2f})")
ax.plot([0, 1], [0, 1], color="gray", ls="--", lw=1)
ax.set_xlabel("1 − Özgüllük"); ax.set_ylabel("Duyarlılık"); ax.legend(loc="lower right", fontsize=8)
ax.set_title("ROC: model lezyon sayısı ile")
plt.tight_layout(); plt.savefig(CIKTI / "sekil_roc.png", dpi=200); plt.close()

print(json.dumps(sonuc, indent=2, ensure_ascii=False))