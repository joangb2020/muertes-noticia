# m11_contraste.py: la masacre frente al asesinato de un líder o firmante, y las víctimas que están en las dos listas. Sin red.
# Unidad: celda observada (hecho por medio). Masacres: máscara simétrica (y_sim de m08). Líderes y firmantes: celdas de F8
# (datos_LOCAL/celdas_F8_LOCAL.csv: base v12 con la regla de catálogo de F8 y sin los unos de El Heraldo del archivo), colapsadas
# a hecho (1 si alguna víctima del hecho tiene nota; sin observar si todas lo están), sin los hechos que coinciden con una
# masacre (mismo municipio y departamento, fecha a un día o menos).
# Modelos: logit y ~ masacre + año + departamento + medio, errores agrupados por hecho. En cada ajuste se quitan los
# departamentos sin variación en y (sus efectos fijos se van a infinito y no aportan a la razón de la masacre).
#   marcos: núcleo 2024-2025, 2022-2023, cuatro años (once medios) y panel largo P5 de F8;
#   sensibilidades (segunda vuelta): errores agrupados en dos sentidos (hecho y medio); «cero por corte» como sin
#   observar (en las masacres y, en el otro sentido, también en la red de líderes); razón por tipo de medio (comercial,
#   regional con sede, alternativo) con la prueba de razón de verosimilitudes de la interacción masacre por tipo.
#   diferencia estratificada por año y departamento con permutación dentro de estrato (2 000, semilla 20261211).
# Instrumento frente a cobertura: en las víctimas de la lista que murieron en una masacre, mismo hecho
#   medido con dos instrumentos: celda de la víctima (nombre) frente a celda de su masacre (lugar), en los medios con las dos
#   celdas observadas; con y sin la regla N (sin ella, la celda de la masacre se rehace con el código por lugar).
# Tipo de masacre (cuatro años): cuatro víctimas o más, capital, con víctima de la lista (con y sin la regla N).
# Orden de los medios: Spearman entre la proporción de hechos con nota de cada medio en las dos redes, por periodo.
# Escribe tablas/m11_*.csv (agregados, con «<5» y supresión secundaria) y datos_LOCAL/m11_*_LOCAL.csv.
import sys, pathlib
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import spearmanr, chi2
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10")); sys.path.insert(0, str(AQUI / "guiones"))
import instrumento as I
import m_celdas as MC, m_privacidad as PV

ONCE = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
P5 = ["blu", "colombiainforma", "las2orillas", "vanguardia", "verdadabierta"]
TIPO = {**{m: "comercial" for m in ["espectador", "caracol", "infobae", "blu", "cambio"]}, "heraldo": "regional", "vanguardia": "regional",
        **{m: "alternativo" for m in ["lasilla", "las2orillas", "colombiainforma", "verdadabierta"]}}
A = pd.read_csv(AQUI / "datos_LOCAL/masacres_atributos_LOCAL.csv", parse_dates=["fecha"])
CM = pd.read_csv(AQUI / "datos_LOCAL/base_celdas_masacres_LOCAL.csv")
VM = pd.read_csv(AQUI / "datos_LOCAL/victimas_en_masacre_LOCAL.csv", dtype=str)
X = pd.read_csv(AQUI / "datos_LOCAL/pares_final_LOCAL.csv", keep_default_na=False)
E = pd.read_csv(AQUI / "datos_LOCAL/candidatas_LOCAL.csv", keep_default_na=False, dtype={"wb_timestamp": str})
CO = pd.read_csv(AQUI / "datos_LOCAL/cobertura_celdas_LOCAL.csv")
F8 = pd.read_csv(MN / "<carpeta_de_estudios>/serie_de_tiempo/datos_LOCAL/celdas_F8_LOCAL.csv", dtype={"id_hecho": str})
F8 = F8[F8.anio.isin([2022, 2023, 2024, 2025]) & F8.medio.isin(ONCE)].copy()
F8["dep_n"] = F8.departamento.map(I.canon_dep)
hechos_en_masacre = set(VM.id_hecho)
# celdas de masacres sin la regla N (pares por nombre con su código por lugar)
X2 = X.copy()
k = X2.fuente_codigo == "base_por_nombre"
X2.loc[k, "codigo"] = X2.loc[k, "codigo_lugar"].replace({"": "0"})
X2["codigo"] = X2.codigo.replace({"sin_codigo_final": "X"})
SN = MC.estados(CO, X2, E, "simetrica")[["id_masacre", "medio", "estado", "y"]].rename(columns={"estado": "estado_sinN", "y": "y_sinN"})
CM = CM.merge(SN, on=["id_masacre", "medio"])


def hechos(corte_na=False):
    F = F8.copy()
    if corte_na: F.loc[F.codigo_celda == "0_corte", "y"] = np.nan
    H = F.groupby(["id_hecho", "medio"]).y.agg(lambda s: 1.0 if (s == 1).any() else (np.nan if s.isna().all() else 0.0)).reset_index()
    hi = F.groupby("id_hecho").agg(anio=("anio", "first"), dep_n=("dep_n", "first"), region=("region", "first")).reset_index()
    H = H.merge(hi, on="id_hecho")
    return H[~H.id_hecho.isin(hechos_en_masacre)].assign(tipo="hecho de la lista", nodo=lambda d: "H" + d.id_hecho.astype(str), masacre=0)


def armar(ycol="y_sim", corte_mas=False, corte_lid=False):
    M = CM.merge(A[["id_masacre", "dep_n", "region"]], on="id_masacre").assign(tipo="masacre", nodo=lambda d: d.id_masacre, masacre=1)
    M["y"] = M[ycol]
    if corte_mas: M.loc[M.estado_sim == "cero por corte", "y"] = np.nan
    cols = ["nodo", "tipo", "masacre", "anio", "dep_n", "region", "medio", "y"]
    D = pd.concat([hechos(corte_lid)[cols], M[cols]])
    D = D[D.y.notna()].copy(); D["y"] = D.y.astype(int); D["tipo_medio"] = D.medio.map(TIPO)
    return D


def sin_variacion(df):
    v = df.groupby("dep_n").y.agg(["min", "max"])
    return df[df.dep_n.isin(v[v["min"] != v["max"]].index)]


def logit(df, formula, grupo="nodo", term="masacre", dos=False):
    df = sin_variacion(df) if "dep_n" in formula else df
    g = pd.factorize(df[grupo])[0]
    if dos: g = np.column_stack([g, pd.factorize(df.medio)[0]])
    f = smf.logit(formula, data=df).fit(disp=0, cov_type="cluster", cov_kwds={"groups": g}, maxiter=300)
    b, se = f.params[term], f.bse[term]
    return np.exp(b), np.exp(b - 1.96 * se), np.exp(b + 1.96 * se), f.pvalues[term]


D = armar()
filas = []
marcos = {"núcleo 2024-2025, once medios": D[D.anio.isin([2024, 2025])], "cuatro años, once medios": D,
          "cuatro años, panel largo P5": D[D.medio.isin(P5)], "2022-2023, once medios": D[D.anio.isin([2022, 2023])]}
for nm, df in marcos.items():
    N = df.groupby(["nodo", "tipo"]).agg(obs=("y", "size"), unos=("y", "sum")).reset_index(); N["prop"] = N.unos / N.obs
    orr, lo, hi_, p = logit(df, "y ~ masacre + C(anio) + C(dep_n) + C(medio)")
    o2, l2, h2, _ = logit(df, "y ~ masacre + C(anio) + C(dep_n) + C(medio)", dos=True)
    fila = {"marco": nm, "celdas": len(df), "masacres": df[df.masacre == 1].nodo.nunique(), "hechos_lista": df[df.masacre == 0].nodo.nunique(),
            "prop_masacre": N[N.tipo == "masacre"].prop.mean(), "prop_hecho": N[N.tipo != "masacre"].prop.mean(),
            "medios_masacre": N[N.tipo == "masacre"].unos.mean(), "medios_hecho": N[N.tipo != "masacre"].unos.mean(),
            "odds_ratio": orr, "ic_lo": lo, "ic_hi": hi_, "p": p, "ic_lo_dos_sentidos": l2, "ic_hi_dos_sentidos": h2,
            "departamentos_sin_variacion_quitados": int(df.dep_n.nunique() - sin_variacion(df).dep_n.nunique())}
    N2 = N.merge(df.drop_duplicates("nodo")[["nodo", "anio", "dep_n"]], on="nodo")
    st = [g for _, g in N2.groupby(["anio", "dep_n"]) if g.tipo.nunique() == 2]
    def est(gs):
        t = np.array([(g[g.tipo == "masacre"].prop.mean() - g[g.tipo != "masacre"].prop.mean(), 1 / (1 / (g.tipo == "masacre").sum() + 1 / (g.tipo != "masacre").sum())) for g in gs])
        return np.average(t[:, 0], weights=t[:, 1])
    o = est(st); rng = np.random.default_rng(20261211); sims = [est([g.assign(tipo=rng.permutation(g.tipo.values)) for g in st]) for _ in range(2000)]
    fila.update({"estratos": len(st), "dif_estratificada_prop": o, "p_permutacion": (1 + sum(abs(s) >= abs(o) for s in sims)) / 2001})
    if nm.startswith("cuatro años, once"):
        f2 = smf.logit("y ~ masacre * C(anio) + C(dep_n) + C(medio)", data=sin_variacion(df)).fit(disp=0, cov_type="cluster", cov_kwds={"groups": pd.factorize(sin_variacion(df).nodo)[0]}, maxiter=300)
        for a in (2023, 2024, 2025):
            kk = f"masacre:C(anio)[T.{a}]"
            fila[f"interaccion_{a}_or"] = np.exp(f2.params.get(kk, np.nan)); fila[f"interaccion_{a}_p"] = f2.pvalues.get(kk, np.nan)
    filas.append(fila); print(nm, {k_: (round(v, 3) if isinstance(v, float) else v) for k_, v in fila.items()}, flush=True)
pd.DataFrame(filas).to_csv(AQUI / "tablas/m11_contraste.csv", index=False)

# ---- sensibilidad: ceros por corte como sin observar
sens = []
for nm, kw in (("como está", {}), ("corte de masacres sin observar", {"corte_mas": True}), ("corte sin observar en las dos redes", {"corte_mas": True, "corte_lid": True}),
               ("sin la regla N", {"ycol": "y_sinN"})):
    Dk = armar(**kw)
    for per, anios in (("núcleo 2024-2025", [2024, 2025]), ("2022-2023", [2022, 2023])):
        orr, lo, hi_, p = logit(Dk[Dk.anio.isin(anios)], "y ~ masacre + C(anio) + C(dep_n) + C(medio)")
        sens.append({"sensibilidad": nm, "periodo": per, "odds_ratio": orr, "ic_lo": lo, "ic_hi": hi_})
SE = pd.DataFrame(sens); SE.to_csv(AQUI / "tablas/m11_sensibilidad.csv", index=False); print(SE.round(3).to_string())

# ---- por año
por_anio = []
for a, df in D.groupby("anio"):
    orr, lo, hi_, p = logit(df, "y ~ masacre + C(dep_n) + C(medio)")
    por_anio.append({"anio": a, "odds_ratio": orr, "ic_lo": lo, "ic_hi": hi_, "p": p, "celdas": len(df)})
pd.DataFrame(por_anio).to_csv(AQUI / "tablas/m11_contraste_por_anio.csv", index=False); print(pd.DataFrame(por_anio).round(3).to_string())

# ---- por tipo de medio, con la prueba de la interacción
tm = []
for per, anios in (("núcleo 2024-2025", [2024, 2025]), ("cuatro años", [2022, 2023, 2024, 2025])):
    df = sin_variacion(D[D.anio.isin(anios)])
    for t in ("comercial", "regional", "alternativo"):
        orr, lo, hi_, p = logit(df[df.tipo_medio == t], "y ~ masacre + C(anio) + C(dep_n) + C(medio)")
        tm.append({"periodo": per, "tipo_medio": t, "odds_ratio": orr, "ic_lo": lo, "ic_hi": hi_, "p": p, "celdas": int((df.tipo_medio == t).sum())})
    m0 = smf.logit("y ~ masacre + C(anio) + C(dep_n) + C(medio)", data=df).fit(disp=0, maxiter=300)
    m1 = smf.logit("y ~ masacre * C(tipo_medio) + C(anio) + C(dep_n) + C(medio)", data=df).fit(disp=0, maxiter=300)
    lr = 2 * (m1.llf - m0.llf)
    tm.append({"periodo": per, "tipo_medio": "interacción masacre por tipo (razón de verosimilitudes, 2 gl)", "odds_ratio": np.nan, "ic_lo": lr, "ic_hi": np.nan, "p": chi2.sf(lr, 2), "celdas": len(df)})
TM = pd.DataFrame(tm); TM.to_csv(AQUI / "tablas/m11_por_tipo_de_medio.csv", index=False); print(TM.round(4).to_string())

# ---- por medio y Spearman entre redes
pm = D.groupby(["anio", "medio", "tipo"]).y.agg(["size", "sum"]).reset_index()
pm["periodo"] = np.where(pm.anio >= 2024, "2024-2025", "2022-2023")
pm = pm.groupby(["periodo", "medio", "tipo"])[["size", "sum"]].sum().reset_index(); pm["pct"] = 100 * pm["sum"] / pm["size"]
pm.to_csv(AQUI / "datos_LOCAL/m11_por_medio_LOCAL.csv", index=False)
pp = pm.copy(); chico = pp["sum"].map(PV.pequeno)
pp["sum"] = pp["sum"].astype(object); pp.loc[chico, "sum"] = "<5"; pp["pct"] = pp.pct.round(1).astype(object); pp.loc[chico, "pct"] = "<5 hechos"
pp.to_csv(AQUI / "tablas/m11_por_medio.csv", index=False)
sp = []
for per, g in pm.groupby("periodo"):
    w = g.pivot(index="medio", columns="tipo", values="pct").dropna()
    r = spearmanr(w["masacre"], w["hecho de la lista"])
    sp.append({"periodo": per, "medios": len(w), "spearman": r.statistic, "p": r.pvalue})
pd.DataFrame(sp).to_csv(AQUI / "tablas/m11_spearman.csv", index=False); print(pd.DataFrame(sp).round(3).to_string())

# ---- tipo de masacre (cuatro años), con y sin la regla N
MM = CM.merge(A, on=["id_masacre", "anio"])
MM["v4mas"] = (MM.n_victimas >= 4).astype(int); MM["lista"] = (MM.victimas_lista > 0).astype(int)
tip = []
for ycol, etiqueta in (("y_sim", "con la regla N"), ("y_sinN", "sin la regla N")):
    Mk = MM[MM[ycol].notna()].copy(); Mk["y"] = Mk[ycol].astype(int)
    for nm, frm in (("número de víctimas (4 o más)", "y ~ v4mas + capital_dep + C(anio) + C(region) + C(medio)"),
                    ("municipio capital", "y ~ capital_dep + v4mas + C(anio) + C(region) + C(medio)"),
                    ("con una víctima de la lista de líderes y firmantes", "y ~ lista + v4mas + capital_dep + C(anio) + C(region) + C(medio)")):
        term = frm.split("~ ")[1].split(" ")[0]
        orr, lo, hi_, p = logit(Mk, frm, grupo="id_masacre", term=term)
        tip.append({"lectura": etiqueta, "termino": nm, "odds_ratio": orr, "ic_lo": lo, "ic_hi": hi_, "p": p, "celdas": len(Mk)})
TP = pd.DataFrame(tip); TP.to_csv(AQUI / "tablas/m11_tipo_masacre.csv", index=False); print(TP.round(3).to_string())

# ---- descriptivo por atributo (máscara simétrica), con «<5» y supresión secundaria dentro de cada atributo
A["tamano"] = np.where(A.n_victimas == 3, "3", "4 o más o sin dato")
desc = []
for k_ in ("tamano", "capital_dep", "region"):
    blk = A.groupby(k_).agg(masacres=("id_masacre", "size"), sin_nota=("sin_nota_sim", "sum"), medios_con_nota_media=("grado_sim", "mean")).reset_index().rename(columns={k_: "valor"})
    blk.insert(0, "atributo", k_)
    desc.append(PV.enmascarar(blk, ["masacres", "sin_nota"], filas_con_total=False, cols_con_total=True))
DS = pd.concat(desc); DS["medios_con_nota_media"] = pd.to_numeric(DS.medios_con_nota_media).round(2)
DS.to_csv(AQUI / "tablas/m11_atributos.csv", index=False); print(DS.to_string())

# ---- víctimas en las dos listas
PA = pd.read_csv(MN / "02_datos/base_v12_ampliada/pares_v10.csv", dtype=str, keep_default_na=False, usecols=["id_nota", "id_victima", "medio", "capa", "codigo_final", "fuera_ventana"])
PA = PA[(PA.capa == "nacional") & PA.medio.isin(ONCE) & (PA.codigo_final == "1") & (PA.fuera_ventana != "1")]
CV = F8[F8.id_victima.isin(VM.id_victima)]
fil, par = [], []
for v in VM.itertuples():
    nv = set(PA[PA.id_victima == v.id_victima].id_nota); xm = X[X.id_masacre == v.id_masacre]
    nm_ = set(xm[xm.codigo == "1"].id_nota)
    nl_ = set(xm[((xm.fuente_codigo != "base_por_nombre") & (xm.codigo == "1")) | ((xm.fuente_codigo == "base_por_nombre") & (xm.codigo_lugar == "1"))].id_nota)
    cvv = CV[CV.id_victima == v.id_victima].set_index("medio").y; cmm = CM[CM.id_masacre == v.id_masacre].set_index("medio")
    mv = set(cvv[cvv == 1].index); mm = set(cmm[cmm.y_sim == 1].index)
    for med in ONCE:
        if med in cvv.index and pd.notna(cvv.get(med)) and pd.notna(cmm.y_sim.get(med)):
            par.append({"victima": cvv.get(med), "masacre": cmm.y_sim.get(med), "masacre_sinN": cmm.y_sinN.get(med)})
    fil.append({"id_victima": v.id_victima, "id_masacre": v.id_masacre, "anio": v.anio, "notas_victima": len(nv), "comunes": len(nv & nm_),
                "comunes_sin_N": len(nv & nl_), "medios_victima": len(mv), "medios_masacre": len(mm), "medios_comunes": len(mv & mm),
                "solo_masacre": len(mm - mv)})
XV = pd.DataFrame(fil); XV.to_csv(AQUI / "datos_LOCAL/m11_dos_listas_LOCAL.csv", index=False)
PR = pd.DataFrame(par)
res = {"victimas": len(XV), "masacres": XV.id_masacre.nunique(), "victimas_nucleo": int(XV.anio.isin(["2024", "2025"]).sum()),
       "masacres_nucleo": XV[XV.anio.isin(["2024", "2025"])].id_masacre.nunique(),
       "notas_1_victima": int(XV.notas_victima.sum()), "de_ellas_1_masacre": int(XV.comunes.sum()), "de_ellas_1_masacre_sin_regla_N": int(XV.comunes_sin_N.sum()),
       "celdas_victima_1": int(XV.medios_victima.sum()), "de_ellas_masacre_1": int(XV.medios_comunes.sum()), "celdas_masacre_1_sin_victima_1": int(XV.solo_masacre.sum()),
       "victimas_sin_nota": int((XV.medios_victima == 0).sum())}
res["pct_notas_comunes_sin_regla_N"] = 100 * res["de_ellas_1_masacre_sin_regla_N"] / max(res["notas_1_victima"], 1)
res["pct_celdas_comunes"] = 100 * res["de_ellas_masacre_1"] / max(res["celdas_victima_1"], 1)
# comparación pareada: mismo hecho, dos instrumentos
for nm, col in (("con_N", "masacre"), ("sin_N", "masacre_sinN")):
    pv, pmz = PR.victima.mean(), PR[col].mean()
    res[f"pareadas_celdas"] = len(PR)
    res[f"pareadas_pct_victima"] = 100 * pv; res[f"pareadas_pct_masacre_{nm}"] = 100 * pmz
    res[f"pareadas_solo_masacre_{nm}"] = int(((PR[col] == 1) & (PR.victima == 0)).sum())
    res[f"pareadas_solo_victima_{nm}"] = int(((PR[col] == 0) & (PR.victima == 1)).sum())
    res[f"pareadas_or_marginal_{nm}"] = (pmz / (1 - pmz)) / (pv / (1 - pv))
pd.DataFrame([res]).to_csv(AQUI / "datos_LOCAL/m11_dos_listas_resumen_LOCAL.csv", index=False)
pub = {k_: ("<5" if PV.pequeno(v) else v) for k_, v in res.items()}
pd.DataFrame([pub]).to_csv(AQUI / "tablas/m11_dos_listas.csv", index=False); print(pub)
