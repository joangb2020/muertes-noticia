# g08b: respuesta a la revisión. Declarado: el contraste "disputa frente al resto" y la familia de
# especificaciones se fijaron DESPUES de ver los datos (la categoria "ninguna familia" quedo con pocas victimas sin nota).
# Por eso no se corrige por multiplicidad: se presenta una curva de especificaciones (analisis de sensibilidad).
#  1. Curva de especificaciones del nucleo: razon de odds de la disputa (logistica, errores por hecho) con cada conjunto de
#     controles: ninguno; año y rol; mas PDET; mas capital; mas region; todos; todos mas tamaño del hecho y figura publica;
#     y en escala de probabilidad, el modelo lineal con los mismos controles sin y con efectos fijos de departamento, la
#     logistica condicional por departamento y el efecto marginal promedio de la logistica principal.
#  2. Paneles (F8) partidos por periodo: victimas del nucleo (2024 y 2025) y fuera del nucleo (2022, 2023, 2026), con
#     interaccion disputa x periodo. Las victimas del nucleo estan dentro de los dos paneles.
#  3. Conteo de victimas de los paneles: F8 trae 1 008 (P5) y 598 (P8); aqui 1 006 y 597 porque 2 victimas de la lista
#     no tienen municipio (una de 2022 y una de 2026) y no tienen medida de presencia.
# Salidas: tablas\g08b_curva.csv, tablas\g08b_periodos.csv, tablas\g08b_resumen.json.
import os, json, warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from statsmodels.discrete.conditional_models import ConditionalLogit

warnings.filterwarnings("ignore")
MN = r"<raiz_de_trabajo>"
AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "tablas")

V = pd.read_csv(os.path.join(AQUI, "LOCAL", "victimas_presencia_LOCAL.csv"))
V["firmante"] = (V.rol == "Firmante").astype(int)
V["sin_nota"] = (V.unos_nac == 0).astype(int)
V["disputa"] = (V.I_n3_2022 >= 2).astype(int)
V["anio_f"] = V.anio.astype(str)
V["varias"] = (V.victimas_hecho > 1).astype(int)
N = V[V.anio.isin([2024, 2025])].copy()
assert len(N) == 418


def lg(formula, d, grupos):
    return smf.glm(formula, data=d, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(grupos)[0]})


ESPEC = [("sin controles", ""), ("año y rol", "C(anio_f) + firmante"), ("año, rol y PDET", "C(anio_f) + firmante + pdet"),
         ("año, rol y capital", "C(anio_f) + firmante + capital_dep"), ("año, rol y región", "C(anio_f) + firmante + C(region)"),
         ("año, rol, PDET, capital y región (principal)", "C(anio_f) + firmante + pdet + capital_dep + C(region)"),
         ("principal más hecho de varias víctimas y figura pública", "C(anio_f) + firmante + pdet + capital_dep + C(region) + varias + figura_publica")]
cur = []
for nom, ctrl in ESPEC:
    f = lg("sin_nota ~ disputa" + (" + " + ctrl if ctrl else ""), N, N.id_hecho)
    b, se = f.params["disputa"], f.bse["disputa"]
    cur.append(dict(especificacion=nom, escala="razón de odds", estimacion=round(float(np.exp(b)), 2),
                    ic_inf=round(float(np.exp(b - 1.96 * se)), 2), ic_sup=round(float(np.exp(b + 1.96 * se)), 2), p=round(float(f.pvalues["disputa"]), 4)))
# efecto marginal promedio de la principal (puntos porcentuales)
f = smf.glm("sin_nota ~ disputa + C(anio_f) + firmante + pdet + capital_dep + C(region)", data=N, family=sm.families.Binomial()).fit()
d1 = N.assign(disputa=1); d0 = N.assign(disputa=0)
ame = float((f.predict(d1) - f.predict(d0)).mean())
cur.append(dict(especificacion="principal, efecto marginal promedio", escala="puntos porcentuales", estimacion=round(100 * ame, 1),
                ic_inf=np.nan, ic_sup=np.nan, p=np.nan))
# lineal con los mismos controles, sin y con efectos fijos de departamento (errores por municipio)
for nom, extra in [("lineal, principal sin efectos fijos de departamento", " + C(region)"),
                   ("lineal, principal con efectos fijos de departamento", " + C(dp)")]:
    f = smf.ols("sin_nota ~ disputa + C(anio_f) + firmante + pdet + capital_dep" + extra, data=N).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(N.mpio)[0]})
    b, se = f.params["disputa"], f.bse["disputa"]
    cur.append(dict(especificacion=nom, escala="puntos porcentuales", estimacion=round(100 * b, 1), ic_inf=round(100 * (b - 1.96 * se), 1),
                    ic_sup=round(100 * (b + 1.96 * se), 1), p=round(float(f.pvalues["disputa"]), 4)))
# logistica condicional por departamento
X = N[["disputa", "firmante", "pdet", "capital_dep"]].assign(a2025=(N.anio == 2025).astype(int))
cl = ConditionalLogit(N.sin_nota.values, X.values, groups=N.dp.values).fit(disp=0)
b, se = cl.params[0], cl.bse[0]
cur.append(dict(especificacion="logística condicional por departamento", escala="razón de odds", estimacion=round(float(np.exp(b)), 2),
                ic_inf=round(float(np.exp(b - 1.96 * se)), 2), ic_sup=round(float(np.exp(b + 1.96 * se)), 2), p=round(float(cl.pvalues[0]), 4)))
CU = pd.DataFrame(cur)
print(CU.to_string())
CU.to_csv(os.path.join(TAB, "g08b_curva.csv"), index=False)

# ------------------------------------------------------------------ paneles por periodo
F = pd.read_csv(os.path.join(MN, "<carpeta_de_estudios>", "serie_de_tiempo", "datos_LOCAL", "victimas_F8_LOCAL.csv"))
per, res_p = [], {}
CTRL = "C(anio_f) + firmante + pdet + capital_dep + C(region)"
for marco, nombre in [("P5", "cinco medios"), ("P8", "ocho medios")]:
    P = F[F.marco == marco].merge(V[["id_victima", "disputa", "pdet", "capital_dep", "dp", "mpio", "firmante"]], on="id_victima", how="inner")
    P["anio_f"] = P.anio.astype(str); P["nucleo"] = P.anio.isin([2024, 2025]).astype(int)
    res_p[marco] = dict(victimas_F8=int((F.marco == marco).sum()), victimas_con_municipio=len(P))
    for etq, d in [("todo el panel", P), ("núcleo (2024 y 2025)", P[P.nucleo == 1]), ("fuera del núcleo", P[P.nucleo == 0])]:
        f = lg(f"sin_nota_alta ~ disputa + {CTRL}", d, d.id_hecho)
        b, se = f.params["disputa"], f.bse["disputa"]
        per.append(dict(panel=nombre, periodo=etq, victimas=len(d), sin_nota=int(d.sin_nota_alta.sum()),
                        pct_sin_nota=round(100 * d.sin_nota_alta.mean(), 1), razon_odds=round(float(np.exp(b)), 2),
                        ic_inf=round(float(np.exp(b - 1.96 * se)), 2), ic_sup=round(float(np.exp(b + 1.96 * se)), 2), p=round(float(f.pvalues["disputa"]), 4)))
    f = lg(f"sin_nota_alta ~ disputa + disputa:nucleo + {CTRL}", P, P.id_hecho)   # nucleo lo absorben los efectos de año
    t = "disputa:nucleo"
    res_p[marco]["interaccion_razon"] = round(float(np.exp(f.params[t])), 2)
    res_p[marco]["interaccion_ic"] = [round(float(np.exp(f.params[t] - 1.96 * f.bse[t])), 2), round(float(np.exp(f.params[t] + 1.96 * f.bse[t])), 2)]
    res_p[marco]["interaccion_p"] = round(float(f.pvalues[t]), 4)
PE = pd.DataFrame(per)
print(PE.to_string()); print(res_p)
PE.to_csv(os.path.join(TAB, "g08b_periodos.csv"), index=False)
or_vals = CU[CU.escala == "razón de odds"].estimacion
json.dump(dict(paneles=res_p, rango_razon_odds_curva=[float(or_vals.min()), float(or_vals.max())],
               victimas_sin_municipio="<5 (registros de la lista sin municipio; no se cruzan con la cobertura)"),
          open(os.path.join(TAB, "g08b_resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("listo")
