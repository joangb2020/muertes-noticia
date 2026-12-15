"""Figura 6. (a) Bondad de ajuste por simulación de cuatro modelos en cinco estadísticos, con la máscara de la red.
(b) Estimadores de captura y recaptura (tratamiento i) frente al conteo de 64 y su intervalo de identificación.

Entradas: 01_simetrica_bondad_ajuste.csv (500 redes simuladas por modelo), p3_tabla_estimadores.csv, cifras/cifras.csv.
Salida: salida/fig06.pdf, fig06.png, fig06a_datos.csv, fig06b_datos.csv.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402

# variantes del Modelo 2 (logística mixta): nombres del texto; entre paréntesis, el nombre de la tabla de origen
# variantes del Modelo 2 (logística mixta): (nombre en la tabla de origen, subíndice, primera línea, segunda línea)
MODELOS = [("M1", "0", ": sin", "heterogeneidad"),
           ("M2", "σ", ": heterogeneidad", "entre víctimas"),
           ("M2c", "σc", ": más la", "cercanía regional"),
           ("M4h", "h", ": el hecho", "como unidad")]


def etiqueta_variante(fig, ax, y, sub, l1, l2, x0=0.012):
    """«L» en cursiva con su subíndice a 8 pt (sin reducir) y el resto del rótulo, alineados a la izquierda."""
    from matplotlib.transforms import blended_transform_factory
    tr = blended_transform_factory(fig.transFigure, ax.transData)
    t1 = ax.text(x0, y + 0.21, "L", transform=tr, fontsize=S.T_BASE, style="italic", ha="left", va="center")
    t2 = ax.annotate(sub, xy=(1.0, 0.0), xycoords=t1, xytext=(0.4, 0.0), textcoords="offset points",
                     fontsize=S.T_CHICO, ha="left", va="center")
    ax.annotate(l1, xy=(1.0, 0.5), xycoords=(t2, t1), xytext=(0.3, 0.0), textcoords="offset points",
                fontsize=S.T_BASE, ha="left", va="center")
    ax.text(x0, y - 0.23, l2, transform=tr, fontsize=S.T_BASE, ha="left", va="center")


ESTAD = [("sin_nota", "Víctimas sin nota", 0),
         ("seis_o_mas", "Víctimas con seis\nmedios o más", 0),
         ("coincidencia_hecho", "Coincidencia dentro\ndel hecho", 2),
         ("cercania", "Cercanía regional\n(aristas)", 0),
         ("nodf_proy", "NODF total", 2)]
CAPTURA = [("Mt", "Efecto por medio", "capMt"),
           ("M0", "Sin heterogeneidad", "capMcero"),
           ("lcmcr", "Clases latentes bayesianas", "capLC"),
           ("chao", "Cota inferior de Chao", "capChao"),
           ("Mth Darroch", "Cuasisimetría de Darroch", "capDarroch"),
           ("cobertura", "Cobertura de muestra", "capCob"),
           ("rasch_ht", "Rasch con efecto normal", "capRasch")]
NARANJA_CLARO = "#f1cfa8"


def dibujar():
    bond = [r for r in E.leer_csv("01_simetrica_bondad_ajuste.csv") if r["mascara"] == "simetrica"]
    tab = {(r["modelo"], r["estadistico"]): r for r in bond}
    cap = {r["id"]: r for r in E.leer_csv("p3_tabla_estimadores.csv") if r["tratamiento"] == "i"}
    sn, cota = E.cifra("sinNota"), E.cifra("cotaInferior")

    fig = plt.figure(figsize=(S.ANCHO, 12.2 * S.CM))
    ga = fig.add_gridspec(1, len(ESTAD), wspace=0.16, left=0.175, right=0.985, top=0.855, bottom=0.565)
    gb = fig.add_gridspec(1, 1, left=0.245, right=0.985, top=0.385, bottom=0.085)
    filas_a = []
    ny = len(MODELOS)
    for j, (est, nom, dec) in enumerate(ESTAD):
        ax = fig.add_subplot(ga[j])
        obs = float(tab[(MODELOS[0][0], est)]["observado"])
        lo_all = min(float(tab[(m, est)]["q025"]) for m, *_r in MODELOS)
        hi_all = max(float(tab[(m, est)]["q975"]) for m, *_r in MODELOS)
        lo_all, hi_all = min(lo_all, obs), max(hi_all, obs)
        pad = 0.08 * (hi_all - lo_all)
        for i, (m, *_r) in enumerate(MODELOS):
            r = tab[(m, est)]
            q1, q2, med = float(r["q025"]), float(r["q975"]), float(r["media_sim"])
            y = ny - 1 - i
            construccion = (m == "M4h" and est == "coincidencia_hecho")
            dentro = q1 <= obs <= q2
            if construccion:
                ax.text(obs - 0.04 * (hi_all - lo_all), y, "*", ha="right", va="center", fontsize=S.T_BASE,
                        color=S.TINTA_SUAVE, fontweight="bold")
            else:
                col = S.GRIS_NULO if dentro else NARANJA_CLARO
                w = max(q2 - q1, 0.006 * (hi_all - lo_all))
                ax.add_patch(Rectangle((q1, y - 0.28), w, 0.56, facecolor=col,
                                       edgecolor="none" if dentro else S.NARANJA, linewidth=0.6, zorder=1))
                ax.plot([med, med], [y - 0.28, y + 0.28], color=S.TINTA_SUAVE, lw=0.8, zorder=2)
            filas_a.append([f"01_simetrica_bondad_ajuste:{m}:{est}:q025", round(q1, 4), "banda 95 % central de 500 redes"])
            filas_a.append([f"01_simetrica_bondad_ajuste:{m}:{est}:q975", round(q2, 4), "banda 95 % central de 500 redes"])
            filas_a.append([f"01_simetrica_bondad_ajuste:{m}:{est}:media_sim", round(med, 4), "media de las simulaciones"])
        filas_a.append([f"01_simetrica_bondad_ajuste:{est}:observado", round(obs, 4), "línea: observado (máscara de la red)"])
        ax.axvline(obs, color=S.VERDE, lw=1.4, zorder=3)
        ax.set_xlim(lo_all - pad, hi_all + pad)
        ax.set_ylim(-0.6, ny - 0.45)
        ax.set_yticks(range(ny))
        if j == 0:
            ax.set_yticklabels([])
            for i, (_m, sub, l1, l2) in enumerate(MODELOS):
                etiqueta_variante(fig, ax, ny - 1 - i, sub, l1, l2)
        else:
            ax.set_yticklabels([])
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        ax.xaxis.set_major_locator(plt.MaxNLocator(3))
        ax.xaxis.set_major_formatter(S.formato_coma(0 if est == "nodf_proy" else (dec if dec else 0)))
        ax.set_title(nom, fontsize=S.T_CHICO, fontweight="normal", loc="center", color=S.TINTA, pad=12,
                     linespacing=1.0)
        ax.text(0.5, 1.0, "observado: " + S.num(obs, dec), ha="center", va="bottom", fontsize=S.T_CHICO, color=S.VERDE,
                fontweight="bold", transform=ax.transAxes)
        for yy in range(ny):
            ax.axhline(yy, color="#f1f3f4", lw=0.5, zorder=0)
    fig.text(0.985, 0.505, "* impuesta por construcción. La variante con el hecho se simula por hechos y se proyecta a las víctimas.", ha="right", va="center", fontsize=S.T_CHICO,
             color=S.TINTA_SUAVE)
    fig.text(0.012, 0.975, "a. Bondad de ajuste por simulación: 500 redes por variante, con la máscara de la red",
             fontsize=S.T_TITULO, fontweight="bold", ha="left", va="top")

    # ---------------- (b) captura y recaptura
    bx = fig.add_subplot(gb[0])
    filas_b = []
    ny = len(CAPTURA)
    xmax = 215
    bx.add_patch(Rectangle((cota, -0.6), sn - cota, ny + 0.2, facecolor=S.VERDE_CLARO, edgecolor="none", zorder=0, alpha=0.55))
    bx.axvline(sn, color=S.VERDE, lw=1.4, zorder=1)
    bx.text(sn + 1.5, ny - 0.45, "recuento de la lista: {} (identificación de {} a {})".format(S.num(sn), S.num(cota), S.num(sn)),
            ha="left", va="center", fontsize=S.T_CHICO, color=S.VERDE, fontweight="bold")
    for i, (cid, lab, macro) in enumerate(CAPTURA):
        r = cap[cid]
        f0, lo, hi = float(r["f0"]), float(r["lo"]), float(r["hi"])
        y = ny - 1 - i
        S.remuestreo(bx, y, lo, hi, color=S.AZUL, remate=0.16, lw=1.0)
        S.conteo(bx, f0, y, color=S.AZUL, s=24)
        d = 0 if cid == "lcmcr" else 1
        bx.text(hi + 3, y, "{} ({} a {})".format(S.num(f0, d), S.num(lo, d), S.num(hi, d)), ha="left", va="center",
                fontsize=S.T_CHICO, color=S.TINTA)
        filas_b += [[macro, round(f0, 1) if d else round(f0), lab + ": estimación"],
                    [f"p3_tabla_estimadores:i:{cid}:lo", round(lo, 1), lab + ": extremo inferior del intervalo del 95 %"],
                    [f"p3_tabla_estimadores:i:{cid}:hi", round(hi, 1), lab + ": extremo superior del intervalo del 95 %"]]
    filas_b += [[E.k("sinNota"), sn, "línea: conteo"], [E.k("cotaInferior"), cota, "banda de identificación"]]
    bx.set_yticks(range(ny))
    bx.set_yticklabels([lab for _, lab, _ in CAPTURA][::-1], fontsize=S.T_BASE)
    bx.tick_params(axis="y", length=0)
    bx.spines["left"].set_visible(False)
    bx.set_ylim(-0.6, ny - 0.1)
    bx.set_xlim(0, xmax)
    bx.set_xticks(range(0, 161, 20))
    bx.grid(axis="x", color="#eef0f1", lw=0.6)
    bx.set_axisbelow(True)
    bx.set_xlabel("Víctimas sin nota estimadas desde las 354 con alguna nota")
    fig.text(0.012, 0.455, "b. Si solo se tuviera la prensa: estimadores de captura y recaptura con los once medios como listas",
             fontsize=S.T_TITULO, fontweight="bold", ha="left", va="top")
    S.guardar(fig, "fig06", filas_por_archivo={"fig06a": filas_a, "fig06b": filas_b})


if __name__ == "__main__":
    dibujar()
    print("fig06 lista;", E.informe_usadas())
