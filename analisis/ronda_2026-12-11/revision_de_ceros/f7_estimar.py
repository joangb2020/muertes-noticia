# f7_estimar.py: veredicto de cada celda de la muestra y estimación ponderada de la proporción de ceros falsos.
# Veredicto (fecha de la página; si no la hay, fecha del mapa):
#   falso_cero   = alguna candidata nueva con código final 1 y fecha de -3 a +21 días del hecho (la ventana del protocolo);
#   fuera_ventana = algún 1 solo fuera de esa ventana (de -7 a +60): no contradice el cero bajo el protocolo;
#   dudosa       = alguna X en la ventana y ningún 1;
#   cero_confirmado = lo demás (con candidatas leídas o sin candidatas).
# Lo no leído (candidatas sin texto por el tope o por error) se extrapola: para cada prioridad se mide la tasa de 1 en la
# ventana entre los pares leídos y se suma, por celda, la probabilidad de que alguno de sus pares sin leer fuera un 1.
# Intervalo de la proporción ponderada: Korn y Graubard (Clopper y Pearson con tamaño efectivo del diseño estratificado).
# Escribe estimacion.csv (agregados) y muestra_LOCAL.csv (celdas de la muestra con su veredicto). Imprime solo conteos.
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import beta

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
pd.set_option("display.width", 220)
AQUI = pathlib.Path(__file__).resolve().parent
VENT = (-3, 21)
N_CEROS, CON_NOTA, OBSERVADAS, SIN_NOTA, CEROS_G0 = 3268, 1075, 4343, 64, 664

M = pd.read_csv(AQUI / "muestra_base_LOCAL.csv", dtype={"id_victima": str})
K = pd.read_csv(AQUI / "candidatas_prioridad_LOCAL.csv", dtype=str, keep_default_na=False)
F = pd.read_csv(AQUI / "f6_codigos_finales.csv", dtype=str, keep_default_na=False)
S = F[F.grupo == "S"].merge(K[["caso", "id_nota", "prioridad", "en_ventana"]], on=["caso", "id_nota"], how="left")
S["leido"] = S.codigo_final != ""
dem = pd.to_numeric(S.demora_pagina, errors="coerce")
S["dem"] = dem.fillna(pd.to_numeric(S.demora_mapa, errors="coerce"))
S["en_vent"] = S.dem.between(*VENT)
S["en_ancha"] = S.dem.between(-7, 60)
print("pares de la muestra:", len(S), "| leídos:", int(S.leido.sum()), "| código final:", S.codigo_final.value_counts().to_dict())
print("unos por ventana: en la del protocolo", int(((S.codigo_final == "1") & S.en_vent).sum()),
      "| solo en la ancha", int(((S.codigo_final == "1") & ~S.en_vent & S.en_ancha).sum()),
      "| más lejos", int(((S.codigo_final == "1") & ~S.en_ancha).sum()))
print("\nleídos y unos (en ventana) por prioridad:")
tp = S.groupby("prioridad").agg(pares=("leido", "size"), leidos=("leido", "sum"),
                                unos_vent=("codigo_final", lambda s: int(((s == "1") & S.loc[s.index, "en_vent"]).sum())))
print(tp.to_string())
# tasa por prioridad (solo pares de la ventana con margen, que son los que se buscó leer)
tasa = {}
for p, g in S[S.en_ventana == "1"].groupby("prioridad"):
    l = g[g.leido]
    k = int(((l.codigo_final == "1") & l.en_vent).sum())
    tasa[p] = (k + 0.5) / (len(l) + 1) if len(l) else 0.5   # con corrección de Jeffreys para no dar cero exacto
print("tasa de 1 por par leído en ventana, por prioridad (Jeffreys):", {k: round(v, 4) for k, v in tasa.items()})

filas = []
for r in M.itertuples():
    g = S[S.caso == r.caso]
    l = g[g.leido]
    uno_v = ((l.codigo_final == "1") & l.en_vent).any()
    uno_f = ((l.codigo_final == "1") & ~l.en_vent).any()
    x_v = ((l.codigo_final == "X") & l.en_vent).any()
    v = "falso_cero" if uno_v else ("dudosa" if x_v else ("fuera_ventana" if uno_f else "cero_confirmado"))
    nl = g[~g.leido & (g.en_ventana == "1")]
    p_no = np.prod([1 - tasa.get(p, 0.0) for p in nl.prioridad]) if len(nl) else 1.0
    filas.append({"caso": r.caso, "id_victima": r.id_victima, "medio": r.medio, "anio": r.anio, "grado_e": r.grado_e,
                  "estrato": r.estrato, "peso": r.peso, "codigo_celda": r.codigo_celda, "candidatas_nuevas": len(g),
                  "leidas": len(l), "sin_leer_en_ventana": len(nl), "sin_leer_fuera": int((~g.leido & (g.en_ventana != "1")).sum()),
                  "veredicto": v, "y": int(uno_v), "y_amplio": int(uno_v or x_v),
                  "y_extrap": 1.0 if uno_v else 1 - p_no})
R = pd.DataFrame(filas)
R.to_csv(AQUI / "muestra_LOCAL.csv", index=False)
print("\nveredictos:", R.veredicto.value_counts().to_dict())
print("celdas con candidatas sin leer en la ventana:", int((R.sin_leer_en_ventana > 0).sum()))


def kg(y, w, estr, Nh):
    """Proporción ponderada estratificada, varianza con corrección de población finita, IC de Korn y Graubard."""
    d = pd.DataFrame({"y": y, "w": w, "h": estr})
    N = d.w.sum()
    p = (d.w * d.y).sum() / N
    var = 0.0
    for h, g in d.groupby("h"):
        n, Nh_ = len(g), Nh[h]
        if n > 1:
            var += (Nh_ / N) ** 2 * (1 - n / Nh_) * g.y.var(ddof=1) / n
    neff = p * (1 - p) / var if var > 0 else (d.w.sum() ** 2 / (d.w ** 2).sum())
    neff = min(neff, len(d))
    k = p * neff
    lo = 0.0 if k <= 0 else beta.ppf(0.025, k, neff - k + 1)
    hi = 1.0 if k >= neff else beta.ppf(0.975, k + 1, neff - k)
    return p, lo, hi, neff


Nh = M.groupby("estrato").N_h.first().to_dict()
out = []
for nombre, sub in [("todas", R)] + [(f"medio={m}", g) for m, g in R.groupby("medio")] + [(f"grado={k}", g) for k, g in R.groupby("grado_e")]:
    for var in ["y", "y_amplio", "y_extrap"]:
        p, lo, hi, ne = kg(sub[var], sub.peso, sub.estrato, Nh)
        out.append({"dominio": nombre, "medida": var, "celdas_muestra": len(sub), "celdas_marco": int(sub.peso.sum().round()),
                    "con_1_en_ventana": int(sub.y.sum()), "proporcion": round(p, 4), "ic95_inf": round(lo, 4), "ic95_sup": round(hi, 4),
                    "n_efectivo": round(ne, 1)})
E = pd.DataFrame(out)

# Extrapolación al núcleo
tot = E[(E.dominio == "todas")].set_index("medida")
g0 = E[(E.dominio == "grado=g0")].set_index("medida")
cel_g0 = CEROS_G0 / SIN_NOTA
extra = []
for med in ["y", "y_amplio", "y_extrap"]:
    for q in ["proporcion", "ic95_inf", "ic95_sup"]:
        p, p0 = tot.loc[med, q], g0.loc[med, q]
        dcel = p * N_CEROS
        vict = SIN_NOTA * (1 - (1 - p0) ** cel_g0)
        extra.append({"dominio": "extrapolacion_nucleo", "medida": f"{med}:{q}", "proporcion": round(p, 4),
                      "celdas_que_cambian": round(dcel, 1), "densidad": round((CON_NOTA + dcel) / OBSERVADAS, 4),
                      "victimas_sin_nota_que_ganan": round(vict, 1), "sin_nota_resultante": round(SIN_NOTA - vict, 1)})
E = pd.concat([E, pd.DataFrame(extra)], ignore_index=True)
E.to_csv(AQUI / "estimacion.csv", index=False, encoding="utf-8")
print("\n" + E.to_string(index=False))

# Grupo E (direcciones de catálogos externos sobre ceros fuera de la muestra)
G = F[F.grupo == "E"]
print("\ngrupo E (catálogos externos):", len(G), "pares | código final:", G.codigo_final.value_counts().to_dict())
