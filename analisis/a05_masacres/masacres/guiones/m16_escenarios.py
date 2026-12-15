# m16_escenarios.py: cuánto dependen las cifras principales de los unos que siguen apoyados solo en un titular, y de los
# unos adjudicados en notas sin marca de hecho colectivo. Sin red.
# Unos «de titular»: código final 1, leídos solo por el lector A sobre el titular que da el mapa del sitio o la dirección de
# una captura (sin cuerpo: muro de pago, página caída o fuera del tope de la segunda vuelta).
# Calibración: (i) principal: de los unos que en la primera vuelta eran de titular y en la segunda se leyeron con cuerpo (A, B
# y adjudicación), qué parte sigue en 1; (ii) alternativa: el acuerdo del lector B sobre el mismo titular (m05b, 171 de 200),
# que es acuerdo de un segundo lector con la misma información, no precisión.
# Escenarios:
#   S0 como está;
#   S1 ponderado: cada uno de titular se conserva con probabilidad p ~ Beta(1 + k, 1 + n - k) de la calibración (i); 50 réplicas,
#      semilla 20261222 (con la (ii) se informa solo la media);
#   S2 los unos de titular pasan a 0;
#   S3 (sensibilidad aparte) los unos adjudicados en notas cuyo texto no tiene marca de hecho colectivo pasan a 0.
# Cifras: densidad sobre observadas (núcleo y cuatro años), masacres sin nota localizada (núcleo y cuatro años), razón de
# odds frente a los hechos de la lista en el núcleo (logit de m11 con errores agrupados por hecho). Todo con la máscara simétrica.
# Salidas: datos_LOCAL/m16_escenarios_LOCAL.csv y tablas/m16_escenarios.csv (con «<5»), tablas/m16_calibracion.csv.
import sys, pathlib, re
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10")); sys.path.insert(0, str(AQUI / "guiones"))
import instrumento as I
import m_celdas as MC, m_texto as T, m_privacidad as PV, m_lector as LE

TIT = ["titular_del_mapa", "slug_del_archivo"]
X = pd.read_csv(AQUI / "datos_LOCAL/pares_final_LOCAL.csv", keep_default_na=False)
E = pd.read_csv(AQUI / "datos_LOCAL/candidatas_LOCAL.csv", keep_default_na=False, dtype={"wb_timestamp": str})
CO = pd.read_csv(AQUI / "datos_LOCAL/cobertura_celdas_LOCAL.csv")
A = pd.read_csv(AQUI / "datos_LOCAL/masacres_atributos_LOCAL.csv")
V1 = pd.read_csv(AQUI / "datos_LOCAL/titulares_vuelta1_LOCAL.csv")
es_tit = (X.codigo == "1") & (X.fuente_final == "solo_A") & X.fuente_texto.isin(TIT)
# calibración (i)
k1 = X.merge(V1[["id_masacre", "id_nota"]], on=["id_masacre", "id_nota"])
k1 = k1[~k1.fuente_texto.isin(TIT)]
n_c, k_c = len(k1), int((k1.codigo == "1").sum())
cal = [{"calibracion": "unos de titular de la primera vuelta leídos con cuerpo en la segunda: siguen en 1", "n": n_c, "k": k_c, "tasa": k_c / max(n_c, 1)}]
tb = pd.read_csv(AQUI / "tablas/m05b_titulares.csv")
nb = int(pd.to_numeric(tb.pares, errors="coerce").sum()) if "pares" in tb else 200
cal.append({"calibracion": "acuerdo del lector B sobre el mismo titular (m05b)", "n": 200, "k": 171, "tasa": 171 / 200})
CAL = pd.DataFrame(cal); CAL.to_csv(AQUI / "tablas/m16_calibracion.csv", index=False); print(CAL.to_string(index=False))

# líderes (hechos que no coinciden con una masacre), como en m11
ONCE = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
VM = pd.read_csv(AQUI / "datos_LOCAL/victimas_en_masacre_LOCAL.csv", dtype=str)
F8 = pd.read_csv(MN / "<carpeta_de_estudios>/serie_de_tiempo/datos_LOCAL/celdas_F8_LOCAL.csv", dtype={"id_hecho": str})
F8 = F8[F8.anio.isin([2024, 2025]) & F8.medio.isin(ONCE)].copy(); F8["dep_n"] = F8.departamento.map(I.canon_dep)
H = F8.groupby(["id_hecho", "medio"]).y.agg(lambda s: 1.0 if (s == 1).any() else (np.nan if s.isna().all() else 0.0)).reset_index()
H = H.merge(F8.groupby("id_hecho").agg(anio=("anio", "first"), dep_n=("dep_n", "first")).reset_index(), on="id_hecho")
H = H[~H.id_hecho.isin(set(VM.id_hecho))].assign(nodo=lambda d: "H" + d.id_hecho, masacre=0)


def cifras(Xs, con_ic=False):
    Lx = Xs.copy(); Lx["codigo"] = Lx.codigo.replace({"sin_codigo_final": "X"})
    S = MC.estados(CO, Lx, E, "simetrica")
    r = {}
    for nm, per in (("nucleo", [2024, 2025]), ("cuatro", [2022, 2023, 2024, 2025])):
        s = S[S.anio.isin(per)]
        r[f"densidad_{nm}"] = (s.y == 1).sum() / s.y.notna().sum()
        r[f"sin_nota_{nm}"] = int((s.groupby("id_masacre").y.apply(lambda v: (v == 1).sum()) == 0).sum())
    M = S[S.anio.isin([2024, 2025])].merge(A[["id_masacre", "dep_n"]], on="id_masacre").assign(nodo=lambda d: d.id_masacre, masacre=1)
    cols = ["nodo", "masacre", "anio", "dep_n", "medio", "y"]
    D = pd.concat([H[cols], M[cols]]); D = D[D.y.notna()].copy(); D["y"] = D.y.astype(int)
    v = D.groupby("dep_n").y.agg(["min", "max"]); D = D[D.dep_n.isin(v[v["min"] != v["max"]].index)]
    f = smf.logit("y ~ masacre + C(anio) + C(dep_n) + C(medio)", data=D).fit(disp=0, cov_type="cluster" if con_ic else "nonrobust",
                                                                          cov_kwds={"groups": pd.factorize(D.nodo)[0]} if con_ic else None, maxiter=300)
    b = f.params["masacre"]; r["or_nucleo"] = np.exp(b)
    if con_ic: r["or_lo"], r["or_hi"] = np.exp(b - 1.96 * f.bse["masacre"]), np.exp(b + 1.96 * f.bse["masacre"])
    return r


filas = [{"escenario": "S0 como está", "unos_de_titular": int(es_tit.sum()), **cifras(X, True)}]
rng = np.random.default_rng(20261222)
rep = []
for _ in range(50):
    p = rng.beta(1 + k_c, 1 + n_c - k_c)
    Xs = X.copy(); quita = es_tit & (rng.random(len(X)) > p)
    Xs.loc[quita, "codigo"] = "0"; rep.append(cifras(Xs))
R = pd.DataFrame(rep)
f1 = {"escenario": "S1 ponderado por la calibración con cuerpo (50 réplicas; media, percentiles 2,5 y 97,5)", "unos_de_titular": int(es_tit.sum())}
for c in R.columns:
    f1[c] = R[c].mean(); f1[c + "_p025"] = R[c].quantile(.025); f1[c + "_p975"] = R[c].quantile(.975)
filas.append(f1)
Xs = X.copy(); Xs.loc[es_tit, "codigo"] = "0"
filas.append({"escenario": "S2 unos de titular a 0", "unos_de_titular": int(es_tit.sum()), **cifras(Xs, True)})
# S3: unos adjudicados sin marca colectiva en el texto
info = E.drop_duplicates(["url_c", "fuente"]).set_index(["url_c", "fuente"])
adj1 = X[(X.fuente_final == "adjudicado") & (X.codigo == "1")]
sin_marca = []
for r in adj1.itertuples():
    u = info.loc[(r.url_c, r.fuente)]
    t = T.texto(u.url, r.id_nota, r.medio, r.fuente, u.wb_timestamp)
    tx = " " + I.norm_v10((t["titulo"] if t else u.titulo) + " " + " ".join(t["cuerpo"] if t else [])) + " "
    if not LE.colectivo(tx): sin_marca.append(r.Index)
Xs = X.copy(); Xs.loc[sin_marca, "codigo"] = "0"
u1 = X[X.codigo == "1"].assign(sm=lambda d: d.index.isin(sin_marca))
g = u1.groupby(["id_masacre", "medio", "anio"]).sm.agg(["size", "sum"]).reset_index()
celdas_solo_sm = g[g["size"] == g["sum"]]
filas.append({"escenario": "S3 unos adjudicados sin marca colectiva a 0", "unos_adjudicados_sin_marca": len(sin_marca),
              "celdas_que_dependen_solo_de_ellos_nucleo": int(celdas_solo_sm.anio.isin([2024, 2025]).sum()),
              "celdas_que_dependen_solo_de_ellos_cuatro": len(celdas_solo_sm), **cifras(Xs, True)})
F = pd.DataFrame(filas); F.to_csv(AQUI / "datos_LOCAL/m16_escenarios_LOCAL.csv", index=False)
FP = F.copy()
for c in [c for c in FP.columns if c.startswith("sin_nota")]:
    FP[c] = FP[c].map(lambda v: "<5" if (pd.notna(v) and 0 < float(v) < 5) else v)
FP.to_csv(AQUI / "tablas/m16_escenarios.csv", index=False)
pd.set_option("display.width", 250); print(F.round(3).T.to_string())
