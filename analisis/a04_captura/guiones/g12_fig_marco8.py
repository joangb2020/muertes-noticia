"""Figura de la réplica de cuatro años: estimación frente a verdad por año y método (tratamiento i, más iii para Rasch)."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

CAP = r"<raiz_de_trabajo>\articulo_2026-12\captura"
T = pd.read_csv(CAP + r"\resultados\m8_tabla_estimadores.csv")
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
coma = FuncFormatter(lambda x, p: f"{x:.0f}")
orden = ["chao", "cobertura", "Mt", "Mth Darroch", "MthD_BIC", "MthD_AIC", "rasch_ht", "lcmcr"]
cortas = {"chao": "Chao (cota inferior)", "cobertura": "Cobertura de muestra", "Mt": "Mt",
          "Mth Darroch": "Mth Darroch", "MthD_BIC": "Mth Darroch + pares (BIC)", "MthD_AIC": "Mth Darroch + pares (AIC)",
          "rasch_ht": "Rasch, efecto aleatorio", "lcmcr": "Clases latentes (LCMCR)"}
grupos = ["2022", "2023", "2024", "2025", "todos"]
titulos = {"2022": "2022", "2023": "2023", "2024": "2024", "2025": "2025", "todos": "Cuatro años juntos"}
fig, axs = plt.subplots(1, 5, figsize=(11, 3.6), sharey=True)
for ax, g in zip(axs, grupos):
    d = T[(T.grupo.astype(str) == g)]
    di = d[d.tratamiento == "i"].set_index("id")
    dii = d[d.tratamiento == "iii"].set_index("id")
    v, c = di.verdad.iloc[0], di.cota.iloc[0]
    ax.axvspan(c, v, color="#3b8a5a", alpha=0.12, lw=0)
    ax.axvline(v, color="#3b8a5a", lw=1.1)
    for i, m in enumerate(orden):
        if m in di.index:
            r = di.loc[m]
            if pd.notna(r.lo):
                ax.hlines(i, r.lo, r.hi, color="#2b5d8a", lw=1)
            ax.plot(r.f0, i, "o", color="#2b5d8a", ms=3)
        if m in dii.index:
            r = dii.loc[m]
            if pd.notna(r.lo):
                ax.hlines(i + 0.25, r.lo, r.hi, color="#c2672b", lw=1)
            ax.plot(r.f0, i + 0.25, "D", color="#c2672b", ms=2.8)
    ax.set_xlabel(titulos[g], fontsize=8)
    ax.xaxis.set_major_formatter(coma)
    ax.tick_params(axis="x", labelsize=7)
axs[0].set_yticks(range(len(orden))); axs[0].set_yticklabels([cortas[o] for o in orden])
axs[0].invert_yaxis()
axs[2].text(0.5, -0.2, "Víctimas sin nota estimadas (intervalo de 95 %); línea verde: valor verdadero",
            transform=axs[2].transAxes, ha="center", fontsize=7.5)
fig.savefig(CAP + r"\figuras\fig6_cuatro_anios.png", dpi=200, bbox_inches="tight")
print("ok")
