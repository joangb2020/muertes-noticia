# g04: presencia armada en tres medidas y su acuerdo.
#   Indepaz (I3): municipios con afectacion por grupo en 2021 y en el primer semestre de 2022, y continuidad
#     (alta, media alta, media, baja) 2008 o 2016 o 2017 a 2021. Es presencia reportada por el observatorio, medida ANTES
#     del nucleo (2024 y 2025) y que no se arma con las muertes del nucleo.
#   UCDP GED 26.1: eventos letales con actor no estatal identificado, 2022 a 2025 (mismo mapeo que F5).
#   Prensa: grupos nombrados en las notas del nucleo (unidades de g05; la version por atribucion se rehace en g07).
# Cuatro familias comparables entre fuentes:
#   Clan del Golfo  = AGC (Indepaz) = EGC (UCDP) = Clan del Golfo (prensa)
#   Disidencias     = POS-FARC (Indepaz) = FARC-EMC, EMBF, Segunda Marquetalia, CNEB, Comandos de la Frontera (UCDP)
#                     = EMC, EMBF, Segunda Marquetalia y CNEB (prensa)
#   ELN             = ELN en las tres
#   Otros narcoparamilitares = narcoparamilitares sin AGC (Indepaz) = ACSN, Costenos, Pepes, Shottas, Espartanos,
#                     Caparros (UCDP) = ACSN, Pepes y Costenos, Shottas y Espartanos, Caparros (prensa)
# Salidas: LOCAL\municipios_presencia.csv (publica: municipios sin victimas), LOCAL\victimas_presencia_LOCAL.csv,
# tablas\g04_*.csv y g04_resumen.json (agregados).
import os, re, json, itertools, unicodedata
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import cohen_kappa_score

MN = r"<raiz_de_trabajo>"
AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "tablas")
SEMILLA = 20261211
MIN = 5
FAMS = ["Clan del Golfo", "Disidencias", "ELN", "Otros narcoparamilitares"]


def casilla(k):
    return "<5" if 0 < k < MIN else int(k)


# ------------------------------------------------------------------ municipios (DANE) y PDET
D = pd.read_csv(os.path.join(MN, "articulo_2026-12", "datos_nuevos", "publicos", "crudos", "divipola_municipios_DANE.csv"), dtype=str)
D.columns = ["cod_dpto", "dpto", "divipola", "mpio", "tipo", "lon", "lat"]
D["divipola"] = D.divipola.astype(int); D["cod_dpto"] = D.cod_dpto.astype(int)
PD = pd.read_csv(os.path.join(MN, "articulo_2026-12", "datos_nuevos", "publicos", "crudos", "pdet_municipios_ART.csv"))
D["pdet"] = D.divipola.isin(PD.CodigoMunicipio.astype(int)).astype(int)
M = D[["divipola", "cod_dpto", "dpto", "mpio", "pdet"]].set_index("divipola")

# ------------------------------------------------------------------ Indepaz
X = pd.read_csv(os.path.join(TAB, "presencia_indepaz_municipio_extraccion.csv"))
X["divipola"] = X.divipola.astype(int)
def lista(tabla):
    return set(X[X.tabla == tabla].divipola)
IND = {("narco", "2021"): lista(2), ("narco", "2022"): lista(3), ("agc", "2021"): lista(5), ("agc", "2022"): lista(6),
       ("posfarc", "2021"): lista(8), ("posfarc", "2022"): lista(9), ("bso", "2021"): lista(10), ("bso", "2022"): lista(11),
       ("cco", "2021"): lista(12), ("cco", "2022"): lista(13), ("sm", "2021"): lista(14), ("sm", "2022"): lista(15),
       ("eln", "2021"): lista(17), ("eln", "2022"): lista(18)}
for (g, p), s in IND.items():
    M[f"ind_{g}_{p}"] = M.index.isin(s).astype(int)
for g in ["narco", "agc", "posfarc", "bso", "cco", "sm", "eln"]:
    M[f"ind_{g}_2122"] = ((M[f"ind_{g}_2021"] + M[f"ind_{g}_2022"]) > 0).astype(int)
ESC = {"ALTA": 3, "MEDIA-ALTA": 2.5, "MEDIA": 2, "BAJA": 1}
for t, g in [(1, "narco"), (4, "agc"), (7, "posfarc"), (16, "eln")]:
    c = X[X.tabla == t].assign(v=lambda d: d.nivel.map(ESC)).groupby("divipola").v.max()
    M[f"cont_{g}"] = c.reindex(M.index).fillna(0)
# familias Indepaz (2022-S1 principal; 2021 o 2022 como sensibilidad)
for p in ["2022", "2122"]:
    M[f"I_Clan del Golfo_{p}"] = M[f"ind_agc_{p}"]
    M[f"I_Disidencias_{p}"] = M[f"ind_posfarc_{p}"]
    M[f"I_ELN_{p}"] = M[f"ind_eln_{p}"]
    M[f"I_Otros narcoparamilitares_{p}"] = ((M[f"ind_narco_{p}"] == 1) & (M[f"ind_agc_{p}"] == 0)).astype(int)
    # numero de familias grandes (narcoparamilitares incluido AGC, POS-FARC, ELN): 0 a 3
    M[f"I_n3_{p}"] = M[f"ind_narco_{p}"] + M[f"ind_posfarc_{p}"] + M[f"ind_eln_{p}"]
M["I_intensidad"] = M.cont_narco + M.cont_posfarc + M.cont_eln     # 0 a 9
print("municipios con alguna familia (2022-S1):", int((M.I_n3_2022 > 0).sum()), "de", len(M),
      "| con dos o mas:", int((M.I_n3_2022 >= 2).sum()))

# ------------------------------------------------------------------ UCDP (mismo mapeo que F5 g03)
MAPA = {"EGC": "Clan del Golfo", "ELN": "ELN", "FARC-EMC": "Disidencias", "FARC-EMC-Calarcá": "Disidencias", "EMBF": "Disidencias",
        "FARC - Segunda Marquetalia": "Disidencias", "Comandos de la Frontera": "Disidencias",
        "Guerrilla Coordinadora Nacional Ejército Bolivariano": "Disidencias", "FARC- Frente 57 Yair Bermúdez": "Disidencias",
        "Autodefensas Conquistadoras de la Sierra Nevada": "Otros narcoparamilitares", "ACSN": "Otros narcoparamilitares",
        "Los Pachenca": "Otros narcoparamilitares", "Los Costenos": "Otros narcoparamilitares", "Los Pepes": "Otros narcoparamilitares",
        "Los Shottas": "Otros narcoparamilitares", "Los Espartanos": "Otros narcoparamilitares", "Los Caparros": "Otros narcoparamilitares",
        "EPL–Los Pelusos": "Otras", "Comuneros del Sur": "Otras"}
FUERA = {"Government of Colombia", "Civilians", "Government of United States of America"}
G = pd.read_csv(os.path.join(MN, "articulo_2026-12", "datos_nuevos", "publicos", "ucdp", "ucdp_colombia_2022_2025.csv"))
G = G[G.fuente == "GED 26.1"].copy()
G["fecha"] = pd.to_datetime(G.date_start.str[:10])
fil = []
for r in G.itertuples():
    for lado in (r.side_a, r.side_b):
        for a in str(lado).split(", "):
            a = a.strip()
            if a in FUERA or a.startswith("XXX") or a == "nan":
                continue
            fil.append((r.id, r.fecha, r.divipola, a, MAPA.get(a, "Otras")))
A = pd.DataFrame(fil, columns=["id", "fecha", "divipola", "actor", "fam"]).drop_duplicates(["id", "fam"])
A = A[A.divipola.notna()].copy()
A["divipola"] = A.divipola.astype(int); A["cod_dpto"] = A.divipola // 1000; A["anio"] = A.fecha.dt.year
for f in FAMS:
    for nom, anios in [("2225", [2022, 2023, 2024, 2025]), ("2022", [2022]), ("2223", [2022, 2023])]:
        s = set(A[(A.fam == f) & A.anio.isin(anios)].divipola)
        M[f"U_{f}_{nom}"] = M.index.isin(s).astype(int)
M["U_n3_2225"] = sum(M[f"U_{f}_2225"] for f in ["Clan del Golfo", "Disidencias", "ELN"])

# ------------------------------------------------------------------ acuerdo municipal Indepaz frente a UCDP (todos los municipios)
ac = []
for f in FAMS:
    for pi, pu in [("2022", "2022"), ("2022", "2223"), ("2022", "2225"), ("2122", "2223"), ("2122", "2225")]:
        a = M[f"I_{f}_{pi}"].values; b = M[f"U_{f}_{pu}"].values
        ac.append(dict(familia=f, indepaz=pi, ucdp=pu, municipios=len(a), indepaz_si=int(a.sum()), ucdp_si=int(b.sum()),
                       ambos=int((a & b).sum()), kappa=round(cohen_kappa_score(a, b), 3),
                       ucdp_dentro_de_indepaz=round((a & b).sum() / max(b.sum(), 1), 3),
                       indepaz_con_evento_ucdp=round((a & b).sum() / max(a.sum(), 1), 3),
                       razon_odds=round(((a & b).sum() * ((1 - a) & (1 - b)).sum() + .5) / ((a & (1 - b)).sum() * ((1 - a) & b).sum() + .5), 2)))
AC = pd.DataFrame(ac)
print(AC.to_string())
AC.to_csv(os.path.join(TAB, "g04_acuerdo_municipal_indepaz_ucdp.csv"), index=False)
rho_n = spearmanr(M.I_n3_2022, M.U_n3_2225)
rho_i = spearmanr(M.I_intensidad, M.U_n3_2225)

# ------------------------------------------------------------------ victimas (2022 a 2026) y su presencia
V = pd.read_csv(os.path.join(MN, "02_datos", "base_v12_ampliada", "victimas_v10.csv"))
print("victimas sin municipio en la lista (fuera del analisis territorial):", int(V.divipola_mpio.isna().sum()))
V = V[V.divipola_mpio.notna()].copy()
V["mpio"] = V.divipola_mpio.astype(int); V["dp"] = V.divipola_dpto.astype(int)
V["fecha"] = pd.to_datetime(V.fecha)
cols = [c for c in M.columns if c.startswith(("I_", "U_", "ind_", "cont_"))] + ["pdet"]
V = V.join(M[cols], on="mpio")
assert V.pdet.notna().all(), V[V.pdet.isna()].mpio.unique()
# UCDP en ventana del hecho (F5: 365 dias previos sin la semana previa), solo util de 2023 en adelante
def ucdp_previo(v, antes=365, excl=7):
    d = (A.fecha - v.fecha).dt.days
    x = A[(A.divipola == v.mpio) & (d >= -antes) & (d < -excl)]
    return sorted(set(x.fam) & {"Clan del Golfo", "Disidencias", "ELN", "Otros narcoparamilitares"})
V["U_previo"] = [";".join(ucdp_previo(v)) for v in V.itertuples()]
V["U_previo_n3"] = V.U_previo.apply(lambda s: len(set(s.split(";")) & {"Clan del Golfo", "Disidencias", "ELN"}) if s else 0)
# prensa (menciones) por victima: union de los grupos nombrados en sus notas, por familia
UN = pd.read_csv(os.path.join(AQUI, "LOCAL", "unidades_atribucion_LOCAL.csv"))
FAM_PRENSA = {"Clan del Golfo": "Clan del Golfo", "ELN": "ELN", "EMC": "Disidencias", "EMBF": "Disidencias",
              "Segunda Marquetalia y CNEB": "Disidencias", "ACSN": "Otros narcoparamilitares",
              "Pepes y Costeños": "Otros narcoparamilitares", "Shottas y Espartanos": "Otros narcoparamilitares",
              "Los Caparros": "Otros narcoparamilitares", "Tren de Aragua": "Otras", "EPL o Pelusos": "Otras"}
UN["fam"] = UN.grupo_armado.map(FAM_PRENSA)
pv = []
for r in UN.itertuples():
    for vid in str(r.victimas_pos).split(";"):
        pv.append((vid, r.fam))
PV = pd.DataFrame(pv, columns=["id_victima", "fam"]).drop_duplicates()
for f in FAMS:
    V[f"P_{f}"] = V.id_victima.isin(PV[PV.fam == f].id_victima).astype(int)
V.drop(columns=["fecha"]).to_csv(os.path.join(AQUI, "LOCAL", "victimas_presencia_LOCAL.csv"), index=False)
M.to_csv(os.path.join(AQUI, "LOCAL", "municipios_presencia.csv"))

# ------------------------------------------------------------------ nucleo: tres medidas sobre las victimas con nota con cuerpo
N = V[V.anio.isin([2024, 2025])].copy()
import sys
sys.path.insert(0, os.path.join(MN, "exposicion_2026-12", "texto_nuevo"))
from comun_texto import cargar_notas  # noqa: E402
Unotas = cargar_notas()
con_cuerpo = set(itertools.chain.from_iterable(str(x).split(";") for x in Unotas.victimas_pos))
N["con_cuerpo"] = N.id_victima.isin(con_cuerpo).astype(int)
print("nucleo:", len(N), "| con nota con cuerpo:", int(N.con_cuerpo.sum()))
tv = []
Nc = N[N.con_cuerpo == 1]
for f in FAMS:
    I = Nc[f"I_{f}_2022"].values; U_ = (Nc.U_previo.str.contains(f)).astype(int).values; P = Nc[f"P_{f}"].values
    for nom, a, b in [("Indepaz frente a UCDP", I, U_), ("Indepaz frente a prensa", I, P), ("UCDP frente a prensa", U_, P)]:
        tv.append(dict(familia=f, par=nom, victimas=len(a), si_primera=int(a.sum()), si_segunda=int(b.sum()), ambas=int((a & b).sum()),
                       ninguna=int(((1 - a) & (1 - b)).sum()), acuerdo=round(float((a == b).mean()), 3),
                       kappa=round(cohen_kappa_score(a, b), 3) if a.sum() and b.sum() else np.nan,
                       p_segunda_si_primera=round(float(b[a == 1].mean()), 3) if a.sum() else np.nan,
                       p_segunda_si_no_primera=round(float(b[a == 0].mean()), 3) if (1 - a).sum() else np.nan))
TV = pd.DataFrame(tv)
print(TV.to_string())
pub = TV.copy()
for c in ["si_primera", "si_segunda", "ambas", "ninguna"]:
    pub[c] = pub[c].map(casilla)
pub.to_csv(os.path.join(TAB, "g04_acuerdo_victimas_nucleo.csv"), index=False)

# ------------------------------------------------------------------ departamento: las tres medidas y las acciones de I5
dep = M.groupby("cod_dpto").agg(dpto=("dpto", "first"), municipios=("dpto", "size"))
for f in FAMS:
    dep[f"I_{f}"] = M.groupby("cod_dpto")[f"I_{f}_2022"].sum()
    dep[f"U_{f}"] = A[(A.fam == f) & A.anio.isin([2024, 2025])].groupby("cod_dpto").id.nunique().reindex(dep.index).fillna(0).astype(int)
    dep[f"P_{f}"] = N[N.con_cuerpo == 1].groupby("dp")[f"P_{f}"].sum().reindex(dep.index).fillna(0).astype(int)
dep["victimas_nucleo"] = N.groupby("dp").size().reindex(dep.index).fillna(0).astype(int)
dep["victimas_con_cuerpo"] = N[N.con_cuerpo == 1].groupby("dp").size().reindex(dep.index).fillna(0).astype(int)
I5 = pd.read_csv(os.path.join(TAB, "presencia_indepaz_departamento_I5.csv"))
for g, f in [("EMC", "Disidencias"), ("ELN", "ELN")]:
    dep[f"I5_{f}_acciones_2023"] = I5[I5.grupo == g].set_index("cod_dpto").acciones_2023.reindex(dep.index).fillna(0).astype(int)
dd = []
nuc = dep[dep.victimas_con_cuerpo > 0]
for f in FAMS:
    for nom, a, b, base in [("Indepaz (municipios) frente a UCDP (eventos 2024-2025)", f"I_{f}", f"U_{f}", dep),
                            ("Indepaz frente a prensa (víctimas con mención)", f"I_{f}", f"P_{f}", nuc),
                            ("UCDP frente a prensa", f"U_{f}", f"P_{f}", nuc)]:
        r = spearmanr(base[a], base[b])
        x = (base[a] > 0).astype(int); y = (base[b] > 0).astype(int)
        dd.append(dict(familia=f, par=nom, departamentos=len(base), spearman=round(float(r.statistic), 3), p=round(float(r.pvalue), 4),
                       dep_presencia_primera=int(x.sum()), dep_presencia_segunda=int(y.sum()), dep_ambas=int((x & y).sum()),
                       kappa_presencia=round(cohen_kappa_score(x, y), 3) if 0 < x.sum() < len(x) and 0 < y.sum() < len(y) else np.nan))
    # con tasas: proporcion de municipios del departamento con presencia (Indepaz) frente a
    # proporcion de victimas con nota con cuerpo que tienen mencion de la familia (prensa); UCDP por cada 10 municipios
    ti = nuc[f"I_{f}"] / nuc.municipios; tp = nuc[f"P_{f}"] / nuc.victimas_con_cuerpo; tu = nuc[f"U_{f}"] / nuc.municipios
    for nom, a, b in [("tasas: Indepaz frente a prensa", ti, tp), ("tasas: UCDP frente a prensa", tu, tp)]:
        r = spearmanr(a, b)
        dd.append(dict(familia=f, par=nom, departamentos=len(nuc), spearman=round(float(r.statistic), 3), p=round(float(r.pvalue), 4)))
    r = spearmanr(dep[f"I_{f}"] / dep.municipios, dep[f"U_{f}"] / dep.municipios)
    dd.append(dict(familia=f, par="tasas: Indepaz frente a UCDP", departamentos=len(dep), spearman=round(float(r.statistic), 3), p=round(float(r.pvalue), 4)))
    if f in ("Disidencias", "ELN"):
        for nom, b, base in [("I5 acciones 2023 frente a Indepaz 2022 (municipios)", f"I_{f}", dep),
                             ("I5 acciones 2023 frente a UCDP 2024-2025", f"U_{f}", dep),
                             ("I5 acciones 2023 frente a prensa", f"P_{f}", nuc)]:
            r = spearmanr(base[f"I5_{f}_acciones_2023"], base[b])
            dd.append(dict(familia=f, par=nom, departamentos=len(base), spearman=round(float(r.statistic), 3), p=round(float(r.pvalue), 4)))
DD = pd.DataFrame(dd)
print(DD.to_string())
DD.to_csv(os.path.join(TAB, "g04_acuerdo_departamental.csv"), index=False)
# la columna de victimas con nota con cuerpo, junto a la de victimas del nucleo, daria el sin nota por departamento:
# no sale de LOCAL. Tampoco sale el total de victimas del nucleo por departamento.
dep.to_csv(os.path.join(AQUI, "LOCAL", "g04_departamentos_LOCAL.csv"))
dep_pub = dep.drop(columns=["victimas_con_cuerpo", "victimas_nucleo"]).copy()
for c in [c for c in dep_pub.columns if c.startswith("P_")]:
    dep_pub[c] = dep_pub[c].map(casilla)
dep_pub.to_csv(os.path.join(TAB, "g04_departamentos_tres_medidas.csv"))

# ------------------------------------------------------------------ descriptivo de victimas por categoria Indepaz (para el capitulo)
V["I_cat"] = pd.cut(V.I_n3_2022, [-1, 0, 1, 3], labels=["ninguna", "una", "dos o tres"]).astype(str)
desc = V.groupby("I_cat").agg(victimas=("id_victima", "size"), nucleo=("anio", lambda s: s.isin([2024, 2025]).sum()),
                              pdet=("pdet", "mean"), capital=("capital_dep", "mean"))
print(desc.to_string())
json.dump(dict(
    municipios=len(M), municipios_alguna_familia_2022=int((M.I_n3_2022 > 0).sum()),
    municipios_dos_o_mas_2022=int((M.I_n3_2022 >= 2).sum()),
    municipios_por_familia_2022={f: int(M[f"I_{f}_2022"].sum()) for f in FAMS},
    municipios_ucdp_2022_2025={f: int(M[f"U_{f}_2225"].sum()) for f in FAMS},
    spearman_municipal_n3=dict(rho=round(float(rho_n.statistic), 3), p=float(rho_n.pvalue)),
    spearman_municipal_intensidad=dict(rho=round(float(rho_i.statistic), 3), p=float(rho_i.pvalue)),
    pdet_por_n3={str(k): round(float(v), 3) for k, v in M.groupby("I_n3_2022").pdet.mean().items()},
    victimas_por_categoria={k: dict(victimas=int(r.victimas), nucleo=int(r.nucleo), pdet=round(float(r.pdet), 3),
                                    capital=round(float(r.capital), 3)) for k, r in desc.iterrows()}),
    open(os.path.join(TAB, "g04_resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("listo")
