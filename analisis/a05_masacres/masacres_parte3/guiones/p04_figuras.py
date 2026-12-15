# p04_figuras.py: dos figuras agregadas para las conclusiones (PDF y PNG). Sin red.
#   G3.1 masacres sin nota localizada (bajo el protocolo), 2022 a 2025, por año, municipio PDET, capital y tamaño, con
#        intervalos de Wilson (sin región: dos regiones tienen menos de cinco masacres sin nota).
#   G3.2 razón de odds de nota para una masacre frente al asesinato de un líder o firmante (núcleo) por tipo de medio, junto
#        a la parte que se atribuye al instrumento (víctimas de las dos listas), escala logarítmica.
import pathlib
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.ticker
AQ = pathlib.Path("<raiz_de_trabajo>/<carpeta_de_estudios_2>/masacres_parte3")
F14 = AQ.parent
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
C1, C2, C3 = "#1f5f8b", "#c0703a", "#9aa5ad"


def guardar(fig, n):
    fig.tight_layout(); fig.savefig(AQ / f"figuras/{n}.png", dpi=200); fig.savefig(AQ / f"figuras/{n}.pdf"); plt.close(fig)


F = pd.read_csv(AQ / "datos_LOCAL/p01_sin_nota_por_atributo_LOCAL.csv")
F = F[(F.periodo == "2022-2025") & F.atributo.isin(["anio", "pdet", "capital", "tamano"])].copy()
assert (F.sin_nota >= 5).all()
NOM = {"anio": "Año", "pdet": "Municipio PDET", "capital": "Capital de departamento", "tamano": "Víctimas"}
F["etq"] = [f"{NOM[a]}: {v}" for a, v in zip(F.atributo, F.valor)]
fig, ax = plt.subplots(figsize=(6.2, 3.6)); y = np.arange(len(F))[::-1]
ax.errorbar(F.pct_sin_nota, y, xerr=[F.pct_sin_nota - F.ic_lo, F.ic_hi - F.pct_sin_nota], fmt="o", color=C1, ecolor=C3, capsize=2)
ax.set_yticks(y); ax.set_yticklabels(F.etq); ax.set_xlabel("Masacres sin nota localizada, 2022 a 2025 (%; IC 95 %)")
guardar(fig, "g3_sin_nota_por_atributo")

T = pd.read_csv(AQ / "tablas/p03_instrumento_cobertura.csv")
T = T[T.medios.isin(["comercial", "regional con sede", "alternativo", "todos los medios"])]
fig, ax = plt.subplots(figsize=(6.2, 3.2)); y = np.arange(len(T))[::-1]
ax.barh(y + 0.2, T.or_total_nucleo, 0.38, color=C1, label="Masacre frente a líder o firmante (núcleo)")
ax.barh(y - 0.2, T.or_instrumento, 0.38, color=C2, label="Parte del instrumento (mismo hecho, dos listas)")
ax.set_xscale("log"); ax.axvline(1, color="k", lw=0.6)
ax.set_xlim(0.25, 5); ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
ax.set_xticks([0.25, 0.5, 1, 2, 4]); ax.set_xticklabels(["0,25", "0,5", "1", "2", "4"])
ax.set_yticks(y); ax.set_yticklabels(["Todos los medios" if m == "todos los medios" else m.capitalize() for m in T.medios])
ax.set_xlabel("Razón de odds de nota localizada (escala logarítmica)"); ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, 1.22), ncol=1, fontsize=7)
guardar(fig, "g3_instrumento_y_cobertura")
print("listo")
