# m07_union.py: código final de cada par nota y masacre a partir de los lectores, y acuerdo entre lectores. Sin red.
# Reglas (como en la base, INSUMOS 6 y F9 sección 6):
#   - pares por nombre (regla N con código de la base): el código heredado de la base (base_por_nombre);
#   - pares leídos por A y por B: si coinciden, ese código (acuerdo_AB); si no, el del adjudicador si lo hay (adjudicado);
#     si no hay adjudicación, «sin código final» (cuenta como sin decidir en la celda, igual que un X). Se adjudican solo los
#     desacuerdos binarios (uno de los dos lectores da 1): son los que pueden cambiar una celda; los demás (0, M o X frente a
#     otro de esos) quedan sin código final, como los 375 de la base;
#     un «pendiente» de A frente a un código de B: el de B si no es 1 (B leyó el cuerpo y A no pudo fechar); si B da 1, va
#     a adjudicación;
#   - pares leídos solo por A (titular del mapa, slug, o cuerpo fuera de la selección de B): el de A (solo_A).
# Kappa entre A y B (binario: 1 frente a M, 0 y X; y con cuatro códigos) sobre los pares con los dos códigos, con intervalo
# de 95 % por remuestreo de masacres (2 000 réplicas, semilla 20261217, como 06b_kappa de F9).
# Escribe datos_LOCAL/pares_final_LOCAL.csv, datos_LOCAL/desacuerdos_LOCAL.csv y tablas/m07_kappa.csv, m07_flujo.csv.
import sys, pathlib, json
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios_2>/masacres_parte3/anio2026"

A = pd.read_csv(AQUI / "datos_LOCAL/lectura_A_LOCAL.csv", keep_default_na=False)
fB = AQUI / "datos_LOCAL/lectura_B_LOCAL.csv"
B = pd.read_csv(fB, keep_default_na=False, dtype=str) if fB.exists() else pd.DataFrame(columns=["id_masacre", "id_nota", "codigo_B", "grupo_B"])
B = B[B.codigo_B != ""]
X = A.merge(B[["id_masacre", "id_nota", "codigo_B", "grupo_B"]], on=["id_masacre", "id_nota"], how="left").fillna({"codigo_B": "", "grupo_B": ""})
fJ = AQUI / "datos_LOCAL/adjudicacion_LOCAL.csv"
J = pd.read_csv(fJ, dtype=str, keep_default_na=False) if fJ.exists() else pd.DataFrame(columns=["id_masacre", "id_nota", "codigo_adjudicado", "eleccion"])
X = X.merge(J[["id_masacre", "id_nota", "codigo_adjudicado", "eleccion"]], on=["id_masacre", "id_nota"], how="left").fillna({"codigo_adjudicado": "", "eleccion": ""})


def final(r):
    if r.fuente_codigo == "base_por_nombre": return r.codigo_A, "base_por_nombre"
    if not r.codigo_B: return r.codigo_A, "solo_A"
    a, b = r.codigo_A, r.codigo_B
    if a == b: return a, "acuerdo_AB"
    if a == "pendiente" and b != "1": return b, "B_sobre_pendiente_de_A"
    if r.codigo_adjudicado: return r.codigo_adjudicado, "adjudicado"
    return "sin_codigo_final", "desacuerdo_sin_adjudicar"


ff = [final(r) for r in X.itertuples()]
X["codigo"] = [f[0] for f in ff]; X["fuente_final"] = [f[1] for f in ff]
X.to_csv(AQUI / "datos_LOCAL/pares_final_LOCAL.csv", index=False)
D = X[(X.codigo_B != "") & (X.fuente_codigo == "lector_A") & (X.codigo_A != X.codigo_B) & ~((X.codigo_A == "pendiente") & (X.codigo_B != "1"))]
D = D.assign(binario=((D.codigo_A == "1") != (D.codigo_B == "1")).astype(int))
D.to_csv(AQUI / "datos_LOCAL/desacuerdos_LOCAL.csv", index=False)

# ---- flujo
fl = [("pares candidatos (sin P2 saturadas)", len(X)), ("leídos con texto de cuerpo o de pago", int((~X.fuente_texto.isin(["titular_del_mapa", "slug_del_archivo"])).sum())),
      ("leídos solo por el titular del mapa o el slug", int(X.fuente_texto.isin(["titular_del_mapa", "slug_del_archivo"]).sum())),
      ("con código heredado de la base por nombre", int((X.fuente_codigo == "base_por_nombre").sum())),
      ("leídos también por el lector B", int((X.codigo_B != "").sum())),
      ("desacuerdos entre A y B (cuatro códigos, sin pendientes resueltos por B)", len(D)),
      ("de ellos, en la decisión binaria", int(((D.codigo_A == "1") != (D.codigo_B == "1")).sum())),
      ("desacuerdos adjudicados", int((X.fuente_final == "adjudicado").sum())),
      ("desacuerdos sin código final", int((X.fuente_final == "desacuerdo_sin_adjudicar").sum())),
      ("pares con código final 1", int((X.codigo == "1").sum()))]
for k, v in X.fuente_final.value_counts().items(): fl.append((f"fuente del código final: {k}", int(v)))
F = pd.DataFrame(fl, columns=["etapa", "pares"]); F.to_csv(AQUI / "tablas/m07_flujo.csv", index=False)
print(F.to_string(index=False))

# ---- kappa
K = X[(X.codigo_B != "") & (X.fuente_codigo == "lector_A") & X.codigo_A.isin(["1", "M", "0", "X"])].copy()


def kappa(a, b):
    a, b = np.asarray(a), np.asarray(b)
    cats = sorted(set(a) | set(b)); po = np.mean(a == b)
    pe = sum(np.mean(a == c) * np.mean(b == c) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else np.nan, po, pe


filas = []
if len(K):
    rng = np.random.default_rng(20261217)
    grupos = {k: g.index.values for k, g in K.groupby("id_masacre")}; ids = list(grupos)
    for nombre, fa in (("binario (1 frente a M, 0 y X)", lambda s: np.where(s == "1", "1", "no")), ("cuatro códigos", lambda s: s)):
        for sub, KK in (("todos", K), ("grupos a y b (sin la muestra de S)", K[K.grupo_B != "c_muestra_S"])):
            if len(KK) == 0: continue
            k0, po, pe = kappa(fa(KK.codigo_A.values), fa(KK.codigo_B.values))
            gs = {k: v for k, v in grupos.items() if len(set(v) & set(KK.index))}
            ids2 = list(gs); bs = []
            for _ in range(2000):
                s = rng.choice(ids2, len(ids2), replace=True)
                idx = np.concatenate([np.intersect1d(gs[x], KK.index.values) for x in s])
                bs.append(kappa(fa(KK.loc[idx, "codigo_A"].values), fa(KK.loc[idx, "codigo_B"].values))[0])
            filas.append({"medida": nombre, "pares": sub, "n_pares": len(KK), "masacres": KK.id_masacre.nunique(), "kappa": k0,
                          "ic_lo": np.nanpercentile(bs, 2.5), "ic_hi": np.nanpercentile(bs, 97.5), "acuerdo": po, "acuerdo_azar": pe})
    print(pd.crosstab(K.codigo_A, K.codigo_B, margins=True).to_string())
KT = pd.DataFrame(filas); KT.to_csv(AQUI / "tablas/m07_kappa.csv", index=False)
if len(KT): print(KT.round(3).to_string(index=False))

# ---- segunda vuelta: kappa por año, sin las X del lector A, y tasa con que un 1 de A leído con cuerpo queda en 1
if len(K):
    ex = []
    for nm, KK in [(f"año {a}", K[K.anio == a]) for a in sorted(K.anio.unique())] + [("sin las X del lector A", K[K.codigo_A != "X"]),
                                                                                    ("sin las X del lector A, núcleo", K[(K.codigo_A != "X") & K.anio.isin([2024, 2025])])]:
        k0, po, pe = kappa(np.where(KK.codigo_A == "1", "1", "no"), np.where(KK.codigo_B == "1", "1", "no"))
        ex.append({"subconjunto": nm, "n_pares": len(KK), "kappa_binario": k0, "acuerdo": po})
    a1 = X[(X.codigo_B != "") & (X.fuente_codigo == "lector_A") & (X.codigo_A == "1")]
    for rg, g in a1.groupby("regla"):
        ex.append({"subconjunto": f"unos de A con cuerpo leídos por B, regla {rg}: parte con código final 1", "n_pares": len(g),
                   "kappa_binario": np.nan, "acuerdo": (g.codigo == "1").mean()})
    ex.append({"subconjunto": "unos de A con cuerpo leídos por B, todas las reglas: parte con código final 1", "n_pares": len(a1),
               "kappa_binario": np.nan, "acuerdo": (a1.codigo == "1").mean()})
    EX = pd.DataFrame(ex); EX.to_csv(AQUI / "tablas/m07_kappa_extra.csv", index=False); print(EX.round(3).to_string(index=False))
