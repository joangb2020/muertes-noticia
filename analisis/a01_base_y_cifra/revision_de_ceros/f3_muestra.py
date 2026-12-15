# f3_muestra.py: muestra aleatoria estratificada de celdas en cero del núcleo (marco: las 3 268 de ceros_LOCAL.csv).
# Estratos: medio (11) por grado de la víctima en tres clases (0 = víctima sin nota localizada; 1 o 2; 3 o más), 33
# estratos. Asignación igual: 8 celdas por estrato (264 en total), para tener intervalo por medio y para cargar la
# muestra hacia las víctimas sin nota, que son las que mueven la cifra de 64. Peso de diseño = N_h / n_h.
# Semilla fija. Escribe marco_muestreo_LOCAL.csv (todo el marco con su estrato y si salió) y muestra_base_LOCAL.csv.
import pathlib
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
SEMILLA = 20261213
POR_ESTRATO = 8

Z = pd.read_csv(AQUI / "ceros_LOCAL.csv", dtype={"id_victima": str})
assert len(Z) == 3268
Z["grado_e"] = np.select([Z.grado == 0, Z.grado <= 2], ["g0", "g1_2"], "g3m")
Z["estrato"] = Z.medio + "|" + Z.grado_e
Z = Z.sort_values(["estrato", "id_victima"]).reset_index(drop=True)
rng = np.random.default_rng(SEMILLA)
Z["u"] = rng.random(len(Z))
Z["N_h"] = Z.groupby("estrato").id_victima.transform("size")
Z["rango"] = Z.groupby("estrato").u.rank(method="first")
Z["en_muestra"] = (Z.rango <= POR_ESTRATO).astype(int)
Z["n_h"] = Z.groupby("estrato").en_muestra.transform("sum")
Z["peso"] = Z.N_h / Z.n_h
Z.drop(columns=["rango"]).to_csv(AQUI / "marco_muestreo_LOCAL.csv", index=False)
M = Z[Z.en_muestra == 1].drop(columns=["rango"]).reset_index(drop=True)
M.insert(0, "caso", [f"C_{k:03d}" for k in range(1, len(M) + 1)])
M.to_csv(AQUI / "muestra_base_LOCAL.csv", index=False)
print("marco:", len(Z), "| estratos:", Z.estrato.nunique(), "| muestra:", len(M), "| semilla:", SEMILLA)
print("muestra por grado:", M.grado_e.value_counts().to_dict(), "| víctimas distintas:", M.id_victima.nunique())
print("muestra por tipo de cero:", M.codigo_celda.value_counts().to_dict(), "| marco:", Z.codigo_celda.value_counts().to_dict())
print("suma de pesos:", round(M.peso.sum(), 1))
