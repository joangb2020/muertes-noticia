# v4_02_red_palabras.py (12 de diciembre de 2026)
# 1) Vocabulario del conflicto, definición A (la publicada): uso de la comunidad «Conflicto armado y grupos» de la red de
#    palabras de exposicion_2026-12/texto_nuevo/red_terminos.py por notas de firmantes y de líderes, con intervalos por
#    remuestreo de grupos de hechos (2 000 réplicas).
# 2) Nulo completo de la red de palabras: matrices nota por término con los dos márgenes fijos (curveball), y en CADA
#    réplica se repiten la coocurrencia, el filtro hipergeométrico con Bonferroni, la proyección con pesos, Leiden,
#    la modularidad, la transitividad y el soporte de triángulos. Variante de igual densidad: en cada réplica se toman
#    los 828 pares más significativos (misma cantidad de aristas que la red observada).
# Corre con el Python del entorno venv_texto_ml (tiene igraph y leidenalg), como red_terminos.py:
#   set PYTHONNOUSERSITE=1 & <entorno_de_texto>/python -I -X utf8 v4_02_red_palabras.py [B]
# Solo agregados. Lee la tabla de notas de la caché local (no escribe texto de notas).
import os, sys, re, json, time, itertools, collections, pathlib
import numpy as np, pandas as pd
TX = "<raiz_de_trabajo>/exposicion_2026-12/texto_nuevo"
sys.path.insert(0, TX)
from comun_texto import cargar_notas, palabras_vacias, Vocabulario, SEMILLA
from scipy.stats import hypergeom
import igraph as ig, leidenalg as la
OUT = pathlib.Path(__file__).resolve().parent.parent / "tablas"
B_NULO = int(sys.argv[1]) if len(sys.argv) > 1 else 200
t0 = time.time()

# ---- bloque copiado de red_terminos.py (términos y matriz M), sin cambios
src = open(TX + "/red_terminos.py", encoding="utf-8").read()
ini = src.index("N_TERM, DF_MIN"); fin = src.index("dfv = M.sum(0).astype(int)")
exec(src[ini:fin])
B_NULO = int(sys.argv[1]) if len(sys.argv) > 1 else 500   # (el bloque copiado define B_NULO = 500; aquí manda el argumento)
dfv = M.sum(0).astype(int); n, T = M.shape
print("notas", n, "términos", T, flush=True)
PARES = np.array(list(itertools.combinations(range(T), 2)))
NP = len(PARES)


def espina(X, alfa=0.01, top=None):
    """Aristas como en red_terminos.py (cola superior hipergeométrica, Bonferroni al 1 %), vectorizado.
    Con top=k: los k pares con menor p entre los que coocurren más de lo esperado (variante de igual densidad)."""
    C = X.T.astype(np.int32) @ X.astype(np.int32); d = np.diag(C).astype(float)
    c = C[PARES[:, 0], PARES[:, 1]].astype(float); esp = d[PARES[:, 0]] * d[PARES[:, 1]] / X.shape[0]
    sube = c > esp
    p = np.ones(NP); p[sube] = hypergeom.sf(c[sube] - 1, X.shape[0], d[PARES[sube, 0]], d[PARES[sube, 1]])
    if top is None:
        sel = np.flatnonzero(sube & (p < alfa / NP))
    else:
        cand = np.flatnonzero(sube); sel = cand[np.lexsort((-(c[cand] / esp[cand]), p[cand]))][:top]
    w = np.log2(c[sel] / esp[sel])
    return PARES[sel], w, C


def medidas(X, aristas, w, C, semillas=10):
    g = ig.Graph(n=T, edges=[tuple(a) for a in aristas]); g.es["weight"] = list(w)
    best_q, best_m = -1, None
    for s in range(semillas):
        part = la.find_partition(g, la.ModularityVertexPartition, weights="weight", seed=SEMILLA + s)
        q = g.modularity(part.membership, weights="weight")
        if q > best_q:
            best_q, best_m = q, part.membership
    tam = collections.Counter(best_m[v] for v in range(T) if g.degree(v) > 0)
    trans = g.transitivity_undirected() if g.ecount() else float("nan")
    # soporte de triángulos: de las notas del par más débil de cada triángulo, fracción que contiene la tercera palabra
    tri = [t for t in g.cliques(3, 3)]
    if tri:
        tr = np.array(tri); Xi = X.astype(np.int32)
        t3 = (Xi[:, tr[:, 0]] * Xi[:, tr[:, 1]] * Xi[:, tr[:, 2]]).sum(0)
        mp = np.minimum(np.minimum(C[tr[:, 0], tr[:, 1]], C[tr[:, 0], tr[:, 2]]), C[tr[:, 1], tr[:, 2]])
        sop = float(np.median(t3 / np.maximum(mp, 1)))
    else:
        sop = float("nan")
    return dict(aristas=int(g.ecount()), terminos_con_arista=int(sum(1 for v in range(T) if g.degree(v) > 0)),
                comunidades=len(tam), comunidades_4_o_mas=sum(1 for k in tam.values() if k >= 4),
                modularidad=float(best_q), transitividad=float(trans), triangulos=len(tri), soporte_triangulos=sop), best_m, g


ar_o, w_o, C_o = espina(M)
obs, memb, g_o = medidas(M, ar_o, w_o, C_o, semillas=100)
print("observada", obs, flush=True)

# ---------------------------------------------------------------- 1. vocabulario del conflicto, definición A
ii0 = [i for i in range(T) if memb[i] == memb[idx["disidencias"]]]
rolv = np.asarray(U.rol, dtype=object)
grupo = pd.factorize(U.grupo)[0]; G = grupo.max() + 1
ind = np.zeros((G, n)); ind[grupo, np.arange(n)] = 1
rb = np.random.default_rng(SEMILLA + 7)
Wm = rb.multinomial(G, np.ones(G) / G, size=2000)


def uso_por_rol(ii):
    uso = M[:, ii].mean(1)
    r = dict(n_terminos=len(ii), terminos=[terminos[i] for i in ii]); bo = {}
    for k, et in (("firmante", "Firmante"), ("lider", "Líder")):
        m = rolv == et
        bo[k] = (Wm @ (ind @ (uso * m))) / (Wm @ (ind @ m.astype(float)))
        r[k] = dict(notas=int(m.sum()), uso=float(uso[m].mean()), ic95=[float(np.quantile(bo[k], q)) for q in (.025, .975)])
    r["diferencia"] = dict(valor=r["firmante"]["uso"] - r["lider"]["uso"], ic95=[float(np.quantile(bo["firmante"] - bo["lider"], q)) for q in (.025, .975)])
    r["razon"] = dict(valor=r["firmante"]["uso"] / r["lider"]["uso"], ic95=[float(np.quantile(bo["firmante"] / bo["lider"], q)) for q in (.025, .975)])
    alguna = (M[:, ii].sum(1) > 0).astype(float)
    for k, et in (("firmante", "Firmante"), ("lider", "Líder")):
        m = rolv == et; b2 = (Wm @ (ind @ (alguna * m))) / (Wm @ (ind @ m.astype(float)))
        r[k]["notas_con_alguno"] = float(alguna[m].mean()); r[k]["notas_con_alguno_ic95"] = [float(np.quantile(b2, q)) for q in (.025, .975)]
    r["grupos_de_hechos"] = int(G)
    return r


ROL_TERM = {"firmante_de_paz"}                       # nombra el rol de la víctima
TRAY_TERM = {"firmante_de_paz", "farc", "proceso"}   # rol y trayectoria (FARC, proceso de paz)
res_A = dict(publicada=uso_por_rol(ii0),
             sin_palabra_de_rol=uso_por_rol([i for i in ii0 if terminos[i] not in ROL_TERM]),
             sin_rol_ni_trayectoria=uso_por_rol([i for i in ii0 if terminos[i] not in TRAY_TERM]))
print("A", json.dumps(res_A, ensure_ascii=False), flush=True)
if B_NULO == 0:
    json.dump(dict(observada=obs, vocabulario_A=res_A), open(OUT / "vocabulario_A_v4.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(0)


# ---------------------------------------------------------------- 2. nulo completo con márgenes fijos
def curveball(filas, pasos, rng):
    m = len(filas)
    for _ in range(pasos):
        a, b = rng.integers(m), rng.integers(m)
        if a == b:
            continue
        A_, B_ = filas[a], filas[b]
        sa = A_ - B_; sb = B_ - A_
        if not sa or not sb:
            continue
        P = list(sa | sb); rng.shuffle(P); k = len(sa)
        com = A_ & B_
        filas[a] = com | set(P[:k]); filas[b] = com | set(P[k:])
    return filas


def matriz(filas):
    Y = np.zeros((n, T), dtype=np.int8)
    for i, f in enumerate(filas):
        if f:
            Y[i, list(f)] = 1
    return Y


rng = np.random.default_rng(20261212)
filas = [set(np.flatnonzero(r)) for r in M]
curveball(filas, 30 * n, rng)                     # calentamiento: unos 34 000 intercambios
nul, nul_d = [], []
obs_d, _, _ = medidas(M, *espina(M, top=len(ar_o))[:2], C_o, semillas=10)
for b in range(B_NULO):
    curveball(filas, 5 * n, rng)                  # unos 5 700 intercambios entre réplicas
    Y = matriz(filas)
    assert (Y.sum(0) == dfv).all() and (Y.sum(1) == M.sum(1)).all()
    a1, w1, C1 = espina(Y)
    nul.append(medidas(Y, a1, w1, C1, semillas=10)[0])
    a2, w2, _ = espina(Y, top=len(ar_o))
    nul_d.append(medidas(Y, a2, w2, C1, semillas=10)[0])
    if (b + 1) % 20 == 0:
        print(b + 1, "réplicas", round(time.time() - t0), "s;", nul[-1], flush=True)
N1 = pd.DataFrame(nul); N2 = pd.DataFrame(nul_d)
N1.to_csv(OUT / "red_palabras_nulo_completo.csv", index=False); N2.to_csv(OUT / "red_palabras_nulo_igual_densidad.csv", index=False)


def resumen(D, o):
    r = {}
    for c in ["aristas", "terminos_con_arista", "comunidades", "comunidades_4_o_mas", "modularidad", "transitividad", "triangulos", "soporte_triangulos"]:
        s = D[c].astype(float).dropna().values
        if len(s) == 0:
            r[c] = dict(observado=o[c], nulo="sin valores"); continue
        ge = (1 + (s >= o[c]).sum()) / (len(s) + 1)
        r[c] = dict(observado=o[c], nulo_media=float(s.mean()), nulo_p2_5=float(np.quantile(s, .025)), nulo_p97_5=float(np.quantile(s, .975)),
                    nulo_max=float(s.max()), p_superior=float(ge), replicas_validas=int(len(s)))
    return r


R = dict(B=B_NULO, observada=obs, nulo_completo=resumen(N1, obs), observada_igual_densidad=obs_d,
         nulo_igual_densidad=resumen(N2, obs_d), vocabulario_A=res_A, segundos=round(time.time() - t0))
json.dump(R, open(OUT / "red_palabras_v4.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in R.items() if k != "vocabulario_A"}, ensure_ascii=False, indent=1))
print("listo en", round(time.time() - t0), "s")
