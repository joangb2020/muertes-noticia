"""Réplica de cuatro años: matriz 877 x 8 del marco de ocho medios,
2022 a 2025, versión `_despues` (solo lectura). Escribe en captura/datos/marco8/."""
import json
import os
import pandas as pd

MN = r"<raiz_de_trabajo>"
SRC = MN + r"\articulo_2026-12\datos_nuevos\LOCAL\marco8_2022_2025"
OUT = MN + r"\articulo_2026-12\captura\datos\marco8"
os.makedirs(OUT, exist_ok=True)

c = pd.read_csv(SRC + r"\celdas_marco8_despues.csv", dtype=str)
v = pd.read_csv(SRC + r"\victimas_marco8_despues.csv", dtype=str)
k = pd.read_csv(SRC + r"\conteos_marco8_despues.csv", dtype=str)
mapa = {"con_nota": 1.0, "cero": 0.0, "sin_observar": float("nan")}
c["z"] = c.estado_marco.map(mapa)
assert c.estado_marco.isin(mapa).all()
M = c.pivot(index="id_victima", columns="medio", values="z")
M = M[sorted(M.columns)]
vv = v.set_index("id_victima").loc[M.index]
anio = vv.anio.astype(int)

ctrl = {"medios": list(M.columns), "por_anio": {}}
ok = True
for a, g in M.groupby(anio):
    unos = (g == 1).sum(1); nas = g.isna().sum(1)
    d = {"victimas": len(g), "todo_observado": int((nas == 0).sum()), "con_nota": int((unos > 0).sum()),
         "sin_nota": int((unos == 0).sum()), "sin_nota_todo_observado": int(((unos == 0) & (nas == 0)).sum()),
         "celdas_con_nota": int((g == 1).sum().sum()), "celdas_cero": int((g == 0).sum().sum()),
         "celdas_sin_observar": int(g.isna().sum().sum())}
    ref = k[k.anio == str(a)].iloc[0]
    pares = [("victimas", "victimas"), ("todo_observado", "todo_observado"), ("con_nota", "con_nota"),
             ("sin_nota", "sin_nota_total"), ("sin_nota_todo_observado", "sin_nota_todo_observado"),
             ("celdas_con_nota", "celdas_con_nota"), ("celdas_cero", "celdas_cero"),
             ("celdas_sin_observar", "celdas_sin_observar")]
    d["coincide"] = all(d[x] == int(ref[y]) for x, y in pares)
    ok &= d["coincide"]
    ctrl["por_anio"][str(a)] = d
ctrl["coincide_todo"] = bool(ok)
ctrl["capturas_por_medio_menos_de_cinco"] = [m for m in M.columns if (M[m] == 1).sum() < 5]
print(json.dumps(ctrl, indent=1, ensure_ascii=False))
if not ok:
    raise SystemExit("CONTROL NO COINCIDE: PARAR")
M.to_csv(OUT + r"\matriz_marco8.csv", na_rep="NA")
pd.DataFrame({"anio": anio}).to_csv(OUT + r"\anio_marco8.csv")
with open(OUT + r"\control_marco8.json", "w", encoding="utf-8") as f:
    json.dump(ctrl, f, indent=1, ensure_ascii=False)
