# g02a: inventario de los PDF de Indepaz (solo como datos, con PyMuPDF): paginas, texto por pagina, imagenes, y
# paginas que parecen tablas de municipios (muchas lineas cortas, palabras clave). Escribe el texto plano por pagina en
# fuentes_indepaz\texto\ (para buscar) y un resumen en pantalla.
import sys, pathlib, re, json
import fitz

AQUI = pathlib.Path(__file__).resolve().parent
SRC = AQUI / "fuentes_indepaz"
OUT = SRC / "texto"
OUT.mkdir(exist_ok=True)
CLAVES = re.compile(r"municipio|presencia|departamento|clan del golfo|agc|eln|disidencia|segunda marquetalia|estado mayor", re.I)
res = {}
for pdf in sorted(SRC.glob("I*.pdf")):
    doc = fitz.open(pdf)
    paginas = []
    with open(OUT / (pdf.stem + ".txt"), "w", encoding="utf-8") as f:
        for i, p in enumerate(doc):
            t = p.get_text("text")
            f.write(f"\n=== PAGINA {i + 1} ===\n{t}")
            nlin = len([l for l in t.splitlines() if l.strip()])
            tabs = 0
            try:
                tabs = len(p.find_tables().tables)
            except Exception:
                pass
            paginas.append(dict(p=i + 1, chars=len(t), lineas=nlin, imgs=len(p.get_images()), tablas=tabs,
                                claves=len(CLAVES.findall(t))))
    res[pdf.name] = paginas
    print(pdf.name, "paginas:", len(doc), "| con tablas detectadas:", [x["p"] for x in paginas if x["tablas"]][:60])
    print("   paginas casi sin texto:", [x["p"] for x in paginas if x["chars"] < 80][:60])
json.dump(res, open(OUT / "inventario_paginas.json", "w", encoding="utf-8"), indent=0)
