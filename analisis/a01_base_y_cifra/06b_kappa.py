# Reanálisis, paso 06b: kappa de Cohen entre el lector de reglas (A) y el modelo local (B), calculado desde los datos.
# Pares: los 4 286 pares del núcleo (2024 y 2025, once medios nacionales) con código de A y de B no vacíos en
# pares_v10.csv (columnas codigo_A y codigo_B, códigos 1, M, 0 y X). Binario: 1 frente a todo lo demás.
# Intervalo: percentiles de 2 000 réplicas que remuestrean hechos completos (todos los pares de las víctimas de un hecho),
# semilla 20261217. Solo conteos. Uso: python -I -X utf8 06b_kappa.py
import json, numpy as np, pandas as pd
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "comun"))
from rutas import BASE, ANALISIS  # noqa: E402
B = str(BASE) + "/"; DIR_RE = str(ANALISIS / "a01_base_y_cifra") + "/"
M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
P = pd.read_csv(B + "pares_v10.csv", dtype=str, keep_default_na=False)
P = P[(P.anio.isin(["2024", "2025"])) & (P.capa == "nacional") & (P.medio.isin(M11)) & (P.codigo_A != "") & (P.codigo_B != "")]
V = pd.read_csv(B + "victimas_v10.csv", dtype=str, keep_default_na=False)
P = P.merge(V[["id_victima", "id_hecho"]], on="id_victima", how="left"); assert P.id_hecho.notna().all()
cods = ["1", "M", "0", "X"]
def kap(a, b, cats):
    a = np.asarray(a); b = np.asarray(b); po = np.mean(a == b); pe = sum(np.mean(a == c) * np.mean(b == c) for c in cats); return (po - pe) / (1 - pe), po, pe
k4, po4, pe4 = kap(P.codigo_A, P.codigo_B, cods)
k2, po2, pe2 = kap(P.codigo_A == "1", P.codigo_B == "1", [True, False])
idx = {h: np.flatnonzero((P.id_hecho == h).to_numpy()) for h in P.id_hecho.unique()}; hs = list(idx)
rng = np.random.default_rng(20261217); A = P.codigo_A.to_numpy(); Bv = P.codigo_B.to_numpy(); b4, b2 = [], []
for _ in range(2000):
    s = np.concatenate([idx[hs[i]] for i in rng.integers(0, len(hs), len(hs))])
    b4.append(kap(A[s], Bv[s], cods)[0]); b2.append(kap(A[s] == "1", Bv[s] == "1", [True, False])[0])
out = {"pares": len(P), "hechos": len(hs), "victimas": int(P.id_victima.nunique()),
       "kappa_binario": round(k2, 3), "acuerdo_binario": round(po2, 3), "azar_binario": round(pe2, 3),
       "kappa_binario_ic95_hechos": [round(float(np.percentile(b2, 2.5)), 3), round(float(np.percentile(b2, 97.5)), 3)],
       "kappa_4": round(k4, 3), "acuerdo_4": round(po4, 3), "azar_4": round(pe4, 3),
       "kappa_4_ic95_hechos": [round(float(np.percentile(b4, 2.5)), 3), round(float(np.percentile(b4, 97.5)), 3)],
       "desacuerdos_4": int((P.codigo_A != P.codigo_B).sum()), "desacuerdos_binarios": int(((P.codigo_A == "1") != (P.codigo_B == "1")).sum()),
       "por_tipo_de_candidata": P.tipo.value_counts().to_dict()}
json.dump(out, open(DIR_RE + "tablas/06b_kappa.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
