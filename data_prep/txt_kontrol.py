from pathlib import Path
from collections import defaultdict

kok = Path("data/raw/ACNE04")
degerler = defaultdict(dict)  # görüntü -> {dosya: (derece, sayı)}

for f in sorted(kok.rglob("NNEW_*.txt")):
    satirlar = [s.split() for s in f.read_text(encoding="utf-8").splitlines() if s.strip()]
    print(f.relative_to(kok), len(satirlar))
    for p in satirlar:
        degerler[p[0]][str(f.relative_to(kok))] = (p[1], p[2])

celiskili = [g for g, v in degerler.items() if len(set(v.values())) > 1]
print("\nÇelişkili görüntü sayısı:", len(celiskili))
for g in celiskili[:3]:
    print(g, degerler[g])