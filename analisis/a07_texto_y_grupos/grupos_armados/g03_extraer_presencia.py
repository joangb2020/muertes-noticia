# g03: extrae las tablas de presencia de los PDF de Indepaz (abiertos solo como datos con PyMuPDF) y las une a DIVIPOLA.
#
# I3 (Informe de grupos armados, nov. 2022), anexos, paginas 52 a 72 del PDF (cada pagina del PDF es un pliego de dos
# paginas impresas, 102 a 143): 18 tablas.
#   Tablas 1, 4, 7, 16: continuidad por municipio (ALTA, MEDIA-ALTA, MEDIA, BAJA) de narcoparamilitares 2008-2021, AGC
#   2016-2021, POS-FARC 2017-2021 y ELN 2017-2021.
#   Tablas 2, 5, 8, 10, 12, 14, 17: municipios con afectacion en 2021 (narcoparamilitares, AGC, POS-FARC, Bloque
#   Suroriental, Comando Coordinador de Occidente, Segunda Marquetalia, ELN).
#   Tablas 3, 6, 9, 11, 13, 15, 18: lo mismo en 2022 (primer semestre).
# I5 (Cese 2023-2024, feb. 2024), paginas 12 y 24: acciones por departamento del EMC y del ELN (ene. 2023 a ene. 2024).
# I4 (Resumen 2022), pagina 10: numero de municipios por grupo en 2021 y 2022 (control de la extraccion).
# I2 (Clan del Golfo, abr. 2026), paginas 4 y 5: municipios de cuatro corredores del EGC con su actor en disputa
#   (lista corta; se transcribe a mano desde el texto extraido y se marca como tal).
# I1 (dic. 2024): ensayo de cuatro paginas sin tablas; no aporta datos por territorio.
#
# Salidas: presencia_indepaz_municipio.csv (largo: municipio, grupo, periodo, medida), presencia_indepaz_departamento.csv,
# extraccion_paginas.csv (de que pagina sale cada fila), no_emparejados.csv, control_I4.csv.
import re, sys, pathlib, unicodedata, collections
import fitz
import pandas as pd
from rapidfuzz import process, fuzz

AQUI = pathlib.Path(__file__).resolve().parent
SRC = AQUI / "fuentes_indepaz"
MN = pathlib.Path(r"<raiz_de_trabajo>")
TAB = AQUI / "tablas"
TAB.mkdir(exist_ok=True)


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return " ".join(s.split())


# ------------------------------------------------------------------ DIVIPOLA
D = pd.read_csv(MN / "articulo_2026-12" / "datos_nuevos" / "publicos" / "crudos" / "divipola_municipios_DANE.csv",
                dtype=str)
D.columns = ["cod_dpto", "dpto", "divipola", "mpio", "tipo", "lon", "lat"]
D["dn"] = D.dpto.map(norm); D["mn"] = D.mpio.map(norm)
ALIAS_DPTO = {"bogota": "bogota d c", "bogota d c": "bogota d c", "valle": "valle del cauca",
              "san andres y providencia": "archipielago de san andres providencia y santa catalina",
              "san andres": "archipielago de san andres providencia y santa catalina",
              "san andres y santa catalina": "archipielago de san andres providencia y santa catalina",
              "norte santander": "norte de santander", "guajira": "la guajira"}
DPTOS = sorted(D.dn.unique())


def dpto_norm(x):
    n = norm(x)
    n = ALIAS_DPTO.get(n, n)
    if n in DPTOS:
        return n
    m = process.extractOne(n, DPTOS, scorer=fuzz.ratio)
    return m[0] if m and m[1] >= 85 else None


ALIAS_MPIO = {"cali": "santiago de cali", "bogota d c": "bogota d c", "bogota": "bogota d c", "cartagena de indias": "cartagena de indias",
              "san jose de cucuta": "san jose de cucuta", "cucuta": "san jose de cucuta",
              "guadalajara de buga": "guadalajara de buga", "buga": "guadalajara de buga",
              "san sebastian de mariquita": "san sebastian de mariquita", "mariquita": "san sebastian de mariquita",
              "san andres de tumaco": "san andres de tumaco", "tumaco": "san andres de tumaco",
              "santa fe de antioquia": "santa fe de antioquia", "santafe de antioquia": "santa fe de antioquia",
              "el carmen de viboral": "el carmen de viboral", "carmen de viboral": "el carmen de viboral",
              "el carmen de bolivar": "el carmen de bolivar", "carmen de bolivar": "el carmen de bolivar",
              "inirida": "inirida", "puerto inirida": "inirida", "mitu": "mitu", "san andres": "san andres",
              "providencia": "providencia", "lopez de micay": "lopez de micay", "lopez": "lopez de micay",
              "medio atrato": "medio atrato", "el litoral del san juan": "el litoral del san juan",
              "litoral del san juan": "el litoral del san juan", "rio quito": "rio quito",
              "san luis de since": "san luis de since", "since": "san luis de since", "tolu": "santiago de tolu",
              "santiago de tolu": "santiago de tolu", "togui": "togui", "colon genova": "colon", "genova": "colon",
              "valle del guamuez": "valle del guamuez", "la hormiga": "valle del guamuez",
              "san juan de rio seco": "san juan de rioseco", "cerro de san antonio": "cerro de san antonio",
              "puerto leguizamo": "leguizamo", "leguizamo": "leguizamo", "san vicente de chucuri": "san vicente de chucuri",
              "el canton del san pablo": "el canton del san pablo", "canton de san pablo": "el canton del san pablo",
              "magui": "magui", "magui payan": "magui", "roberto payan": "roberto payan", "olaya herrera": "olaya herrera",
              "puerto carreno": "puerto carreno", "la primavera": "la primavera", "el charco": "el charco",
              "francisco pizarro": "francisco pizarro", "salahonda": "francisco pizarro",
              "santa barbara de iscuande": "santa barbara", "iscuande": "santa barbara",
              "el tablon de gomez": "el tablon de gomez", "uribe": "uribe", "la macarena": "la macarena",
              "vista hermosa": "vistahermosa", "vistahermosa": "vistahermosa", "mapiripan": "mapiripan",
              "carmen del darien": "carmen del darien", "belen de bajira": "belen de bajira",
              "santa rosa del sur": "santa rosa del sur", "barrancominas": "barrancominas"}


def emparejar(dn, nombre):
    n = norm(nombre)
    n = re.sub(r"^(municipio de|municipios de) ", "", n)
    n = ALIAS_MPIO.get(n, n)
    cand = D[D.dn == dn]
    if not len(cand):
        return None, 0
    exact = cand[cand.mn == n]
    if len(exact):
        return exact.divipola.iloc[0], 100
    m = process.extractOne(n, cand.mn.tolist(), scorer=fuzz.ratio)
    if m and m[1] >= 88:
        return cand[cand.mn == m[0]].divipola.iloc[0], m[1]
    m2 = process.extractOne(n, cand.mn.tolist(), scorer=fuzz.token_set_ratio)
    if m2 and m2[1] >= 95 and len(n) >= 5:
        return cand[cand.mn == m2[0]].divipola.iloc[0], m2[1]
    return None, (m[1] if m else 0)


# ------------------------------------------------------------------ I3: tablas del anexo
TABLAS_I3 = {
    1: ("Narcoparamilitares", "continuidad 2008-2021"), 2: ("Narcoparamilitares", "2021"), 3: ("Narcoparamilitares", "2022-S1"),
    4: ("AGC", "continuidad 2016-2021"), 5: ("AGC", "2021"), 6: ("AGC", "2022-S1"),
    7: ("POS-FARC", "continuidad 2017-2021"), 8: ("POS-FARC", "2021"), 9: ("POS-FARC", "2022-S1"),
    10: ("Bloque Suroriental", "2021"), 11: ("Bloque Suroriental", "2022-S1"),
    12: ("Comando Coordinador de Occidente", "2021"), 13: ("Comando Coordinador de Occidente", "2022-S1"),
    14: ("Segunda Marquetalia", "2021"), 15: ("Segunda Marquetalia", "2022-S1"),
    16: ("ELN", "continuidad 2017-2021"), 17: ("ELN", "2021"), 18: ("ELN", "2022-S1")}
NIVELES4 = ["ALTA", "MEDIA-ALTA", "MEDIA", "BAJA"]
NIVELES3 = ["ALTA", "MEDIA", "BAJA"]


def texto_celda(p, rect):
    t = p.get_text("text", clip=fitz.Rect(rect))
    t = re.sub(r"-\s*\n\s*", "", t)          # guion de corte de linea
    return " ".join(t.split())


def tablas_pagina(p):
    """Tablas de la pagina en orden de lectura (mitad izquierda, luego derecha; arriba abajo) con su titulo si lo hay."""
    mitad = p.rect.width / 2
    tt = sorted(p.find_tables().tables, key=lambda t: (t.bbox[0] >= mitad, t.bbox[1]))
    titulos = []
    for b in p.get_text("blocks"):
        m = re.match(r"\s*Tabla\s+(\d+)\.", b[4])
        if m:
            titulos.append((int(m.group(1)), b[0] >= mitad, b[1]))
    out = []
    for t in tt:
        lado = t.bbox[0] >= mitad
        cand = [(n, y) for n, l, y in titulos if l == lado and y < t.bbox[1] and t.bbox[1] - y < 60]
        out.append((max(cand, key=lambda x: x[1])[0] if cand else None, t))
    return out


doc = fitz.open(next(SRC.glob("I3_*.pdf")))
filas, origen = [], []
actual, dpto_prev = None, None
for ip in range(51, 72):     # paginas 52 a 72
    p = doc[ip]
    for num, t in tablas_pagina(p):
        if num is not None:
            actual, dpto_prev = num, None
        if actual is None:
            continue
        grupo, periodo = TABLAS_I3[actual]
        cont = periodo.startswith("continuidad")
        NIVELES = NIVELES4 if actual == 1 else NIVELES3
        n_filas = 0
        for r in t.rows:
            cs = r.cells
            txt = [None if c is None else texto_celda(p, c) for c in cs]
            if not any(txt) or (txt[0] or "").upper().startswith(("DEPARTAMENTO", "MUNICPIO", "MUNICIPIO")) or (txt[1] or "").upper() in ("ALTA", "MUNICIPIOS", "MUNICIPIO"):
                continue
            d = txt[0] if txt[0] else dpto_prev
            dpto_prev = d
            if cont:
                for k, nivel in enumerate(NIVELES):
                    if k + 1 < len(txt) and txt[k + 1]:
                        filas.append(dict(tabla=actual, grupo=grupo, periodo=periodo, medida="continuidad", nivel=nivel,
                                          dpto_txt=d, mpio_txt=txt[k + 1], pagina_pdf=ip + 1))
                        n_filas += 1
            else:
                lista = txt[1] if len(txt) > 1 else ""
                for m in re.split(r",|\by\b(?= [A-ZÁÉÍÓÚ])", lista or ""):
                    m = m.strip(" .;")
                    if m:
                        filas.append(dict(tabla=actual, grupo=grupo, periodo=periodo, medida="afectacion", nivel="",
                                          dpto_txt=d, mpio_txt=m, pagina_pdf=ip + 1))
                        n_filas += 1
        origen.append(dict(fuente="I3", pagina_pdf=ip + 1, pagina_impresa=f"{2 * (ip + 1) - 2}-{2 * (ip + 1) - 1}",
                           tabla=actual, grupo=grupo, periodo=periodo, filas_extraidas=n_filas))

X = pd.DataFrame(filas)
# correcciones de texto conocidas (Bogota, D.C. partido por la coma)
X = X[~X.mpio_txt.str.fullmatch(r"D\.?\s?C\.?", case=False)]
X["dn"] = X.dpto_txt.map(dpto_norm)
res = [emparejar(a, b) if a else (None, 0) for a, b in zip(X.dn, X.mpio_txt)]
X["divipola"] = [r[0] for r in res]; X["puntaje"] = [r[1] for r in res]
X["correccion"] = ""
# Errores de diagramacion del propio PDF, revisados a ojo contra la imagen de la pagina (revision_ojo):
#  p. 72, Tabla 17: los municipios de Arauca estan en la fila rotulada "San Andres y Providencia" y "San Andres" en la de
#  Arauca (filas cruzadas). Se reasignan. p. 66, Tabla 7: seis municipios del Tolima quedaron dentro de la celda de Putumayo.
m = (X.tabla == 17) & (X.dn == "arauca") & (X.mpio_txt.map(norm) == "san andres")
X.loc[m, ["divipola", "correccion"]] = ["88001", "fila cruzada en el PDF (p. 72)"]
# resto: si el nombre no casa en el departamento rotulado pero es unico en el pais, se asigna y se marca
cuenta = D.mn.value_counts()
for i in X.index[X.divipola.isna()]:
    n = ALIAS_MPIO.get(norm(X.at[i, "mpio_txt"]), norm(X.at[i, "mpio_txt"]))
    if cuenta.get(n, 0) == 1:
        X.at[i, "divipola"] = D.loc[D.mn == n, "divipola"].iloc[0]
        X.at[i, "correccion"] = f"departamento rotulado {X.at[i, 'dpto_txt']}; nombre unico en el pais (p. {X.at[i, 'pagina_pdf']})"
print("correcciones:", (X.correccion != "").sum())
print(X[X.correccion != ""][["tabla", "dpto_txt", "mpio_txt", "divipola", "correccion"]].to_string())
no = X[X.divipola.isna()]
no.to_csv(TAB / "no_emparejados.csv", index=False)
print("filas extraidas I3:", len(X), "| sin emparejar:", len(no))
print(no[["tabla", "dpto_txt", "mpio_txt", "puntaje", "pagina_pdf"]].to_string())
X = X[X.divipola.notna()].drop_duplicates(["tabla", "divipola", "nivel"])
X["fuente"] = "I3"
X.to_csv(TAB / "presencia_indepaz_municipio_extraccion.csv", index=False)
pd.DataFrame(origen).to_csv(TAB / "extraccion_paginas.csv", index=False)

# control: municipios por tabla frente al resumen (I4, pagina 10) y totales
cnt = X.groupby(["tabla", "grupo", "periodo"]).divipola.nunique().rename("municipios").reset_index()
print(cnt.to_string())
docr = fitz.open(next(SRC.glob("I4_*.pdf")))
p10 = docr[9]
t10 = p10.find_tables().tables[0]
ctrl = [[texto_celda(p10, c) if c else "" for c in r.cells] for r in t10.rows]
print("I4 p10:", ctrl)
pd.DataFrame(ctrl).to_csv(TAB / "control_I4.csv", index=False, header=False)

# ------------------------------------------------------------------ I5: acciones por departamento (EMC y ELN)
doc5 = fitz.open(next(SRC.glob("I5_*.pdf")))
dep = []
for pag, grupo in [(12, "EMC"), (24, "ELN")]:
    p = doc5[pag - 1]
    lineas = [l.strip() for l in p.get_text("text").splitlines()]
    i0 = lineas.index("DEPTO.")
    i = i0 + 1
    while i < len(lineas) and lineas[i] in ("Acciones 2023", "Acciones 2024", "2023", "2024"):
        i += 1
    while i + 2 < len(lineas) and re.fullmatch(r"\d+", lineas[i + 1] or "") and re.fullmatch(r"\d+", lineas[i + 2] or ""):
        if re.fullmatch(r"\d+", lineas[i]):
            break
        dep.append(dict(fuente="I5", pagina_pdf=pag, grupo=grupo, dpto_txt=lineas[i], acciones_2023=int(lineas[i + 1]),
                        acciones_2024_enero=int(lineas[i + 2])))
        i += 3
DP = pd.DataFrame(dep)
DP["dn"] = DP.dpto_txt.map(dpto_norm)
DP["cod_dpto"] = DP.dn.map(D.drop_duplicates("dn").set_index("dn").cod_dpto)
print(DP.to_string())
assert DP.cod_dpto.notna().all()
DP.to_csv(TAB / "presencia_indepaz_departamento_I5.csv", index=False)

# ------------------------------------------------------------------ I2: corredores del EGC (transcripcion del texto de p. 4 y 5)
I2 = [("La Guajira y Sierra Nevada", "EGC frente a ACSN", "la guajira", ["Dibulla", "Riohacha", "San Juan del Cesar"]),
      ("Sur de Bolivar y Serrania de San Lucas", "EGC frente a ELN y disidencias de las FARC", "bolivar",
       ["Montecristo", "Santa Rosa del Sur", "Arenal", "Morales", "Norosí"]),
      ("Cordoba y Montes de Maria", "EGC con baja disputa", "cordoba",
       ["Chinú", "Sahagún", "Ciénaga de Oro", "San Carlos", "Chimá", "Tuchín", "San Andrés de Sotavento"]),
      ("Choco y Pacifico", "EGC frente a ELN", "choco",
       ["San José del Palmar", "Medio San Juan", "Istmina", "Bojayá", "Medio Atrato"])]
f2 = []
for corredor, disputa, dn, ms in I2:
    for m in ms:
        cod, sc = emparejar(dn, m)
        f2.append(dict(fuente="I2", pagina_pdf="4-5", corredor=corredor, disputa=disputa, dpto=dn, mpio_txt=m, divipola=cod))
F2 = pd.DataFrame(f2)
print(F2.to_string())
F2.to_csv(TAB / "presencia_indepaz_I2_corredores_egc.csv", index=False)
print("listo")
