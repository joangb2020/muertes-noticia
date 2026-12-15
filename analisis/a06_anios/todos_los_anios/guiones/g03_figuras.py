# G2, paso g03: figuras agregadas (PDF y PNG) para el informe y la presentación. Sin datos por víctima.
# Entradas: datos_LOCAL/g01_num_LOCAL.csv (solo se usan porcentajes y totales por año), tablas/g02_nulo_*.csv,
# tablas/g05_escalera_anio.csv y, si existe, tablas/g14_anteriores.csv (panel aparte de años anteriores).
# Salidas: figuras/pdf/G2_*.pdf y figuras/png/G2_*.png
import os, numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
G2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/"
for d in ("figuras/pdf", "figuras/png"): os.makedirs(G2 + d, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.formatter.use_locale": False})
AZUL, NARANJA, GRIS, VERDE = "#2a6f97", "#d17a22", "#8a8a8a", "#4c8c4a"
coma = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")
fmt_coma = matplotlib.ticker.FuncFormatter(lambda x, p: coma(x, 0) if float(x).is_integer() else coma(x, 1))


def guarda(fig, nombre):
    fig.savefig(G2 + f"figuras/pdf/{nombre}.pdf", bbox_inches="tight"); fig.savefig(G2 + f"figuras/png/{nombre}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


N = pd.read_csv(G2 + "datos_LOCAL/g01_num_LOCAL.csv", dtype={"periodo": str})
ANT = None   # los años anteriores van en su propia figura (G2_5), con el puente de primera pasada

# ---- G2.1: sin nota localizada por año, panel de cinco y de ocho medios, con intervalo de Wilson y cota inferior
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8), gridspec_kw={"width_ratios": [1.25, 1]})
for marco, col, lab, dx in (("P5", AZUL, "Cinco medios (panel largo)", -0.1), ("P8", NARANJA, "Ocho medios (panel ancho)", 0.1)):
    d = N[(N.marco == marco) & (N.periodo != "todo")].copy()
    if marco == "P8": d = d[d.periodo != "2023"]
    x = d.periodo.astype(int) + dx
    ax[0].errorbar(x, d.pct_sin_nota, yerr=[d.pct_sin_nota - d.ic_inf, d.ic_sup - d.pct_sin_nota], fmt="o-", color=col, capsize=3, label=lab)
    ax[0].scatter(x, d.pct_cota_inferior, marker="_", s=120, color=col, zorder=3)
    ax[1].plot(d.periodo.astype(int), d.densidad, "o-", color=col, label=lab)
if ANT is not None:
    a = ANT[ANT.periodo != "todo"]
    ax[0].errorbar(a.periodo.astype(int) - 0.1, a.pct_sin_nota, yerr=[a.pct_sin_nota - a.ic_inf, a.ic_sup - a.pct_sin_nota], fmt="o", mfc="white",
                   color=AZUL, capsize=3, label="Cinco medios, primera pasada (panel aparte)")
    ax[1].plot(a.periodo.astype(int), a.densidad, "o", mfc="white", color=AZUL)
ax[0].set_ylabel("Víctimas sin nota localizada (%)"); ax[0].set_ylim(0, 70); ax[0].yaxis.set_major_formatter(fmt_coma)
ax[0].set_title("Sin nota localizada; raya: cota inferior", loc="left", fontsize=10)
ax[1].set_ylabel("Densidad (celdas con nota / observadas)"); ax[1].set_ylim(0, 0.32)
ax[1].yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, p: coma(x, 2)))
ax[1].set_title("Densidad de la red", loc="left", fontsize=10)
for a_ in ax: a_.set_xlabel("Año del hecho"); a_.set_xticks(sorted(set(range(2021 if ANT is not None else 2022, 2027))))
ax[0].legend(frameon=False, fontsize=8, loc="lower left")
fig.text(0, -0.04, "Niveles comparables solo dentro de cada panel. 2026 hasta septiembre. Ocho medios: desde 2024 (2023 solo trae el último trimestre).",
         fontsize=8, color=GRIS)
guarda(fig, "G2_1_sin_nota_y_densidad")

# ---- G2.2: z frente al nulo de márgenes fijos por año (hecho, región, cercanía)
T = pd.concat([pd.read_csv(G2 + f"tablas/g02_nulo_{m}.csv", dtype={"periodo": str}) for m in ("P5", "P8", "M11obs") if os.path.exists(G2 + f"tablas/g02_nulo_{m}.csv")])
nom = {"hom_hecho": "Co-cobertura dentro del hecho", "hom_region": "Homofilia por región", "cercania": "Cercanía regional"}
col = {"P5": AZUL, "P8": NARANJA, "M11obs": VERDE}; labm = {"P5": "Cinco medios", "P8": "Ocho medios", "M11obs": "Once medios observados (cambia con el año)"}
dxm = {"P5": -0.18, "P8": 0, "M11obs": 0.18}
fig, ax = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
orden = ["2022", "2023", "2024", "2025", "2026", "todo"]
for k, (e, t) in enumerate(nom.items()):
    for m in col:
        d = T[(T.marco == m) & (T.estadistico == e)].copy()
        if m == "P8": d = d[d.periodo != "2023"]
        d = d[d.z.notna()]
        x = [orden.index(p) + dxm[m] for p in d.periodo]
        ax[k].scatter(x, d.z, color=col[m], s=28, label=labm[m] if k == 0 else None, zorder=3)
    ax[k].axhline(1.96, color=GRIS, lw=0.8, ls="--"); ax[k].axhline(0, color=GRIS, lw=0.6)
    ax[k].set_xticks(range(len(orden))); ax[k].set_xticklabels(["2022", "2023", "2024", "2025", "2026", "Todo"], fontsize=8)
    ax[k].set_title(t, loc="left", fontsize=10)
ax[0].set_ylabel("z frente al nulo de márgenes fijos"); ax[0].yaxis.set_major_formatter(fmt_coma)
fig.legend(frameon=False, fontsize=8, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.08))
fig.text(0, -0.13, "Línea discontinua: z = 1,96. Nulo: cadena de lazos sin cuerdas, 2 000 redes por año, máscara de cada año. 2023 casi no tiene hechos de varias víctimas.",
         fontsize=8, color=GRIS)
guarda(fig, "G2_2_red_frente_al_nulo")

# ---- G2.3: brecha PDET y de capitales por año
fig, ax = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
for k, (b, t) in enumerate((("pdet", "Brecha PDET (PDET menos no PDET)"), ("capital", "Brecha de capitales (capital menos resto)"))):
    for marco, c, dx in (("P5", AZUL, -0.1), ("P8", NARANJA, 0.1), ("NUCLEO", GRIS, 0.0)):
        d = N[(N.marco == marco) & (N.periodo != "todo")]
        if marco == "P8": d = d[d.periodo != "2023"]
        if marco == "NUCLEO": continue
        x = d.periodo.astype(int) + dx
        ax[k].errorbar(x, d[f"brecha_{b}"], yerr=[d[f"brecha_{b}"] - d[f"brecha_{b}_inf"], d[f"brecha_{b}_sup"] - d[f"brecha_{b}"]], fmt="o",
                       color=c, capsize=3, label={"P5": "Cinco medios", "P8": "Ocho medios"}[marco] if k == 0 else None)
        tt = N[(N.marco == marco) & (N.periodo == "todo")].iloc[0]
        ax[k].errorbar([2027.2 + dx], [tt[f"brecha_{b}_estrat"]], yerr=[[tt[f"brecha_{b}_estrat"] - tt[f"brecha_{b}_estrat_inf"]], [tt[f"brecha_{b}_estrat_sup"] - tt[f"brecha_{b}_estrat"]]],
                       fmt="D", color=c, capsize=3)
    nu = N[(N.marco == "NUCLEO") & (N.periodo == "todo")].iloc[0]
    ax[k].errorbar([2027.2 + 0.3], [nu[f"brecha_{b}"]], yerr=[[nu[f"brecha_{b}"] - nu[f"brecha_{b}_inf"]], [nu[f"brecha_{b}_sup"] - nu[f"brecha_{b}"]]],
                   fmt="s", color="black", capsize=3, label="Núcleo, once medios (2024 y 2025)" if k == 0 else None)
    ax[k].axhline(0, color=GRIS, lw=0.8); ax[k].set_title(t, loc="left", fontsize=10)
    ax[k].set_xticks([2022, 2023, 2024, 2025, 2026, 2027.35]); ax[k].set_xticklabels(["2022", "2023", "2024", "2025", "2026", "Todo"])
ax[0].set_ylabel("Puntos de sin nota localizada"); ax[0].yaxis.set_major_formatter(fmt_coma)
fig.legend(frameon=False, fontsize=8, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.08))
fig.text(0, -0.13, "Intervalos del 95 % por remuestreo de municipios. «Todo»: brecha estratificada por año (rombos).", fontsize=8, color=GRIS)
guarda(fig, "G2_3_brechas_territorio")

# ---- G2.4: medios regionales y locales por año: escalera de sin nota
E = pd.read_csv(G2 + "tablas/g05_escalera_anio.csv")
num = lambda s: pd.to_numeric(s, errors="coerce")
fig, ax = plt.subplots(figsize=(7.5, 3.6))
pasos = [("once_medios_M11obs", "Once medios observados"), ("mas_capa_regional", "+ ocho regionales y locales"), ("mas_pulzo", "+ Pulzo (2022 y 2023)"),
         ("mas_archivo_internet_F2", "+ notas del archivo de Internet (2022 y 2023)")]
w = 0.2
for j, (c, l) in enumerate(pasos):
    y = 100 * num(E[c]) / E.victimas
    ax.bar(E.anio + (j - 1.5) * w, y, width=w, color=[AZUL, VERDE, NARANJA, GRIS][j], label=l)
ax.set_ylabel("Víctimas sin nota localizada (%)"); ax.yaxis.set_major_formatter(fmt_coma); ax.set_xticks(E.anio)
ax.legend(frameon=False, fontsize=8, loc="upper right"); ax.set_title("Lo que agregan los medios regionales y locales, por año", loc="left", fontsize=10)
fig.text(0, -0.06, "El marco de once medios cambia con el año (Caracol, Infobae, La Silla Vacía y El Heraldo entran después): los niveles no se comparan entre años.",
         fontsize=8, color=GRIS)
guarda(fig, "G2_4_medios_locales")
# ---- G2.5: panel aparte de años anteriores y puente (solo primera pasada en todos los años)
if os.path.exists(G2 + "tablas/g14_puente.csv"):
    Q = pd.read_csv(G2 + "tablas/g14_puente.csv", dtype={"periodo": str})
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for k, pan in enumerate(("P5", "P4")):
        for fu, c, mk, lab in (("base completa (P5)", GRIS, "s", "Base 2022 a 2026, lectura completa"),
                               ("base, solo primera pasada", AZUL, "o", "Base 2022 a 2026, solo primera pasada"),
                               ("primera pasada", NARANJA, "D", "Años anteriores, primera pasada (panel aparte)")):
            d = Q[(Q.panel == pan) & Q.fuente.str.startswith(fu)].sort_values("periodo")
            if not len(d): continue
            x = d.periodo.astype(int)
            ax[k].errorbar(x, d.pct_sin_nota, yerr=[d.pct_sin_nota - d.ic_inf, d.ic_sup - d.pct_sin_nota], fmt=mk + ("-" if fu != "primera pasada" else ""),
                           color=c, capsize=3, label=lab if k == 0 else None)
        ax[k].set_title({"P5": "Cinco medios", "P4": "Cuatro medios (sin Vanguardia)"}[pan], loc="left", fontsize=10)
        ax[k].set_xlabel("Año del hecho"); ax[k].set_xticks(range(2019, 2027))
    ax[0].set_ylabel("Víctimas sin nota localizada (%)"); ax[0].set_ylim(0, 90); ax[0].yaxis.set_major_formatter(fmt_coma)
    fig.legend(frameon=False, fontsize=8, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.08))
    fig.text(0, -0.13, "Intervalos de Wilson del 95 %. Los años anteriores a 2022 se leyeron solo con la primera pasada; se comparan con la línea azul, no con la gris.",
             fontsize=8, color=GRIS)
    guarda(fig, "G2_5_anios_anteriores")
print("figuras escritas")
