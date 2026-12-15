# V1, paso 01: desglose de los 13 253 pares leídos solo por el lector de reglas, de los 3 938 sin leer
# (2 210 + 1 728) y de los 4 313 pares sin código final, contra el estado de la celda.
# Lee la base canónica en solo lectura (pares_v10.csv y celdas_v10.csv), con el mismo filtro que F9/06_flujo_lectura.py.
# Solo conteos. Uso: python -I -X utf8 v1_01_flujo.py
import json, pandas as pd
B = "<raiz_de_trabajo>/02_datos/base_v12_ampliada/"
OUT = "<raiz_de_trabajo>/<carpeta_de_estudios>/verificaciones/contradicciones/"
M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
P = pd.read_csv(B + "pares_v10.csv", dtype=str, keep_default_na=False)
N = P[(P.anio.isin(["2024", "2025"])) & (P.capa == "nacional") & (P.medio.isin(M11))].copy()
C = pd.read_csv(B + "celdas_v10.csv", dtype=str, keep_default_na=False)
C = C[(C.anio.isin(["2024", "2025"])) & (C.capa == "nacional") & (C.medio.isin(M11))]
print("columnas celdas:", list(C.columns))
est = C.set_index(["id_victima", "medio"]).codigo_celda
N["estado_celda"] = [est.get((v, m), "?") for v, m in zip(N.id_victima, N.medio)]
r = {}
v = lambda s: s.replace("", "(vacío)")
# 1. leídos solo por A
soloA = N[(N.codigo_A != "") & (N.codigo_B == "")]
r["soloA"] = len(soloA)
print("\n== solo A: fuente_codigo x tipo\n", pd.crosstab(v(soloA.fuente_codigo), v(soloA.tipo), margins=True))
print("\n== solo A: fuente_codigo x codigo_final\n", pd.crosstab(v(soloA.fuente_codigo), v(soloA.codigo_final), margins=True))
print("\n== solo A: fuente_texto x fuente_codigo\n", pd.crosstab(v(soloA.fuente_texto), v(soloA.fuente_codigo), margins=True))
# 2. sin leer
sl = N[N.leida != "1"]
print("\n== sin leer: fuente_codigo x estado de la celda\n", pd.crosstab(v(sl.fuente_codigo), v(sl.estado_celda), margins=True))
print("\n== sin leer: tipo x estado de la celda\n", pd.crosstab(v(sl.tipo), v(sl.estado_celda), margins=True))
print("\n== sin leer: fuente_texto x fuente_codigo\n", pd.crosstab(v(sl.fuente_texto), v(sl.fuente_codigo), margins=True))
# 3. sin código final
sc = N[N.codigo_final == ""]
print("\n== sin código final: leida x fuente_codigo\n", pd.crosstab(v(sc.leida), v(sc.fuente_codigo), margins=True))
r["sin_codigo_final_total"] = len(sc); r["sin_codigo_final_leidos"] = int((sc.leida == "1").sum())
r["sin_codigo_final_no_leidos"] = int((sc.leida != "1").sum())
json.dump(r, open(OUT + "v1_01_flujo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(r)
