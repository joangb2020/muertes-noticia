# g02b: renderiza paginas de un PDF de fuentes_indepaz a PNG (para revisar a ojo). Uso: g02b_render.py I3 52 57 ...
import sys, pathlib
import fitz

AQUI = pathlib.Path(__file__).resolve().parent
SRC = AQUI / "fuentes_indepaz"
OUT = AQUI / "revision_ojo"
OUT.mkdir(exist_ok=True)
pref = sys.argv[1]
pdf = next(SRC.glob(pref + "_*.pdf"))
doc = fitz.open(pdf)
zoom = float(sys.argv[-1][5:]) if sys.argv[-1].startswith("zoom=") else 1.6
for a in sys.argv[2:]:
    if a.startswith("zoom="):
        continue
    p = doc[int(a) - 1]
    pix = p.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
    pix.save(OUT / f"{pref}_p{int(a):03d}.png")
    print(OUT / f"{pref}_p{int(a):03d}.png")
