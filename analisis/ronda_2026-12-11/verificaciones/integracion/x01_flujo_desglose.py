# x01: desglose del embudo de lectura (Tabla 1 del artículo) para las macros de cifras_externos.tex.
# Mismo filtro que V1 (v1_01_flujo.py) y F9 (06_flujo_lectura.py). Lee la base canónica en solo lectura. Solo conteos.
# Uso: python -I -X utf8 x01_flujo_desglose.py [--explorar]
import json, sys
from pathlib import Path
import pandas as pd

B = "<raiz_de_trabajo>/02_datos/base_v12_ampliada/"
OUT = Path(__file__).resolve().parent / "x01_flujo.json"
M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas",
       "colombiainforma", "verdadabierta"]
P = pd.read_csv(B + "pares_v10.csv", dtype=str, keep_default_na=False)
N = P[(P.anio.isin(["2024", "2025"])) & (P.capa == "nacional") & (P.medio.isin(M11))].copy()
C = pd.read_csv(B + "celdas_v10.csv", dtype=str, keep_default_na=False)
C = C[(C.anio.isin(["2024", "2025"])) & (C.capa == "nacional") & (C.medio.isin(M11))]
est = C.set_index(["id_victima", "medio"]).codigo_celda
N["estado_celda"] = [est.get((v, m), "?") for v, m in zip(N.id_victima, N.medio)]
soloA = N[(N.codigo_A != "") & (N.codigo_B == "")]
sl = N[N.leida != "1"]
if "--explorar" in sys.argv:
    print(pd.crosstab(soloA.fuente_codigo, soloA.codigo_final, margins=True))
    print(pd.crosstab(soloA.fuente_texto, soloA.fuente_codigo, margins=True))
    print(pd.crosstab(sl.fuente_codigo, sl.estado_celda, margins=True))
    print(pd.crosstab(sl.fuente_texto, sl.fuente_codigo, margins=True))
    sys.exit()
resto = sl[sl.fuente_codigo != "pendiente_wayback"]
r = {
    "soloA": len(soloA),
    "soloA_ampliada": int((soloA.fuente_codigo == "cuerpo").sum()),
    "soloA_archivo": int((soloA.fuente_codigo == "wayback").sum()),
    "soloA_cero": int((soloA.codigo_final == "0").sum()),
    "soloA_x": int((soloA.codigo_final == "X").sum()),
    "soloA_titular": int((soloA.fuente_texto == "solo_titular").sum()),
    "sinleer": len(sl),
    "sinleer_archivo": int((sl.fuente_codigo == "pendiente_wayback").sum()),
    "sinleer_resto": len(resto),
    "sinleer_resto_nota": int((resto.estado_celda == "1").sum()),
    "sinleer_resto_sinobs": int(resto.estado_celda.str.startswith("NA").sum()),
    "sinleer_resto_corte": int((resto.estado_celda == "0_corte").sum()),
    "sinleer_resto_contexto": int((resto.fuente_texto != "").sum()),
}
assert r["soloA_ampliada"] + r["soloA_archivo"] == r["soloA"] == r["soloA_cero"] + r["soloA_x"]
assert r["sinleer_resto_nota"] + r["sinleer_resto_sinobs"] + r["sinleer_resto_corte"] == r["sinleer_resto"]
OUT.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
print(r)
