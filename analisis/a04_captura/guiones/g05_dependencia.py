"""Paso 5 de E14: dependencia entre medios.
(a) razón de momios marginal entre pares de medios sobre las 418 (celdas sin observar del par excluidas);
(b) razón de momios condicional al modelo de Rasch (cuasi simetría: efectos de medio + puntaje libre),
    tabla completa 2^11 con la casilla de ceros observada (sin observar como cero);
(c) relación con el texto compartido (insumo agregado de la exposición).
Privacidad: un par con alguna casilla de su tabla 2x2 menor que cinco no se informa."""
import itertools
import json
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

MN = r"<raiz_de_trabajo>"
CAP = MN + r"\articulo_2026-12\captura"
import sys
# uso opcional: g05_dependencia.py <matriz.csv> <prefijo de salida>  (por omisión, el núcleo y "p5")
MAT = sys.argv[1] if len(sys.argv) > 1 else CAP + r"\datos\matriz_nucleo.csv"
PRE = sys.argv[2] if len(sys.argv) > 2 else "p5"
M = pd.read_csv(MAT, index_col=0)
med = list(M.columns)
t = len(med)
Y0 = M.fillna(0).to_numpy().astype(int)

# tabla completa de historias
H = np.array(list(itertools.product([0, 1], repeat=t)))
cod = H @ (2 ** np.arange(t - 1, -1, -1))
cy = Y0 @ (2 ** np.arange(t - 1, -1, -1))
y = np.array([np.sum(cy == c) for c in cod])
k = H.sum(1)
S = np.zeros((len(k), t))  # puntaje libre k = 1..11 (k = 0 es la base)
for j in range(1, t + 1):
    S[:, j - 1] = (k == j)
S = S[:, S.sum(0) > 0]
Xbase = np.column_stack([np.ones(len(y)), H, S])
fit0 = sm.GLM(y, Xbase, family=sm.families.Poisson()).fit()
dev0 = fit0.deviance

filas = []
for a, b in itertools.combinations(range(t), 2):
    m = M.iloc[:, [a, b]].dropna().to_numpy().astype(int)
    n11 = int(((m[:, 0] == 1) & (m[:, 1] == 1)).sum()); n10 = int(((m[:, 0] == 1) & (m[:, 1] == 0)).sum())
    n01 = int(((m[:, 0] == 0) & (m[:, 1] == 1)).sum()); n00 = int(((m[:, 0] == 0) & (m[:, 1] == 0)).sum())
    informa = min(n11, n10, n01, n00) >= 5
    lor = np.log((n11 + .5) * (n00 + .5) / ((n10 + .5) * (n01 + .5)))
    se = np.sqrt(1 / (n11 + .5) + 1 / (n10 + .5) + 1 / (n01 + .5) + 1 / (n00 + .5))
    X = np.column_stack([Xbase, H[:, a] * H[:, b]])
    f = sm.GLM(y, X, family=sm.families.Poisson()).fit()
    lc, sc = f.params[-1], f.bse[-1]
    filas.append(dict(medio_a=med[a], medio_b=med[b], informa=informa,
                      rm_marginal=np.exp(lor), rm_marg_lo=np.exp(lor - 1.96 * se), rm_marg_hi=np.exp(lor + 1.96 * se),
                      rm_condicional=np.exp(lc), rm_cond_lo=np.exp(lc - 1.96 * sc), rm_cond_hi=np.exp(lc + 1.96 * sc),
                      rv_par=dev0 - f.deviance, log_rm_cond=lc))
D = pd.DataFrame(filas)
D["rv_positivo"] = np.where(D.log_rm_cond > 0, D.rv_par, 0)

# texto compartido
T = pd.read_csv(MN + r"\exposicion_2026-12\insumos_texto\base_v12_ampliada\nucleo\t2_parejas_de_medios.csv", dtype=str)
for c in ["contencion_media", "tasa_texto_compartido"]:
    T[c] = pd.to_numeric(T[c], errors="coerce")
key = lambda a, b: tuple(sorted([a, b]))
T["par"] = [key(a, b) for a, b in zip(T.medio_a, T.medio_b)]
D["par"] = [key(a, b) for a, b in zip(D.medio_a, D.medio_b)]
D = D.merge(T[["par", "contencion_media", "tasa_texto_compartido"]], on="par", how="left")

inf = D[D.informa]
res = {"pares": int(len(D)), "pares_informables": int(D.informa.sum()),
       "rasch_cuasi_simetria_desvio": float(dev0), "rasch_gl": int(len(y) - Xbase.shape[1])}
res["marginal_mayor_1_sig"] = int((inf.rm_marg_lo > 1).sum())
res["marginal_menor_1_sig"] = int((inf.rm_marg_hi < 1).sum())
res["condicional_mayor_1_sig"] = int((inf.rm_cond_lo > 1).sum())
res["condicional_menor_1_sig"] = int((inf.rm_cond_hi < 1).sum())
res["mediana_rm_marginal"] = float(inf.rm_marginal.median())
res["mediana_rm_condicional"] = float(inf.rm_condicional.median())
# concentración (solo pares informables): fracción del cociente de verosimilitud que llevan los 5 pares mayores
pos = inf.sort_values("rv_par", ascending=False)
res["rv_total_informables"] = float(inf.rv_par.sum())
res["rv_top5_fraccion"] = float(pos.rv_par.head(5).sum() / inf.rv_par.sum())
res["top5_condicional"] = [f"{a}-{b} ({'+' if l > 0 else '-'})" for a, b, l in
                           zip(pos.medio_a.head(5), pos.medio_b.head(5), pos.log_rm_cond.head(5))]
res["pares_con_colombiainforma_entre_top5"] = int(sum("colombiainforma" in s for s in res["top5_condicional"]))
res["rv_positivo_informables"] = float(inf.rv_positivo.sum())
res["rv_negativo_informables"] = float(inf.rv_par.sum() - inf.rv_positivo.sum())
for col in ["contencion_media", "tasa_texto_compartido"]:
    s = D.dropna(subset=[col])
    s = s[s.informa]
    if len(s) >= 5:
        for lab, x in [("marginal", np.log(s.rm_marginal)), ("condicional", s.log_rm_cond)]:
            rho, p = stats.spearmanr(x, s[col])
            res[f"spearman_{lab}_{col}"] = {"rho": float(rho), "p": float(p), "pares": int(len(s))}

out = D.drop(columns=["par"]).copy()
cols_num = [c for c in out.columns if c.startswith("rm_")]
out.loc[~out.informa, cols_num] = np.nan
out.to_csv(CAP + rf"\resultados\{PRE}_dependencia_pares.csv", index=False)
with open(CAP + rf"\resultados\{PRE}_dependencia.json", "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
print(out[out.informa].sort_values("rv_par", ascending=False)[["medio_a", "medio_b", "rm_marginal", "rm_condicional", "rm_cond_lo", "rm_cond_hi", "rv_par", "contencion_media"]].round(2).to_string())
