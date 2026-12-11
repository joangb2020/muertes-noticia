# 07_validar_fechas_2016.py: la lista de 2016 de "Todos los nombres" (jun-2018) trae casi todas las fechas en mm/dd/aaaa y unas
# pocas en dd/mm/aaaa (04_unificar.py las resuelve fila a fila). Se contrastan con el informe final de 2016 (feb-2017), que
# escribe las fechas en letras ("Enero 3 de 2016"), emparejando por nombre normalizado.
# Salida: crudos/indepaz/_trabajo/validacion_fechas_2016.json
import re, sys, json, pathlib
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_indepaz import TRABAJO
from reglas_v9 import norm

M = {m: i + 1 for i, m in enumerate("enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split())}
F = pd.read_csv(TRABAJO / "victimas_todas_filas.csv", dtype=str, keep_default_na=False)
P = pd.read_csv(TRABAJO / "pdf_filas.csv", dtype=str, keep_default_na=False)
i16 = P[P.fuente_lista == "if2016_lideres"].copy()
def f(s):
    m = re.match(r"\s*([A-Za-z]+)\s+(\d{1,2})\s+de\s+(\d{4})", s)
    return pd.Timestamp(int(m.group(3)), M[norm(m.group(1))], int(m.group(2))) if m and norm(m.group(1)) in M else pd.NaT
i16["f_informe"] = i16.fecha_txt.map(f); i16["k"] = i16.nombre.map(norm)
t = F[F.fuente_lista == "tn2018_lideres2016"].copy(); t["k"] = t.nombre.map(norm)
j = t.merge(i16[["k", "f_informe"]], on="k"); j["fecha"] = pd.to_datetime(j.fecha)
c = j[j.f_informe.notna() & (j.f_informe.dt.year == 2016)]
res = {"filas_2016": int(len(t)), "emparejadas_por_nombre": int(len(j)), "comparables": int(len(c)),
       "misma_fecha": int((c.fecha == c.f_informe).sum()),
       "por_tipo_de_lectura": {k: [int((g.fecha == g.f_informe).sum()), int(len(g))] for k, g in c.groupby("nota_fecha")},
       "distintas": c[c.fecha != c.f_informe][["id", "fecha_txt", "nota_fecha"]].assign(
           fecha=c.fecha.dt.strftime("%Y-%m-%d"), f_informe=c.f_informe.dt.strftime("%Y-%m-%d")).to_dict("records")}
(TRABAJO / "validacion_fechas_2016.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
