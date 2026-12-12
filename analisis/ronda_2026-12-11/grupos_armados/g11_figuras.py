# g11: figuras del capitulo (PDF y PNG en figuras\). Solo agregados. Tamaño de impresion: 6,3 pulgadas de ancho (el ancho
# de texto con margenes de 2,5 cm), letra de 8 pt o mas al tamaño impreso. Sin notas dentro de la imagen: van en la leyenda.
#   F15_1: sin nota localizada en municipios en disputa y en el resto, en el nucleo (once medios) y en los dos paneles de
#          la serie de tiempo partidos en victimas del nucleo y de fuera del nucleo; escala comun.
#   F15_2: curva de especificaciones de la disputa en el nucleo (razones de odds) y, aparte, en puntos porcentuales.
#   F15_3: medio por familia (tres familias), razon observado sobre esperado con el nulo estratificado por departamento
#          (g09c, semilla 1); ** = estable en las tres semillas con q < 0,10; medios con menos de cinco victimas en gris.
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm, LinearSegmentedColormap

AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "tablas")
FIG = os.path.join(AQUI, "figuras")
os.makedirs(FIG, exist_ok=True)
TINTA, GRIS, GRIS_CLARO = "#1f2933", "#6b7280", "#c9ccd1"
CLARO, OSCURO = "#9ecae1", "#2171b5"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRIS, "axes.labelcolor": TINTA,
                     "xtick.color": TINTA, "ytick.color": TINTA, "axes.spines.top": False, "axes.spines.right": False,
                     "xtick.labelsize": 9.5, "ytick.labelsize": 9.5})
ANCHO = 6.3


def coma(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def guardar(fig, nombre):
    fig.savefig(os.path.join(FIG, nombre + ".pdf"), bbox_inches="tight")
    fig.savefig(os.path.join(FIG, nombre + ".png"), dpi=220, bbox_inches="tight")
    plt.close(fig)


# ------------------------------------------------------------------ F15_1
V = pd.read_csv(os.path.join(AQUI, "LOCAL", "victimas_presencia_LOCAL.csv"))
V["disputa"] = (V.I_n3_2022 >= 2).astype(int)
F = pd.read_csv(os.path.join(AQUI, "..", "serie_de_tiempo", "datos_LOCAL", "victimas_F8_LOCAL.csv"))
rng = np.random.default_rng(20261211)


def prop_ic(y, h, B=2000):
    g = pd.factorize(h)[0]; H = g.max() + 1
    num = np.bincount(g, weights=y, minlength=H); den = np.bincount(g, minlength=H)
    W = rng.multinomial(H, np.ones(H) / H, size=B)
    b = (W @ num) / np.maximum(W @ den, 1e-9)
    return y.mean(), np.quantile(b, .025), np.quantile(b, .975)


grupos = []
N = V[V.anio.isin([2024, 2025])]
grupos.append(("Once medios\nnúcleo", N.assign(y=(N.unos_nac == 0).astype(float))))
for m, et in [("P8", "Ocho medios"), ("P5", "Cinco medios")]:
    P = F[F.marco == m].merge(V[["id_victima", "disputa"]], on="id_victima")
    P = P.assign(y=P.sin_nota_alta.astype(float))
    grupos.append((f"{et}\nnúcleo", P[P.anio.isin([2024, 2025])]))
    grupos.append((f"{et}\nfuera del núcleo", P[~P.anio.isin([2024, 2025])]))
fig, ax = plt.subplots(figsize=(ANCHO, 2.9))
for k, (et, d) in enumerate(grupos):
    for j, (val, col) in enumerate([(0, CLARO), (1, OSCURO)]):
        x = d[d.disputa == val]
        p, lo, hi = prop_ic(x.y.values, x.id_hecho.values)
        xp = k + (j - 0.5) * 0.36
        ax.bar(xp, 100 * p, width=0.34, color=col, edgecolor="white", linewidth=1)
        ax.plot([xp, xp], [100 * lo, 100 * hi], color=TINTA, lw=0.9)
        ax.text(xp, 100 * hi + 1.5, coma(100 * p, 0), ha="center", va="bottom", fontsize=10, color=TINTA)
ax.set_xticks(range(len(grupos))); ax.set_xticklabels([g[0] for g in grupos], fontsize=9.5)
ax.set_ylabel("Sin nota localizada (%)")
ax.set_ylim(0, 75)
ax.grid(axis="y", color=GRIS_CLARO, lw=0.5); ax.set_axisbelow(True)
ax.bar(0, 0, color=CLARO, label="resto de municipios"); ax.bar(0, 0, color=OSCURO, label="municipios en disputa")
ax.legend(frameon=False, fontsize=9.5, loc="upper left")
guardar(fig, "F15_1_sin_nota_por_presencia")

# ------------------------------------------------------------------ F15_2 curva de especificaciones
CU = pd.read_csv(os.path.join(TAB, "g08b_curva.csv"))
orr = CU[CU.escala == "razón de odds"].reset_index(drop=True)
pp = CU[(CU.escala == "puntos porcentuales") & CU.ic_inf.notna()].reset_index(drop=True)
CORTO = {"sin controles": "Sin controles", "año y rol": "Año y rol", "año, rol y PDET": "Año, rol y PDET",
         "año, rol y capital": "Año, rol y capital", "año, rol y región": "Año, rol y región",
         "año, rol, PDET, capital y región (principal)": "Año, rol, PDET, capital y región",
         "principal más hecho de varias víctimas y figura pública": "Lo anterior, tamaño del hecho y figura pública",
         "logística condicional por departamento": "Condicional por departamento",
         "lineal, principal sin efectos fijos de departamento": "Lineal, sin efectos de departamento",
         "lineal, principal con efectos fijos de departamento": "Lineal, con efectos de departamento"}
fig, (a1, a2) = plt.subplots(2, 1, figsize=(ANCHO - 1.4, 4.0), gridspec_kw={"height_ratios": [len(orr), 2.6]})
for i, r in orr.iloc[::-1].reset_index(drop=True).iterrows():
    a1.plot([r.ic_inf, r.ic_sup], [i, i], color=OSCURO, lw=1.2); a1.plot(r.estimacion, i, "o", color=OSCURO, ms=4)
a1.axvline(1, color=TINTA, lw=0.8)
a1.set_xscale("log"); a1.set_xlim(0.5, 8); a1.set_xticks([0.5, 1, 2, 4, 8]); a1.set_xticklabels(["0,5", "1", "2", "4", "8"])
a1.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
a1.set_yticks(range(len(orr))); a1.set_yticklabels([CORTO[e] for e in orr.especificacion[::-1]], fontsize=9.5)
a1.set_xlabel("Razón de odds de la disputa")
a1.grid(axis="x", color=GRIS_CLARO, lw=0.5)
for i, r in pp.iloc[::-1].reset_index(drop=True).iterrows():
    a2.plot([r.ic_inf, r.ic_sup], [i, i], color=OSCURO, lw=1.2); a2.plot(r.estimacion, i, "o", color=OSCURO, ms=4)
a2.axvline(0, color=TINTA, lw=0.8)
a2.set_yticks(range(len(pp))); a2.set_yticklabels([CORTO[e].replace("Lineal, sin efectos de departamento", "Con región").replace("Lineal, con efectos de departamento", "Con efectos fijos de departamento") for e in pp.especificacion[::-1]], fontsize=9.5)
a2.set_ylim(-0.8, len(pp) - 0.2)
a2.set_xlabel("Diferencia en puntos porcentuales (modelo lineal con año, rol, PDET y capital)")
a2.set_xlim(-5, 25)
a2.grid(axis="x", color=GRIS_CLARO, lw=0.5)
fig.tight_layout()
guardar(fig, "F15_2_razones_de_odds")

# ------------------------------------------------------------------ F15_3
ruta = os.path.join(TAB, "g09c_medio_familia.csv")
MG = pd.read_csv(ruta, dtype={"observado": str, "victimas_del_medio": str})
fams = ["Clan del Golfo", "Disidencias", "ELN"]
cmap = LinearSegmentedColormap.from_list("div", ["#b35806", "#f1f1f1", "#2166ac"]); cmap.set_bad("#e5e7eb")
fig, axs = plt.subplots(1, 2, figsize=(ANCHO, 3.6), sharey=True)
for ax, v, tit in zip(axs, ["indepaz", "atribuye"], ["Presente según Indepaz (2022)", "Atribuida por la prensa"]):
    d = MG[MG.version == v]
    medios = list(dict.fromkeys(d.medio))
    Z = np.full((len(medios), 3), np.nan); txt = [["" for _ in fams] for _ in medios]
    for i, m in enumerate(medios):
        for j, f in enumerate(fams):
            r = d[(d.medio == m) & (d.familia == f)].iloc[0]
            marca = "**" if r.estable_departamento == 1 else ""
            if r.victimas_del_medio == "<5":
                txt[i][j] = "sin casos"
            elif r.observado == "<5":
                txt[i][j] = "<5" + marca
            else:
                Z[i, j] = r.razon_departamento_s1; txt[i][j] = coma(r.razon_departamento_s1, 2) + marca
    ax.imshow(np.ma.masked_invalid(np.log2(np.clip(Z, 0.25, 4))), cmap=cmap, norm=TwoSlopeNorm(0, -1.2, 1.2), aspect="auto")
    for i in range(len(medios)):
        for j in range(3):
            ax.text(j, i, txt[i][j], ha="center", va="center", fontsize=9, color=TINTA if txt[i][j] != "sin casos" else GRIS)
    ax.set_xticks(range(3)); ax.set_xticklabels(["Clan del\nGolfo", "Disidencias", "ELN"], fontsize=9.5)
    ax.set_yticks(range(len(medios))); ax.set_yticklabels(medios, fontsize=9.5)
    ax.set_title(tit, fontsize=10, color=TINTA)
    for s in ax.spines.values():
        s.set_visible(False)
fig.tight_layout()
guardar(fig, "F15_3_medio_por_familia")
print("figuras listas")
