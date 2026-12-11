# f4_06_cruce.py: cruce de las dos listas y contraste masacre frente a hecho de la lista de líderes y firmantes. Sin red.
# 1. Víctimas de la lista en una masacre: mismo municipio (normalizado con el instrumento) y fecha a un día o menos (regla de la tabla de masacres).
#    Para cada una: sus notas con código 1 en la base (pares_v10, once medios, dentro de la ventana) y las notas con código 1
#    de su masacre en el piloto. ¿Es la misma nota? ¿Cuánta de su cobertura es la del hecho colectivo? Además, recuperación
#    del piloto: de las notas de esas víctimas (que tratan de la masacre), cuántas propuso y codificó 1 el instrumento de masacres.
# 2. Contraste a igual año y departamento: masacres frente a hechos de la lista (sin los que coinciden con una masacre).
#    Celda observada como unidad: logit y ~ masacre + año + departamento + medio, errores agrupados por hecho; y diferencia de
#    medias estratificada por año y departamento (estratos con los dos tipos).
# Escribe cruce_resumen.csv, contraste_estratos.csv, contraste_modelo.csv y cruce_victimas_LOCAL.csv (por víctima: no sale).
import sys, pathlib
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10"))
import instrumento as I

ONCE = sorted(["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"])
P = pd.read_csv(AQUI / "masacres_piloto_LOCAL.csv", parse_dates=["fecha"])
Lc = pd.read_csv(AQUI / "lectura_LOCAL.csv", keep_default_na=False)
E = pd.read_csv(AQUI / "candidatas_LOCAL.csv", keep_default_na=False)
CM = pd.read_csv(AQUI / "celdas_masacres.csv")
V = pd.read_csv(MN / "02_datos/base_v12_ampliada/victimas_v10.csv", dtype=str)
V = V[V.anio.isin(["2024", "2025"])].copy()
V["fecha"] = pd.to_datetime(V.fecha); V["dep_n"] = V.departamento.map(I.canon_dep); V["mun_n"] = V.municipio.map(I.norm_v10)
PA = pd.read_csv(MN / "02_datos/base_v12_ampliada/pares_v10.csv", dtype=str, keep_default_na=False,
                 usecols=["id_nota", "id_victima", "medio", "anio", "capa", "codigo_final", "fuera_ventana"])
PA = PA[PA.anio.isin(["2024", "2025"]) & PA.medio.isin(ONCE) & (PA.capa == "nacional")]
CEL = pd.read_csv(MN / "02_datos/base_v12_ampliada/celdas_v10.csv", dtype=str)
CEL = CEL[CEL.anio.isin(["2024", "2025"]) & CEL.medio.isin(ONCE) & (CEL.capa == "nacional")]

# ---------------------------------------------------------------- 1. víctimas en una masacre
mas = []
for v in V.itertuples():
    k = P[(P.mun_n == v.mun_n) & (P.dep_n == v.dep_n) & ((P.fecha - v.fecha).dt.days.abs() <= 1)]
    mas.append(k.id_masacre.iloc[0] if len(k) else "")
V["id_masacre"] = mas
VM = V[V.id_masacre != ""]
print("víctimas de la lista en una masacre:", len(VM), "| hechos de la lista:", VM.id_hecho.nunique(), "| masacres:", VM.id_masacre.nunique())
uno_v = PA[(PA.codigo_final == "1") & (PA.fuera_ventana != "1")]
uno_m = Lc[Lc.codigo == "1"]
cand_m = E
filas = []
for v in VM.itertuples():
    nv = set(uno_v[uno_v.id_victima == v.id_victima].id_nota)
    nm = set(uno_m[uno_m.id_masacre == v.id_masacre].id_nota)
    cm = set(cand_m[cand_m.id_masacre == v.id_masacre].id_nota)
    mv = set(CEL[(CEL.id_victima == v.id_victima) & (CEL.codigo_celda == "1")].medio)
    mm = set(CM[(CM.id_masacre == v.id_masacre) & (CM.y == 1)].medio)
    filas.append({"id_victima": v.id_victima, "id_masacre": v.id_masacre, "notas_victima": len(nv), "notas_masacre": len(nm),
                  "comunes": len(nv & nm), "notas_victima_candidatas_masacre": len(nv & cm),
                  "medios_victima": len(mv), "medios_masacre": len(mm), "medios_comunes": len(mv & mm),
                  "medios_solo_victima": len(mv - mm), "medios_solo_masacre": len(mm - mv)})
X = pd.DataFrame(filas)
X.to_csv(AQUI / "cruce_victimas_LOCAL.csv", index=False)
tv, tm, tc, tcand = X.notas_victima.sum(), X.drop_duplicates("id_masacre").notas_masacre.sum(), X.comunes.sum(), X.notas_victima_candidatas_masacre.sum()
res = {"victimas_en_masacre": len(X), "hechos_lista": VM.id_hecho.nunique(), "masacres": X.id_masacre.nunique(),
       "notas_1_de_esas_victimas": int(tv), "de_ellas_tambien_1_de_la_masacre": int(tc), "pct_comunes": 100 * tc / max(tv, 1),
       "de_ellas_candidatas_del_piloto": int(tcand), "pct_candidatas": 100 * tcand / max(tv, 1),
       "notas_1_de_esas_masacres": int(tm),
       "medios_con_nota_victima_media": X.medios_victima.mean(), "medios_con_nota_masacre_media": X.medios_masacre.mean(),
       "celdas_victima_1": int(X.medios_victima.sum()), "celdas_victima_1_con_masacre_1": int(X.medios_comunes.sum()),
       "celdas_masacre_1_sin_victima_1": int(X.medios_solo_masacre.sum())}
for k, v in res.items(): print(f"  {k}: {round(v, 2) if isinstance(v, float) else v}")
pd.DataFrame([res]).to_csv(AQUI / "cruce_resumen.csv", index=False)

# ---------------------------------------------------------------- 2. contraste masacre frente a hecho de la lista
V2 = V.set_index("id_victima")
CEL["id_hecho"] = CEL.id_victima.map(V2.id_hecho)
CEL["y"] = np.where(CEL.codigo_celda == "1", 1, np.where(CEL.codigo_celda.str.startswith("NA"), np.nan, 0))
H = CEL.groupby(["id_hecho", "medio"]).y.agg(lambda s: 1 if (s == 1).any() else (np.nan if s.isna().all() else 0)).reset_index()
hinfo = V.groupby("id_hecho").agg(anio=("anio", "first"), dep_n=("dep_n", "first"), id_masacre=("id_masacre", "max"),
                                  n_lista=("id_victima", "size")).reset_index()
H = H.merge(hinfo, on="id_hecho")
H = H[H.id_masacre == ""].assign(tipo="hecho de la lista", nodo=lambda d: "H" + d.id_hecho.astype(str))
M = CM.merge(P[["id_masacre", "dep_n"]], on="id_masacre").assign(tipo="masacre", nodo=lambda d: d.id_masacre)
M["anio"] = M.anio.astype(str)
D = pd.concat([H[["nodo", "tipo", "anio", "dep_n", "medio", "y"]], M[["nodo", "tipo", "anio", "dep_n", "medio", "y"]]])
D = D[D.y.notna()].copy(); D["y"] = D.y.astype(int); D["masacre"] = (D.tipo == "masacre").astype(int)
# por nodo: proporción de medios observados con nota y número de medios con nota
N = D.groupby(["nodo", "tipo", "anio", "dep_n"]).agg(obs=("y", "size"), unos=("y", "sum")).reset_index()
N["prop"] = N.unos / N.obs
print("\npor tipo:\n", N.groupby("tipo").agg(nodos=("nodo", "size"), medios_con_nota=("unos", "mean"), prop=("prop", "mean"),
                                            sin_nota=("unos", lambda s: int((s == 0).sum()))).round(3).to_string())
# estratos año x departamento con los dos tipos
st = []
for (a, d), g in N.groupby(["anio", "dep_n"]):
    if g.tipo.nunique() < 2: continue
    m, h = g[g.tipo == "masacre"], g[g.tipo != "masacre"]
    st.append({"anio": a, "dep_n": d, "masacres": len(m), "hechos": len(h), "prop_masacre": m.prop.mean(), "prop_hecho": h.prop.mean(),
               "medios_masacre": m.unos.mean(), "medios_hecho": h.unos.mean()})
ST = pd.DataFrame(st)
w = 1 / (1 / ST.masacres + 1 / ST.hechos)
dif = np.average(ST.prop_masacre - ST.prop_hecho, weights=w)
difm = np.average(ST.medios_masacre - ST.medios_hecho, weights=w)
print(f"\nestratos año x departamento con los dos tipos: {len(ST)}; masacres {ST.masacres.sum()}, hechos {ST.hechos.sum()}")
print(f"diferencia estratificada (pesos de Cochran-Mantel-Haenszel en tamaños): proporción {dif:.3f}; medios con nota {difm:.2f}")
ST["masacres_tabla"] = ST.masacres.map(lambda n: "<5" if 1 <= n <= 4 else str(n))
ST["hechos_tabla"] = ST.hechos.map(lambda n: "<5" if 1 <= n <= 4 else str(n))
ST.round(3).drop(columns=["masacres", "hechos"]).to_csv(AQUI / "contraste_estratos.csv", index=False)
# permutación dentro de estrato (etiqueta de tipo barajada entre nodos del mismo año y departamento)
rng = np.random.default_rng(20261211)
NN = N.merge(ST[["anio", "dep_n"]], on=["anio", "dep_n"])
def est(df):
    t = []
    for (a, d), g in df.groupby(["anio", "dep_n"]):
        m, h = g[g.tipo == "masacre"], g[g.tipo != "masacre"]
        t.append((m.prop.mean() - h.prop.mean(), 1 / (1 / len(m) + 1 / len(h))))
    t = np.array(t); return np.average(t[:, 0], weights=t[:, 1])
obs = est(NN); sims = []
for _ in range(2000):
    z = NN.copy(); z["tipo"] = z.groupby(["anio", "dep_n"]).tipo.transform(lambda s: rng.permutation(s.values)); sims.append(est(z))
p_perm = (1 + sum(abs(s) >= abs(obs) for s in sims)) / 2001
print(f"permutación dentro de estrato (2 000): diferencia {obs:.3f}, p = {p_perm:.4f}")
# logit de celda con efectos fijos y errores agrupados por nodo
import statsmodels.formula.api as smf
mods = []
for nombre, df in (("todos los departamentos", D), ("solo estratos con los dos tipos", D.merge(ST[["anio", "dep_n"]], on=["anio", "dep_n"]))):
    f = smf.logit("y ~ masacre + C(anio) + C(dep_n) + C(medio)", data=df).fit(disp=0, cov_type="cluster", cov_kwds={"groups": pd.factorize(df.nodo)[0]})
    b, se = f.params["masacre"], f.bse["masacre"]
    mods.append({"muestra": nombre, "celdas": len(df), "nodos": df.nodo.nunique(), "masacres": df[df.masacre == 1].nodo.nunique(),
                 "odds_ratio": np.exp(b), "ic_lo": np.exp(b - 1.96 * se), "ic_hi": np.exp(b + 1.96 * se), "p": f.pvalues["masacre"]})
    print(f"logit ({nombre}): odds ratio masacre {np.exp(b):.2f} (IC 95 % {np.exp(b - 1.96 * se):.2f} a {np.exp(b + 1.96 * se):.2f}), p {f.pvalues['masacre']:.4g}; {len(df)} celdas")
MO = pd.DataFrame(mods); MO["diferencia_estratificada_prop"] = dif; MO["diferencia_estratificada_medios"] = difm; MO["p_permutacion"] = p_perm
MO.to_csv(AQUI / "contraste_modelo.csv", index=False)
N.groupby("tipo").agg(nodos=("nodo", "size"), medios_con_nota=("unos", "mean"), prop_con_nota=("prop", "mean"),
                      sin_nota=("unos", lambda s: int((s == 0).sum()))).to_csv(AQUI / "contraste_por_tipo.csv")
N.to_csv(AQUI / "contraste_nodos_LOCAL.csv", index=False)
