# p03_instrumento_cobertura.py: la comparación con la lista de líderes separando instrumento y cobertura. Sin red.
# Parte del instrumento: en las víctimas de la lista que murieron en una masacre, mismo hecho medido con dos instrumentos
# (celda de la víctima: nombre; celda de su masacre: lugar), en los medios con las dos celdas observadas; razón de odds
# marginal y su intervalo por remuestreo de víctimas (2 000 réplicas, semilla 20261223); también por tipo de medio.
# Parte de la cobertura (aproximada): razón de la masacre frente al asesinato de un líder (m11) dividida por la del
# instrumento. Supone que el efecto del instrumento en esas víctimas vale para todas las masacres y que los dos efectos se
# multiplican en la escala de odds; es una descomposición gruesa, no una estimación causal.
# Salidas: parte3/tablas/p03_instrumento_cobertura.csv
import sys, pathlib
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
F14 = MN / "<carpeta_de_estudios>/masacres"; AQ = F14 / "parte3"
TIPO = {**{m: "comercial" for m in ["espectador", "caracol", "infobae", "blu", "cambio"]}, "heraldo": "regional con sede", "vanguardia": "regional con sede",
        **{m: "alternativo" for m in ["lasilla", "las2orillas", "colombiainforma", "verdadabierta"]}}
VM = pd.read_csv(F14 / "datos_LOCAL/victimas_en_masacre_LOCAL.csv", dtype=str)
CM = pd.read_csv(F14 / "datos_LOCAL/base_celdas_masacres_LOCAL.csv")
F8 = pd.read_csv(MN / "<carpeta_de_estudios>/serie_de_tiempo/datos_LOCAL/celdas_F8_LOCAL.csv", dtype={"id_hecho": str})
F8 = F8[F8.id_victima.isin(VM.id_victima)]
P = F8[["id_victima", "medio", "y"]].rename(columns={"y": "yv"}).merge(VM[["id_victima", "id_masacre"]], on="id_victima")
P = P.merge(CM[["id_masacre", "medio", "y_sim"]], on=["id_masacre", "medio"]).dropna(subset=["yv", "y_sim"])
P["tipo"] = P.medio.map(TIPO)


def orm(d):
    pv, pm = d.yv.mean(), d.y_sim.mean()
    if pv in (0, 1) or pm in (0, 1): return np.nan
    return (pm / (1 - pm)) / (pv / (1 - pv))


rng = np.random.default_rng(20261223)
vs = P.id_victima.unique(); grupos = {v: g for v, g in P.groupby("id_victima")}
fil = []
for nm, D in [("todos los medios", P)] + [(t, P[P.tipo == t]) for t in ("comercial", "regional con sede", "alternativo")]:
    o = orm(D); bs = []
    vv = D.id_victima.unique(); gg = {v: g for v, g in D.groupby("id_victima")}
    for _ in range(2000):
        s = rng.choice(vv, len(vv), replace=True); bs.append(orm(pd.concat([gg[x] for x in s])))
    fil.append({"medios": nm, "celdas_pareadas": len(D), "pct_victima": 100 * D.yv.mean(), "pct_masacre": 100 * D.y_sim.mean(),
                "or_instrumento": o, "ic_lo": np.nanpercentile(bs, 2.5), "ic_hi": np.nanpercentile(bs, 97.5)})
T = pd.DataFrame(fil)
ct = pd.read_csv(F14 / "tablas/m11_contraste.csv").set_index("marco").loc["núcleo 2024-2025, once medios"]
tm = pd.read_csv(F14 / "tablas/m11_por_tipo_de_medio.csv"); tm = tm[tm.periodo == "núcleo 2024-2025"].set_index("tipo_medio")
total = {"todos los medios": ct.odds_ratio, "comercial": tm.loc["comercial", "odds_ratio"], "regional con sede": tm.loc["regional", "odds_ratio"],
         "alternativo": tm.loc["alternativo", "odds_ratio"]}
T["or_total_nucleo"] = T.medios.map(total)
T["or_cobertura_aprox"] = T.or_total_nucleo / T.or_instrumento
T.to_csv(AQ / "tablas/p03_instrumento_cobertura.csv", index=False)
print(T.round(2).to_string())
