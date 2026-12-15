# g08: la pregunta de fondo con presencia independiente.
# ¿Queda mas a menudo sin nota localizada (bajo el protocolo) la victima de un municipio con mas presencia armada o con
# disputa entre grupos? Presencia: Indepaz (I3, primer semestre de 2022; sensibilidad 2021 o 2022 y continuidad), UCDP
# como contraste. Controles: año, region (efectos fijos) o departamento (efectos fijos, modelo lineal de probabilidad),
# PDET, capital de departamento, rol. Errores agrupados por hecho (y por municipio como sensibilidad); remuestreo por
# hecho para el modelo principal. Segundo desenlace: medios con nota sobre celdas observadas (binomial por victima).
# Panel largo (F8): P5 (cinco medios, 2022 a 2026, 1 008 victimas) y P8 (ocho medios, 2023 T4 a 2026 T3, 598 victimas).
# Salidas: tablas\g08_modelos.csv, tablas\g08_descriptivo.csv, tablas\g08_resumen.json.
import os, json, warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
MN = r"<raiz_de_trabajo>"
AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "tablas")
SEMILLA = 20261211
MIN = 5
B = 1000


def casilla(k):
    return "<5" if 0 < k < MIN else int(k)


V = pd.read_csv(os.path.join(AQUI, "LOCAL", "victimas_presencia_LOCAL.csv"))
V["firmante"] = (V.rol == "Firmante").astype(int)
V["sin_nota"] = (V.unos_nac == 0).astype(int)
V["sin_nota_inf"] = ((V.unos_nac == 0) & (V.na_nac == 0)).astype(int)
V["obs"] = 11 - V.na_nac
V["no_nota"] = V.obs - V.unos_nac
V["cat"] = pd.cut(V.I_n3_2022, [-1, 0, 1, 3], labels=["0", "1", "2"]).astype(str)
V["cat2122"] = pd.cut(V.I_n3_2122, [-1, 0, 1, 3], labels=["0", "1", "2"]).astype(str)
V["disputa"] = (V.I_n3_2022 >= 2).astype(int)
V["intens_z"] = (V.I_intensidad - V.I_intensidad.mean()) / V.I_intensidad.std()
V["u_cat"] = pd.cut(V.U_previo_n3, [-1, 0, 1, 3], labels=["0", "1", "2"]).astype(str)
V["anio_f"] = V.anio.astype(str)
for f in ["Clan del Golfo", "Disidencias", "ELN"]:
    V["fam_" + f.split()[0]] = V[f"I_{f}_2022"]
N = V[V.anio.isin([2024, 2025])].copy()
assert len(N) == 418 and N.sin_nota.sum() == 64 and N.sin_nota_inf.sum() == 28

# ------------------------------------------------------------------ descriptivo del nucleo por categoria Indepaz
desc = []
N["cat01"] = np.where(N.cat == "2", "2", "01")
for var, etiquetas in [("cat", {"0": "ninguna familia", "1": "una familia", "2": "dos o tres (disputa)"}),
                       ("cat01", {"01": "ninguna o una familia"}),
                       ("u_cat", {"0": "UCDP: ningun grupo", "1": "UCDP: uno", "2": "UCDP: dos o mas"})]:
    for c, et in etiquetas.items():
        x = N[N[var] == c]
        desc.append(dict(medida=var, categoria=et, victimas=len(x), sin_nota=int(x.sin_nota.sum()),
                         pct_sin_nota=round(100 * x.sin_nota.mean(), 1), sin_nota_cota_inferior=int(x.sin_nota_inf.sum()),
                         medios_con_nota_media=round(x.unos_nac.mean(), 2), pdet_pct=round(100 * x.pdet.mean(), 1),
                         capital_pct=round(100 * x.capital_dep.mean(), 1), firmantes=int(x.firmante.sum())))
DE = pd.DataFrame(desc)
print(DE.to_string())


def ic_boot_prop(x, hechos, rng):
    """IC por remuestreo de hechos para una proporcion."""
    h = pd.factorize(hechos)[0]; H = h.max() + 1
    num = np.bincount(h, weights=x, minlength=H); den = np.bincount(h, minlength=H)
    W = rng.multinomial(H, np.ones(H) / H, size=B)
    b = (W @ num) / np.maximum(W @ den, 1e-9)
    return np.quantile(b, .025), np.quantile(b, .975)


rng = np.random.default_rng(SEMILLA)
lo, hi = [], []
for r in DE.itertuples():
    x = N[N[r.medida] == {"ninguna o una familia": "01", "ninguna familia": "0", "una familia": "1", "dos o tres (disputa)": "2", "UCDP: ningun grupo": "0",
                          "UCDP: uno": "1", "UCDP: dos o mas": "2"}[r.categoria]]
    a, b_ = ic_boot_prop(x.sin_nota.values.astype(float), x.id_hecho.values, rng)
    lo.append(round(100 * a, 1)); hi.append(round(100 * b_, 1))
DE["ic_inf"] = lo; DE["ic_sup"] = hi
pub = DE.copy()
for c in ["victimas", "sin_nota", "sin_nota_cota_inferior", "firmantes"]:
    pub[c] = pub[c].map(casilla)
pub.loc[DE.sin_nota < MIN, ["pct_sin_nota", "ic_inf", "ic_sup"]] = np.nan
# "ninguna familia" tiene menos de cinco victimas sin nota: en la tabla publica no van ni "ninguna" ni "una" por separado
# (cualquiera de las dos se despejaria por resta con "ninguna o una"); solo "ninguna o una" y "dos o tres".
pub = pub[~((DE.medida == "cat") & DE.categoria.isin(["ninguna familia", "una familia"]))]
pub.to_csv(os.path.join(TAB, "g08_descriptivo.csv"), index=False)
DE.to_csv(os.path.join(AQUI, "LOCAL", "g08_descriptivo_completo_LOCAL.csv"), index=False)

# ------------------------------------------------------------------ modelos
res = []


def guardar(nombre, muestra, desenlace, fit, terminos, cluster, n, eventos, nota=""):
    for t in terminos:
        if t not in fit.params.index:
            continue
        b, se = fit.params[t], fit.bse[t]
        lineal = nombre.startswith("LPM")
        res.append(dict(modelo=nombre, muestra=muestra, desenlace=desenlace, termino=t, n=n, eventos=eventos, errores=cluster,
                        estimacion=round(float(b if lineal else np.exp(b)), 3),
                        ic_inf=round(float(b - 1.96 * se if lineal else np.exp(b - 1.96 * se)), 3),
                        ic_sup=round(float(b + 1.96 * se if lineal else np.exp(b + 1.96 * se)), 3),
                        p=round(float(fit.pvalues[t]), 4), escala="diferencia de probabilidad" if lineal else "razón de odds", nota=nota))


def logit(formula, d, grupos, nombre, muestra, desenlace, terminos, cluster="hecho"):
    fit = smf.glm(formula, data=d, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(grupos)[0]})
    y = formula.split("~")[0].strip()
    guardar(nombre, muestra, desenlace, fit, terminos, cluster, len(d), int(d[y].sum()) if y in d else None)
    return fit


CTRL = "C(anio_f) + firmante + pdet + capital_dep + C(region)"
TC = ["C(cat)[T.1]", "C(cat)[T.2]"]
# 1. principal: sin nota (protocolo), categorias Indepaz 2022
logit(f"sin_nota ~ C(cat) + {CTRL}", N, N.id_hecho, "Logística, categorías Indepaz 2022", "núcleo", "sin nota (protocolo)", TC)
logit(f"sin_nota ~ C(cat) + {CTRL}", N, N.mpio, "Logística, categorías Indepaz 2022", "núcleo", "sin nota (protocolo)", TC, "municipio")
logit(f"sin_nota ~ C(cat) + C(anio_f) + firmante", N, N.id_hecho, "Logística sin PDET, capital ni región", "núcleo", "sin nota (protocolo)", TC)
# cota inferior: ninguna victima sin nota de cota inferior en la categoria "ninguna familia" (separacion): solo disputa
logit(f"sin_nota_inf ~ disputa + {CTRL}", N, N.id_hecho, "Logística, disputa (dos o tres familias)", "núcleo", "sin nota (cota inferior)", ["disputa"])
logit(f"sin_nota ~ disputa + {CTRL}", N, N.id_hecho, "Logística, disputa (dos o tres familias)", "núcleo", "sin nota (protocolo)", ["disputa"])
logit(f"sin_nota ~ disputa + {CTRL}", N, N.mpio, "Logística, disputa (dos o tres familias)", "núcleo", "sin nota (protocolo)", ["disputa"], "municipio")
logit(f"sin_nota ~ disputa + C(anio_f) + firmante", N, N.id_hecho, "Logística sin PDET, capital ni región", "núcleo", "sin nota (protocolo)", ["disputa"])
logit(f"sin_nota ~ intens_z + {CTRL}", N, N.id_hecho, "Logística, intensidad de continuidad (por desviación estándar)", "núcleo", "sin nota (protocolo)", ["intens_z"])
logit(f"sin_nota ~ C(cat2122) + {CTRL}", N, N.id_hecho, "Logística, categorías Indepaz 2021 o 2022", "núcleo", "sin nota (protocolo)", ["C(cat2122)[T.1]", "C(cat2122)[T.2]"])
logit(f"sin_nota ~ fam_Clan + fam_Disidencias + fam_ELN + {CTRL}", N, N.id_hecho, "Logística, familias Indepaz 2022", "núcleo", "sin nota (protocolo)", ["fam_Clan", "fam_Disidencias", "fam_ELN"])
logit(f"sin_nota ~ C(u_cat) + {CTRL}", N, N.id_hecho, "Logística, UCDP (365 días previos), contraste", "núcleo", "sin nota (protocolo)", ["C(u_cat)[T.1]", "C(u_cat)[T.2]"])
# departamento como efecto fijo: modelo lineal de probabilidad (con 64 eventos la logística con 29 efectos fijos separa)
for nom, f_, t in [("LPM, categorías Indepaz 2022, efectos fijos de departamento", f"sin_nota ~ C(cat) + C(anio_f) + firmante + pdet + capital_dep + C(dp)", TC),
                   ("LPM, disputa, efectos fijos de departamento", f"sin_nota ~ disputa + C(anio_f) + firmante + pdet + capital_dep + C(dp)", ["disputa"])]:
    fit = smf.ols(f_, data=N).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(N.mpio)[0]})
    guardar(nom, "núcleo", "sin nota (protocolo)", fit, t, "municipio", len(N), int(N.sin_nota.sum()))
# segundo desenlace: medios con nota sobre celdas observadas (binomial por victima)
for nom, rhs, t in [("Binomial, medios con nota, categorías Indepaz 2022", f"C(cat) + {CTRL}", TC),
                    ("Binomial, medios con nota, disputa", f"disputa + {CTRL}", ["disputa"]),
                    ("Binomial, medios con nota, UCDP", f"C(u_cat) + {CTRL}", ["C(u_cat)[T.1]", "C(u_cat)[T.2]"])]:
    fit = smf.glm(f"unos_nac + no_nota ~ {rhs}", data=N, family=sm.families.Binomial()).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(N.id_hecho)[0]})
    guardar(nom, "núcleo", "medios con nota (por celda observada)", fit, t, "hecho", len(N), None)

# remuestreo por hecho del modelo principal (razones de odds de las categorias)
h = pd.factorize(N.id_hecho)[0]; idx = {k: np.flatnonzero(h == k) for k in range(h.max() + 1)}
rb = np.random.default_rng(SEMILLA + 1)
bs = []
for _ in range(B):
    ii = np.concatenate([idx[k] for k in rb.integers(0, h.max() + 1, h.max() + 1)])
    try:
        f = smf.glm(f"sin_nota ~ C(cat) + {CTRL}", data=N.iloc[ii], family=sm.families.Binomial()).fit()
        f2 = smf.glm(f"sin_nota ~ disputa + {CTRL}", data=N.iloc[ii], family=sm.families.Binomial()).fit()
        bs.append(np.r_[f.params[TC].values, f2.params["disputa"]])
    except Exception:
        pass
bs = np.array(bs)
bs = bs[np.all(np.abs(bs) < 15, axis=1)]
boot = {t: [round(float(np.exp(np.quantile(bs[:, j], .025))), 2), round(float(np.exp(np.quantile(bs[:, j], .975))), 2)]
        for j, t in enumerate(TC + ["disputa"])}
print("remuestreo por hecho (", len(bs), "):", boot)

# ------------------------------------------------------------------ panel largo (F8)
F = pd.read_csv(os.path.join(MN, "<carpeta_de_estudios>", "serie_de_tiempo", "datos_LOCAL", "victimas_F8_LOCAL.csv"))
cols = ["id_victima", "cat", "cat2122", "disputa", "intens_z", "pdet", "capital_dep", "dp", "mpio", "firmante"]
pan = {}
for marco in ["P5", "P8"]:
    P = F[F.marco == marco].merge(V[cols], on="id_victima", how="inner")
    P["anio_f"] = P.anio.astype(str); P["no_nota"] = P.n_obs - P.unos
    pan[marco] = P
    for nom, d, t in [("Logística, categorías Indepaz 2022", P, TC),
                      ("Logística, categorías Indepaz 2022, sin las víctimas de 2022", P[P.anio >= 2023] if marco == "P5" else None, TC),
                      ("Logística, categorías Indepaz 2021 o 2022", P, ["C(cat2122)[T.1]", "C(cat2122)[T.2]"]),
                      ("Logística, disputa (dos o tres familias)", P, ["disputa"])]:
        if d is None:
            continue
        var = "cat2122" if "2021 o 2022" in nom else ("disputa" if "disputa" in nom else "cat")
        rhs = f"C({var})" if var != "disputa" else "disputa"
        logit(f"sin_nota_alta ~ {rhs} + {CTRL}", d, d.id_hecho, nom, f"panel {marco}", "sin nota en el panel (protocolo)", t)
    fit = smf.glm(f"unos + no_nota ~ C(cat) + {CTRL}", data=P, family=sm.families.Binomial()).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(P.id_hecho)[0]})
    guardar("Binomial, medios con nota, categorías Indepaz 2022", f"panel {marco}", "medios con nota (por celda observada)", fit, TC, "hecho", len(P), None)
    fit = smf.ols(f"sin_nota_alta ~ C(cat) + C(anio_f) + firmante + pdet + capital_dep + C(dp)", data=P).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(P.mpio)[0]})
    guardar("LPM, categorías Indepaz 2022, efectos fijos de departamento", f"panel {marco}", "sin nota en el panel (protocolo)", fit, TC, "municipio", len(P), int(P.sin_nota_alta.sum()))
    print(marco, len(P), "sin nota:", int(P.sin_nota_alta.sum()), P.groupby("cat").sin_nota_alta.agg(["size", "mean"]).round(3).to_dict())

R = pd.DataFrame(res)
R["termino"] = R.termino.replace({"C(cat)[T.1]": "una familia (frente a ninguna)", "C(cat)[T.2]": "dos o tres familias (frente a ninguna)",
                                  "C(cat2122)[T.1]": "una familia (frente a ninguna)", "C(cat2122)[T.2]": "dos o tres familias (frente a ninguna)",
                                  "C(u_cat)[T.1]": "UCDP: un grupo (frente a ninguno)", "C(u_cat)[T.2]": "UCDP: dos o más (frente a ninguno)",
                                  "disputa": "disputa (dos o tres familias)", "intens_z": "intensidad (una desviación estándar)",
                                  "fam_Clan": "Clan del Golfo presente", "fam_Disidencias": "disidencias presentes", "fam_ELN": "ELN presente"})
R.to_csv(os.path.join(TAB, "g08_modelos.csv"), index=False)
pd.set_option("display.width", 250)
print(R[["modelo", "muestra", "desenlace", "termino", "n", "eventos", "errores", "estimacion", "ic_inf", "ic_sup", "p"]].to_string())
panel_res = {}
for m, p in pan.items():
    panel_res[m] = dict(victimas=len(p), sin_nota=int(p.sin_nota_alta.sum()),
                        por_categoria={c: dict(victimas=int((p.cat == c).sum()),
                                               pct_sin_nota=round(100 * float(p[p.cat == c].sin_nota_alta.mean()), 1))
                                       for c in ["0", "1", "2"]})
json.dump(dict(remuestreo_hecho_modelo_principal=boot, remuestras_validas=int(len(bs)), panel=panel_res),
          open(os.path.join(TAB, "g08_resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("listo")
