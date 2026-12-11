# 02_parsear_html.py: lee las tablas HTML de los listados de Indepaz (2020 a 2026) y las deja en un formato crudo comun,
# una fila por fila de la lista, sin derivar nada. Columnas por nombre de cabecera (el orden Departamento/Municipio cambia
# entre anios). La tabla de firmantes de 2020 no tiene cabecera; la de familiares de 2020 se guarda aparte (no son lideres).
# Entradas: crudos/indepaz/html/*.html. Salida: crudos/indepaz/_trabajo/html_filas.csv (con nombres: local, no redistribuir).
import re, sys, pathlib
import pandas as pd
from bs4 import BeautifulSoup
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_indepaz import CRUDOS, TRABAJO, norm

TRABAJO.mkdir(parents=True, exist_ok=True)
# archivo -> lista de (anio, tipo, fuente_lista) en el orden de las tablas de la pagina
PAGS = {
    "html/2020_observatorio_lideres.html": [(2020, "lider", "html2020_lideres"), (2020, "familiar", "html2020_familiares"),
                                            (2020, "firmante", "html2020_firmantes")],
    "html/2021_lideres_y_defensores.html": [(2021, "lider", "html2021_lideres"), (2021, "firmante", "html2021_firmantes")],
    "html/2022_lideres_y_firmantes.html": [(2022, "lider", "html2022_lideres"), (2022, "firmante", "html2022_firmantes")],
    "html/2023_lideres_y_firmantes.html": [(2023, "lider", "html2023_lideres"), (2023, "firmante", "html2023_firmantes")],
    "html/2024_2026_lideres_y_firmantes.html": [(2026, "lider", "html2426_lideres2026"), (2026, "firmante", "html2426_firmantes2026"),
                                                (2025, "lider", "html2426_lideres2025"), (2025, "firmante", "html2426_firmantes2025"),
                                                (2024, "lider", "html2426_lideres2024"), (2024, "firmante", "html2426_firmantes2024")],
    "html/2020_desde_2020.html": [(0, "lider", "html_desde2020")],   # lista 2020 a 2022 en una sola tabla: solo para contraste
}


def col(cab, *claves):
    for k, c in enumerate(cab):
        if any(x in norm(c) for x in claves):
            return k
    return None


filas = []
for arch, meta in PAGS.items():
    s = BeautifulSoup((CRUDOS / arch).read_bytes().decode("utf-8"), "lxml")
    tablas = s.find_all("table")
    assert len(tablas) == len(meta), (arch, len(tablas))
    for (anio, tipo, fuente), t in zip(meta, tablas):
        trs = t.find_all("tr")
        celdas = [[x.get_text(" ", strip=True) for x in tr.find_all(["td", "th"])] for tr in trs]
        cab = celdas[0]
        if norm(cab[0]) in ("n", "no", "") or not cab[0].isdigit():
            datos = celdas[1:]
        else:   # sin cabecera (firmantes 2020): N, Nombre, Fecha, Municipio, Departamento
            cab, datos = ["N", "Nombre", "Fecha", "Municipio", "Departamento"], celdas
        iN, iNom, iF = 0, col(cab, "nombre"), col(cab, "fecha")
        iD, iM = col(cab, "departamento"), col(cab, "municipio")
        iS = col(cab, "sector", "calidad")
        iP = col(cab, "parentesco")
        orden = 0
        for c in datos:
            if len(c) < 5 or not c[iNom].strip():
                continue
            orden += 1
            filas.append({"fuente_lista": fuente, "fuente_archivo": arch, "anio_lista": anio, "tipo": tipo, "n": c[iN], "orden": orden,
                          "nombre": re.sub(r"\s+", " ", c[iNom]).strip(), "fecha_txt": c[iF], "departamento": c[iD].strip(),
                          "municipio": c[iM].strip(),
                          "sector_raw": (c[iS].strip().upper() if iS is not None and len(c) > iS else ("FIRMANTE" if tipo == "firmante" else "")),
                          "cabecera_sector": cab[iS] if iS is not None else "", "parentesco": c[iP] if iP is not None else "",
                          "sexo_lista": "", "responsable": "", "organizacion": ""})
df = pd.DataFrame(filas)
df.to_csv(TRABAJO / "html_filas.csv", index=False, encoding="utf-8")
print(df.groupby(["fuente_lista"]).size().to_string())
