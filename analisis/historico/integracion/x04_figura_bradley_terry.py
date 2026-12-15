# x04: figura de Bradley y Terry reestimada (V4): máxima verosimilitud con suma cero sobre los ocho medios con alguna
# victoria, intervalos del 95 % por 500 remuestreos de hechos (columnas mle_* de texto_tiempo\tablas\
# bt_fuerzas_reestimadas.csv). Los dos medios sin victorias van como conteo, sin fuerza.
# Uso: python -I -X utf8 x04_figura_bradley_terry.py  ->  articulo\figuras\bradley_terry_v4.pdf
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = Path(__file__).resolve().parent
CSV = AQUI.parent / "texto_tiempo" / "tablas" / "bt_fuerzas_reestimadas.csv"
OUT = AQUI.parent.parent / "articulo" / "figuras" / "bradley_terry_v4.pdf"
NOM = {"caracol": "Caracol Radio", "blu": "Blu Radio", "heraldo": "El Heraldo", "infobae": "Infobae",
       "lasilla": "La Silla Vacía", "vanguardia": "Vanguardia", "cambio": "Cambio", "espectador": "El Espectador",
       "verdadabierta": "Verdad Abierta", "las2orillas": "Las2orillas"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
coma = lambda x, d=2: f"{x:.{d}f}".replace(".", ",").replace("-", "−")

with open(CSV, encoding="utf-8") as f:
    R = list(csv.DictReader(f))
con = sorted([r for r in R if r["mle_centrada8"] != "NA"], key=lambda r: float(r["mle_centrada8"]))
sin = [r for r in R if r["mle_centrada8"] == "NA"]
fig, ax = plt.subplots(figsize=(8.5, 4.6))
for i, r in enumerate(con):
    e, lo, hi = float(r["mle_centrada8"]), float(r["mle_inf"]), float(r["mle_sup"])
    ax.plot([lo, hi], [i, i], color="#0c7466", lw=2.2)
    ax.plot([e], [i], "o", color="#0c7466", ms=7)
    g, p = int(r["gana"]), int(r["pierde"])
    ax.text(1.62, i, f"{g} de {g + p}", va="center", fontsize=10, color="#444")
ax.axvline(0, color="#999", lw=1, ls="--")
ax.set_yticks(range(len(con)))
ax.set_yticklabels([NOM[r["medio"]] for r in con])
ax.set_xlim(-1.4, 1.95)
ax.set_xticks([-1, -0.5, 0, 0.5, 1, 1.5])
ax.set_xticklabels([coma(t, 1) for t in [-1, -0.5, 0, 0.5, 1, 1.5]])
ax.set_xlabel("Fuerza para llegar primero (escala logarítmica; 0 = promedio de los ocho medios)")
ax.text(1.62, len(con) - 0.35, "gana", fontsize=10, color="#444", weight="bold")
nota = "; ".join(f"{NOM[r['medio']]}, 0 de {int(r['gana']) + int(r['pierde'])}" for r in sin)
fig.text(0.01, 0.01, f"Sin victorias y sin fuerza finita: {nota}.", fontsize=9, color="#555")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(OUT)
print("->", OUT)
