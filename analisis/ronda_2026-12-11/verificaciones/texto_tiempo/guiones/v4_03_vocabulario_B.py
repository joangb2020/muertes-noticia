# v4_03_vocabulario_B.py (12 de diciembre de 2026)
# Vocabulario del conflicto, definición B: la del recálculo independiente (<guiones_de_texto>/
# r11_redes_texto.py): 160 unigramas más frecuentes sin palabras casi siempre en mayúscula (eso deja fuera FARC,
# ELN, Clan), espina hipergeométrica con Bonferroni al 1 %, Louvain de networkx (50 semillas). Se rehace tal cual y se añaden
# intervalos por remuestreo de hechos (2 000 réplicas). La comunidad se elige de dos maneras: (i) la que contiene
# «disidencias» (el ancla de la definición A) y (ii) la de mayor brecha entre firmantes y líderes (como la eligió ese recálculo, después
# de mirar). Solo agregados. Corre con el Python canon:
#   "python" -I -X utf8 v4_03_vocabulario_B.py
import sys, json, re, collections, itertools, pathlib
import numpy as np, pandas as pd, networkx as nx
from scipy.stats import hypergeom
GT = "<raiz_de_trabajo>/<guiones_de_texto>"
OUT = pathlib.Path(__file__).resolve().parent.parent / "tablas"
src = open(GT + "/r2_texto.py", encoding="utf-8").read()
exec(src[:src.index("def tokens")])          # T, texts, STOP, PROPER, raw_tokens (carga y nombres propios, sin cambios)
exec(src[src.index("par = {}"):src.index('T["puro"]')])   # grupos de hechos y filtro de 80 palabras, como r2_texto.py
OUT = pathlib.Path(__file__).resolve().parent.parent / "tablas"   # (r2_texto define su propio OUT)


class _r:  # el bloque de r11 usa el módulo como «r»
    pass
r = _r(); r.T, r.STOP, r.PROPER, r.raw_tokens = T, STOP, PROPER, raw_tokens
N = len(T)


def uni(nid):
    s = set()
    for p in r.raw_tokens(nid):
        for w in p:
            lw = w.lower()
            if lw in r.STOP or len(lw) < 3 or lw in r.PROPER:
                continue
            s.add(lw)
    return s


D = [uni(n) for n in T.id_nota]
df = collections.Counter(t for d in D for t in d)
rol = np.where(T.roles.str.contains(r"\|"), "Mixto", T.roles)
top = [t for t, _ in df.most_common(160)]
idx = {t: i for i, t in enumerate(top)}
X = np.zeros((N, len(top)), bool)
for i, d in enumerate(D):
    for t in d:
        if t in idx:
            X[i, idx[t]] = True
C = X.T.astype(int) @ X.astype(int); k = X.sum(0)
npairs = len(top) * (len(top) - 1) // 2; alpha = 0.01 / npairs
G = nx.Graph()
for i, j in itertools.combinations(range(len(top)), 2):
    o = C[i, j]; e = k[i] * k[j] / N
    if o > e and hypergeom.sf(o - 1, N, k[i], k[j]) < alpha:
        G.add_edge(top[i], top[j], weight=float(np.log(o / e)))
best = None
for s in range(50):
    part = nx.community.louvain_communities(G, weight="weight", seed=s)
    q = nx.community.modularity(G, part, weight="weight")
    if best is None or q > best[0]:
        best = (q, part)
q, part = best
print("nodos", G.number_of_nodes(), "aristas", G.number_of_edges(), "comunidades", len(part), "modularidad", round(q, 3))

grupo = pd.factorize(T.grupo.astype(str))[0]; Gn = grupo.max() + 1
ind = np.zeros((Gn, N)); ind[grupo, np.arange(N)] = 1
Wm = np.random.default_rng(20261212).multinomial(Gn, np.ones(Gn) / Gn, size=2000)


def uso_por_rol(cols):
    share = X[:, cols].mean(1); out = dict(n_terminos=len(cols), terminos=sorted(top[c] for c in cols)); bo = {}
    for kk, et in (("firmante", "Firmante"), ("lider", "Líder")):
        m = rol == et
        bo[kk] = (Wm @ (ind @ (share * m))) / (Wm @ (ind @ m.astype(float)))
        out[kk] = dict(notas=int(m.sum()), uso=float(share[m].mean()), ic95=[float(np.quantile(bo[kk], qq)) for qq in (.025, .975)])
    out["diferencia"] = dict(valor=out["firmante"]["uso"] - out["lider"]["uso"], ic95=[float(np.quantile(bo["firmante"] - bo["lider"], qq)) for qq in (.025, .975)])
    out["razon"] = dict(valor=out["firmante"]["uso"] / out["lider"]["uso"], ic95=[float(np.quantile(bo["firmante"] / bo["lider"], qq)) for qq in (.025, .975)])
    return out


todas = []
for c, ps in enumerate(part):
    u = uso_por_rol([idx[t] for t in ps]); u["id"] = c; todas.append(u)
    print(c, u["n_terminos"], round(100 * u["firmante"]["uso"], 1), round(100 * u["lider"]["uso"], 1))
ancla = [u for u in todas if "disidencias" in u["terminos"]]
mayor = max(todas, key=lambda u: u["diferencia"]["valor"])
R = dict(notas=N, grupos_de_hechos=int(Gn), nodos=G.number_of_nodes(), aristas=G.number_of_edges(), comunidades=len(part),
         modularidad=q, comunidad_ancla_disidencias=ancla[0] if ancla else None, comunidad_mayor_brecha=mayor,
         todas=[{kk: v for kk, v in u.items() if kk != "terminos"} for u in todas])
json.dump(R, open(OUT / "vocabulario_B_v4.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for nom, u in (("ancla", R["comunidad_ancla_disidencias"]), ("mayor brecha", mayor)):
    if u:
        print(nom, u["n_terminos"], u["terminos"], "F", round(u["firmante"]["uso"], 3), u["firmante"]["ic95"], "L", round(u["lider"]["uso"], 3),
              u["lider"]["ic95"], "dif", round(u["diferencia"]["valor"], 3), u["diferencia"]["ic95"], "razon", round(u["razon"]["valor"], 2), u["razon"]["ic95"])
