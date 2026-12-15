# g02c: prueba de find_tables de PyMuPDF en paginas dadas; el texto de cada celda se toma con un recorte (clip) de la
# pagina, que respeta los espacios mejor que extract(). Uso: g02c_probar_tablas.py I3 52 57 [max_filas]
import sys, pathlib
import fitz

AQUI = pathlib.Path(__file__).resolve().parent


def celdas(p, t):
    filas = []
    for r in t.rows:
        fila = []
        for c in r.cells:
            if c is None:
                fila.append(None)
            else:
                fila.append(" ".join(p.get_text("text", clip=fitz.Rect(c)).split()))
        filas.append(fila)
    return filas


if __name__ == "__main__":
    pdf = next((AQUI / "fuentes_indepaz").glob(sys.argv[1] + "_*.pdf"))
    doc = fitz.open(pdf)
    for a in sys.argv[2:]:
        p = doc[int(a) - 1]
        tt = p.find_tables()
        print(f"### pagina {a}: {len(tt.tables)} tablas; ancho {p.rect.width:.0f}")
        for k, t in enumerate(tt.tables):
            filas = celdas(p, t)
            print(f"  tabla {k} bbox {[round(x) for x in t.bbox]} filas {len(filas)} cols {t.col_count}")
            for f in filas[:6]:
                print("    ", [None if c is None else c[:70] for c in f])
