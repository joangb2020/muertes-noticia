"""Extendido, figura 4. Todos los años con un panel fijo.
(a) Panel de cinco medios, 2022 a 2026: porcentaje de víctimas de la lista sin nota localizada, con su intervalo de
identificación (cota inferior al conteo) y su intervalo de Wilson del 95 %.
(b) Masacres frente a los hechos de la lista del mismo año y el mismo panel: razón de odds de tener nota (logit con
efectos fijos de departamento y medio; intervalo de Wald con errores agrupados por hecho), 2022 a 2025.

Entradas: g01_por_anio.csv (marco P5), p12_por_anio.csv. Salida: salida/ext04.pdf, ext04.png, ext04_datos.csv.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402

ANIOS_OR = ("2022", "2023", "2024", "2025")


def dibujar():
    g = [r for r in E.leer_csv("g01_por_anio.csv") if r["marco"] == "P5" and r["periodo"] != "todo"]
    m = {r["anio"]: r for r in E.leer_csv("p12_por_anio.csv")}
    fig = plt.figure(figsize=(S.ANCHO, 6.4 * S.CM))
    gs = fig.add_gridspec(1, 2, wspace=0.32, left=0.075, right=0.985, top=0.83, bottom=0.15)
    ax, bx = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    filas = []
    for r in g:
        x = int(r["periodo"])
        p, c, lo, hi = (float(r[k]) for k in ("pct_sin_nota", "pct_cota_inferior", "ic_inf", "ic_sup"))
        if abs(p - c) > 1e-9:
            ax.plot([x, x], [c, p], color=S.VERDE_CLARO, lw=7, solid_capstyle="butt", zorder=2)
        S.remuestreo(ax, x, lo, hi, remate=0.08, vertical=True)
        S.conteo(ax, x, p, s=28)
        ax.text(x + 0.12, p, S.num(p, 1), ha="left", va="center", fontsize=S.T_CHICO)
        filas += [[f"g01_por_anio:P5:{x}:pct_sin_nota", round(p, 1), "punto"],
                  [f"g01_por_anio:P5:{x}:pct_cota_inferior", round(c, 1), "identificación"],
                  [f"g01_por_anio:P5:{x}:ic_inf", round(lo, 1), "Wilson"], [f"g01_por_anio:P5:{x}:ic_sup", round(hi, 1), "Wilson"]]
    ax.set_xticks([int(r["periodo"]) for r in g])
    ax.set_xlim(2021.5, 2026.6)
    ax.set_ylim(30, 70)
    ax.set_ylabel("% sin nota localizada")
    ax.yaxis.set_major_formatter(S.formato_coma(0))
    ax.grid(axis="y", color="#eef0f1", lw=0.6)
    ax.set_axisbelow(True)
    fig.text(0.012, 0.975, "a. Panel de cinco medios: víctimas sin nota", fontsize=S.T_TITULO, fontweight="bold", va="top")
    for a in ANIOS_OR:
        r = m[a]
        x = int(a)
        o, lo, hi = float(r["odds_ratio"]), float(r["ic_lo"]), float(r["ic_hi"])
        S.remuestreo(bx, x, lo, hi, remate=0.08, vertical=True, color=S.AZUL)
        S.conteo(bx, x, o, s=28, color=S.AZUL)
        bx.text(x + 0.12, o, S.num(o, 2), ha="left", va="center", fontsize=S.T_CHICO)
        filas += [[f"p12_por_anio:{a}:odds_ratio", round(o, 2), "punto"], [f"p12_por_anio:{a}:ic_lo", round(lo, 2), "Wald"],
                  [f"p12_por_anio:{a}:ic_hi", round(hi, 2), "Wald"]]
    bx.axhline(1, color=S.GRIS_MEDIO, lw=0.8, ls=(0, (3, 2)))
    bx.set_yscale("log")
    bx.set_yticks([1, 1.5, 2, 3, 4])
    bx.yaxis.set_major_formatter(S.formato_coma())
    bx.yaxis.set_minor_formatter(plt.NullFormatter())
    bx.set_ylim(0.9, 4.6)
    bx.set_xticks([int(a) for a in ANIOS_OR])
    bx.set_xlim(2021.5, 2025.7)
    bx.set_ylabel("Razón de odds de tener nota")
    bx.grid(axis="y", color="#eef0f1", lw=0.6)
    bx.set_axisbelow(True)
    fig.text(0.53, 0.975, "b. Masacres frente a hechos de la lista", fontsize=S.T_TITULO, fontweight="bold", va="top")
    S.guardar(fig, "ext04", filas)


if __name__ == "__main__":
    dibujar()
    print("ext04 lista;", E.informe_usadas())
