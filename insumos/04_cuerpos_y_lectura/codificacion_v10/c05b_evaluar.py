# c05b_evaluar.py: desempeno de un codificador (B, A o adjudicado) contra la referencia automatica de la v9 y contra las
# etiquetas del revisor, en una particion. Metricas: acuerdo y kappa de Cohen en cuatro categorias (1, M, 0, X); y en la
# version binaria "nota sustantiva" (1 frente a lo demas): acuerdo, kappa, sensibilidad y especificidad. Intervalos: Wilson
# para proporciones y remuestreo por notas (1 000 replicas, semilla fija) para kappa.
# Uso: python -I c05b_evaluar.py <codigos.csv> <columna> <particion|todas> <salida.json>
import sys, json
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import numpy as np, pandas as pd
from cv_comun import COD, SEMILLA

CAT = ["1", "M", "0", "X"]


def kappa(a, b, cats):
    a, b = np.asarray(a), np.asarray(b)
    if len(a) == 0:
        return np.nan
    po = np.mean(a == b)
    pe = sum(np.mean(a == c) * np.mean(b == c) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else np.nan


def wilson(k, n, z=1.96):
    if n == 0:
        return [np.nan, np.nan, np.nan]
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(p, 3), round(c - h, 3), round(c + h, 3)]


def ic_kappa(df, col_a, col_b, cats, reps=1000):
    """Remuestreo por notas: cada replica sortea notas con reposicion; cada fila pesa las veces que salio su nota."""
    rng = np.random.default_rng(SEMILLA)
    cod, idx = np.unique(df.id_nota.to_numpy(), return_inverse=True)
    a = df[col_a].to_numpy(); b = df[col_b].to_numpy()
    A = np.stack([a == c for c in cats]).astype(float); Bm = np.stack([b == c for c in cats]).astype(float); igual = (a == b).astype(float)
    ks = []
    for _ in range(reps):
        w = np.bincount(rng.integers(0, len(cod), len(cod)), minlength=len(cod))[idx].astype(float)
        W = w.sum(); po = (w * igual).sum() / W
        pe = float(((A @ w) / W * (Bm @ w) / W).sum())
        ks.append((po - pe) / (1 - pe) if pe < 1 else np.nan)
    return [round(float(np.nanpercentile(ks, 2.5)), 3), round(float(np.nanpercentile(ks, 97.5)), 3)]


def medir(df, ref, cod):
    d = df[df[ref].isin(CAT) & df[cod].isin(CAT)].copy()
    if d.empty:
        return {"n": 0}
    out = {"n": len(d), "notas": int(d.id_nota.nunique()), "acuerdo_4": wilson(int((d[ref] == d[cod]).sum()), len(d)),
           "kappa_4": round(kappa(d[ref], d[cod], CAT), 3), "kappa_4_ic": ic_kappa(d, ref, cod, CAT),
           "confusion_ref_filas": pd.crosstab(d[ref], d[cod]).to_dict(orient="index")}
    d["r1"] = (d[ref] == "1").astype(str); d["c1"] = (d[cod] == "1").astype(str)
    tp = int(((d.r1 == "True") & (d.c1 == "True")).sum()); fn = int(((d.r1 == "True") & (d.c1 == "False")).sum())
    tn = int(((d.r1 == "False") & (d.c1 == "False")).sum()); fp = int(((d.r1 == "False") & (d.c1 == "True")).sum())
    out.update({"binario_acuerdo": wilson(tp + tn, len(d)), "binario_kappa": round(kappa(d.r1, d.c1, ["True", "False"]), 3),
                "binario_kappa_ic": ic_kappa(d, "r1", "c1", ["True", "False"]),
                "sensibilidad": wilson(tp, tp + fn), "especificidad": wilson(tn, tn + fp), "vp_fn_vn_fp": [tp, fn, tn, fp]})
    return out


def evaluar(C, col, particion="todas"):
    E = pd.read_csv(COD / "eval_pares.csv", dtype=str).fillna("")
    D = E.merge(C[["id_nota", "id_victima", col]], on=["id_nota", "id_victima"], how="left")
    if particion != "todas":
        D = D[D.particion == particion]
    D[col] = D[col].fillna("").astype(str)
    res = {"codificador": col, "particion": particion, "pares": len(D), "sin_codigo": int((D[col] == "").sum()),
           "contra_v9_final": medir(D, "v9_final", col),
           "contra_revisor": medir(D.assign(rv=D.etiqueta_revisor.replace({"dudosa": "X", "F": "1"})), "rv", col),
           "por_conjunto": {k: {"n": len(g), "acuerdo_4": wilson(int((g.ref == g[col]).sum()), len(g))}
                            for k, g in D[D.ref.isin(CAT)].groupby("conjunto")}}
    if "v9_B" in D.columns:
        res["v9_B_contra_v9_final"] = medir(D, "v9_final", "v9_B")
        res["v9_A_contra_v9_final"] = medir(D, "v9_final", "v9_A")
    return res, D


if __name__ == "__main__":
    f, col, part, sal = sys.argv[1:5]
    C = pd.read_csv(f, dtype=str)
    res, D = evaluar(C, col, part)
    if "B_segundos" in C.columns:
        s = pd.to_numeric(C.B_segundos, errors="coerce")
        res["tiempo_s"] = {"media": round(float(s.mean()), 2), "mediana": round(float(s.median()), 2), "p90": round(float(s.quantile(0.9)), 2)}
    json.dump(res, open(sal, "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
    for k in ("contra_v9_final", "contra_revisor"):
        r = res[k]
        print(k, "n", r.get("n"), "acuerdo4", r.get("acuerdo_4"), "kappa4", r.get("kappa_4"), r.get("kappa_4_ic"), "| bin kappa", r.get("binario_kappa"),
              r.get("binario_kappa_ic"), "Se", r.get("sensibilidad"), "Sp", r.get("especificidad"))
        print("  confusion (filas ref):", r.get("confusion_ref_filas"))
    print("tiempo", res.get("tiempo_s"))
