"""
ACNE04 - Uzman derecesi ile sayıdan hesaplanan derecenin örtüşme oranı

Ne yapar?
  1) ACNE04 klasöründeki NNEW_*.txt dosyalarını bulur. Her satırda
     görüntü adı, uzman derecesi (0-3) ve lezyon sayısı vardır.
  2) Lezyon sayısını Hayashi ölçütüyle dereceye çevirir:
       0-5 -> 0 (hafif), 6-20 -> 1 (orta), 21-50 -> 2 (şiddetli), >50 -> 3 (çok şiddetli)
  3) Bu dereceyi uzman derecesiyle karşılaştırıp örtüşme oranını yazar.
  4) Varsa XML etiket dosyalarındaki kutu sayısını da sayar ve
     txt'deki sayıyla tutarlı olup olmadığını kontrol eder.

Kullanım (terminalde):
  python derece_ortusme.py "C:\\Users\\...\\ACNE04"

Sadece Python'un kendi kütüphanelerini kullanır, ek kurulum gerekmez.
"""

import csv
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

DERECE_ADLARI = ["hafif", "orta", "şiddetli", "çok şiddetli"]


def hayashi(sayi: int) -> int:
    if sayi <= 5:
        return 0
    if sayi <= 20:
        return 1
    if sayi <= 50:
        return 2
    return 3


def txt_oku(kok: Path) -> dict:
    """Tüm NNEW_*.txt dosyalarını okur; aynı görüntü birden fazla
    dosyada geçiyorsa (5 ayrım) tek kez sayar."""
    dosyalar = sorted(kok.rglob("NNEW_*.txt"))
    if not dosyalar:
        sys.exit("NNEW_*.txt dosyası bulunamadı. Klasör yolunu kontrol et.")

    print(f"{len(dosyalar)} txt dosyası bulundu. İlk dosyanın ilk 3 satırı:")
    with open(dosyalar[0], encoding="utf-8") as f:
        for _, satir in zip(range(3), f):
            print("   ", satir.rstrip())
    print()

    veri = {}
    celiski = 0
    for dosya in dosyalar:
        with open(dosya, encoding="utf-8") as f:
            for satir in f:
                parca = satir.split()
                if len(parca) < 3:
                    continue
                ad, uzman, sayi = Path(parca[0]).name, int(parca[1]), int(parca[2])
                if ad in veri and veri[ad] != (uzman, sayi):
                    celiski += 1
                veri[ad] = (uzman, sayi)
    if celiski:
        print(f"UYARI: {celiski} görüntü farklı dosyalarda farklı değerlerle geçiyor.\n")
    return veri


def xml_say(kok: Path) -> dict:
    """XML (VOC) etiket dosyalarındaki kutu sayısı: {görüntü_adı_uzantısız: sayı}"""
    sayilar = {}
    for xml in kok.rglob("*.xml"):
        try:
            agac = ET.parse(xml)
        except ET.ParseError:
            continue
        sayilar[xml.stem] = len(agac.findall("object"))
    return sayilar


def karisiklik_yaz(baslik, gercek, tahmin):
    print(baslik)
    print("  (satır = uzman derecesi, sütun = sayıdan hesaplanan derece)")
    print("          " + "".join(f"{i:>7}" for i in range(4)))
    sayac = Counter(zip(gercek, tahmin))
    for i in range(4):
        print(f"  uzman {i}" + "".join(f"{sayac[(i, j)]:>7}" for j in range(4)))
    print()


def main():
    if len(sys.argv) < 2:
        sys.exit('Kullanım: python derece_ortusme.py "ACNE04_klasör_yolu"')
    kok = Path(sys.argv[1])

    veri = txt_oku(kok)
    adlar = sorted(veri)
    uzman = [veri[a][0] for a in adlar]
    hesap = [hayashi(veri[a][1]) for a in adlar]

    toplam = len(adlar)
    ortusen = sum(u == h for u, h in zip(uzman, hesap))
    print(f"Toplam görüntü: {toplam}")
    print(f"txt sayısından hesaplanan derece = uzman derecesi: "
          f"{ortusen}/{toplam} (%{100 * ortusen / toplam:.2f})\n")

    print("Derece bazında örtüşme:")
    for d in range(4):
        idx = [i for i, u in enumerate(uzman) if u == d]
        if idx:
            ok = sum(hesap[i] == d for i in idx)
            print(f"  {d} ({DERECE_ADLARI[d]}): {ok}/{len(idx)} (%{100 * ok / len(idx):.2f})")
    print()
    karisiklik_yaz("Karışıklık matrisi (txt sayısı):", uzman, hesap)

    # XML kutu sayıları ile karşılaştırma (varsa)
    xml = xml_say(kok)
    eslesen = [a for a in adlar if Path(a).stem in xml]
    satirlar = []
    if eslesen:
        ayni_sayi = sum(xml[Path(a).stem] == veri[a][1] for a in eslesen)
        xml_hesap = [hayashi(xml[Path(a).stem]) for a in eslesen]
        xml_uzman = [veri[a][0] for a in eslesen]
        xml_ok = sum(u == h for u, h in zip(xml_uzman, xml_hesap))
        print(f"XML etiketi bulunan görüntü: {len(eslesen)}")
        print(f"  XML kutu sayısı = txt sayısı: {ayni_sayi}/{len(eslesen)} "
              f"(%{100 * ayni_sayi / len(eslesen):.2f})")
        print(f"  XML kutu sayısından hesaplanan derece = uzman derecesi: "
              f"{xml_ok}/{len(eslesen)} (%{100 * xml_ok / len(eslesen):.2f})\n")
        karisiklik_yaz("Karışıklık matrisi (XML kutu sayısı):", xml_uzman, xml_hesap)
    else:
        print("XML etiket dosyası bulunamadı; kutu sayısı karşılaştırması atlandı.\n")

    for a in adlar:
        u, s = veri[a]
        x = xml.get(Path(a).stem)
        if hayashi(s) != u or (x is not None and (x != s or hayashi(x) != u)):
            satirlar.append([a, u, s, hayashi(s), x if x is not None else "",
                             hayashi(x) if x is not None else ""])
    with open(Path("results") / "grade_check_uyusmayanlar.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["goruntu", "uzman_derece", "txt_sayi", "txt_derece",
                    "xml_kutu_sayisi", "xml_derece"])
        w.writerows(satirlar)
    print(f"Uyuşmayan {len(satirlar)} görüntü 'results/grade_check_uyusmayanlar.csv' dosyasına yazıldı.")


if __name__ == "__main__":
    main()
