# m13_figuras.py: figuras del capítulo de masacres. Sin red. Solo agregados.
#   F14.1 proporción de hechos observados con nota por medio, 2024 y 2025: masacres frente a hechos de la lista de líderes y
#         firmantes (máscara simétrica y regla de catálogo). Los cuatro medios alternativos van juntos en una barra (por medio,
#         algunos tienen menos de cinco hechos con nota y el porcentaje dejaría leer el conteo).
#   F14.2 la familia de contrastes de la red de masacres frente al nulo de márgenes fijos: z de cada contraste; en color los
#         que pasan la corrección de Holm sobre el valor p empírico (el z es descriptivo). Sin el conteo discreto de masacres
#         solo con alternativos, cuyo z no es interpretable.
import pathlib
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
FIG = AQUI / "figuras"; FIG.mkdir(exist_ok=True)
for f in FIG.glob("f14_grados_masacres_y_lideres.*"): f.unlink()
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
C1, C2 = "#1f5f8b", "#c0703a"
NOM = {"espectador": "El Espectador", "caracol": "Caracol Radio", "infobae": "Infobae", "blu": "Blu Radio", "cambio": "Cambio",
       "heraldo": "El Heraldo", "vanguardia": "Vanguardia", "alternativos": "Cuatro alternativos"}
ALT = ["lasilla", "las2orillas", "colombiainforma", "verdadabierta"]


def guardar(fig, nombre):
    fig.tight_layout(); fig.savefig(FIG / f"{nombre}.png", dpi=200); fig.savefig(FIG / f"{nombre}.pdf"); plt.close(fig)


pm = pd.read_csv(AQUI / "datos_LOCAL/m11_por_medio_LOCAL.csv")
pm = pm[pm.periodo == "2024-2025"].copy(); pm["medio"] = pm.medio.where(~pm.medio.isin(ALT), "alternativos")
pm = pm.groupby(["medio", "tipo"])[["size", "sum"]].sum().reset_index(); pm["pct"] = 100 * pm["sum"] / pm["size"]
w = pm.pivot(index="medio", columns="tipo", values="pct").sort_values("masacre")
fig, ax = plt.subplots(figsize=(6.2, 3.4)); y = np.arange(len(w))
ax.barh(y + 0.2, w["masacre"], 0.4, color=C1, label="Masacres"); ax.barh(y - 0.2, w["hecho de la lista"], 0.4, color=C2, label="Asesinatos de líderes y firmantes")
ax.set_yticks(y); ax.set_yticklabels([NOM[m] for m in w.index]); ax.set_xlabel("Hechos observados con nota localizada (%)")
ax.legend(frameon=False, loc="lower right"); guardar(fig, "f14_medios_masacres_y_lideres")

T = pd.read_csv(AQUI / "datos_LOCAL/salidas_LOCAL/m09_familia_n24_simetrica_LOCAL.csv")
T = T[T.clave != "solo_alt"].sort_values("z")
fig, ax = plt.subplots(figsize=(6.2, 4.0)); y = np.arange(len(T))
ax.barh(y, T.z, color=[C1 if p else "#9aa5ad" for p in T.pasa_holm]); ax.axvline(0, color="k", lw=0.6)
ax.axvline(2, color="#9aa5ad", lw=0.6, ls=":"); ax.axvline(-2, color="#9aa5ad", lw=0.6, ls=":")
ax.text(2.05, -0.9, "z = 2", fontsize=7, color="#6b757c")
ax.set_yticks(y); ax.set_yticklabels(T.contraste); ax.set_xlabel("z frente al nulo de márgenes fijos (20 000 redes)")
guardar(fig, "f14_familia_nulo")
print("figuras en", FIG)
