# 03_parsear_pdf.py: extrae con pdfplumber las tablas nominales de los PDF de Indepaz (2016 a 2020) a un formato crudo comun.
# Listas que entran a la base (ver informe): lideres de 2016 del informe "Todos los nombres, todos los rostros" (junio de 2018);
# lideres de 2017 a 2019 del "Listado de homicidios de lideres sociales y defensores de DD. HH. desde la firma del Acuerdo"
# (agosto de 2020, 1 000 filas); excombatientes Farc de "Todos los nombres" (24-nov-2016 a 17-abr-2018).
# Listas que solo sirven de contraste (versiones anteriores o parciales): informe final 2016 (feb-2017), listas de 2017 y 2018
# de "Todos los nombres", separata de nov-2018, anexo "Gobierno Duque" de sep-2019 y anexo de 2020 (dic-2020).
# Salida: crudos/indepaz/_trabajo/pdf_filas.csv (con nombres: local, no redistribuir).
import re, sys, pathlib
import pandas as pd, pdfplumber
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_indepaz import CRUDOS, TRABAJO, norm

# (archivo, primera pagina, ultima pagina, [nombres de las listas en el orden en que aparecen sus cabeceras], reticula explicita)
FUENTES = [
    ("pdf/2018_todos_los_nombres_5jun.pdf", 41, 63, ["tn2018_lideres2016", "tn2018_lideres2017", "tn2018_lideres2018", "tn2018_excombatientes"], False),
    ("pdf/2020_listado_lideres_para_publicar_ago.pdf", 1, 348, ["ls2020_lideres"], True),
    ("pdf/2016_informe_final_L.pdf", 1, 14, ["if2016_lideres"], False),
    ("pdf/2018_separata_19nov.pdf", 14, 38, ["sep2018_lideres2018"], False),
    ("pdf/2019_violaciones_ddhh_sep.pdf", 61, 84, ["vd2019_lideres_duque"], False),
    ("pdf/2020_informe_lideres_21dic.pdf", 34, 47, ["id2020_lideres2020"], False),
]
NO_PEGAR = {"Y", "E", "y", "e", "o", "a", "u"}   # letras sueltas que pueden ser palabras (conjunciones, preposiciones)


def unir(celda):
    """Une las lineas de una celda partida por el ancho de columna: una letra suelta se pega a la anterior (VISBA + L),
    un guion final entre letras se quita (San- + tander); lo demas se une con un espacio."""
    if celda is None:
        return ""
    lineas = [l.strip() for l in str(celda).split("\n") if l.strip()]
    out = ""
    for l in lineas:
        if not out:
            out = l
        elif len(l) == 1 and l.isalpha() and l not in NO_PEGAR:
            out += l
        elif re.search(r"[A-Za-zÁÉÍÓÚÑáéíóúñ]-$", out):
            out = out[:-1] + l
        else:
            out += " " + l
    return re.sub(r"\s+", " ", out).strip()


def es_cabecera(fila):
    t = norm(" ".join(x or "" for x in fila))
    return ("nombre" in t and "fecha" in t) or t.startswith("no nombre") or t.startswith("n nombre")


def mapa_cols(cab):
    cab = [norm(unir(c)) for c in cab]
    def k(*claves, excl=()):
        for i, c in enumerate(cab):
            if any(x in c for x in claves) and not any(e in c for e in excl):
                return i
        return None
    return {"nombre": k("nombre"), "seudonimo": k("seudonimo"), "sexo": k("sexo"), "fecha": k("fecha"), "municipio": k("municipio"),
            "departamento": k("departa"), "responsable": k("responsa"), "organizacion": k("pertenen", "organizacion o", "pertenecia"),
            "perfil": k("perfil", "ocupacion", excl=("pertenen",)), "sector": k("sector"), "cacep": k("cacep"), "fuente": k("fuente")}


def lineas(vals, tol=3):
    out = []
    for v in sorted(vals):
        if not out or v - out[-1] > tol:
            out.append(v)
    return out


def tablas_pagina(pg, explicita):
    """Tablas de una pagina. Si la pagina trae lineas de la reticula se usan como lineas explicitas (en el listado de 2020
    varias lineas horizontales no cruzan la columna del nombre y la deteccion automatica pierde filas); si no, la automatica."""
    V = lineas([e["x0"] for e in pg.vertical_edges])
    H = lineas([e["top"] for e in pg.horizontal_edges if e["x1"] - e["x0"] > 30])
    if explicita and len(V) >= 5 and len(H) >= 2:
        t = pg.extract_table({"vertical_strategy": "explicit", "horizontal_strategy": "explicit",
                              "explicit_vertical_lines": V, "explicit_horizontal_lines": H})
        if t:
            return [t]
    return pg.extract_tables()


filas = []
for arch, p0, p1, listas, explicita in FUENTES:
    k_lista, cols, ultima = -1, None, None
    with pdfplumber.open(CRUDOS / arch) as pdf:
        for pn in range(p0, min(p1, len(pdf.pages)) + 1):
            for t in tablas_pagina(pdf.pages[pn - 1], explicita):
                for fila in t:
                    if not fila or all((x or "").strip() == "" for x in fila):
                        continue
                    if es_cabecera(fila):
                        # en un PDF de una sola lista, una cabecera repetida no abre lista nueva
                        k_lista = 0 if len(listas) == 1 else k_lista + 1
                        cols = mapa_cols(fila); ultima = None; continue
                    if cols is None or k_lista >= len(listas):   # antes de la primera cabecera o lista no pedida
                        continue
                    n = unir(fila[0])
                    nombre = unir(fila[cols["nombre"]]) if cols["nombre"] is not None and cols["nombre"] < len(fila) else ""
                    if not re.fullmatch(r"\d{1,4}", n):
                        # continuacion de una fila partida entre paginas: se pegan los textos a la fila anterior
                        if ultima is not None and n == "":
                            for campo, i in cols.items():
                                if i is not None and i < len(fila) and campo in ultima and unir(fila[i]):
                                    ultima[campo] = (ultima[campo] + " " + unir(fila[i])).strip()
                        continue
                    g = lambda c: unir(fila[cols[c]]) if cols[c] is not None and cols[c] < len(fila) else ""
                    ultima = {"fuente_lista": listas[k_lista], "fuente_archivo": arch, "pagina": pn, "n": n,
                              "nombre": nombre, "seudonimo": g("seudonimo"), "sexo_lista": g("sexo"), "fecha_txt": g("fecha"),
                              "municipio": g("municipio"), "departamento": g("departamento"), "responsable": g("responsable"),
                              "organizacion": g("organizacion"), "perfil": g("perfil"), "sector_raw": g("sector"), "cacep": g("cacep")}
                    filas.append(ultima)
    print(arch, "listas halladas:", k_lista + 1, "de", len(listas), flush=True)
df = pd.DataFrame(filas)
df["orden"] = df.groupby("fuente_lista").cumcount() + 1
df.to_csv(TRABAJO / "pdf_filas.csv", index=False, encoding="utf-8")
print(df.groupby("fuente_lista").size().to_string())
