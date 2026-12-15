# g09c: red medio por familia con el nulo principal estratificado por departamento.
# Capa medio-victima: curveball con celdas sin observar fijas (regla c04_paso, como g09). Capa victima-familia: curveball
# que intercambia familias SOLO entre victimas del mismo departamento (conserva familias por victima y victimas por familia
# dentro de cada departamento). Tres familias (Clan del Golfo, Disidencias, ELN): "otros narcoparamilitares" queda fuera,
# como en la comparacion de medidas. 33 casillas; Benjamini y Hochberg sobre las 33.
# 10 000 redes por corrida y tres semillas; una casilla se informa como estable si tiene q < 0,10 en las tres. Error de
# Monte Carlo de cada p: sqrt(p (1 - p) / R). Como contraste, el nulo nacional de g09 (intercambio entre todas las
# victimas) con las mismas tres familias, 10 000 redes, una semilla. La version "nombra" (secundaria) usa una sola semilla.
# Ademas: nulo de encuadre a nivel de nota (permuta medios entre las notas de cada victima), 10 000 permutaciones.
# Salidas publicas (casillas de 1 a 4 y medios con menos de cinco victimas enmascarados): tablas\g09c_medio_familia.csv,
# tablas\g09c_encuadre.csv, tablas\g09c_resumen.json. Completas: LOCAL\g09c_medio_familia_LOCAL.csv.
import os, sys, json, time
import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(AQUI, "g09_red_tres_modos.py"), encoding="utf-8").read()
src = src.split("rng = np.random.default_rng(SEMILLA)")[0]       # solo datos, capas y funciones de g09
ns = {"__file__": os.path.join(AQUI, "g09_red_tres_modos.py"), "__name__": "g09_piezas"}
exec(compile(src, "g09_piezas", "exec"), ns)
X, O, V, capa, paso_mv, curveball_filas, bh, MEDIOS11, NOMBRE_MEDIO, UN, vi = (ns[k] for k in
    ["X", "O", "V", "capa", "paso_mv", "curveball_filas", "bh", "MEDIOS11", "NOMBRE_MEDIO", "UN", "vi"])
TAB = os.path.join(AQUI, "tablas")
FAM3 = ["Clan del Golfo", "Disidencias", "ELN"]
R = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
PASOS_MV, PASOS_VG = 300, 600
SEMILLAS = [20261211, 20261212, 20261213]
MIN = 5
dp = V.dp.values
estratos = [np.flatnonzero(dp == d) for d in np.unique(dp)]
estratos = [e for e in estratos if len(e) > 1]


def cb_estr(G, pasos, rng):
    for _ in range(pasos):
        e = estratos[rng.integers(len(estratos))]
        i, j = rng.choice(e, 2, replace=False); a, b = G[i], G[j]
        sa = np.flatnonzero((a == 1) & (b == 0)); sb = np.flatnonzero((b == 1) & (a == 0))
        if len(sa) == 0 and len(sb) == 0:
            continue
        P = np.r_[sa, sb]; rng.shuffle(P); G[i, P] = 0; G[j, P] = 0; G[i, P[:len(sa)]] = 1; G[j, P[len(sa):]] = 1


def corrida(G, semilla, estratificado):
    rng = np.random.default_rng(semilla)
    Xn = X.copy(); Gn = G.copy()
    for _ in range(5000):
        paso_mv(Xn, O, rng)
    (cb_estr if estratificado else curveball_filas)(Gn, 20000, rng)
    sims = np.zeros((R,) + (X.shape[0], G.shape[1]))
    for r in range(R):
        for _ in range(PASOS_MV):
            paso_mv(Xn, O, rng)
        (cb_estr if estratificado else curveball_filas)(Gn, PASOS_VG, rng)
        sims[r] = Xn.astype(int) @ Gn.astype(int)
    if estratificado:
        for d in np.unique(dp):
            assert (Gn[dp == d].sum(0) == G[dp == d].sum(0)).all()
    Cobs = X.astype(int) @ G.astype(int)
    esp = sims.mean(0)
    pge = (1 + (sims >= Cobs).sum(0)) / (1 + R); ple = (1 + (sims <= Cobs).sum(0)) / (1 + R)
    p = np.minimum(1, 2 * np.minimum(pge, ple))
    return Cobs, esp, p, bh(p.ravel()).reshape(p.shape)


t0 = time.time()
filas, resumen = [], {}
for version in ["indepaz", "nombra", "atribuye"]:
    G4 = capa(version)
    G = G4[:, :3].copy()                                   # FAMS de g09: el orden empieza por las tres familias
    assert ns["FAMS"][:3] == FAM3
    res = {}
    sem = SEMILLAS if version != "nombra" else SEMILLAS[:1]      # "nombra" es secundaria: una semilla
    for k, s in enumerate(sem):
        res[f"departamento_s{k + 1}"] = corrida(G, s, True)
        print(version, "estratificado semilla", k + 1, round(time.time() - t0), "s", flush=True)
    res["nacional_s1"] = corrida(G, SEMILLAS[0] + 100, False)
    print(version, "nacional", round(time.time() - t0), "s", flush=True)
    Cobs = res["departamento_s1"][0]
    estables = []
    for i, m in enumerate(MEDIOS11):
        for j, f in enumerate(FAM3):
            fila = dict(version=version, medio=NOMBRE_MEDIO[m], familia=f, victimas_del_medio=int(X[i].sum()),
                        victimas_familia=int(G[:, j].sum()), observado=int(Cobs[i, j]))
            for nombre, (C_, esp, p, q) in res.items():
                fila[f"esperado_{nombre}"] = round(float(esp[i, j]), 2)
                fila[f"razon_{nombre}"] = round(float(C_[i, j] / esp[i, j]), 2) if esp[i, j] > 0 else np.nan
                fila[f"p_{nombre}"] = round(float(p[i, j]), 4)
                fila[f"ee_mc_{nombre}"] = round(float(np.sqrt(p[i, j] * (1 - p[i, j]) / R)), 4)
                fila[f"q_{nombre}"] = round(float(q[i, j]), 4)
            nsem = len(sem)
            fila["estable_departamento"] = int(all(fila[f"q_departamento_s{k + 1}"] < 0.10 for k in range(nsem)))
            fila["q_departamento_max"] = max(fila[f"q_departamento_s{k + 1}"] for k in range(nsem))
            filas.append(fila)
            if fila["estable_departamento"]:
                estables.append((fila["medio"], f))
    resumen[version] = dict(victimas_con_familia=int((G.sum(1) > 0).sum()), casillas=33, redes_por_corrida=R,
                            semillas=sem, estables_departamento=estables,
                            casillas_q_menor_0_10_por_corrida={n: int((r[3] < 0.10).sum()) for n, r in res.items()})
    print(version, resumen[version], flush=True)

MG = pd.DataFrame(filas)
MG.to_csv(os.path.join(AQUI, "LOCAL", "g09c_medio_familia_LOCAL.csv"), index=False)
pub = MG.copy()
chico = MG.victimas_del_medio < MIN
cols_num = [c for c in MG.columns if c.startswith(("esperado_", "razon_", "p_", "ee_mc_", "q_"))] + ["observado", "estable_departamento", "q_departamento_max"]
pub.loc[chico, cols_num] = np.nan
pub["victimas_del_medio"] = pub.victimas_del_medio.astype(object)
pub.loc[chico, "victimas_del_medio"] = "<5"
celda = (MG.observado > 0) & (MG.observado < MIN) & ~chico
pub["observado"] = pub.observado.astype(object)
pub.loc[celda, "observado"] = "<5"
pub.loc[celda, [c for c in cols_num if c.startswith(("esperado_", "razon_"))]] = np.nan
pub.to_csv(os.path.join(TAB, "g09c_medio_familia.csv"), index=False)

# ------------------------------------------------------------------ encuadre a nivel de nota, tres familias
sys.path.insert(0, os.path.join(ns["MN"], "exposicion_2026-12", "texto_nuevo"))
from comun_texto import cargar_notas  # noqa: E402
Un = cargar_notas()[["id_nota", "medio", "victimas_pos"]]
mi = {m: i for i, m in enumerate(MEDIOS11)}
enc = []
for version in ["nombra", "atribuye"]:
    u = UN if version == "nombra" else UN[UN.codigo_final == "atribuye"]
    u = u[u.fam.isin(FAM3)]
    NG = np.zeros((len(Un), 3), dtype=int); idn = {n: i for i, n in enumerate(Un.id_nota)}
    for r in u.itertuples():
        NG[idn[r.id_nota], FAM3.index(r.fam)] = 1
    estr = Un.victimas_pos.str.split(";").str[0].values
    Mi = np.array([mi[m] for m in Un.medio])
    obs = np.zeros((11, 3)); np.add.at(obs, Mi, NG)
    grupos = [g for g in (np.flatnonzero(estr == e) for e in np.unique(estr)) if len(g) > 1]
    rr = np.random.default_rng(SEMILLAS[0] + 7); sims = np.zeros((R, 11, 3))
    for r in range(R):
        Mp = Mi.copy()
        for g in grupos:
            Mp[g] = Mp[rr.permutation(g)]
        s = np.zeros((11, 3)); np.add.at(s, Mp, NG); sims[r] = s
    esp = sims.mean(0)
    p = np.minimum(1, 2 * np.minimum((1 + (sims >= obs).sum(0)) / (1 + R), (1 + (sims <= obs).sum(0)) / (1 + R)))
    q = bh(p.ravel()).reshape(p.shape)
    for i, m in enumerate(MEDIOS11):
        for j, f in enumerate(FAM3):
            enc.append(dict(version=version, medio=NOMBRE_MEDIO[m], familia=f, notas_del_medio=int((Mi == i).sum()),
                            observado=int(obs[i, j]), esperado=round(float(esp[i, j]), 2),
                            razon=round(float(obs[i, j] / esp[i, j]), 2) if esp[i, j] > 0 else np.nan,
                            p=round(float(p[i, j]), 4), q=round(float(q[i, j]), 4)))
    resumen[version + "_encuadre"] = dict(casillas_q_menor_0_10=int((q < 0.10).sum()))
EN = pd.DataFrame(enc)
EN.to_csv(os.path.join(AQUI, "LOCAL", "g09c_encuadre_LOCAL.csv"), index=False)
pe = EN.copy()
ch = EN.notas_del_medio < MIN
pe.loc[ch, ["observado", "esperado", "razon", "p", "q"]] = np.nan
c2 = (EN.observado > 0) & (EN.observado < MIN) & ~ch
pe["observado"] = pe.observado.astype(object); pe.loc[c2, "observado"] = "<5"; pe.loc[c2, ["esperado", "razon"]] = np.nan
pe.to_csv(os.path.join(TAB, "g09c_encuadre.csv"), index=False)
json.dump(resumen, open(os.path.join(TAB, "g09c_resumen.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("listo", round(time.time() - t0), "s")
