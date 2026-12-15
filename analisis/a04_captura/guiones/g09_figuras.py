"""Paso 9 de E14: figuras (PNG, 200 ppp, sin título dentro, coma decimal, rótulos llanos)."""
import json
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

MN = r"<raiz_de_trabajo>"
CAP = MN + r"\articulo_2026-12\captura"
RES = CAP + r"\resultados"
FIG = CAP + r"\figuras"
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "font.family": "DejaVu Sans"})
coma = FuncFormatter(lambda x, p: (f"{x:.2f}".rstrip("0").rstrip(".") if abs(x - round(x)) > 1e-9 else f"{x:.0f}").replace(".", ","))
coma1 = FuncFormatter(lambda x, p: f"{x:.1f}".replace(".", ","))
AZUL, GRIS, NARANJA, VERDE = "#2b5d8a", "#8c8c8c", "#c2672b", "#3b8a5a"


def guarda(fig, nombre):
    fig.savefig(os.path.join(FIG, nombre), dpi=200, bbox_inches="tight")
    plt.close(fig)


# 1. curva de acumulación
az = pd.read_csv(RES + r"\p2_curva_azar.csv")
co = pd.read_csv(RES + r"\p2_curva_codiciosa.csv")
with open(RES + r"\p2_descriptivo.json", encoding="utf-8") as f:
    fin = json.load(f)["codiciosa_final"]
fig, ax = plt.subplots(figsize=(6, 3.8))
m = az.minimo.notna()
ax.fill_between(az.medios[m], az.minimo[m], az.maximo[m], color=GRIS, alpha=0.18, lw=0, label="Orden al azar: mínimo y máximo")
ax.fill_between(az.medios, az.p25, az.p75, color=AZUL, alpha=0.25, lw=0, label="Orden al azar: mitad central")
ax.plot(az.medios, az.media, color=AZUL, lw=1.5, label="Orden al azar: media")
xs = list(co.paso) + [fin["medios_en_el_ultimo_punto"]]
ys = list(co.fraccion) + [fin["fraccion"]]
ax.plot(xs, ys, color=NARANJA, lw=1.5, marker="o", ms=3.5, label="Orden codicioso (el medio que más suma primero)")
ax.set_xlabel("Número de medios")
ax.set_ylabel("Fracción de víctimas con alguna nota")
ax.set_xticks(range(1, 12)); ax.set_ylim(0, 1)
ax.yaxis.set_major_formatter(coma)
ax.legend(frameon=False, fontsize=7.5, loc="lower right")
guarda(fig, "fig1_curva_acumulacion.png")

# 2. estimaciones con intervalo frente al valor verdadero y su rango
T = pd.read_csv(RES + r"\p3_tabla_estimadores.csv")
orden = ["chao", "zelterman", "cobertura", "jack1", "jack2", "M0", "Mt", "Mh Chao", "Mh Poisson", "Mh Darroch",
         "Mth Chao", "Mth Poisson", "Mth Darroch", "Mt_BIC", "Mt_AIC", "MthD_BIC", "MthD_AIC", "huggins_mt",
         "rasch_ht", "lcmcr"]
cortas = {"chao": "Chao (cota inferior)", "zelterman": "Zelterman", "cobertura": "Cobertura de muestra",
          "jack1": "Jackknife 1", "jack2": "Jackknife 2", "M0": "M0", "Mt": "Mt", "Mh Chao": "Mh Chao",
          "Mh Poisson": "Mh Poisson", "Mh Darroch": "Mh Darroch", "Mth Chao": "Mth Chao (Rasch condicional)",
          "Mth Poisson": "Mth Poisson", "Mth Darroch": "Mth Darroch (Rasch condicional)",
          "Mt_BIC": "Mt + pares (BIC)", "Mt_AIC": "Mt + pares (AIC)", "MthD_BIC": "Mth Darroch + pares (BIC)",
          "MthD_AIC": "Mth Darroch + pares (AIC)", "huggins_mt": "Mt condicional (Huggins)",
          "rasch_ht": "Rasch, efecto aleatorio", "lcmcr": "Clases latentes (LCMCR)"}
fig, ax = plt.subplots(figsize=(6.2, 6))
ax.axvspan(28, 64, color=VERDE, alpha=0.12, lw=0, label="Rango por las celdas sin observar (28 a 64)")
ax.axvline(64, color=VERDE, lw=1.2, label="Valor verdadero (64)")
estilos = {"i": (AZUL, "o", -0.18, "Sin observar como cero"), "ii": (GRIS, "s", 0.0, "Sin El Heraldo en 2024"),
           "iii": (NARANJA, "D", 0.18, "Celda sin observar omitida")}
for tr, (col, mk, dy, lab) in estilos.items():
    d = T[T.tratamiento == tr].set_index("id")
    ys_, xs_, lo_, hi_ = [], [], [], []
    for i, idm in enumerate(orden):
        if idm in d.index and pd.notna(d.loc[idm, "f0"]):
            ys_.append(i + dy); xs_.append(d.loc[idm, "f0"]); lo_.append(d.loc[idm, "lo"]); hi_.append(d.loc[idm, "hi"])
    xs_, lo_, hi_ = np.array(xs_), np.array(lo_), np.array(hi_)
    ok = ~np.isnan(lo_)
    ax.hlines(np.array(ys_)[ok], lo_[ok], hi_[ok], color=col, lw=1)
    ax.plot(xs_, ys_, mk, color=col, ms=3.5, label=lab)
ax.set_yticks(range(len(orden))); ax.set_yticklabels([cortas[o] for o in orden], fontsize=7.5)
ax.invert_yaxis()
ax.set_xlabel("Víctimas sin nota estimadas (con intervalo de 95 %)")
ax.xaxis.set_major_formatter(coma)
ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.4, -0.08), ncol=2)
guarda(fig, "fig2_estimaciones.png")

# 3. error según k
D = pd.read_csv(RES + r"\p4_subconjuntos.csv")
fig, ax = plt.subplots(figsize=(6, 3.8))
for met, col, lab, dx in [("rel_chao", AZUL, "Chao", -0.22), ("rel_loglin", NARANJA, "Mejor log-lineal (AIC)", 0.0),
                           ("rel_lcmcr", VERDE, "Clases latentes (muestra menor)", 0.22)]:
    g = D.groupby("k")[met]
    med = g.median(); q1 = g.quantile(0.25); q3 = g.quantile(0.75); p10 = g.quantile(0.1); p90 = g.quantile(0.9)
    x = med.index + dx
    ax.vlines(x, p10, p90, color=col, lw=0.8, alpha=0.6)
    ax.vlines(x, q1, q3, color=col, lw=3)
    ax.plot(x, med, "o", color=col, ms=3.5, label=lab)
ax.axhline(1, color="black", lw=0.8)
ax.set_xlabel("Número de medios usados como listas")
ax.set_ylabel("Estimado / verdadero (víctimas sin nota)")
ax.set_xticks(sorted(D.k.unique()))
ax.yaxis.set_major_formatter(coma)
ax.legend(frameon=False, fontsize=7.5)
guarda(fig, "fig3_error_segun_k.png")

# 4. mapa de dependencia (razón de momios condicional al modelo de Rasch)
P = pd.read_csv(RES + r"\p5_dependencia_pares.csv")
nombres = {"blu": "Blu", "cambio": "Cambio", "caracol": "Caracol", "colombiainforma": "Colombia Informa",
           "espectador": "El Espectador", "heraldo": "El Heraldo", "infobae": "Infobae", "las2orillas": "Las2orillas",
           "lasilla": "La Silla Vacía", "vanguardia": "Vanguardia", "verdadabierta": "Verdad Abierta"}
med = sorted(set(P.medio_a) | set(P.medio_b))
idx = {m: i for i, m in enumerate(med)}
A = np.full((len(med), len(med)), np.nan)
for _, r in P.iterrows():
    if r.informa:
        A[idx[r.medio_a], idx[r.medio_b]] = A[idx[r.medio_b], idx[r.medio_a]] = np.log(r.rm_condicional)
fig, ax = plt.subplots(figsize=(5.6, 4.8))
lim = np.nanmax(np.abs(A))
im = ax.imshow(A, cmap="RdBu_r", vmin=-lim, vmax=lim)
ax.set_xticks(range(len(med))); ax.set_yticks(range(len(med)))
ax.set_xticklabels([nombres[m] for m in med], rotation=60, ha="right", fontsize=7)
ax.set_yticklabels([nombres[m] for m in med], fontsize=7)
for s in ax.spines.values():
    s.set_visible(False)
cb = fig.colorbar(im, ax=ax, shrink=0.8)
cb.set_label("Logaritmo de la razón de momios, dado el modelo de Rasch", fontsize=7.5)
cb.ax.yaxis.set_major_formatter(coma1)
ax.text(0, 1.02, "En blanco: pares con alguna casilla de menos de cinco víctimas", transform=ax.transAxes, fontsize=6.5, color=GRIS)
guarda(fig, "fig4_dependencia.png")

# 5. error observado frente al simulado
fs = [f for f in os.listdir(RES) if f.startswith("p7_sim_") and f.endswith(".csv")]
if fs:
    S = pd.concat([pd.read_csv(os.path.join(RES, f)) for f in fs])
    S["error"] = S.f0 - S.verdad
    Ti = T[T.tratamiento == "i"].set_index("id")
    ids = [o for o in orden if o in S.id.unique()]
    fig, ax = plt.subplots(figsize=(6.2, 6))
    data = [S[S.id == o].error.dropna().to_numpy() for o in ids]
    ax.boxplot(data, orientation="horizontal", positions=range(len(ids)), widths=0.55, showfliers=False,
               medianprops=dict(color=AZUL), boxprops=dict(color=GRIS), whiskerprops=dict(color=GRIS), capprops=dict(color=GRIS))
    ax.plot([Ti.loc[o, "f0"] - 64 for o in ids], range(len(ids)), "D", color=NARANJA, ms=4, label="Error observado")
    ax.plot([], [], color=AZUL, label="Error simulado con el modelo de Rasch (mediana, mitad central y 1,5 veces)")
    ax.axvline(0, color="black", lw=0.8)
    ax.set_yticks(range(len(ids))); ax.set_yticklabels([cortas[o] for o in ids], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("Error en víctimas sin nota (estimado menos verdadero)")
    ax.xaxis.set_major_formatter(coma)
    ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.4, -0.08))
    guarda(fig, "fig5_error_observado_vs_simulado.png")
print("figuras:", sorted(os.listdir(FIG)))
