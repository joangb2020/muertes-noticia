"""Segundo cálculo independiente (Python) del estimador de Chao y de dos log-lineales (Mt, Mth Darroch),
tratamiento i, comparado con la tabla del paso 3 hecha en R."""
import itertools
import json
import numpy as np
import pandas as pd
import statsmodels.api as sm

MN = r"<raiz_de_trabajo>"
CAP = MN + r"\articulo_2026-12\captura"
M = pd.read_csv(CAP + r"\datos\matriz_nucleo.csv", index_col=0)
Y = M.fillna(0).to_numpy().astype(int)
Y = Y[Y.sum(1) > 0]
n, t = Y.shape
k = Y.sum(1)
f1, f2 = int((k == 1).sum()), int((k == 2).sum())
chao = (t - 1) / t * f1 ** 2 / (2 * f2)

H = np.array([h for h in itertools.product([0, 1], repeat=t) if sum(h) > 0])
pw = 2 ** np.arange(t - 1, -1, -1)
cnt = pd.Series(Y @ pw).value_counts()
y = np.array([cnt.get(c, 0) for c in H @ pw])
kk = H.sum(1)
res = {"n": n, "f1": f1, "f2": f2, "chao_py": chao}
for nom, X in [("Mt", H), ("Mth Darroch", np.column_stack([H, kk ** 2 / 2]))]:
    f = sm.GLM(y, sm.add_constant(X), family=sm.families.Poisson()).fit()
    res[nom + "_py"] = float(np.exp(f.params[0]))
T = pd.read_csv(CAP + r"\resultados\p3_tabla_estimadores.csv")
Ti = T[T.tratamiento == "i"].set_index("id")
res["chao_R"] = float(Ti.loc["chao", "f0"])
res["Mt_R"] = float(Ti.loc["Mt", "f0"])
res["Mth Darroch_R"] = float(Ti.loc["Mth Darroch", "f0"])
res["coinciden"] = all(abs(res[a + "_py"] - res[a + "_R"]) < 1e-3 for a in ["chao", "Mt", "Mth Darroch"])
with open(CAP + r"\resultados\p3_verificacion_python.json", "w", encoding="utf-8") as fh:
    json.dump(res, fh, indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
