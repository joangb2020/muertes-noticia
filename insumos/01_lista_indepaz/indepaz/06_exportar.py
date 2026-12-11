# 06_exportar.py: escribe las tablas comunes de 02_datos/intermedios/ a partir de crudos/indepaz/_trabajo/victimas_todas_filas.csv
#   victimas_2016_2026.csv      una fila por victima (sin duplicados), sin nombres: las 19 columnas de la v9 en el mismo orden,
#                               mas fuente_lista y fecha_consulta y columnas nuevas al final (ver informes/indepaz.md)
#   victimas_nombres_LOCAL.csv  id y nombre completo (tambien de las filas retiradas por duplicado). Solo para emparejar; no se redistribuye
#   conteos_indepaz_por_anio.csv victimas por anio, rol y region, con el total de filas de la lista y la cobertura de cada lista
# y, en crudos/indepaz/_trabajo/, comparacion_totales.csv (frente a otras versiones de Indepaz, la Defensoria y la ONU),
# validacion_sexo.csv y resumen_derivacion.json.
import sys, json, pathlib
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_indepaz import INTER, TRABAJO, V9

F = pd.read_csv(TRABAJO / "victimas_todas_filas.csv", dtype=str, keep_default_na=False)
V9V = pd.read_csv(V9 / "entrega" / "data" / "victimas.csv", dtype=str)
F["anio_i"] = F.anio.astype(int)
v = F[F.duplicado_de == ""].copy()

def num(s, nd=None):
    x = pd.to_numeric(s, errors="coerce")
    return x.round(nd) if nd is not None else x

COLS_V9 = ["id", "iniciales", "rol", "sector", "sector_indepaz", "departamento", "municipio", "region", "lat", "lon", "fecha", "id_hecho",
           "victimas_hecho", "dist_bogota_km", "capital_dep", "sexo_inferido", "ventana_electoral", "figura_publica", "anio"]
out = pd.DataFrame({
    "id": v.id, "iniciales": v.iniciales, "rol": v.rol, "sector": v.sector, "sector_indepaz": v.sector_indepaz,
    "departamento": v.departamento, "municipio": v.municipio, "region": v.region, "lat": num(v.lat, 5), "lon": num(v.lon, 5),
    "fecha": v.fecha.str[:10], "id_hecho": num(v.id_hecho).astype("Int64"), "victimas_hecho": num(v.victimas_hecho).astype("Int64"),
    "dist_bogota_km": num(v.dist_bogota_km, 1), "capital_dep": num(v.capital_dep).astype("Int64"), "sexo_inferido": v.sexo_inferido,
    "ventana_electoral": num(v.ventana_electoral).astype("Int64"), "figura_publica": num(v.figura_publica).astype("Int64"),
    "anio": v.anio_i,
    # columnas pedidas para la fase 1
    "fuente_lista": "indepaz_" + v.fuente_lista, "fecha_consulta": v.fecha_consulta,
    # columnas nuevas
    "n_lista": v.n, "departamento_norm": v.departamento_norm, "municipio_norm": v.municipio_norm, "divipola_mpio": v.divipola,
    "divipola_dpto": v.divipola.str[:2], "geo_fuente": v.geo_fuente, "coord_fuente": v.coord_fuente,
    "dist_capital_km": num(v.dist_capital_km, 1), "sexo_lista": v.sexo_lista, "sector_fuente": v.sector_fuente,
    "nota_fecha": v.nota_fecha, "tambien_lider": num(v.tambien_lider).astype("Int64"),
    "responsable_lista": v.responsable, "organizacion_lista": v.organizacion,
    "en_v9": v.id.isin(V9V.id).astype(int),
})
out = out.sort_values(["anio", "rol", "id"], ascending=[True, False, True])
assert list(out.columns[:19]) == COLS_V9
assert out.id.is_unique
INTER.mkdir(parents=True, exist_ok=True)
out.to_csv(INTER / "victimas_2016_2026.csv", index=False, encoding="utf-8")

# nombres (local)
nom = F[["id", "nombre", "seudonimo", "duplicado_de"]].copy()
nom.to_csv(INTER / "victimas_nombres_LOCAL.csv", index=False, encoding="utf-8")

# cobertura de cada lista (de donde sale cada anio y rol)
COB = {
    ("2016", "Líder"): ("Todos los nombres, todos los rostros (jun-2018), lista de 2016", "completa (1-ene a 31-dic); sector derivado de texto libre; fechas mm/dd"),
    ("2016", "Firmante"): ("Todos los nombres (jun-2018), excombatientes", "parcial: desde el 13-nov-2016"),
    ("2017", "Líder"): ("Listado desde la firma del Acuerdo (ago-2020)", "completa"),
    ("2017", "Firmante"): ("Todos los nombres (jun-2018), excombatientes", "completa segun esa lista; Indepaz no publico lista anual"),
    ("2018", "Líder"): ("Listado desde la firma del Acuerdo (ago-2020)", "completa"),
    ("2018", "Firmante"): ("Todos los nombres (jun-2018), excombatientes", "parcial: hasta el 17-abr-2018"),
    ("2019", "Líder"): ("Listado desde la firma del Acuerdo (ago-2020)", "completa"),
    ("2019", "Firmante"): ("ninguna", "sin lista nominal publicada en el sitio"),
    ("2020", "Líder"): ("pagina anual HTML de 2020", "completa; la columna de sector se llama Calidad"),
    ("2020", "Firmante"): ("pagina anual HTML de 2020", "completa; fechas sin anio ('1 de enero')"),
    ("2026", "Líder"): ("pagina ?p=18125", "parcial: hasta el 2-oct-2026"),
    ("2026", "Firmante"): ("pagina ?p=18125", "parcial: hasta el 22-sep-2026"),
}
for a in ("2021", "2022", "2023"):
    COB[(a, "Líder")] = (f"pagina anual HTML de {a}", "completa" + ("; la columna de sector se llama Calidad" if a != "2023" else ""))
    COB[(a, "Firmante")] = (f"pagina anual HTML de {a}", "completa")
for a in ("2024", "2025"):
    COB[(a, "Líder")] = ("pagina ?p=18125 (la de la v9)", "completa")
    COB[(a, "Firmante")] = ("pagina ?p=18125 (la de la v9)", "completa")
filas_lista = F.groupby(["anio", "rol"]).size()
c = out.groupby(["anio", "rol", "region"]).size().rename("victimas").reset_index()
tot = out.groupby(["anio", "rol"]).size().rename("victimas").reset_index().assign(region="Total")
c = pd.concat([c, tot], ignore_index=True)
# anios y roles sin filas (firmantes de 2019)
for (a, r), _ in COB.items():
    if not ((c.anio.astype(str) == a) & (c.rol == r)).any():
        c = pd.concat([c, pd.DataFrame([{"anio": int(a), "rol": r, "region": "Total", "victimas": 0}])], ignore_index=True)
c["filas_lista"] = [filas_lista.get((str(a), r), 0) if g == "Total" else np.nan for a, r, g in zip(c.anio, c.rol, c.region)]
c["fuente"] = [COB.get((str(a), r), ("", ""))[0] for a, r in zip(c.anio, c.rol)]
c["cobertura"] = [COB.get((str(a), r), ("", ""))[1] for a, r in zip(c.anio, c.rol)]
c["filas_lista"] = c.filas_lista.astype("Int64")
c = c.sort_values(["anio", "rol", "region"]).reset_index(drop=True)
c.to_csv(INTER / "conteos_indepaz_por_anio.csv", index=False, encoding="utf-8")

# comparacion de totales anuales de lideres (y firmantes) con otras versiones y otras fuentes
P = pd.read_csv(TRABAJO / "pdf_filas.csv", dtype=str, keep_default_na=False)
H = pd.read_csv(TRABAJO / "html_filas.csv", dtype=str, keep_default_na=False)
def anio_de(s):
    m = s.str.extract(r"/(\d{2,4})\s*$")[0]
    return m.map(lambda y: y if not isinstance(y, str) or len(y) == 4 else "20" + y)
ls = P[P.fuente_lista == "ls2020_lideres"]; ls_a = anio_de(ls.fecha_txt).value_counts()
d20 = H[H.fuente_lista == "html_desde2020"]; d20_a = anio_de(d20.fecha_txt).value_counts()
nmax = P.groupby("fuente_lista").n.apply(lambda s: s.astype(int).max())
lid = out[out.rol == "Líder"].groupby("anio").size(); fir = out[out.rol == "Firmante"].groupby("anio").size()
filas_l = F[F.rol == "Líder"].groupby("anio_i").size(); filas_f = F[F.rol == "Firmante"].groupby("anio_i").size()
# Indepaz, serie del Observatorio citada en "Los primeros 100 dias del gobierno de Abelardo de la Espriella" (corte 14-nov-2026),
# pdf/2026_100_dias_balance_2016_2026.pdf, seccion 3.4 (solo los anios que el texto da con cifra)
SERIE26_L = {2016: 109, 2018: 249, 2020: 252, 2026: 134}
SERIE26_F = {2020: 83, 2021: 56, 2026: 14}
# Defensoria del Pueblo (lideres y personas defensoras): El Tiempo, 9-dic-2021 (2016 a 2020); Pulzo (2022); El Tiempo y Forbes
# (2023); El Espectador, 28-ene-2026 (2025). 2021: 130 al 30-nov-2021 (El Tiempo, 9-dic-2021). 2024: sin cifra a mano.
DEF = {2016: 133, 2017: 126, 2018: 178, 2019: 134, 2020: 182, 2022: 215, 2023: 181, 2025: 177}
# ONU Derechos Humanos (OACNUDH), homicidios verificados de personas defensoras: 2023: 105; 2024: 89 (informes anuales, segun prensa)
ONU = {2023: 105, 2024: 89}
filas = []
for a in range(2016, 2027):
    filas.append({"anio": a, "lideres_base": int(lid.get(a, 0)), "lideres_filas_lista": int(filas_l.get(a, 0)),
                  "firmantes_base": int(fir.get(a, 0)), "firmantes_filas_lista": int(filas_f.get(a, 0)),
                  "indepaz_serie_nov2026_lideres": SERIE26_L.get(a, pd.NA), "indepaz_serie_nov2026_firmantes": SERIE26_F.get(a, pd.NA),
                  "indepaz_informe_final_2016_feb2017": int(nmax["if2016_lideres"]) if a == 2016 else pd.NA,
                  "indepaz_todos_los_nombres_jun2018": {2016: int(nmax["tn2018_lideres2016"]), 2017: int(nmax["tn2018_lideres2017"]),
                                                       2018: int(nmax["tn2018_lideres2018"])}.get(a, pd.NA),
                  "indepaz_listado_ago2020": int(ls_a.get(str(a), 0)) if a <= 2020 else pd.NA,
                  "indepaz_separata_nov2018_numeracion": int(nmax["sep2018_lideres2018"]) if a == 2018 else pd.NA,
                  "indepaz_anexo_dic2020_numeracion": int(nmax["id2020_lideres2020"]) if a == 2020 else pd.NA,
                  "indepaz_tabla_desde2020_html": int(d20_a.get(str(a), 0)) if 2020 <= a <= 2022 else pd.NA,
                  "defensoria": DEF.get(a, pd.NA), "onu_verificados": ONU.get(a, pd.NA)})
C = pd.DataFrame(filas)
C.to_csv(TRABAJO / "comparacion_totales.csv", index=False, encoding="utf-8")

# validacion de la inferencia de sexo frente al sexo que trae la lista (2016 a 2019)
s = out[out.sexo_lista != ""]
val = pd.crosstab(s.sexo_lista, s.sexo_inferido)
val.to_csv(TRABAJO / "validacion_sexo.csv", encoding="utf-8")
res = {"victimas_por_anio_rol": out.groupby(["anio", "rol"]).size().unstack(fill_value=0).to_dict(),
       "sexo_ND_por_anio": {int(a): [int((g.sexo_inferido == "ND").sum()), int(len(g)), round(float((g.sexo_inferido == "ND").mean()) * 100, 1)]
                           for a, g in out.groupby("anio")},
       "sexo_validacion": {"filas_con_sexo_lista": int(len(s)), "inferido_ND": int((s.sexo_inferido == "ND").sum()),
                           "acuerdo_entre_inferidos": int(((s.sexo_inferido != "ND") & (s.sexo_inferido == s.sexo_lista)).sum()),
                           "desacuerdo": int(((s.sexo_inferido != "ND") & (s.sexo_inferido != s.sexo_lista)).sum())},
       "figura_publica_por_anio": {int(a): int(g.figura_publica.sum()) for a, g in out.groupby("anio")},
       "ventana_electoral_por_anio": {int(a): int(g.ventana_electoral.sum()) for a, g in out.groupby("anio")},
       "capital_dep_por_anio": {int(a): int(g.capital_dep.sum()) for a, g in out.groupby("anio")},
       "sin_coordenadas": out[out.lat.isna()][["id", "departamento", "municipio", "geo_fuente"]].to_dict("records"),
       "coord_fuente": out.coord_fuente.value_counts().to_dict(), "geo_fuente": out.geo_fuente.value_counts().to_dict(),
       "sin_divipola": int((out.divipola_mpio == "").sum()),
       "sector_por_fuente": out.groupby("sector_fuente").sector.value_counts().unstack(fill_value=0).to_dict(),
       "hechos_varias_victimas_por_anio": {int(a): int((g.groupby("id_hecho").size() > 1).sum()) for a, g in out.groupby("anio")},
       "duplicados": F[F.duplicado_de != ""].groupby(["anio", "motivo_dup"]).size().reset_index().values.tolist(),
       "notas_fecha": out.nota_fecha.value_counts().to_dict()}
(TRABAJO / "resumen_derivacion.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
print(json.dumps({k: res[k] for k in ["victimas_por_anio_rol", "sexo_ND_por_anio", "sexo_validacion", "figura_publica_por_anio",
                                      "capital_dep_por_anio", "coord_fuente", "sin_divipola", "duplicados"]}, ensure_ascii=False, indent=1, default=str))
print(C.to_string())
