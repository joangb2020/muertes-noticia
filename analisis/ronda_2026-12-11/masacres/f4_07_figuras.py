# f4_07_figuras.py: dos figuras del piloto, con el estilo de las figuras del borrador (DejaVu Sans 9, grises, coma decimal).
# Lee red_medios_comparada.csv y contraste_nodos_LOCAL.csv (solo agregados en la figura). Escribe figuras\*.png y *.pdf.
import pathlib
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = pathlib.Path("<raiz_de_trabajo>/<carpeta_de_estudios>/masacres")
(AQUI / "figuras").mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.formatter.use_locale": False})
NOMBRES = {"blu": "Blu Radio", "cambio": "Cambio", "caracol": "Caracol Radio", "colombiainforma": "Colombia Informa",
           "espectador": "El Espectador", "heraldo": "El Heraldo", "infobae": "Infobae", "las2orillas": "Las2orillas",
           "lasilla": "La Silla Vacía", "vanguardia": "Vanguardia", "verdadabierta": "Verdad Abierta"}
coma = lambda x, d=0: f"{x:.{d}f}".replace(".", ",")

# ---------- figura 1: por medio
MD = pd.read_csv(AQUI / "red_medios_comparada.csv")
w = MD.pivot(index="medio", columns="red", values="pct")
w = w.sort_values("Líderes y firmantes, hecho como nodo")
fig, a = plt.subplots(figsize=(6.2, 3.8))
y = np.arange(len(w))
a.barh(y + 0.2, w["Masacres (piloto)"], height=0.38, color="#1f1f1f", label="Masacres (piloto, 154)")
a.barh(y - 0.2, w["Líderes y firmantes, hecho como nodo"], height=0.38, color="#aaaaaa", label="Hechos de la lista de líderes y firmantes (398)")
a.set_yticks(y); a.set_yticklabels([NOMBRES[m] for m in w.index])
a.set_xlabel("Hechos con nota localizada, % de los observados en el medio")
a.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: coma(v)))
a.legend(frameon=False, loc="lower right")
a.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
for ext in ("png", "pdf"): fig.savefig(AQUI / "figuras" / f"f4_medios_masacres_y_lideres.{ext}", dpi=200, bbox_inches="tight")

# ---------- figura 2: distribución del número de medios con nota
N = pd.read_csv(AQUI / "contraste_nodos_LOCAL.csv")
fig, a = plt.subplots(figsize=(6.2, 3.0))
k = np.arange(0, 12)
for tipo, col, dx, et in (("masacre", "#1f1f1f", 0.2, "Masacres (piloto)"), ("hecho de la lista", "#aaaaaa", -0.2, "Hechos de la lista, sin los que coinciden con una masacre")):
    s = N[N.tipo == tipo].unos
    f = s.value_counts().reindex(k, fill_value=0) / len(s) * 100
    a.bar(k + dx, f.values, width=0.38, color=col, label=f"{et} ({len(s)})")
a.set_xticks(k); a.set_xlabel("Medios con nota localizada (de once)"); a.set_ylabel("% de los hechos")
a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: coma(v)))
a.legend(frameon=False, loc="upper right"); a.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
for ext in ("png", "pdf"): fig.savefig(AQUI / "figuras" / f"f4_grados_masacres_y_lideres.{ext}", dpi=200, bbox_inches="tight")
print("figuras escritas")
