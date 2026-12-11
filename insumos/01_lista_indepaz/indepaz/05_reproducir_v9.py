# 05_reproducir_v9.py: reproducibilidad de 2024 y 2025.
# (1) Tablas de Indepaz: compara fila a fila la pagina ?p=18125 bajada el 11-nov-2026 (crudo de la v6) con la bajada hoy
#     (altas, bajas y cambios de nombre, fecha, lugar o sector, para 2024, 2025 y 2026).
# (2) Base derivada: compara las victimas de 2024 y 2025 reconstruidas hoy (04_unificar.py) con las 419 de la v9
#     (propuestas/pruebas_v9/A/entrega/data/victimas.csv), columna por columna.
# Salidas: crudos/indepaz/_trabajo/reproduccion_v9.json y reproduccion_v9_diferencias.csv (sin nombres completos).
import re, sys, json, pathlib
import numpy as np, pandas as pd
from bs4 import BeautifulSoup
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_indepaz import CRUDOS, TRABAJO, V6, V9, sha256
from reglas_v9 import norm, inic

META = [(2026, "lider"), (2026, "firmante"), (2025, "lider"), (2025, "firmante"), (2024, "lider"), (2024, "firmante")]


def tablas_v6(path):
    """El mismo recorrido de 01_casos.py de la v6 (posiciones fijas de columnas)."""
    soup = BeautifulSoup(open(path, encoding="utf-8").read(), "html.parser")
    filas = []
    for (anio, tipo), t in zip(META, soup.find_all("table")):
        for tr in t.find_all("tr")[1:]:
            c = [x.get_text(" ", strip=True) for x in tr.find_all(["td", "th"])]
            if len(c) < 5 or not c[1]: continue
            filas.append({"anio": anio, "tipo": tipo, "n": c[0], "nombre": re.sub(r"\s+", " ", c[1]).strip(), "fecha_txt": c[2],
                          "departamento": c[3].strip(), "municipio": c[4].strip(),
                          "sector_raw": c[5].strip().upper() if len(c) > 5 else "FIRMANTE"})
    return pd.DataFrame(filas)


antes = tablas_v6(V6 / "datos" / "indepaz" / "indepaz_lideres_2024_2026.html")
hoy = tablas_v6(CRUDOS / "html" / "2024_2026_lideres_y_firmantes.html")
out = {"html_v6": {"archivo": str(V6 / "datos" / "indepaz" / "indepaz_lideres_2024_2026.html"),
                   "sha256": sha256(V6 / "datos" / "indepaz" / "indepaz_lideres_2024_2026.html"),
                   "fecha_consulta": (V6 / "datos" / "indepaz" / "fecha_consulta.txt").read_text().strip()},
       "html_hoy": {"archivo": "crudos/indepaz/html/2024_2026_lideres_y_firmantes.html",
                    "sha256": sha256(CRUDOS / "html" / "2024_2026_lideres_y_firmantes.html")}}
out["filas_por_tabla"] = {f"{a}_{t}": [int(((antes.anio == a) & (antes.tipo == t)).sum()), int(((hoy.anio == a) & (hoy.tipo == t)).sum())]
                          for a, t in META}
# emparejamiento fila a fila por (anio, tipo, n) y, aparte, por nombre normalizado (por si Indepaz renumera)
k = ["anio", "tipo", "n"]
m = antes.merge(hoy, on=k, how="outer", suffixes=("_antes", "_hoy"), indicator=True)
cambios = []
for c in ["nombre", "fecha_txt", "departamento", "municipio", "sector_raw"]:
    d = m[(m._merge == "both") & (m[f"{c}_antes"] != m[f"{c}_hoy"])]
    for r in d.itertuples():
        cambios.append({"anio": r.anio, "tipo": r.tipo, "n": r.n, "campo": c,
                        "antes": inic(getattr(r, f"{c}_antes")) if c == "nombre" else getattr(r, f"{c}_antes"),
                        "hoy": inic(getattr(r, f"{c}_hoy")) if c == "nombre" else getattr(r, f"{c}_hoy")})
out["altas_por_posicion"] = int((m._merge == "right_only").sum())
out["bajas_por_posicion"] = int((m._merge == "left_only").sum())
out["cambios_de_campo"] = len(cambios)
ka, kh = set(zip(antes.anio, antes.tipo, antes.nombre.map(norm))), set(zip(hoy.anio, hoy.tipo, hoy.nombre.map(norm)))
out["altas_por_nombre"] = sorted([(a, t, inic(n)) for a, t, n in kh - ka])
out["bajas_por_nombre"] = sorted([(a, t, inic(n)) for a, t, n in ka - kh])

# (2) base derivada
v9 = pd.read_csv(V9 / "entrega" / "data" / "victimas.csv", dtype={"sexo_inferido": str}, keep_default_na=False)
f_todas = pd.read_csv(TRABAJO / "victimas_todas_filas.csv", dtype=str, keep_default_na=False)
f_todas = f_todas[f_todas.anio.isin(["2024", "2025"])]
f = f_todas[f_todas.duplicado_de == ""].copy()
# misma reconstruccion con las reglas de la v9 (antes de las correcciones de la auditoria), para probar la reproducibilidad
f9 = f_todas[(f_todas.duplicado_de == "") | f_todas.motivo_dup.str.startswith("lider repetido como firmante con otra fecha")]
out["victimas_hoy_reglas_v9"] = int(len(f9))
v9cols = {"lat": "lat_v9", "lon": "lon_v9", "dist_bogota_km": "dist_bogota_km_v9", "capital_dep": "capital_dep_v9"}
g9 = f9.drop(columns=list(v9cols)).rename(columns={b: a for a, b in v9cols.items()}).assign(
    sexo_inferido=lambda x: x.sexo_inferido.replace("ND", ""))
jj = v9.merge(g9, on="id", suffixes=("_v9", "_hoy"))
igual = {}
for c in ["iniciales", "rol", "sector", "sector_indepaz", "departamento", "municipio", "region", "fecha", "sexo_inferido", "capital_dep",
          "ventana_electoral", "figura_publica", "victimas_hecho"]:
    igual[c] = int((jj[f"{c}_v9"].astype(str).str[:10] == jj[f"{c}_hoy"].astype(str).str[:10]).sum())
for c in ["lat", "lon", "dist_bogota_km"]:
    igual[c] = int(((jj[f"{c}_v9"].astype(float) - jj[f"{c}_hoy"].astype(float)).abs() < 0.051).sum())
out["reglas_v9_filas_iguales_por_columna"] = igual
out["reglas_v9_ids_iguales"] = sorted(set(v9.id)) == sorted(set(g9.id))
out["victimas_v9"] = int(len(v9)); out["victimas_hoy"] = int(len(f))
out["ids_solo_v9"] = sorted(set(v9.id) - set(f.id)); out["ids_solo_hoy"] = sorted(set(f.id) - set(v9.id))
j = v9.merge(f.drop(columns=list(v9cols.values())), on="id", suffixes=("_v9", "_hoy"))
dif = []
def num(x):
    try: return float(x)
    except Exception: return np.nan
comparar = {"iniciales": "s", "rol": "s", "sector": "s", "sector_indepaz": "s", "departamento": "s", "municipio": "s", "region": "s",
            "lat": "n", "lon": "n", "fecha": "fecha", "victimas_hecho": "n", "dist_bogota_km": "n1", "capital_dep": "n",
            "sexo_inferido": "s", "ventana_electoral": "n", "figura_publica": "n", "anio": "n"}
for c, tipo in comparar.items():
    a, b = j[f"{c}_v9"], j[f"{c}_hoy"]
    if tipo == "s": malo = a.astype(str) != b.astype(str)
    elif tipo == "fecha": malo = a.astype(str).str[:10] != b.astype(str).str[:10]
    elif tipo == "n1": malo = (a.map(num).round(1) - b.map(num).round(1)).abs() > 0.05
    else: malo = (a.map(num) - b.map(num)).abs() > 1e-6
    for r in j[malo].itertuples():
        dif.append({"id": r.id, "campo": c, "v9": getattr(r, f"{c}_v9"), "hoy": getattr(r, f"{c}_hoy")})
# id_hecho: los numeros cambian de base (v9: 2025 = k, 2024 = 1000 + k; hoy: anio*1000 + k); se compara la particion:
# con que otras victimas comparte hecho cada una
def companeros(df, col):
    g = df.groupby(col).id.apply(lambda s: frozenset(s)).to_dict()
    return {i: g[h] for i, h in zip(df.id, df[col])}
c9, ch = companeros(j, "id_hecho_v9"), companeros(j, "id_hecho_hoy")
for i in j.id:
    if c9[i] != ch[i]:
        dif.append({"id": i, "campo": "id_hecho (victimas con las que comparte hecho)", "v9": len(c9[i]), "hoy": len(ch[i])})
for i in out["ids_solo_v9"]:
    dif.append({"id": i, "campo": "fila", "v9": "presente", "hoy": "duplicado_de " + f.loc[f.id == i, "duplicado_de"].iloc[0]
                if (f.id == i).any() else "ausente"})
D = pd.DataFrame(dif, columns=["id", "campo", "v9", "hoy"])
MOTIVO = {"lat": "coordenadas de la cabecera municipal (auditoria M8)", "lon": "coordenadas de la cabecera municipal (auditoria M8)",
          "dist_bogota_km": "cabecera y Bogota en el PPLC de GeoNames (auditoria M8)",
          "capital_dep": "capital por codigo DIVIPOLA (auditoria G1)", "sexo_inferido": "faltante explicito ND (auditoria M9)",
          "fila": "duplicado lider y firmante con otra fecha (auditoria M3)",
          "victimas_hecho": "duplicado retirado (auditoria M3)", "id_hecho (victimas con las que comparte hecho)": "duplicado retirado (auditoria M3)"}
D["motivo"] = D.campo.map(MOTIVO).fillna("sin explicar")
D.loc[(D.campo == "sexo_inferido") & ~((D.v9.astype(str) == "") & (D.hoy == "ND")), "motivo"] = "sin explicar"
D.to_csv(TRABAJO / "reproduccion_v9_diferencias.csv", index=False, encoding="utf-8")
pd.DataFrame(cambios).to_csv(TRABAJO / "reproduccion_v9_cambios_indepaz.csv", index=False, encoding="utf-8")
out["diferencias_por_campo"] = {f"{a} | {b}": int(n) for (a, b), n in D.groupby(["campo", "motivo"]).size().items()} if len(D) else {}
(TRABAJO / "reproduccion_v9.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
