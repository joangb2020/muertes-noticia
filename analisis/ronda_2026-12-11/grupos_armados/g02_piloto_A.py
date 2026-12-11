# g02_piloto_A.py: la red territorio por grupo armado que arma la propia prensa.
# Fuente: las 1 142 notas del nucleo con cuerpo (cargar_notas de exposicion_2026-12/texto_nuevo), texto normalizado sin
# las palabras que nombran el rol (tok_mr, asi "FARC" como pasado del firmante no cuenta). Cada nota se une a sus
# victimas (victimas_pos) y cada victima a su departamento y su region (base v12 ampliada, solo lectura).
# Es "a quien nombra la prensa en las notas de las victimas de cada territorio", NO presencia ni autoria.
# Salidas agregadas (casillas de 1 a 4 como "<5") y un archivo LOCAL por victima para el piloto B.
# Uso: python -I -X utf8 g02_piloto_A.py
import os, sys, re, json, collections, itertools
import numpy as np
import pandas as pd
import networkx as nx
from networkx.algorithms import community as nxc

MN = r"<raiz_de_trabajo>"
AQUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(AQUI, "LOCAL"), exist_ok=True)
sys.path.insert(0, os.path.join(MN, "exposicion_2026-12", "texto_nuevo"))
from comun_texto import cargar_notas, NOMBRE_MEDIO  # noqa: E402

SEMILLA = 20261211
MIN = 5

# ------------------------------------------------------------------ diccionario de grupos (sobre texto normalizado)
GRUPOS = [
    ("Clan del Golfo", r"clan del golfo|\bagc\b|\begc\b|gaitanistas?\b|ejercito gaitanista|\burabenos\b"),
    ("ELN", r"\beln\b|ejercito de liberacion nacional"),
    ("EMC", r"estado mayor central|\bemc\b|\bmordisco\b|carlos patino|dagoberto ramos|jaime martinez"),
    ("EMBF", r"estado mayor de bloques|\bembf\b|\bcalarca\b"),
    ("Segunda Marquetalia y CNEB", r"segunda marquetalia|coordinadora nacional ejercito bolivariano|\bcneb\b|comandos de (la )?frontera"),
    ("ACSN", r"conquistador[ea]s de la sierra|\bacsn\b|autodefensas conquistadoras|pachenca"),
    ("Pepes y Costeños", r"\blos pepes\b|\b(banda|grupo|estructura|clan|bandas) (de )?los costenos\b|los costenos y los pepes"),
    ("Shottas y Espartanos", r"\bshottas\b|\bespartanos\b"),
    ("Tren de Aragua", r"tren de aragua"),
    ("EPL o Pelusos", r"\bepl\b|\bpelusos\b"),
    ("Los Caparros", r"\bcaparros\b"),
    ("Disidencias sin especificar", r"\bdisiden(cia|cias|te|tes)\b"),
    ("Paramilitares (genérico)", r"\bparamilitar(es|ismo)?\b"),
]
ESPECIFICAS_FARC = {"EMC", "EMBF", "Segunda Marquetalia y CNEB"}
GENERICOS = {"Disidencias sin especificar", "Paramilitares (genérico)"}
RX = [(g, re.compile(p)) for g, p in GRUPOS]
ATRIB = re.compile(r"atribu|responsabiliz|responsables? (seria|serian|del|de este|de la muerte|del crimen|del asesinato|del hecho)|"
                   r"autor(es|ia)|presunt|al parecer|habria(n)? sido|a manos de|senal(a|an|o|aron|ado|ados) (a|como)|sindica|"
                   r"detras de(l)?|integrantes de(l)?|miembros de(l)?|hombres de(l)?|pertenecientes a|"
                   r"cometido por|perpetrado por|ordenad[oa]|hipotesis")
VENTANA = 90


def grupos_de(s):
    """{grupo: con_senal_de_atribucion} para un texto normalizado."""
    out = {}
    for g, rx in RX:
        ms = list(rx.finditer(s))
        if ms:
            out[g] = any(ATRIB.search(s[max(0, m.start() - VENTANA): m.end() + VENTANA]) for m in ms)
    if "Disidencias sin especificar" in out and ESPECIFICAS_FARC & set(out):
        out.pop("Disidencias sin especificar")      # ya se sabe cual disidencia
    return out


def casilla(k):
    return "<5" if 0 < k < MIN else int(k)


# ------------------------------------------------------------------ datos
U = cargar_notas()
V = pd.read_csv(os.path.join(MN, "02_datos", "base_v12_ampliada", "victimas_v10.csv"))
V = V[V.anio.isin([2024, 2025])].copy()
assert len(V) == 418
V["dpto"] = V.divipola_dpto.map(V.groupby("divipola_dpto").departamento.agg(lambda s: s.str.strip().mode().iloc[0]))
U["g"] = [grupos_de(s) for s in U.tok_mr]
filas = []
for _, r in U.iterrows():
    for vid in str(r.victimas_pos).split(";"):
        for g, a in r.g.items():
            filas.append((r.id_nota, vid, r.medio, r.grupo, g, int(a)))
NG = pd.DataFrame(filas, columns=["id_nota", "id_victima", "medio", "grupo_hechos", "grupo_armado", "atrib"])
NG = NG[NG.id_victima.isin(V.id_victima)]
print("notas:", len(U), "| notas que nombran algun grupo del diccionario:", int((U.g.str.len() > 0).sum()),
      "| sin genericos:", int(U.g.apply(lambda d: len(set(d) - GENERICOS) > 0).sum()))

# victima por grupo (nombrado en al menos una nota de la victima) y con senal de atribucion en al menos una
VG = NG.groupby(["id_victima", "grupo_armado"]).agg(notas=("id_nota", "nunique"), medios=("medio", "nunique"),
                                                     atrib=("atrib", "max")).reset_index()
VG = VG.merge(V[["id_victima", "id_hecho", "anio", "rol", "dpto", "region", "divipola_mpio"]], on="id_victima")
con_notas = set(NG.id_victima) | set(itertools.chain.from_iterable(str(x).split(";") for x in U.victimas_pos))
con_notas &= set(V.id_victima)
print("victimas del nucleo con al menos una nota con cuerpo:", len(con_notas))

# ------------------------------------------------------------------ tabla por grupo
tg = []
for g, _ in GRUPOS:
    x = VG[VG.grupo_armado == g]
    n_notas = NG[NG.grupo_armado == g].id_nota.nunique()
    tg.append(dict(grupo=g, generico=int(g in GENERICOS), victimas=len(x), hechos=x.id_hecho.nunique(), notas=n_notas,
                   medios=NG[NG.grupo_armado == g].medio.nunique(), departamentos=x.dpto.nunique(), regiones=x.region.nunique(),
                   victimas_con_senal=int(x.atrib.sum()), firmantes=int((x.rol == "Firmante").sum())))
TG = pd.DataFrame(tg)
TG["pct_victimas_con_nota"] = (100 * TG.victimas / len(con_notas)).round(1)
TG["pct_con_senal"] = np.where(TG.victimas > 0, (100 * TG.victimas_con_senal / TG.victimas.clip(lower=1)).round(1), np.nan)
print(TG.to_string())
pub = TG.copy()
for c in ["victimas", "hechos", "notas", "victimas_con_senal", "firmantes"]:
    pub[c] = pub[c].map(casilla)
pub.loc[TG.victimas < MIN, ["pct_victimas_con_nota", "pct_con_senal", "departamentos", "regiones"]] = np.nan
pub.loc[(TG.victimas_con_senal < MIN) | (TG.victimas - TG.victimas_con_senal < MIN), "pct_con_senal"] = np.nan
pub.loc[TG.firmantes < MIN, "firmantes"] = pub.loc[TG.firmantes < MIN, "firmantes"]
pub.to_csv(os.path.join(AQUI, "A_tabla_grupos.csv"), index=False)

# victimas con algun grupo especifico nombrado
esp = VG[~VG.grupo_armado.isin(GENERICOS)]
n_esp = esp.id_victima.nunique(); n_esp_atr = esp[esp.atrib == 1].id_victima.nunique()
n_cualq = VG.id_victima.nunique()
k_por_v = esp.groupby("id_victima").grupo_armado.nunique().reindex(sorted(con_notas), fill_value=0)
print("victimas con nota: %d | con algun grupo (incl. genericos): %d | con grupo especifico: %d | con senal: %d"
      % (len(con_notas), n_cualq, n_esp, n_esp_atr))
print("grupos especificos por victima:", k_por_v.value_counts().sort_index().to_dict())

# ------------------------------------------------------------------ red departamento por grupo (grupos especificos)
E = esp.groupby(["dpto", "grupo_armado"]).id_victima.nunique().rename("victimas").reset_index()
Ea = esp[esp.atrib == 1].groupby(["dpto", "grupo_armado"]).id_victima.nunique().rename("victimas_senal").reset_index()
E = E.merge(Ea, how="left").fillna({"victimas_senal": 0})
dptos_nucleo = V.groupby("dpto").id_victima.nunique()
B = nx.Graph()
for d in dptos_nucleo.index:
    B.add_node(("D", d), bipartite=0)
for g in sorted(esp.grupo_armado.unique()):
    B.add_node(("G", g), bipartite=1)
for _, r in E.iterrows():
    B.add_edge(("D", r.dpto), ("G", r.grupo_armado), weight=int(r.victimas))
D_nodes = [n for n in B if n[0] == "D"]; G_nodes = [n for n in B if n[0] == "G"]
deg_d = {n[1]: B.degree(n) for n in D_nodes}; deg_g = {n[1]: B.degree(n) for n in G_nodes}
print("departamentos del nucleo:", len(D_nodes), "| con algun grupo nombrado:", sum(v > 0 for v in deg_d.values()))
print("aristas:", B.number_of_edges(), "| aristas con 5 o mas victimas:", int((E.victimas >= MIN).sum()))
print("grado de los grupos (departamentos):", dict(sorted(deg_g.items(), key=lambda x: -x[1])))
print("grupos por departamento: media %.2f, mediana %.1f, max %d" % (np.mean(list(deg_d.values())),
      np.median(list(deg_d.values())), max(deg_d.values())))
dens = B.number_of_edges() / (len(D_nodes) * len(G_nodes))

# proyeccion de grupos: departamentos compartidos y Jaccard
proy = []
for a, b in itertools.combinations(sorted(deg_g), 2):
    na = set(B.neighbors(("G", a))); nb = set(B.neighbors(("G", b)))
    inter = len(na & nb); uni = len(na | nb)
    if inter:
        proy.append(dict(grupo_a=a, grupo_b=b, departamentos_compartidos=inter, jaccard=round(inter / uni, 3)))
P = pd.DataFrame(proy).sort_values("departamentos_compartidos", ascending=False)
P.to_csv(os.path.join(AQUI, "A_proyeccion_grupos.csv"), index=False)
print(P.head(12).to_string())

# comunidades (Louvain ponderado) y nulo: barajas que conservan grados (binario) en la bipartita
Bb = nx.Graph(); Bb.add_nodes_from(B.nodes(data=True)); Bb.add_edges_from(B.edges())
Bb.remove_nodes_from([n for n in list(Bb) if Bb.degree(n) == 0])


def louvain_q(G, semilla):
    com = nxc.louvain_communities(G, weight=None, seed=semilla)
    return com, nxc.modularity(G, com, weight=None)


qs = [louvain_q(Bb, SEMILLA + i) for i in range(50)]
com_obs, q_obs = max(qs, key=lambda x: x[1])
rng = np.random.default_rng(SEMILLA)
filas_d = sorted(n for n in Bb if n[0] == "D"); cols_g = sorted(n for n in Bb if n[0] == "G")
M = np.array([[1 if Bb.has_edge(d, g) else 0 for g in cols_g] for d in filas_d])


def curveball(M, pasos, rng):
    filas = [set(np.flatnonzero(r)) for r in M]
    for _ in range(pasos):
        i, j = rng.choice(len(filas), 2, replace=False)
        a, b = filas[i], filas[j]
        sa, sb = a - b, b - a
        if not sa and not sb:
            continue
        pool = list(sa | sb); rng.shuffle(pool)
        na_ = len(sa)
        filas[i] = (a & b) | set(pool[:na_]); filas[j] = (a & b) | set(pool[na_:])
    out = np.zeros_like(M)
    for i, f in enumerate(filas):
        out[i, list(f)] = 1
    return out


qnull = []
Mc = M.copy()
for k in range(300):
    Mc = curveball(Mc, 200, rng)
    G0 = nx.Graph(); G0.add_nodes_from(filas_d + cols_g)
    G0.add_edges_from((filas_d[i], cols_g[j]) for i, j in zip(*np.nonzero(Mc)))
    G0.remove_nodes_from([n for n in list(G0) if G0.degree(n) == 0])
    qnull.append(max(louvain_q(G0, SEMILLA + 1000 + k + 7 * s)[1] for s in range(3)))
qnull = np.array(qnull)
p_q = float((1 + (qnull >= q_obs).sum()) / (1 + len(qnull)))
print("modularidad Louvain observada %.3f | nulo de grados (300 barajas) media %.3f [%.3f, %.3f] | p = %.3f"
      % (q_obs, qnull.mean(), np.quantile(qnull, .025), np.quantile(qnull, .975), p_q))
comunidades = []
for c in sorted(com_obs, key=len, reverse=True):
    comunidades.append(dict(grupos=sorted(n[1] for n in c if n[0] == "G"), departamentos=sorted(n[1] for n in c if n[0] == "D")))
    print("  comunidad:", comunidades[-1]["grupos"], "|", len(comunidades[-1]["departamentos"]), "departamentos")

# tabla departamento por grupo (casillas <5) y region por grupo
T = E.pivot(index="dpto", columns="grupo_armado", values="victimas").reindex(dptos_nucleo.index).fillna(0).astype(int)
T.insert(0, "victimas_nucleo", dptos_nucleo)
T.insert(1, "victimas_con_grupo_nombrado", esp.groupby("dpto").id_victima.nunique().reindex(T.index).fillna(0).astype(int))
T.map(casilla).to_csv(os.path.join(AQUI, "A_departamento_por_grupo.csv"))
R = esp.groupby(["region", "grupo_armado"]).id_victima.nunique().unstack(fill_value=0)
R.insert(0, "victimas_nucleo", V.groupby("region").id_victima.nunique())
R.map(casilla).to_csv(os.path.join(AQUI, "A_region_por_grupo.csv"))
print(R.to_string())

# medios por grupo: notas de cada medio que nombran cada grupo especifico
U["esp"] = U.g.apply(lambda d: sorted(set(d) - GENERICOS))
MG = collections.Counter((m, g) for m, gs in zip(U.medio, U.esp) for g in gs)
MGt = pd.DataFrame([dict(medio=NOMBRE_MEDIO[m], grupo=g, notas=k) for (m, g), k in MG.items()])
MGt = MGt.pivot(index="medio", columns="grupo", values="notas").fillna(0).astype(int)
MGt.insert(0, "notas_del_medio", U.groupby("medio").size().rename(index=NOMBRE_MEDIO).reindex(MGt.index))
MGt.insert(1, "notas_con_grupo_especifico", U[U.esp.str.len() > 0].groupby("medio").size().rename(index=NOMBRE_MEDIO).reindex(MGt.index).fillna(0).astype(int))
MGt.map(casilla).to_csv(os.path.join(AQUI, "A_medios_por_grupo.csv"))
print(MGt.to_string())

# LOCAL por victima: grupos nombrados (para el piloto B)
lv = esp.groupby("id_victima").apply(lambda x: ";".join(sorted(x.grupo_armado)), include_groups=False).rename("grupos_prensa")
la = esp[esp.atrib == 1].groupby("id_victima").apply(lambda x: ";".join(sorted(x.grupo_armado)), include_groups=False).rename("grupos_prensa_senal")
gen = VG[VG.grupo_armado.isin(GENERICOS)].groupby("id_victima").apply(lambda x: ";".join(sorted(x.grupo_armado)), include_groups=False).rename("genericos_prensa")
L = V[["id_victima", "id_hecho", "anio", "rol", "dpto", "region", "divipola_mpio"]].set_index("id_victima")
L["con_nota_con_cuerpo"] = L.index.isin(con_notas).astype(int)
L = L.join(lv).join(la).join(gen).reset_index()
L.to_csv(os.path.join(AQUI, "LOCAL", "victimas_grupos_prensa_LOCAL.csv"), index=False)

json.dump(dict(
    descripcion="Piloto A: departamento por grupo armado nombrado en las notas del nucleo (a quien nombra la prensa, no presencia).",
    notas=len(U), notas_con_algun_grupo=int((U.g.str.len() > 0).sum()),
    notas_con_grupo_especifico=int((U.esp.str.len() > 0).sum()),
    victimas_nucleo=418, victimas_con_nota_con_cuerpo=len(con_notas), victimas_con_grupo_especifico=n_esp,
    victimas_con_grupo_especifico_y_senal=n_esp_atr, victimas_con_algun_grupo_incl_genericos=n_cualq,
    grupos_especificos_por_victima={str(k): casilla(v) for k, v in k_por_v.value_counts().sort_index().items()},
    red=dict(departamentos=len(D_nodes), departamentos_con_grupo=sum(v > 0 for v in deg_d.values()), grupos=len(G_nodes),
             aristas=B.number_of_edges(), aristas_5_o_mas=int((E.victimas >= MIN).sum()), densidad=round(dens, 3),
             grado_grupos=deg_g, grupos_por_departamento_media=round(float(np.mean(list(deg_d.values()))), 2),
             grupos_por_departamento_max=int(max(deg_d.values())),
             modularidad_louvain=round(q_obs, 3), modularidad_nulo_media=round(float(qnull.mean()), 3),
             modularidad_nulo_ic95=[round(float(np.quantile(qnull, .025)), 3), round(float(np.quantile(qnull, .975)), 3)],
             p_modularidad=round(p_q, 3), comunidades=comunidades)),
    open(os.path.join(AQUI, "A_red.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("listo")
