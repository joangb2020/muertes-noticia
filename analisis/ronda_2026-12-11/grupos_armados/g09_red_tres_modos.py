# g09: red de tres modos medio, victima y grupo armado (nucleo 2024 y 2025).
# Capa medio-victima: la matriz canonica del nucleo (celdas_v10, capa nacional, once medios; 1 = nota, 0 = leido sin nota,
# corte o sin candidatas; NA = sin archivo o pendiente), como carga_nucleo() de reanalisis\comun.R.
# Capa victima-grupo, en tres versiones:
#   "indepaz":   familia con afectacion en el municipio de la victima segun Indepaz 2022-S1 (independiente de la prensa);
#   "nombra":    familia nombrada en alguna nota con cuerpo de la victima (g05);
#   "atribuye":  familia a la que alguna nota de la victima atribuye el hecho (codigo final de g07, si existe).
# Nulo por capas: curveball en la capa medio-victima que conserva los grados de medios y victimas y el patron de celdas sin
# observar (misma regla que c04_paso del capitulo 4: solo se intercambian celdas observadas en las dos filas), y curveball
# independiente en la capa victima-grupo que conserva los grados de victimas y grupos. Se conservan asi los grados de las
# tres partes. Estadistico: C[m, g] = victimas de la familia g con nota en el medio m. p bilateral por Monte Carlo y
# correccion de Benjamini y Hochberg sobre las 11 x 4 casillas de cada version.
# Ademas (version "nombra" y "atribuye"), nulo de encuadre a nivel de nota: dentro de cada victima se permutan los medios
# entre sus notas (conserva notas por medio y por victima y los grupos de cada nota): ¿algun medio nombra o atribuye a un
# grupo mas de lo que le tocaria por las victimas que cubre?
# Salidas: tablas\g09_*.csv, g09_resumen.json; figura en figuras\.
import os, sys, json, itertools
import numpy as np
import pandas as pd
import networkx as nx

MN = r"<raiz_de_trabajo>"
AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "tablas")
SEMILLA = 20261211
MIN = 5
R_NULO = 2000
PASOS = 300
MEDIOS11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas",
            "colombiainforma", "verdadabierta"]
FAMS = ["Clan del Golfo", "Disidencias", "ELN", "Otros narcoparamilitares"]
sys.path.insert(0, os.path.join(MN, "exposicion_2026-12", "texto_nuevo"))
from comun_texto import NOMBRE_MEDIO  # noqa: E402


def casilla(k):
    return "<5" if 0 < k < MIN else int(k)


# ------------------------------------------------------------------ capa medio-victima
V = pd.read_csv(os.path.join(AQUI, "LOCAL", "victimas_presencia_LOCAL.csv"))
V = V[V.anio.isin([2024, 2025])].sort_values(["anio", "id_victima"]).reset_index(drop=True)
C = pd.read_csv(os.path.join(MN, "02_datos", "base_v12_ampliada", "celdas_v10.csv"), dtype={"codigo_celda": str})
C = C[(C.capa == "nacional") & C.medio.isin(MEDIOS11) & C.anio.isin([2024, 2025])]
Y = np.full((len(MEDIOS11), len(V)), np.nan)
mi = {m: i for i, m in enumerate(MEDIOS11)}; vi = {v: j for j, v in enumerate(V.id_victima)}
for r in C.itertuples():
    j = vi.get(r.id_victima)
    if j is None:
        continue
    if r.codigo_celda == "1":
        Y[mi[r.medio], j] = 1
    elif r.codigo_celda in ("0_leido", "0_corte", "0_sin_candidatas"):
        Y[mi[r.medio], j] = 0
O = ~np.isnan(Y)
X = np.nan_to_num(Y).astype(np.int8)
print("celdas:", Y.size, "| con nota:", int(X.sum()), "| sin observar:", int((~O).sum()))
assert int(X.sum()) == 1075 and int((~O).sum()) == 255

# ------------------------------------------------------------------ capas victima-grupo
UN = pd.read_csv(os.path.join(AQUI, "LOCAL", "unidades_atribucion_LOCAL.csv"))
FAM_PRENSA = {"Clan del Golfo": "Clan del Golfo", "ELN": "ELN", "EMC": "Disidencias", "EMBF": "Disidencias",
              "Segunda Marquetalia y CNEB": "Disidencias", "ACSN": "Otros narcoparamilitares",
              "Pepes y Costeños": "Otros narcoparamilitares", "Shottas y Espartanos": "Otros narcoparamilitares",
              "Los Caparros": "Otros narcoparamilitares"}
UN["fam"] = UN.grupo_armado.map(FAM_PRENSA)
UN = UN[UN.fam.notna()]
fin = os.path.join(AQUI, "LOCAL", "atribucion_final_LOCAL.csv")
if os.path.exists(fin):
    AF = pd.read_csv(fin)[["id_unidad", "codigo_final"]]
    UN = UN.merge(AF, on="id_unidad", how="left")
else:
    UN["codigo_final"] = np.nan


def capa(version):
    G = np.zeros((len(V), len(FAMS)), dtype=np.int8)
    if version == "indepaz":
        for k, f in enumerate(FAMS):
            G[:, k] = V[f"I_{f}_2022"].values
        return G
    u = UN if version == "nombra" else UN[UN.codigo_final == "atribuye"]
    for r in u.itertuples():
        for vid in str(r.victimas_pos).split(";"):
            if vid in vi:
                G[vi[vid], FAMS.index(r.fam)] = 1
    return G


VERSIONES = ["indepaz", "nombra"] + (["atribuye"] if UN.codigo_final.notna().any() else [])


# ------------------------------------------------------------------ curveball
def paso_mv(X, O, rng):
    """c04_paso: dos medios (filas); intercambia victimas observadas en ambos."""
    a, b = rng.choice(X.shape[0], 2, replace=False)
    solo_a = np.flatnonzero((X[a] == 1) & (X[b] == 0) & O[b])
    solo_b = np.flatnonzero((X[b] == 1) & (X[a] == 0) & O[a])
    if len(solo_a) == 0 or len(solo_b) == 0:
        return
    P = np.r_[solo_a, solo_b]
    nuevo = rng.choice(P, len(solo_a), replace=False)
    X[a, P] = 0; X[b, P] = 0; X[a, nuevo] = 1; X[b, np.setdiff1d(P, nuevo)] = 1


def curveball_filas(G, pasos, rng):
    """curveball clasico sobre filas (victimas) de una matriz binaria: conserva grados de filas y columnas."""
    n = G.shape[0]
    for _ in range(pasos):
        i, j = rng.choice(n, 2, replace=False)
        a, b = G[i], G[j]
        sa = np.flatnonzero((a == 1) & (b == 0)); sb = np.flatnonzero((b == 1) & (a == 0))
        if len(sa) == 0 and len(sb) == 0:
            continue
        P = np.r_[sa, sb]; rng.shuffle(P)
        G[i, P] = 0; G[j, P] = 0
        G[i, P[:len(sa)]] = 1; G[j, P[len(sa):]] = 1


def bh(p):
    p = np.asarray(p, float); n = len(p); o = np.argsort(p)
    q = np.empty(n); acc = 1.0
    for r, i in reversed(list(enumerate(o))):
        acc = min(acc, p[i] * n / (r + 1)); q[i] = acc
    return q


rng = np.random.default_rng(SEMILLA)
resumen, filas_mg = {}, []
for version in VERSIONES:
    G = capa(version)
    Cobs = X.astype(int) @ G.astype(int)
    Xn = X.copy(); Gn = G.copy()
    for _ in range(5000):
        paso_mv(Xn, O, rng)
    curveball_filas(Gn, 20000, rng)
    sims = np.zeros((R_NULO,) + Cobs.shape)
    for r in range(R_NULO):
        for _ in range(PASOS):
            paso_mv(Xn, O, rng)
        curveball_filas(Gn, 400, rng)
        sims[r] = Xn.astype(int) @ Gn.astype(int)
    assert (Xn.sum(1) == X.sum(1)).all() and (Xn.sum(0) == X.sum(0)).all() and (Gn.sum(0) == G.sum(0)).all()
    esp = sims.mean(0); sd = sims.std(0)
    pge = (1 + (sims >= Cobs).sum(0)) / (1 + R_NULO); ple = (1 + (sims <= Cobs).sum(0)) / (1 + R_NULO)
    p = np.minimum(1, 2 * np.minimum(pge, ple))
    q = bh(p.ravel()).reshape(p.shape)
    for i, m in enumerate(MEDIOS11):
        for k, f in enumerate(FAMS):
            filas_mg.append(dict(version=version, medio=NOMBRE_MEDIO[m], familia=f, victimas_familia=int(G[:, k].sum()),
                                 victimas_del_medio=int(X[i].sum()), observado=int(Cobs[i, k]), esperado=round(float(esp[i, k]), 2),
                                 razon_obs_esp=round(float(Cobs[i, k] / esp[i, k]), 2) if esp[i, k] > 0 else np.nan,
                                 z=round(float((Cobs[i, k] - esp[i, k]) / sd[i, k]), 2) if sd[i, k] > 0 else np.nan,
                                 p=round(float(p[i, k]), 4), q_bh=round(float(q[i, k]), 4)))
    # estructura y proyecciones
    vg = int(G.sum())
    proy_g = (G.T.astype(int) @ G.astype(int))
    resumen[version] = dict(victimas=len(V), aristas_victima_grupo=vg, victimas_con_familia=int((G.sum(1) > 0).sum()),
                            victimas_por_familia={f: int(G[:, k].sum()) for k, f in enumerate(FAMS)},
                            victimas_con_dos_o_mas=int((G.sum(1) >= 2).sum()),
                            proyeccion_familias={f"{FAMS[a]} y {FAMS[b]}": int(proy_g[a, b]) for a, b in itertools.combinations(range(4), 2)},
                            casillas_q_menor_0_10=int((q < 0.10).sum()), casillas_p_menor_0_05=int((p < 0.05).sum()))
    print(version, resumen[version])

MG = pd.DataFrame(filas_mg)
pub = MG.copy()
for c in ["victimas_familia", "observado"]:
    pub[c] = pub[c].map(casilla)
pub.loc[(MG.observado > 0) & (MG.observado < MIN), ["esperado", "razon_obs_esp", "z"]] = np.nan   # no deducir la casilla
pub.to_csv(os.path.join(TAB, "g09_medio_familia_nulo_capas.csv"), index=False)
print(MG[MG.p < 0.05].to_string())

# ------------------------------------------------------------------ nulo de encuadre a nivel de nota
sys.path.insert(0, os.path.join(MN, "exposicion_2026-12", "texto_nuevo"))
from comun_texto import cargar_notas  # noqa: E402
Un = cargar_notas()[["id_nota", "medio", "victimas_pos"]]
encuadre = []
for version in [v for v in VERSIONES if v != "indepaz"]:
    u = UN if version == "nombra" else UN[UN.codigo_final == "atribuye"]
    NG = np.zeros((len(Un), len(FAMS)), dtype=int)
    idn = {n: i for i, n in enumerate(Un.id_nota)}
    for r in u.itertuples():
        NG[idn[r.id_nota], FAMS.index(r.fam)] = 1
    # estrato: la primera victima de la nota (las notas de varias victimas casi siempre son del mismo hecho)
    estr = Un.victimas_pos.str.split(";").str[0].values
    med = Un.medio.values
    Mi = np.array([mi[m] for m in med])
    obs = np.zeros((11, 4)); np.add.at(obs, Mi, NG)
    grupos = [np.flatnonzero(estr == e) for e in np.unique(estr)]
    grupos = [g for g in grupos if len(g) > 1]
    sims = np.zeros((R_NULO, 11, 4))
    rr = np.random.default_rng(SEMILLA + 7)
    for r in range(R_NULO):
        Mp = Mi.copy()
        for g in grupos:
            Mp[g] = Mp[rr.permutation(g)]
        s = np.zeros((11, 4)); np.add.at(s, Mp, NG); sims[r] = s
    esp = sims.mean(0)
    p = np.minimum(1, 2 * np.minimum((1 + (sims >= obs).sum(0)) / (1 + R_NULO), (1 + (sims <= obs).sum(0)) / (1 + R_NULO)))
    q = bh(p.ravel()).reshape(p.shape)
    for i, m in enumerate(MEDIOS11):
        for k, f in enumerate(FAMS):
            encuadre.append(dict(version=version, medio=NOMBRE_MEDIO[m], familia=f, notas_del_medio=int((Mi == i).sum()),
                                 observado=int(obs[i, k]), esperado=round(float(esp[i, k]), 2),
                                 razon_obs_esp=round(float(obs[i, k] / esp[i, k]), 2) if esp[i, k] > 0 else np.nan,
                                 p=round(float(p[i, k]), 4), q_bh=round(float(q[i, k]), 4)))
    resumen[version + "_encuadre"] = dict(casillas_q_menor_0_10=int((q < 0.10).sum()), casillas_p_menor_0_05=int((p < 0.05).sum()))
EN = pd.DataFrame(encuadre)
pub = EN.copy(); pub["observado"] = pub.observado.map(casilla)
pub.loc[(EN.observado > 0) & (EN.observado < MIN), ["esperado", "razon_obs_esp"]] = np.nan
pub.to_csv(os.path.join(TAB, "g09_encuadre_nota_nulo.csv"), index=False)
print(EN[EN.p < 0.05].to_string())

# ------------------------------------------------------------------ departamento por familia: prensa frente a Indepaz
dep = V.groupby("dp")
DI = np.array([[int((V[V.dp == d][f"I_{f}_2022"]).any()) for f in FAMS] for d in sorted(V.dp.unique())])
M = pd.read_csv(os.path.join(AQUI, "LOCAL", "municipios_presencia.csv"))
DI_full = np.array([[int(M[(M.cod_dpto == d)][f"I_{f}_2022"].any()) for f in FAMS] for d in sorted(V.dp.unique())])
comp = {}
for version in [v for v in VERSIONES if v != "indepaz"]:
    G = capa(version)
    DP = np.array([[int(G[(V.dp == d).values, k].any()) for k in range(4)] for d in sorted(V.dp.unique())])
    inter = (DP & DI_full).sum(); uni = (DP | DI_full).sum(); jac = inter / uni
    rr = np.random.default_rng(SEMILLA + 11); Dn = DP.copy(); jn = []
    for _ in range(R_NULO):
        curveball_filas(Dn, 60, rr)
        jn.append((Dn & DI_full).sum() / (Dn | DI_full).sum())
    jn = np.array(jn)
    comp[version] = dict(aristas_prensa=int(DP.sum()), aristas_indepaz=int(DI_full.sum()), comunes=int(inter), jaccard=round(float(jac), 3),
                         jaccard_nulo_media=round(float(jn.mean()), 3), jaccard_nulo_ic95=[round(float(np.quantile(jn, .025)), 3), round(float(np.quantile(jn, .975)), 3)],
                         p=round(float((1 + (jn >= jac).sum()) / (1 + R_NULO)), 4))
    print("departamento por familia,", version, comp[version])
resumen["departamento_por_familia_prensa_frente_a_indepaz"] = comp
json.dump(resumen, open(os.path.join(TAB, "g09_resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("listo")
