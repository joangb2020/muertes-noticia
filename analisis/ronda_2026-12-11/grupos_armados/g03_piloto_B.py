# g03_piloto_B.py: presencia armada registrada por UCDP GED 26.1 (actor por municipio) y su cruce con la red de
# victimas por medios. UCDP no es un censo de presencia: registra eventos letales con actor identificado, y se construye
# en buena parte con prensa. Aqui "presente" = el grupo tiene al menos un evento GED en el municipio de la victima en los
# 365 dias previos al hecho, sin contar los 7 dias previos ni el dia del hecho (para no contar la propia muerte).
# Entradas (solo lectura): ucdp_colombia_2022_2025.csv (GED, no candidatos), victimas_v10.csv de la base v12 ampliada,
# victimas_territorio_LOCAL.csv (PDET) y LOCAL/victimas_grupos_prensa_LOCAL.csv del piloto A.
# Uso: python -I -X utf8 g03_piloto_B.py
import os, sys, json, itertools, warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import networkx as nx
from scipy.stats import spearmanr

warnings.filterwarnings("ignore")
MN = r"<raiz_de_trabajo>"
AQUI = os.path.dirname(os.path.abspath(__file__))
SEMILLA = 20261211
MIN = 5
B_REM = 1000

MAPA = {"EGC": "Clan del Golfo", "ELN": "ELN", "FARC-EMC": "EMC", "FARC-EMC-Calarcá": "EMBF", "EMBF": "EMBF",
        "FARC - Segunda Marquetalia": "Segunda Marquetalia y CNEB", "Comandos de la Frontera": "Segunda Marquetalia y CNEB",
        "Guerrilla Coordinadora Nacional Ejército Bolivariano": "Segunda Marquetalia y CNEB",
        "FARC- Frente 57 Yair Bermúdez": "Segunda Marquetalia y CNEB",
        "Autodefensas Conquistadoras de la Sierra Nevada": "ACSN", "ACSN": "ACSN", "Los Pachenca": "ACSN",
        "Los Costenos": "Pepes y Costeños", "Los Pepes": "Pepes y Costeños", "Los Shottas": "Shottas y Espartanos",
        "Los Espartanos": "Shottas y Espartanos", "EPL–Los Pelusos": "EPL o Pelusos", "Los Caparros": "Los Caparros",
        "Comuneros del Sur": "Comuneros del Sur"}
FUERA = {"Government of Colombia", "Civilians", "Government of United States of America"}


def casilla(k):
    return "<5" if 0 < k < MIN else int(k)


# ------------------------------------------------------------------ UCDP: un registro por evento y actor armado no estatal
G = pd.read_csv(os.path.join(MN, "articulo_2026-12", "datos_nuevos", "publicos", "ucdp", "ucdp_colombia_2022_2025.csv"))
G = G[G.fuente == "GED 26.1"].copy()
G["fecha"] = pd.to_datetime(G.date_start.str[:10])
filas = []
for _, r in G.iterrows():
    for lado in (r.side_a, r.side_b):
        for a in str(lado).split(", "):
            a = a.strip()
            if a in FUERA or a.startswith("XXX") or a == "nan":
                continue
            filas.append((r.id, r.fecha, r.divipola, r.type_of_violence, a, MAPA.get(a, "Otras bandas")))
A = pd.DataFrame(filas, columns=["id", "fecha", "divipola", "tipo", "actor", "grupo"]).drop_duplicates(["id", "grupo"])
A = A[A.divipola.notna()]
A["divipola"] = A.divipola.astype(int)
A["dpto"] = A.divipola // 1000
print("eventos GED con actor no estatal identificado:", A.id.nunique(), "| registros evento-grupo:", len(A))
print(A.groupby("grupo").agg(eventos=("id", "nunique"), municipios=("divipola", "nunique")).sort_values("eventos", ascending=False).to_string())
sin_actor = G[~G.id.isin(A.id)].id.nunique()
print("eventos GED sin actor no estatal identificado (o sin municipio):", sin_actor, "de", G.id.nunique())

# ------------------------------------------------------------------ victimas
V = pd.read_csv(os.path.join(MN, "02_datos", "base_v12_ampliada", "victimas_v10.csv"))
V = V[V.anio.isin([2024, 2025])].copy()
V["fecha"] = pd.to_datetime(V.fecha)
V["mpio"] = V.divipola_mpio.astype(int); V["dp"] = V.divipola_dpto.astype(int)
T = pd.read_csv(os.path.join(MN, "articulo_2026-12", "datos_nuevos", "B_territorio_2026-12-11", "victimas_territorio_LOCAL.csv"))
V = V.merge(T[["id_victima", "pdet"]], on="id_victima", how="left")
P = pd.read_csv(os.path.join(AQUI, "LOCAL", "victimas_grupos_prensa_LOCAL.csv"))
V = V.merge(P[["id_victima", "grupos_prensa", "grupos_prensa_senal", "con_nota_con_cuerpo", "dpto"]], on="id_victima", how="left")
V["sin_nota"] = (V.unos_nac == 0).astype(int)
V["sin_nota_inf"] = ((V.unos_nac == 0) & (V.na_nac == 0)).astype(int)
V["obs"] = 11 - V.na_nac
V["firmante"] = (V.rol == "Firmante").astype(int); V["a2025"] = (V.anio == 2025).astype(int)
assert V.sin_nota.sum() == 64 and V.sin_nota_inf.sum() == 28, (V.sin_nota.sum(), V.sin_nota_inf.sum())

ESPEC = sorted(set(MAPA.values()))


def presentes(v, nivel="mpio", antes=365, excl=7, despues=0):
    clave = v.mpio if nivel == "mpio" else v.dp
    col = "divipola" if nivel == "mpio" else "dpto"
    d = (A.fecha - v.fecha).dt.days
    m = (A[col] == clave) & (((d >= -antes) & (d < -excl)) | ((d > excl) & (d <= despues)))
    x = A[m]
    return sorted(set(x.grupo) & set(ESPEC)), int((x.grupo == "Otras bandas").any())


VAR = {"principal": dict(nivel="mpio", antes=365, excl=7, despues=0),
       "simetrica": dict(nivel="mpio", antes=365, excl=7, despues=365),
       "departamento": dict(nivel="dpto", antes=365, excl=7, despues=0)}
for nom, kw in VAR.items():
    res = [presentes(v, **kw) for v in V.itertuples()]
    V["g_" + nom] = [";".join(r[0]) for r in res]
    V["k_" + nom] = [len(r[0]) for r in res]
    V["otras_" + nom] = [r[1] for r in res]
V["kcat"] = pd.cut(V.k_principal, [-1, 0, 1, 99], labels=["0", "1", "2 o más"]).astype(str)
print("grupos presentes (principal):", V.k_principal.value_counts().sort_index().to_dict())
print("simetrica:", V.k_simetrica.value_counts().sort_index().to_dict(), "| departamento:", V.k_departamento.value_counts().sort_index().to_dict())

# ------------------------------------------------------------------ tabla descriptiva
hechos = pd.factorize(V.id_hecho)[0]; H = hechos.max() + 1
rng = np.random.default_rng(SEMILLA)
W = rng.multinomial(H, np.ones(H) / H, size=B_REM).astype(float)
IND = np.zeros((H, len(V))); IND[hechos, np.arange(len(V))] = 1


def prop_ic(y, m):
    y = np.asarray(y, float); m = np.asarray(m, float)
    b = (W @ (IND @ (y * m))) / np.maximum(W @ (IND @ m), 1e-9)
    return float((y * m).sum() / max(m.sum(), 1)), float(np.quantile(b, .025)), float(np.quantile(b, .975))


tab = []
for nom in ["principal", "simetrica", "departamento"]:
    kc = pd.cut(V["k_" + nom], [-1, 0, 1, 99], labels=["0", "1", "2 o más"]).astype(str)
    for c in ["0", "1", "2 o más"]:
        m = (kc == c).values
        p, lo, hi = prop_ic(V.sin_nota, m); pi, loi, hii = prop_ic(V.sin_nota_inf, m)
        tab.append(dict(ventana=nom, grupos_presentes=c, victimas=int(m.sum()), sin_nota=int(V.sin_nota[m].sum()),
                        pct_sin_nota=round(100 * p, 1), ic_inf=round(100 * lo, 1), ic_sup=round(100 * hi, 1),
                        sin_nota_cota_inferior=int(V.sin_nota_inf[m].sum()), pct_cota_inferior=round(100 * pi, 1),
                        medios_con_nota_media=round(float(V.unos_nac[m].mean()), 2), pdet_pct=round(100 * float(V.pdet[m].mean()), 1)))
TB = pd.DataFrame(tab)
print(TB.to_string())
pubTB = TB.copy()
for c in ["victimas", "sin_nota", "sin_nota_cota_inferior"]:
    pubTB[c] = pubTB[c].map(casilla)
pubTB.loc[TB.sin_nota < MIN, ["pct_sin_nota", "ic_inf", "ic_sup"]] = np.nan
pubTB.loc[TB.sin_nota_cota_inferior < MIN, ["pct_cota_inferior"]] = np.nan
pubTB.to_csv(os.path.join(AQUI, "B_tabla_presencia_cobertura.csv"), index=False)

# ------------------------------------------------------------------ modelos con remuestreo por hecho
def disenio(df, k, pdet=False):
    X = pd.DataFrame({"const": 1.0, "k1": (df[k] == 1).astype(float), "k2": (df[k] >= 2).astype(float),
                      "a2025": df.a2025.astype(float), "firmante": df.firmante.astype(float)})
    if pdet:
        X["pdet"] = df.pdet.astype(float)
    return X


def ajustar(df, k, y, fam, pdet=False):
    X = disenio(df, k, pdet)
    if fam == "logit":
        m = sm.GLM(df[y].astype(float), X, family=sm.families.Binomial()).fit()
    else:   # binomial sobre las celdas observadas del medio
        Y = np.column_stack([df.unos_nac, df.obs - df.unos_nac]).astype(float)
        m = sm.GLM(Y, X, family=sm.families.Binomial()).fit()
    return m.params


MODELOS = [("sin nota (protocolo), logística", "sin_nota", "logit", False, "k_principal"),
           ("sin nota (protocolo), logística + PDET", "sin_nota", "logit", True, "k_principal"),
           ("sin nota (cota inferior), logística", "sin_nota_inf", "logit", False, "k_principal"),
           ("medios con nota sobre celdas observadas, binomial", None, "binom", False, "k_principal"),
           ("medios con nota, binomial + PDET", None, "binom", True, "k_principal"),
           ("sin nota (protocolo), logística, ventana simétrica", "sin_nota", "logit", False, "k_simetrica"),
           ("sin nota (protocolo), logística, departamento", "sin_nota", "logit", False, "k_departamento")]
grupos_h = {h: np.flatnonzero(hechos == h) for h in range(H)}
rb = np.random.default_rng(SEMILLA + 1)
muestras = [np.concatenate([grupos_h[h] for h in rb.integers(0, H, H)]) for _ in range(B_REM)]
mod = []
for nom, y, fam, pdet, k in MODELOS:
    est = ajustar(V, k, y, fam, pdet)
    bs = []
    for idx in muestras:
        try:
            bs.append(ajustar(V.iloc[idx], k, y, fam, pdet))
        except Exception:
            pass
    bs = pd.DataFrame(bs)
    for t in ["k1", "k2"]:
        b = bs[t].replace([np.inf, -np.inf], np.nan).dropna()
        mod.append(dict(modelo=nom, termino={"k1": "1 grupo presente", "k2": "2 o más grupos"}[t],
                        razon=round(float(np.exp(est[t])), 2), ic_inf=round(float(np.exp(np.quantile(b, .025))), 2),
                        ic_sup=round(float(np.exp(np.quantile(b, .975))), 2),
                        p_boot=round(float(2 * min((b <= 0).mean(), (b >= 0).mean())), 3), remuestras=len(b)))
    print(nom, [(m["termino"], m["razon"], m["ic_inf"], m["ic_sup"], m["p_boot"]) for m in mod[-2:]])
MB = pd.DataFrame(mod)
MB["nota"] = np.where(MB.ic_sup > 100, "no estimable: separación en las remuestras (pocos casos en la categoría de referencia)", "")
MB.loc[MB.ic_sup > 100, ["ic_inf", "ic_sup", "p_boot"]] = np.nan
MB.to_csv(os.path.join(AQUI, "B_modelos.csv"), index=False)

# ------------------------------------------------------------------ acuerdo prensa y UCDP
def acuerdo(col_prensa, col_ucdp, perm=2000, por="dp"):
    sub = V[V[col_prensa].fillna("").ne("") & V[col_ucdp].ne("")].copy()
    pr = [set(s.split(";")) for s in sub[col_prensa]]; uc = [set(s.split(";")) for s in sub[col_ucdp]]
    obs = np.mean([len(a & b) > 0 for a, b in zip(pr, uc)])
    prec = sum(len(a & b) for a, b in zip(pr, uc)) / sum(len(a) for a in pr)
    rr = np.random.default_rng(SEMILLA + 2)
    estr = sub[por].values
    nul = []
    for _ in range(perm):
        uc2 = list(uc)
        for e in np.unique(estr):
            ii = np.flatnonzero(estr == e)
            jj = rr.permutation(ii)
            for i, j in zip(ii, jj):
                uc2[i] = uc[j]
        nul.append(np.mean([len(a & b) > 0 for a, b in zip(pr, uc2)]))
    nul = np.array(nul)
    return dict(victimas=len(sub), coincide_al_menos_uno=round(float(obs), 3),
                grupos_de_prensa_presentes_segun_ucdp=round(float(prec), 3),
                nulo_permutando_dentro_del_departamento_media=round(float(nul.mean()), 3),
                nulo_ic95=[round(float(np.quantile(nul, .025)), 3), round(float(np.quantile(nul, .975)), 3)],
                p_perm=round(float((1 + (nul >= obs).sum()) / (1 + perm)), 4))


AC = {}
for cp in ["grupos_prensa", "grupos_prensa_senal"]:
    for cu in ["g_principal", "g_simetrica"]:
        AC[f"{cp} frente a {cu}"] = acuerdo(cp, cu)
AC["grupos_prensa frente a g_departamento (nulo dentro de la region)"] = acuerdo("grupos_prensa", "g_departamento", por="region")
for k, v in AC.items():
    print(k, v)
# por grupo: de las victimas cuya prensa nombra al grupo g y con algun grupo UCDP, en cuantas UCDP ubica a g
pg = []
sub = V[V.grupos_prensa.fillna("").ne("") & V.g_simetrica.ne("")]
for g in ESPEC:
    m = sub.grupos_prensa.str.split(";").apply(lambda s: g in s)
    if m.sum() == 0:
        continue
    k = int(sub[m].g_simetrica.str.split(";").apply(lambda s: g in s).sum())
    pg.append(dict(grupo=g, victimas_prensa_nombra=casilla(int(m.sum())), ucdp_lo_ubica=casilla(k),
                   pct=round(100 * k / m.sum(), 1) if m.sum() >= MIN and k >= MIN else np.nan))
pd.DataFrame(pg).to_csv(os.path.join(AQUI, "B_acuerdo_por_grupo.csv"), index=False)
print(pd.DataFrame(pg).to_string())

# ------------------------------------------------------------------ red departamento por grupo segun UCDP y comparacion con A
A24 = A[(A.fecha.dt.year.isin([2024, 2025])) & A.grupo.isin(ESPEC)]
EB = A24.groupby(["dpto", "grupo"]).id.nunique().rename("eventos").reset_index()
dpt_nuc = sorted(V.dp.unique())
EBn = EB[EB.dpto.isin(dpt_nuc)]
nombre_dp = V.groupby("dp").dpto.first()
EA = pd.read_csv(os.path.join(AQUI, "A_departamento_por_grupo.csv"), index_col=0)
ga = [c for c in EA.columns if c not in ("victimas_nucleo", "victimas_con_grupo_nombrado")]
aristas_A = {(d, g) for d in EA.index for g in ga if str(EA.loc[d, g]) not in ("0", "0.0")}
inv = {v: k for k, v in nombre_dp.items()}
aristas_B = {(nombre_dp[r.dpto], r.grupo) for r in EBn.itertuples()}
inter = aristas_A & aristas_B
jac = len(inter) / len(aristas_A | aristas_B)
print("aristas A (prensa):", len(aristas_A), "| B (UCDP 2024-2025, departamentos del nucleo):", len(aristas_B),
      "| comunes:", len(inter), "| Jaccard %.3f" % jac)
# nulo: barajar los grupos de las aristas de B conservando el grado de cada departamento y de cada grupo (curveball)
dl = sorted(set(nombre_dp.values)); gl = ESPEC
MBm = np.array([[1 if (d, g) in aristas_B else 0 for g in gl] for d in dl])
MAm = np.array([[1 if (d, g) in aristas_A else 0 for g in gl] for d in dl])


def curveball(M, pasos, rng):
    filas = [set(np.flatnonzero(r)) for r in M]
    for _ in range(pasos):
        i, j = rng.choice(len(filas), 2, replace=False)
        a, b = filas[i], filas[j]
        sa, sb = a - b, b - a
        if not sa and not sb:
            continue
        pool = list(sa | sb); rng.shuffle(pool)
        filas[i] = (a & b) | set(pool[:len(sa)]); filas[j] = (a & b) | set(pool[len(sa):])
    out = np.zeros_like(M)
    for i, f in enumerate(filas):
        out[i, list(f)] = 1
    return out


rc = np.random.default_rng(SEMILLA + 3)
Mc = MBm.copy(); jn = []
for _ in range(2000):
    Mc = curveball(Mc, 100, rc)
    jn.append(((Mc & MAm).sum()) / ((Mc | MAm).sum()))
jn = np.array(jn)
p_j = float((1 + (jn >= jac).sum()) / (1 + len(jn)))
print("Jaccard nulo de grados: media %.3f [%.3f, %.3f], p = %.4f" % (jn.mean(), np.quantile(jn, .025), np.quantile(jn, .975), p_j))
gA = MAm.sum(0); gB = MBm.sum(0)
rho_g = spearmanr(gA, gB)
dA = MAm.sum(1); dB = MBm.sum(1)
rho_d = spearmanr(dA, dB)
comp = pd.DataFrame({"grupo": gl, "departamentos_prensa": gA, "departamentos_ucdp_2024_2025": gB,
                     "eventos_ucdp_2024_2025": [int(A24[A24.grupo == g].id.nunique()) for g in gl],
                     "departamentos_en_ambas": [(MAm[:, j] & MBm[:, j]).sum() for j in range(len(gl))]})
comp.to_csv(os.path.join(AQUI, "B_red_comparacion_grupos.csv"), index=False)
print(comp.to_string())
print("Spearman grado de los grupos A frente a B: %.2f (p %.3f) | grado de los departamentos: %.2f (p %.3f)"
      % (rho_g.statistic, rho_g.pvalue, rho_d.statistic, rho_d.pvalue))
# matriz departamento por grupo con categoria de acuerdo (para la figura; sin conteos)
fig_m = pd.DataFrame([[(2 if MAm[i, j] and MBm[i, j] else 1 if MAm[i, j] else -1 if MBm[i, j] else 0)
                       for j in range(len(gl))] for i in range(len(dl))], index=dl, columns=gl)
fig_m.to_csv(os.path.join(AQUI, "B_matriz_acuerdo_departamento_grupo.csv"))

# Spearman entre numero de grupos presentes y medios con nota
rs = spearmanr(V.k_principal, V.unos_nac)
json.dump(dict(
    descripcion="Piloto B: presencia registrada por UCDP GED 26.1 (eventos con actor) y cruce con la red de victimas por medios.",
    ventana_principal="365 dias previos al hecho, sin los 7 previos ni el dia del hecho, en el municipio de la victima",
    eventos_ged_colombia_2022_2025=int(G.id.nunique()), eventos_con_actor_no_estatal=int(A.id.nunique()),
    victimas=len(V), grupos_presentes_principal={str(k): casilla(int(v)) for k, v in V.k_principal.value_counts().sort_index().items()},
    victimas_con_algun_grupo_principal=int((V.k_principal > 0).sum()),
    victimas_con_algun_grupo_simetrica=int((V.k_simetrica > 0).sum()),
    victimas_con_algun_grupo_departamento=int((V.k_departamento > 0).sum()),
    spearman_grupos_medios=dict(rho=round(float(rs.statistic), 3), p=round(float(rs.pvalue), 3)),
    acuerdo=AC,
    red=dict(aristas_prensa=len(aristas_A), aristas_ucdp=len(aristas_B), comunes=len(inter), jaccard=round(jac, 3),
             jaccard_nulo_media=round(float(jn.mean()), 3), jaccard_nulo_ic95=[round(float(np.quantile(jn, .025)), 3),
             round(float(np.quantile(jn, .975)), 3)], p_jaccard=round(p_j, 4),
             spearman_grado_grupos=round(float(rho_g.statistic), 3), spearman_grado_departamentos=round(float(rho_d.statistic), 3),
             p_spearman_departamentos=round(float(rho_d.pvalue), 4))),
    open(os.path.join(AQUI, "B_resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
V[["id_victima", "id_hecho", "anio", "rol", "mpio", "pdet", "unos_nac", "na_nac", "sin_nota", "sin_nota_inf",
   "grupos_prensa", "grupos_prensa_senal", "g_principal", "k_principal", "g_simetrica", "k_simetrica",
   "g_departamento", "k_departamento"]].to_csv(os.path.join(AQUI, "LOCAL", "victimas_presencia_ucdp_LOCAL.csv"), index=False)
print("listo")
