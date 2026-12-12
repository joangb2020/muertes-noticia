# x03: rehace la figura de la misma fotografía (articulo\figuras\F15_misma_foto.pdf) con el panel corregido
# tras las dos revisiones externas: «entre 3 y 9» pares comparten además el texto, según la regla. Copia de la pieza A de
# exposicion_2026-12\imagenes_nuevo\guiones\i10_figuras.py, que no se toca; lee el mismo JSON agregado (sin imágenes).
# Uso: python -I -X utf8 x03_figura_misma_foto.py
import json, math
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

FUENTE = Path("<raiz_de_trabajo>/exposicion_2026-12/imagenes_nuevo/datos_misma_foto.json")
OUT = Path(__file__).resolve().parent.parent.parent / "articulo" / "figuras"
TEAL, AMBAR = "#0c7466", "#a36a12"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.spines.top": False, "axes.spines.right": False})
def coma(x, d=0): return f"{x:.{d}f}".replace(".", ",")

A = json.loads(FUENTE.read_text(encoding="utf-8"))
fig = plt.figure(figsize=(16, 9), facecolor="white")
axn = fig.add_axes([0.0, 0.14, 0.52, 0.70])
axr = fig.add_axes([0.60, 0.47, 0.37, 0.30]); axt = fig.add_axes([0.58, 0.07, 0.40, 0.28])
NOMS = {"cambio": "Cambio", "caracol": "Caracol Radio", "espectador": "El Espectador", "heraldo": "El Heraldo",
        "infobae": "Infobae", "lasilla": "La Silla Vacía", "vanguardia": "Vanguardia"}
med = [NOMS[k] for k in ("caracol", "infobae", "espectador", "vanguardia", "heraldo", "lasilla", "cambio")]
n = len(med)
pos = {m: (math.cos(2 * math.pi * k / n + math.pi / 2), math.sin(2 * math.pi * k / n + math.pi / 2)) for k, m in enumerate(med)}
E = [r for r in A["matriz_victimas"] if r["medio_1"] in pos and r["medio_2"] in pos]
mx = max(r["victimas_en_ambos"] for r in E)
for r in E:
    (x1, y1), (x2, y2) = pos[r["medio_1"]], pos[r["medio_2"]]
    axn.plot([x1, x2], [y1, y2], color="#dedede", lw=1 + 30 * r["victimas_en_ambos"] / mx, zorder=1, solid_capstyle="round")
for r in E:
    if r["victimas_misma_foto"] > 0:
        (x1, y1), (x2, y2) = pos[r["medio_1"]], pos[r["medio_2"]]
        axn.plot([x1, x2], [y1, y2], color=TEAL, lw=1 + 30 * r["victimas_misma_foto"] / mx, zorder=2, solid_capstyle="round", alpha=0.9)
for m, (x, y) in pos.items():
    axn.scatter([x], [y], s=700, color="white", edgecolor="#333", zorder=3, lw=1.5)
    axn.text(x * 1.1 + (0.09 if x > 0.2 else -0.09 if x < -0.2 else 0), y * 1.1 + (0.13 if y > 0.9 else -0.13 if y < -0.8 else 0), m,
             ha="left" if x > 0.2 else "right" if x < -0.2 else "center", va="center", fontsize=14)
axn.set_xlim(-2.0, 1.9); axn.set_ylim(-1.35, 1.35); axn.axis("off")
axn.legend(handles=[Line2D([], [], color="#dedede", lw=9, label="víctimas con imagen en ambos medios"),
                    Line2D([], [], color=TEAL, lw=9, label="de ellas, con la misma foto en ambos")],
           loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False, fontsize=12)
tc = A["tasa_por_par_de_medios_segun_cobertura"]
et = ["2 o 3 medios", "4 o 5 medios", "6 medios o más"]
vals = [100 * tc[k]["tasa"] for k in et]
axr.bar(range(3), vals, color=["#9fc9c2", "#9fc9c2", TEAL], width=0.6)
for i, k in enumerate(et):
    axr.text(i, vals[i] + 0.8, f"{coma(vals[i], 1)} %", ha="center", fontsize=13, weight="bold")
    axr.text(i, 1.0, f"{tc[k]['pares_de_medios']} parejas", ha="center", fontsize=10, color="white" if i == 2 else "#1d4f48")
axr.set_xticks(range(3)); axr.set_xticklabels(["víctima en 2 o 3\nmedios", "en 4 o 5\nmedios", "en 6 medios\no más"], fontsize=11)
axr.tick_params(axis="x", pad=4); axr.set_ylim(0, 26); axr.set_yticks([])
axr.spines["left"].set_visible(False)
axr.set_title("Parejas de medios que usan la misma foto de la víctima", loc="left", fontsize=13)
x = A["cruce_foto_texto"]
axt.axis("off")
axt.text(0, 0.92, "Foto y texto compartidos coinciden poco, pero más que al azar", fontsize=13, weight="bold")
axt.text(0, 0.62, f"{x['foto1_texto0'] + x['foto1_texto1']}", fontsize=30, color=TEAL, weight="bold")
axt.text(0.22, 0.64, "pares de notas de medios distintos\ncon la misma foto de la víctima", fontsize=12, va="center")
axt.text(0, 0.22, "3 a 9", fontsize=30, color=AMBAR, weight="bold")
axt.text(0.28, 0.24, "de ellos comparten además el texto\n(según la regla de texto compartido)", fontsize=12, va="center")
p, q = A["de_esas_con_una_foto_repetida_entre_medios"], A["victimas_con_imagen_en_2_o_mas_medios"]
fig.text(0.02, 0.95, "La misma foto de la víctima circula entre medios", fontsize=23, weight="bold")
fig.text(0.02, 0.905, f"{p} de {q} víctimas con imagen en dos o más medios ({coma(100 * p / q, 1)} %) aparecen con la misma fotografía "
         f"en al menos dos de ellos.", fontsize=14, color="#444")
fig.text(0.02, 0.015, "Núcleo 2024 y 2025, imagen principal declarada por la nota (902 notas de nueve medios; sin Blu Radio ni Colombia Informa, imagen no disponible).\n"
         "Misma foto: huella visual con búsqueda de recorte y revisión de los casos dudosos. Grosor proporcional al número de víctimas.",
         fontsize=10, color="#666")
fig.savefig(OUT / "F15_misma_foto.pdf", facecolor="white")
plt.close(fig)
print("->", OUT / "F15_misma_foto.pdf")
