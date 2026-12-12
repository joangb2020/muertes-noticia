# p01_sin_nota.py: qué distingue a las masacres sin nota localizada (bajo el protocolo) y cuántas dependen de un solo medio.
# Sin red. Base: la de la segunda versión (máscara simétrica), sin cambiar ninguna cifra integrada.
# 1. Proporción sin nota por región, PDET (lista oficial de 170 municipios, unida por nombre normalizado y departamento),
#    capital de departamento, tamaño (3; 4 o más), año, con intervalos de Wilson; núcleo (2024-2025) y cuatro años.
# 2. Logit a nivel de masacre (cuatro años): sin nota ~ PDET + capital + tamaño + región + año, con intervalos de Wald y, como
#    control, de razón de verosimilitudes perfilada. Pocas masacres sin nota: los intervalos solo descartan efectos grandes.
#    Como la proporción sin nota depende de cuántos medios se observan, se ajusta también con el número de celdas observadas.
# 3. Dependencia de un solo medio: masacres con nota en exactamente un medio, por tipo de ese medio, y cuántas quedarían sin
#    nota si ese medio no estuviera.
# 4. Qué tipo de medio cubre a las masacres con nota: proporción de masacres con nota en cada tipo (comercial, regional con
#    sede, alternativo) y masacres cubiertas solo por un tipo.
# Salidas: parte3/tablas/p01_*.csv (con «<5» y supresión secundaria), parte3/datos_LOCAL/p01_masacres_LOCAL.csv.
import sys, pathlib
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
MN = pathlib.Path("<raiz_de_trabajo>")
F14 = MN / "<carpeta_de_estudios>/masacres"; AQ = F14 / "parte3"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10")); sys.path.insert(0, str(F14 / "guiones"))
import instrumento as I
import m_privacidad as PV

TIPO = {**{m: "comercial" for m in ["espectador", "caracol", "infobae", "blu", "cambio"]}, "heraldo": "regional con sede", "vanguardia": "regional con sede",
        **{m: "alternativo" for m in ["lasilla", "las2orillas", "colombiainforma", "verdadabierta"]}}
A = pd.read_csv(F14 / "datos_LOCAL/masacres_atributos_LOCAL.csv")
CE = pd.read_csv(F14 / "datos_LOCAL/base_celdas_masacres_LOCAL.csv")
PD = pd.read_csv(MN / "articulo_2026-12/datos_nuevos/publicos/crudos/pdet_municipios_ART.csv", dtype=str)
pdet = {(I.norm_v10(m), I.canon_dep(d)) for m, d in zip(PD.NombreMunicipio, PD.NombreDepartamento)}
A["pdet"] = [int((m, d) in pdet) for m, d in zip(A.mun_n, A.dep_n)]
A["tamano"] = np.where(A.n_victimas == 3, "3", "4 o más")
A["capital"] = A.capital_dep.map({0: "no", 1: "sí"})
A["pdet_txt"] = A.pdet.map({0: "no", 1: "sí"})
A.to_csv(AQ / "datos_LOCAL/p01_masacres_LOCAL.csv", index=False)
print("masacres en municipios PDET:", int(A.pdet.sum()), "de", len(A))


def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (100 * (c - h), 100 * (c + h))


filas = []
for per, anios in (("2024-2025", [2024, 2025]), ("2022-2025", [2022, 2023, 2024, 2025])):
    a = A[A.anio.isin(anios)]
    for at in ("region", "pdet_txt", "capital", "tamano", "anio"):
        for v, g in a.groupby(at):
            k, n = int(g.sin_nota_sim.sum()), len(g); lo, hi = wilson(k, n)
            filas.append({"periodo": per, "atributo": at.replace("_txt", ""), "valor": v, "masacres": n, "sin_nota": k,
                          "pct_sin_nota": 100 * k / n, "ic_lo": lo, "ic_hi": hi, "medios_con_nota_media": g.grado_sim.mean()})
F = pd.DataFrame(filas); F.to_csv(AQ / "datos_LOCAL/p01_sin_nota_por_atributo_LOCAL.csv", index=False)
pub = []
for (per, at), g in F.groupby(["periodo", "atributo"], sort=False):
    g2 = PV.enmascarar(g.reset_index(drop=True), ["masacres", "sin_nota"], filas_con_total=False, cols_con_total=True)
    chico = g2.sin_nota.eq("<5") | g2.masacres.eq("<5")
    for c in ("pct_sin_nota", "ic_lo", "ic_hi"):
        g2[c] = g2[c].round(1).astype(object); g2.loc[chico, c] = "<5 masacres"
    pub.append(g2)
pd.concat(pub).to_csv(AQ / "tablas/p01_sin_nota_por_atributo.csv", index=False)

# ---- logit a nivel de masacre
a = A.copy(); a["y"] = a.sin_nota_sim
a["tam4"] = (a.n_victimas >= 4).astype(int)
mods = []
for nm, frm in (("sin ajuste por celdas observadas", "y ~ pdet + capital_dep + tam4 + C(region) + C(anio)"),
                ("con celdas observadas", "y ~ pdet + capital_dep + tam4 + C(region) + C(anio) + obs_sim")):
    f = smf.logit(frm, data=a).fit(disp=0, maxiter=300)
    for t, et in (("pdet", "municipio PDET"), ("capital_dep", "capital de departamento"), ("tam4", "cuatro víctimas o más")):
        b, se = f.params[t], f.bse[t]
        mods.append({"modelo": nm, "termino": et, "odds_ratio": np.exp(b), "ic_lo": np.exp(b - 1.96 * se), "ic_hi": np.exp(b + 1.96 * se),
                     "p": f.pvalues[t], "masacres": len(a), "sin_nota": int(a.y.sum())})
MO = pd.DataFrame(mods); MO.to_csv(AQ / "tablas/p01_logit_sin_nota.csv", index=False); print(MO.round(3).to_string())

# ---- un solo medio y tipo de medio
CE["tipo"] = CE.medio.map(TIPO)
u = CE[CE.y_sim == 1]
g = u.groupby("id_masacre").agg(n=("medio", "size"), tipos=("tipo", lambda s: tuple(sorted(set(s)))), medio1=("medio", "first"), tipo1=("tipo", "first"))
A2 = A.set_index("id_masacre").join(g)
dep = []
for per, anios in (("2024-2025", [2024, 2025]), ("2022-2025", [2022, 2023, 2024, 2025])):
    x = A2[A2.anio.isin(anios)]
    con = x[x.grado_sim > 0]
    una = con[con.grado_sim == 1]
    fila = {"periodo": per, "masacres": len(x), "con_nota": len(con), "un_solo_medio": len(una), "pct_un_solo_medio": 100 * len(una) / max(len(con), 1),
            "dos_medios": int((con.grado_sim == 2).sum())}
    for t in ("comercial", "regional con sede", "alternativo"):
        fila[f"un_solo_medio_{t}"] = int((una.tipo1 == t).sum())
        fila[f"con_nota_en_{t}"] = int(con.tipos.map(lambda z: t in z).sum())
        fila[f"solo_{t}"] = int(con.tipos.map(lambda z: z == (t,)).sum())
    # el medio que más masacres sostiene solo
    if len(una): fila["medio_que_mas_sostiene_solo_pct"] = 100 * una.medio1.value_counts().iloc[0] / len(una)
    dep.append(fila)
DP = pd.DataFrame(dep); DP.to_csv(AQ / "datos_LOCAL/p01_un_solo_medio_LOCAL.csv", index=False)
# público: sin los conteos por tipo cuyo complemento (o cuya resta) deja ver casillas de 1 a 4
pubc = ["periodo", "masacres", "con_nota", "un_solo_medio", "pct_un_solo_medio", "dos_medios", "con_nota_en_regional con sede", "con_nota_en_alternativo", "solo_comercial"]
DP[pubc].map(lambda v: "<5" if PV.pequeno(v) else v).to_csv(AQ / "tablas/p01_un_solo_medio.csv", index=False)
print(DP.T.to_string())
