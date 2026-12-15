"""Figura 3. El anidamiento (NODF) y el nulo de márgenes fijos, de lo pequeño a la red real.
(a) Una matriz de juguete de 4 medios por 8 víctimas (datos inventados) con un par de NODF calculado.
(b) NODF de todas las matrices con los mismos márgenes, enumeradas, y el de la matriz de (a).
(c) La red real: NODF de las 20 000 redes del nulo (cadena de lazos) y el observado.

Entradas: juguete_matriz.csv, juguete_enumeracion.csv, juguete_resumen.csv (C1); nulo_lazos_estadisticos.csv y
nulo_lazos_observado.csv (C5).
Salida: salida/fig03.pdf, fig03.png, fig03_datos.csv.
"""
import collections
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402


def nodf_filas_columnas(A):
    """NODF (Almeida-Neto y otros, 2008) con la convención del repositorio (c04_nodf): las filas y columnas vacías
    quedan fuera, los pares de igual grado aportan cero, y se promedia sobre todos los pares restantes de filas y de
    columnas. Solo comprueba el valor de C1."""
    tot, par = 0.0, 0
    for X in (A, A.T):
        X = X[X.sum(1) > 0]
        k = X.sum(1)
        for i in range(len(k)):
            for j in range(i + 1, len(k)):
                par += 1
                a, b = (i, j) if k[i] >= k[j] else (j, i)
                if k[a] > k[b]:
                    tot += (X[a] & X[b]).sum() / k[b]
    return 100 * tot / par


def leer_juguete():
    """Matriz del juguete (medios en filas A a D, víctimas en columnas 1 a 8, en el orden de C1), NODF de las matrices
    enumeradas y resumen (medida, valor)."""
    filas = E.leer_csv("juguete_matriz.csv")
    vict = sorted({int(r["victima"]) for r in filas})
    medios = sorted({r["medio"] for r in filas})
    A = np.zeros((len(medios), len(vict)), dtype=int)
    for r in filas:
        A[medios.index(r["medio"]), vict.index(int(r["victima"]))] = int(r["valor"])
    valores = np.array([float(r["nodf"]) for r in E.leer_csv("juguete_enumeracion.csv")])
    resumen = {r["medida"]: float(r["valor"]) for r in E.leer_csv("juguete_resumen.csv")}
    return A, medios, vict, valores, resumen


def panel_matriz(ax, A, medios, vict, par):
    nf, nc = A.shape
    for i in range(nf):
        for j in range(nc):
            ax.add_patch(Rectangle((j, nf - 1 - i), 1, 1, facecolor=S.VERDE if A[i, j] else S.GRIS_CERO,
                                   edgecolor="white", linewidth=1.2))
    kf, kc = A.sum(1), A.sum(0)
    for i, k in enumerate(kf):
        ax.text(nc + 0.2, nf - 1 - i + 0.5, str(k), ha="left", va="center", fontsize=S.T_CHICO)
    for j, k in enumerate(kc):
        ax.text(j + 0.5, -0.15, str(k), ha="center", va="top", fontsize=S.T_CHICO)
        ax.text(j + 0.5, nf + 0.12, str(vict[j]), ha="center", va="bottom", fontsize=S.T_CHICO, color=S.TINTA_SUAVE)
    ax.text(nc + 0.2, -0.15, "grado", ha="left", va="top", fontsize=S.T_CHICO, color=S.TINTA_SUAVE)
    ax.text(-0.15, nf + 0.12, "víctima", ha="right", va="bottom", fontsize=S.T_CHICO, color=S.TINTA_SUAVE)
    ax.set_yticks(np.arange(nf) + 0.5)
    ax.set_yticklabels([f"medio {m}" for m in medios][::-1], fontsize=S.T_CHICO)
    ax.set_xticks([])
    ax.tick_params(length=0, pad=2)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlim(-0.1, nc + 1.3)
    ax.set_ylim(-2.6, nf + 0.8)
    ax.set_aspect("equal")
    # el par calculado (víctimas par_mayor y par_menor de C1)
    for v in par:
        j = vict.index(v)
        ax.add_patch(Rectangle((j + 0.04, 0.04), 0.92, nf - 0.08, facecolor="none", edgecolor=S.NARANJA,
                               linewidth=1.2, zorder=5))
    return kc


def dibujar():
    est = E.leer_csv("nulo_lazos_estadisticos.csv")
    obs = {r["estadistico"]: float(r["observado"]) for r in E.leer_csv("nulo_lazos_observado.csv")}
    v = np.array([float(r["v_nodf"]) for r in est])
    o = obs["v_nodf"]
    hay_j = E.existe("juguete_matriz.csv") and E.existe("juguete_enumeracion.csv")

    # dos filas: (a) y (b) arriba; (c) abajo a todo el ancho, para que ningún rótulo baje de 8 pt
    fig = plt.figure(figsize=(S.ANCHO, 11.6 * S.CM))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.0], wspace=0.30, left=0.075, right=0.985, top=0.90,
                          bottom=0.56)
    gc = fig.add_gridspec(1, 1, left=0.12, right=0.96, top=0.415, bottom=0.085)
    cx = fig.add_subplot(gc[0])
    filas = []

    if hay_j:
        ax, bx = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
        A, medios, vict, valores, res = leer_juguete()
        pm, pn = int(res["par_mayor"]), int(res["par_menor"])
        kc = panel_matriz(ax, A, medios, vict, (pm, pn))
        n0 = nodf_filas_columnas(A)
        assert abs(n0 - res["nodf_observado"]) < 1e-6, (n0, res["nodf_observado"])
        comunes, aporte = int(res["par_comunes"]), res["par_aporte"]
        km, kn = kc[vict.index(pm)], kc[vict.index(pn)]
        ax.set_title("a. Una matriz de juguete", fontsize=S.T_TITULO, loc="left", pad=4)
        ax.text(-0.1, -1.0, "Víctimas {} y {}: la {} comparte sus {} medios\ncon la {}, que tiene {}; el par aporta "
                "100 × {}/{} = {} %.\nLa víctima {}, sin nota, no entra en los pares.".format(
                    pm, pn, pn, kn, pm, km, comunes, kn, S.num(aporte, 0), vict[-1]),
                ha="left", va="top", fontsize=S.T_CHICO, color=S.NARANJA, linespacing=1.05)
        # (b) distribución exacta sobre las matrices con los mismos grados
        cuenta = collections.Counter(np.round(valores, 4))
        xs = np.array(sorted(cuenta))
        hs = np.array([cuenta[x] for x in xs])
        colores = [S.VERDE if x >= n0 - 1e-6 else S.GRIS_MEDIO for x in xs]
        bx.vlines(xs, 0, hs, colors=colores, lw=2.2)
        llegan = int((valores >= n0 - 1e-6).sum())
        assert llegan == int(res["llegan"]) and len(valores) == int(res["matrices"])
        p_ex = llegan / len(valores)
        ymax = hs.max() * 1.75
        bx.plot([res["media_nula"]] * 2, [0, ymax * 0.60], color=S.TINTA_SUAVE, lw=0.8, ls=(0, (3, 2)))
        bx.text(44.6, ymax * 0.985, "observado {}: una de las {}\nmatrices que alcanzan el máximo;\nproporción igual o mayor: {}/{} = {}".format(
            S.num(n0, 2), llegan, llegan, len(valores), S.num(p_ex, 3)), ha="left", va="top", fontsize=S.T_CHICO, color=S.VERDE,
            linespacing=1.05)
        bx.text(res["media_nula"] - 0.3, ymax * 0.57, "media\n{}".format(S.num(res["media_nula"], 2)), ha="right",
                va="top", fontsize=S.T_CHICO, color=S.TINTA_SUAVE, linespacing=1.05)
        bx.set_ylim(0, ymax)
        bx.set_title("b. Las {} matrices con esos mismos grados".format(len(valores)), fontsize=S.T_TITULO,
                     loc="left", pad=4)
        bx.set_xlabel("NODF total")
        bx.set_ylabel("Matrices")
        bx.xaxis.set_major_formatter(S.formato_coma(0))
        bx.yaxis.set_major_locator(plt.MaxNLocator(4, integer=True))
        filas += [["juguete_resumen:matrices", len(valores), "matrices enumeradas con esos grados"],
                  ["juguete_resumen:nodf_observado", round(n0, 2), "NODF de la matriz de (a)"],
                  ["juguete_resumen:media_nula", round(res["media_nula"], 2), "media de las matrices enumeradas"],
                  ["juguete_resumen:llegan", llegan, "matrices con NODF igual o mayor"],
                  ["juguete_resumen:p_exacto", round(p_ex, 3), "proporción exacta, igual o mayor"],
                  ["juguete_resumen:par_comunes", comunes, "par de (a)"],
                  ["juguete_resumen:par_aporte", round(aporte, 1), "aporte del par de (a)"]]
        for x, h in zip(xs, hs):
            filas.append([f"juguete_enumeracion:nodf={x}", int(h), "barras de (b)"])

    # (c) la red real
    lo, hi = np.quantile(v, [0.025, 0.975])
    cx.axvspan(lo, hi, color=S.GRIS_NULO, zorder=0, lw=0)
    cx.hist(v, bins=60, color=S.GRIS_MEDIO, edgecolor="white", linewidth=0.2, zorder=2)
    cx.axvline(v.mean(), color=S.TINTA_SUAVE, lw=0.8, zorder=3)
    cx.axvline(o, color=S.VERDE, lw=1.6, zorder=4)
    ymax = cx.get_ylim()[1]
    cx.text(o - 0.03, ymax * 1.16, "observado\n{}".format(S.num(o, 2)), ha="right", va="top", fontsize=S.T_CHICO,
            color=S.VERDE, fontweight="bold")
    cx.text(v.mean() + 0.06, ymax * 1.16, "media\n{}".format(S.num(v.mean(), 2)), ha="left", va="top",
            fontsize=S.T_CHICO, color=S.TINTA_SUAVE)
    cx.set_xlim(min(o, lo) - 0.45, np.ceil((hi + 0.2) * 4) / 4 + 0.08)
    cx.set_ylim(0, ymax * 1.18)
    cx.set_title("c. La red real frente a {} redes del nulo de márgenes fijos".format(S.num(len(v))), fontsize=S.T_TITULO, loc="left", pad=4)
    cx.set_xlabel("NODF total")
    cx.set_ylabel("Redes")
    cx.xaxis.set_major_locator(plt.MultipleLocator(0.25))
    cx.xaxis.set_major_formatter(S.formato_coma(2))
    cx.yaxis.set_major_formatter(S.formato_miles())
    cx.yaxis.set_major_locator(plt.MaxNLocator(4))
    filas += [["cifRedNodfVictimaObs", round(o, 2), "observado, línea verde"], ["nulo_lazos_estadisticos:v_nodf:media", round(v.mean(), 2), "media del nulo (lazos)"],
              ["nulo_lazos_estadisticos:v_nodf:q025", round(lo, 3), "banda 95 % central"],
              ["nulo_lazos_estadisticos:v_nodf:q975", round(hi, 3), "banda 95 % central"],
              ["nulo_lazos_estadisticos:n_redes", len(v), "redes del nulo"]]
    # títulos a la misma altura en los tres paneles
    for eje in fig.axes:
        t = eje.get_title(loc="left")
        if t:
            eje.set_title("", loc="left")
            x0 = 0.012 if t[:2] in ("a.", "c.") else eje.get_position().x0 - 0.05
            y0 = 0.47 if t.startswith("c.") else 0.975
            fig.text(x0, y0, t, ha="left", va="top",
                     fontsize=S.T_TITULO, fontweight="bold", linespacing=1.1)
    S.guardar(fig, "fig03", filas)


if __name__ == "__main__":
    dibujar()
    print("fig03 lista;", E.informe_usadas())
