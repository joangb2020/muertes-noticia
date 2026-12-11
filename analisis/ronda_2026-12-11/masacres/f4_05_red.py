# f4_05_red.py: red bipartita masacres por medios (piloto) y la misma ficha para la red de líderes y firmantes del núcleo.
# Sin red. Lee la lectura del piloto (lectura_LOCAL.csv, candidatas, cobertura) y la base canónica en solo lectura
# (02_datos\base_v12_ampliada: celdas_v10.csv y victimas_v10.csv, núcleo 2024-2025, once medios).
# Estadísticos, iguales para las tres redes (masacres; víctimas; hechos de la lista):
#   densidad = unos / celdas observadas; nodos sin nota (sin ningún 1) y sin nota con todas sus celdas observadas;
#   grado medio y su desviación; NODF (Almeida-Neto et al. 2008, como en entrega_v13) y asortatividad de grado de la red
#   bipartita (correlación de Pearson entre el grado del hecho y el del medio a lo largo de las aristas), cada uno contra el
#   nulo de grados fijos que respeta las celdas sin observar: curveball por año (3 000 de calentamiento, una matriz cada 30,
#   1 000 réplicas, semilla 20261211), como en la red principal.
# Escribe celdas_masacres.csv (sin URL ni lugar: id interno, medio, estado), red_ficha_comparada.csv, red_medios_comparada.csv.
import sys, pathlib, math
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(AQUI))
import f4_celdas as FC

ONCE = sorted(["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"])
B, QUEMA, ENTRE, SEMILLA = 1000, 3000, 30, 20261211


def nodf(X):
    X = X[:, X.sum(axis=0) > 0].astype(float)
    def lado(A):
        d = A.sum(axis=1); ov = A @ A.T
        usa = (d[:, None] > d[None, :]) & (d[None, :] > 0)
        return 100 * (ov / np.maximum(d[None, :], 1))[usa].sum(), len(d) * (len(d) - 1) / 2
    sf, nf = lado(X); sc, nc = lado(X.T)
    return (sf + sc) / (nf + nc)


def asort(X):
    """Asortatividad de grado bipartita: correlación entre grado de fila (medio) y de columna (hecho) sobre las aristas."""
    i, j = np.nonzero(X)
    a, b = X.sum(axis=1)[i], X.sum(axis=0)[j]
    if a.std() == 0 or b.std() == 0: return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def curveball(y, Bn, rng):
    O = y != -1; X = (y == 1).astype(np.int8); m = X.shape[0]; reps = []
    for t in range(QUEMA + Bn * ENTRE):
        a, b = rng.choice(m, 2, replace=False)
        sa = np.nonzero((X[a] == 1) & (X[b] == 0) & O[b])[0]
        sb = np.nonzero((X[b] == 1) & (X[a] == 0) & O[a])[0]
        if len(sa) and len(sb):
            P = np.concatenate([sa, sb]); rng.shuffle(P)
            X[a, P] = 0; X[b, P] = 0; X[a, P[:len(sa)]] = 1; X[b, P[len(sa):]] = 1
        if t >= QUEMA and (t - QUEMA + 1) % ENTRE == 0: reps.append(X.copy())
    return reps


def p_mc(sim, obs):
    sim = np.asarray(sim, float); n = len(sim)
    return min(1.0, 2 * min((1 + (sim >= obs).sum()) / (n + 1), (1 + (sim <= obs).sum()) / (n + 1)))


def ficha(nombre, Y, rng):
    """Y: {anio: matriz medios x nodos con 1, 0, -1 (sin observar)}."""
    Yc = np.concatenate([Y[a] for a in sorted(Y)], axis=1)
    X = (Yc == 1).astype(int); O = Yc != -1
    g = X.sum(axis=0)
    sin = int((g == 0).sum()); sin_obs = int(((g == 0) & O.all(axis=0)).sum())
    reps = [curveball(Y[a], B, rng) for a in sorted(Y)]
    nod = [nodf(np.concatenate([r[k] for r in reps], axis=1)) for k in range(B)]
    asr = [asort(np.concatenate([r[k] for r in reps], axis=1)) for k in range(B)]
    no, ao = nodf(X), asort(X)
    return {"red": nombre, "nodos": X.shape[1], "celdas": X.size, "celdas_observadas": int(O.sum()), "unos": int(X.sum()),
            "densidad": X.sum() / O.sum(), "sin_nota": sin, "pct_sin_nota": 100 * sin / X.shape[1], "sin_nota_todo_observado": sin_obs,
            "grado_medio": g.mean(), "grado_de": g.std(ddof=1), "grado_mediana": float(np.median(g)), "con_6_o_mas": int((g >= 6).sum()),
            "nodf_obs": no, "nodf_nulo": float(np.mean(nod)), "nodf_ic_lo": float(np.percentile(nod, 2.5)), "nodf_ic_hi": float(np.percentile(nod, 97.5)),
            "nodf_p": p_mc(nod, no), "asort_obs": ao, "asort_nulo": float(np.nanmean(asr)), "asort_ic_lo": float(np.nanpercentile(asr, 2.5)),
            "asort_ic_hi": float(np.nanpercentile(asr, 97.5)), "asort_p": p_mc(asr, ao)}, X, O


def main():
    rng = np.random.default_rng(SEMILLA)
    E = pd.read_csv(AQUI / "candidatas_LOCAL.csv", keep_default_na=False)
    Lc = pd.read_csv(AQUI / "lectura_LOCAL.csv", keep_default_na=False)
    CO = pd.read_csv(AQUI / "cobertura_celdas.csv")
    S = FC.estados(CO, Lc, E)
    S.to_csv(AQUI / "celdas_masacres.csv", index=False)
    print("estados de las celdas de masacres:\n", S.estado.value_counts().to_string())
    # matrices
    Ym = {}
    for a, s in S.groupby("anio"):
        ids = sorted(s.id_masacre.unique())
        y = np.full((11, len(ids)), -9, np.int8)
        for r in s.itertuples():
            y[ONCE.index(r.medio), ids.index(r.id_masacre)] = -1 if pd.isna(r.y) else int(r.y)
        assert (y != -9).all(); Ym[a] = y
    C = pd.read_csv(MN / "02_datos/base_v12_ampliada/celdas_v10.csv", dtype=str)
    V = pd.read_csv(MN / "02_datos/base_v12_ampliada/victimas_v10.csv", dtype=str).set_index("id_victima")
    C = C[C.anio.isin(["2024", "2025"]) & C.medio.isin(ONCE) & (C.capa == "nacional")]
    Yv, Yh = {}, {}
    for a, s in C.groupby("anio"):
        vs = sorted(s.id_victima.unique())
        y = np.full((11, len(vs)), -9, np.int8)
        for r in s.itertuples():
            y[ONCE.index(r.medio), vs.index(r.id_victima)] = 1 if r.codigo_celda == "1" else (-1 if r.codigo_celda.startswith("NA") else 0)
        assert (y != -9).all(); Yv[int(a)] = y
        hs = [V.loc[v, "id_hecho"] for v in vs]; uh = sorted(set(hs)); hi = np.array([uh.index(h) for h in hs])
        yh = np.zeros((11, len(uh)), np.int8)
        for k in range(len(uh)):
            z = y[:, hi == k]
            yh[:, k] = np.where((z == 1).any(axis=1), 1, np.where((z == -1).all(axis=1), -1, 0))
        Yh[int(a)] = yh
    filas, Xs, Os = [], {}, {}
    for nombre, Y in (("Masacres (piloto)", Ym), ("Líderes y firmantes, víctima como nodo", Yv), ("Líderes y firmantes, hecho como nodo", Yh)):
        f, X, O = ficha(nombre, Y, rng); filas.append(f); Xs[nombre] = X; Os[nombre] = O
        print(nombre, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items() if k != "red"}, flush=True)
    F = pd.DataFrame(filas)
    F.to_csv(AQUI / "red_ficha_comparada.csv", index=False)
    # por medio: proporción de nodos observados con nota en cada red
    md = []
    for nombre in Xs:
        X, O = Xs[nombre], Os[nombre]
        for i, m in enumerate(ONCE):
            md.append({"red": nombre, "medio": m, "observados": int(O[i].sum()), "con_nota": int(X[i].sum()), "pct": 100 * X[i].sum() / max(O[i].sum(), 1)})
    MD = pd.DataFrame(md)
    MD.to_csv(AQUI / "red_medios_comparada.csv", index=False)
    w = MD.pivot(index="medio", columns="red", values="pct")
    print("\nporcentaje de nodos observados con nota, por medio:\n", w.round(1).to_string())
    from scipy.stats import spearmanr
    rho = spearmanr(w["Masacres (piloto)"], w["Líderes y firmantes, hecho como nodo"])
    print("Spearman entre redes (orden de los medios por proporción con nota, masacres frente a hechos):", round(rho.statistic, 3), "p", round(rho.pvalue, 4))
    pd.DataFrame([{"spearman_medios_masacres_vs_hechos": rho.statistic, "p": rho.pvalue}]).to_csv(AQUI / "red_spearman_medios.csv", index=False)


if __name__ == "__main__":
    main()
