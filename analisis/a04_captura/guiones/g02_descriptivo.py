"""Paso 2 de E14: frecuencia de víctimas por número de medios y curva de acumulación.
Tratamiento i (sin observar como cero). Casillas de menos de cinco agrupadas."""
import json
import numpy as np
import pandas as pd

MN = r"<raiz_de_trabajo>"
CAP = MN + r"\articulo_2026-12\captura"
M = pd.read_csv(CAP + r"\datos\matriz_nucleo.csv", index_col=0)
Y = M.fillna(0).to_numpy().astype(int)
N, t = Y.shape
k = Y.sum(1)

# frecuencias agrupadas: 0..6 y 7 o más
grupos = [("0", k == 0)] + [(str(j), k == j) for j in range(1, 7)] + [("7 o más", k >= 7)]
frec = pd.DataFrame({"medios_con_nota": [g for g, _ in grupos], "victimas": [int(m.sum()) for _, m in grupos]})
assert frec.victimas.min() >= 5 and frec.victimas.sum() == N
frec["porcentaje"] = (100 * frec.victimas / N).round(1)
frec.to_csv(CAP + r"\resultados\p2_frecuencias.csv", index=False)

# curva codiciosa
cubiertas = np.zeros(N, bool)
orden, acum, nuevos = [], [], []
rest = list(range(t))
while rest:
    gan = [int((Y[:, j].astype(bool) & ~cubiertas).sum()) for j in rest]
    j = rest[int(np.argmax(gan))]
    nuevos.append(max(gan))
    cubiertas |= Y[:, j].astype(bool)
    orden.append(M.columns[j]); acum.append(int(cubiertas.sum()))
    rest.remove(j)
# agrupar el final: desde el primer paso con menos de cinco víctimas nuevas, un solo punto
corte = next((i for i, g in enumerate(nuevos) if g < 5), t)
cod = pd.DataFrame({"paso": range(1, corte + 1), "victimas_con_nota": acum[:corte]})
cod["fraccion"] = cod.victimas_con_nota / N
cod_final = {"medios_en_el_ultimo_punto": t, "victimas_con_nota": acum[-1], "fraccion": acum[-1] / N,
             "pasos_agrupados": t - corte}
cod.to_csv(CAP + r"\resultados\p2_curva_codiciosa.csv", index=False)

# curva al azar: 2000 permutaciones
rng = np.random.default_rng(20261205)
P = 2000
cur = np.zeros((P, t))
for p in range(P):
    o = rng.permutation(t)
    cub = np.cumsum(Y[:, o], axis=1) > 0
    cur[p] = cub.sum(0) / N
azar = pd.DataFrame({"medios": range(1, t + 1), "media": cur.mean(0), "p25": np.quantile(cur, 0.25, axis=0),
                     "p75": np.quantile(cur, 0.75, axis=0), "minimo": cur.min(0), "maximo": cur.max(0)})
# privacidad: un valor que corresponda a menos de cinco víctimas no se informa
for col in ["p25", "p75", "minimo", "maximo"]:
    azar.loc[azar[col] * N < 5, col] = np.nan
azar.loc[azar.minimo.isna(), ["minimo", "maximo"]] = np.nan
azar.to_csv(CAP + r"\resultados\p2_curva_azar.csv", index=False)

res = {"frecuencias": frec.to_dict("records"), "codiciosa": cod.to_dict("records"), "codiciosa_final": cod_final,
       "azar": azar.round(4).to_dict("records"),
       "nota": "orden codicioso por víctimas nuevas; desde el primer medio que agrega menos de cinco, los demás van en un solo punto"}
with open(CAP + r"\resultados\p2_descriptivo.json", "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(frec.to_string()); print(cod.to_string()); print(cod_final); print(azar.round(3).to_string())
print("orden (interno):", orden[:corte])
