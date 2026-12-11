# g04_figuras.py: dos figuras del piloto (PNG y PDF), con el estilo de las piezas de texto de la exposicion.
# 1) figura_red_prensa_ucdp: departamento por grupo; color segun la arista este en la red de la prensa (piloto A),
#    en la de UCDP 2024 y 2025 (piloto B) o en ambas. Sin conteos (no hay casillas pequenas que suprimir).
# 2) figura_presencia_cobertura: victimas sin nota localizada (protocolo) segun el numero de grupos con eventos UCDP
#    en su municipio en los 365 dias previos, con IC 95 % por remuestreo de hechos, y razones de odds del modelo.
# Entradas: B_matriz_acuerdo_departamento_grupo.csv, B_tabla_presencia_cobertura.csv, B_modelos.csv, A_red.json, B_resumen.json
import os, sys, json
import numpy as np
import pandas as pd
MN = r"<raiz_de_trabajo>"
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MN, "exposicion_2026-12", "texto_nuevo"))
from comun_texto import estilo, coma, VERDE, AMBAR, ROJO, GRIS, GRIS_CLARO, TINTA, PIZARRA, VERDE_CLARO  # noqa: E402

plt = estilo()
from matplotlib.patches import Patch  # noqa: E402


def guardar(fig, nombre):
    fig.savefig(os.path.join(AQUI, nombre + ".png"), dpi=200)
    fig.savefig(os.path.join(AQUI, nombre + ".pdf"))


RA = json.load(open(os.path.join(AQUI, "A_red.json"), encoding="utf-8"))
RB = json.load(open(os.path.join(AQUI, "B_resumen.json"), encoding="utf-8"))

# ---------------------------------------------------------------- figura 1
M = pd.read_csv(os.path.join(AQUI, "B_matriz_acuerdo_departamento_grupo.csv"), index_col=0)
M = M.loc[:, (M != 0).any(axis=0)]
M = M.loc[(M != 0).any(axis=1)]
orden_g = (M > 0).sum(axis=0).add((M != 0).sum(axis=0)).sort_values(ascending=False).index
orden_d = ((M > 0).sum(axis=1) * 10 + (M != 0).sum(axis=1)).sort_values(ascending=False).index
M = M.loc[orden_d, orden_g]
COL = {2: VERDE, 1: AMBAR, -1: PIZARRA, 0: "#ffffff"}
fig = plt.figure(figsize=(16, 10))
ax = fig.add_axes([0.15, 0.05, 0.5, 0.7])
for i, d in enumerate(M.index):
    for j, g in enumerate(M.columns):
        v = M.loc[d, g]
        ax.add_patch(plt.Rectangle((j, i), 0.92, 0.86, color=COL[v], ec=GRIS_CLARO if v == 0 else COL[v], lw=0.6))
ax.set_xlim(0, len(M.columns)); ax.set_ylim(len(M.index), 0)
ax.set_xticks(np.arange(len(M.columns)) + 0.46); ax.set_xticklabels([x.replace("Segunda Marquetalia", "Seg. Marquetalia") for x in M.columns], rotation=40, ha="left", fontsize=11.5)
ax.xaxis.tick_top()
ax.set_yticks(np.arange(len(M.index)) + 0.43); ax.set_yticklabels(M.index, fontsize=11)
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
fig.suptitle("La prensa nombra a los mismos grupos que UCDP ubica en cada departamento, y a algunos más",
             x=0.02, y=0.975, ha="left", fontsize=19, fontweight="bold")
fig.text(0.02, 0.93, "Departamento por grupo armado. Prensa: el grupo se nombra en alguna nota de una víctima del departamento "
         "(2024 y 2025).\nUCDP: el grupo tiene eventos letales registrados allí en 2024 y 2025.", fontsize=12, color=GRIS, va="top")
fig.legend(handles=[Patch(color=VERDE, label="En las dos redes"), Patch(color=AMBAR, label="Solo la prensa lo nombra"),
                    Patch(color=PIZARRA, label="Solo UCDP lo registra")], loc="upper left", bbox_to_anchor=(0.7, 0.75),
           fontsize=12.5)
rb = RB["red"]
txt = ("Aristas: %d en la prensa, %d en UCDP,\n%d en ambas.\n\nJaccard %s; con los grados de las dos\nredes fijos "
       "el azar daría %s\n(IC 95 %% %s a %s).\n\nEl número de departamentos de cada grupo\ncasi coincide (Spearman %s); "
       "el de grupos\npor departamento, menos (%s).\n\nLa red de la prensa no muestra comunidades\ndistintas del azar "
       "(modularidad %s frente a %s).\n\nPrensa: reglas sobre el texto, no lectura humana.\nUCDP también se construye con prensa."
       % (rb["aristas_prensa"], rb["aristas_ucdp"], rb["comunes"], coma(rb["jaccard"], 2), coma(rb["jaccard_nulo_media"], 2),
          coma(rb["jaccard_nulo_ic95"][0], 2), coma(rb["jaccard_nulo_ic95"][1], 2), coma(rb["spearman_grado_grupos"], 2),
          coma(rb["spearman_grado_departamentos"], 2), coma(RA["red"]["modularidad_louvain"], 2),
          coma(RA["red"]["modularidad_nulo_media"], 2)))
fig.text(0.7, 0.58, txt, fontsize=12, va="top", color=TINTA, linespacing=1.35)
guardar(fig, "figura_red_prensa_ucdp")

# ---------------------------------------------------------------- figura 2
TB = pd.read_csv(os.path.join(AQUI, "B_tabla_presencia_cobertura.csv"))
MB = pd.read_csv(os.path.join(AQUI, "B_modelos.csv"))
fig = plt.figure(figsize=(16, 8))
fig.suptitle("Con UCDP, el número de grupos armados en el municipio no separa a las víctimas sin nota localizada",
             x=0.02, y=0.97, ha="left", fontsize=19, fontweight="bold")
fig.text(0.02, 0.915, "418 víctimas de 2024 y 2025. Grupos con eventos letales de UCDP en el municipio en los 365 días previos "
         "al hecho (sin la semana previa). Barras finas: IC 95 % por remuestreo de hechos.", fontsize=12, color=GRIS, va="top")
ax = fig.add_axes([0.07, 0.12, 0.38, 0.66])
t = TB[TB.ventana == "principal"].reset_index(drop=True)
for i, r in t.iterrows():
    ax.bar(i, r.pct_sin_nota, width=0.6, color=[GRIS_CLARO, AMBAR, ROJO][i])
    ax.plot([i, i], [r.ic_inf, r.ic_sup], color=TINTA, lw=1.4)
    ax.text(i, r.ic_sup + 0.8, coma(r.pct_sin_nota) + " %", ha="center", fontsize=14, fontweight="bold")
ax.set_xticks(range(len(t))); ax.set_xticklabels(["%s\n%s víctimas\nPDET %s %%" % (n, r.victimas, coma(r.pdet_pct, 0)) for n, r in zip(["Ningún grupo", "Un grupo", "Dos o más"], t.itertuples())], fontsize=12.5)
ax.tick_params(axis="x", pad=6)
ax.set_ylim(0, 30); ax.set_ylabel("% sin nota localizada (protocolo)")
ax.set_title("Víctimas sin nota localizada", loc="left", fontsize=14.5, fontweight="bold")
ax2 = fig.add_axes([0.6, 0.12, 0.37, 0.66])
sel = [("sin nota (protocolo), logística", "Sin nota, año y rol"), ("sin nota (protocolo), logística + PDET", "…y PDET"),
       ("sin nota (cota inferior), logística", "Sin nota, cota inferior"),
       ("medios con nota sobre celdas observadas, binomial", "Medios con nota (binomial)")]
y = 0; yt = []; yl = []
for nom, rot in sel:
    for term, col in (("1 grupo presente", AMBAR), ("2 o más grupos", ROJO)):
        r = MB[(MB.modelo == nom) & (MB.termino == term)].iloc[0]
        ax2.plot([r.ic_inf, r.ic_sup], [y, y], color=col, lw=2.4, solid_capstyle="round")
        ax2.scatter([r.razon], [y], color=col, s=70, zorder=3)
        ax2.text(r.ic_sup * 1.06, y, coma(r.razon, 2), va="center", fontsize=11.5)
        y -= 1
    yt.append(y + 1.5); yl.append(rot); y -= 0.6
ax2.axvline(1, color=GRIS, lw=1)
ax2.set_xscale("log"); from matplotlib.ticker import NullLocator; ax2.xaxis.set_minor_locator(NullLocator()); ax2.set_xticks([0.25, 0.5, 1, 2, 4]); ax2.set_xticklabels(["0,25", "0,5", "1", "2", "4"])
ax2.set_yticks(yt); ax2.set_yticklabels(yl, fontsize=12)
ax2.spines["left"].set_visible(False); ax2.tick_params(axis="y", length=0)
ax2.set_xlabel("Razón de odds frente a ningún grupo (en la binomial, por celda observada)")
ax2.set_title("Modelos con año y rol", loc="left", fontsize=14.5, fontweight="bold")
ax2.legend(handles=[Patch(color=AMBAR, label="Un grupo"), Patch(color=ROJO, label="Dos o más")], loc="lower right", fontsize=11.5)
guardar(fig, "figura_presencia_cobertura")
print("figuras listas")
