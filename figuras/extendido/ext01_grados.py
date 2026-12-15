"""Extendido, figura 1. Grados de la red bipartita del núcleo 2024 y 2025 con la máscara de la base.
(a) Víctimas según el número de medios con nota (de 0 a 11), con las casillas de 1 a 4 como «<5».
(b) Cada medio: víctimas con nota, en cero y sin observar (suman 418).

Entradas: celdas_base.csv y medios_base.csv. Salida: salida/ext01.pdf, ext01.png, ext01_datos.csv.
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "corto"))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402
from fig01_matriz import matriz_observada  # noqa: E402


def dibujar():
    M, medios, nombres = matriz_observada()
    gv = (M == 1).sum(0)
    cuenta = collections.Counter(gv.tolist())
    ks = list(range(0, M.shape[0] + 1))
    hs = [cuenta.get(k, 0) for k in ks]

    fig = plt.figure(figsize=(S.ANCHO, 7.0 * S.CM))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.25], wspace=0.55, left=0.075, right=0.975, top=0.85, bottom=0.17)
    ax, bx = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    filas = []
    # (a) grados de las víctimas; las barras de 1 a 4 se dibujan a altura 4 con rayado y rótulo «<5»
    for k, h in zip(ks, hs):
        chica = 1 <= h <= 4
        alto = 4 if chica else h
        col = S.AMBAR if k == 0 else S.VERDE
        ax.bar(k, alto, width=0.75, color="white" if chica else col, edgecolor=col, hatch="////" if chica else None,
               linewidth=0.6)
        if h > 0:
            ax.text(k, alto + 2, S.casilla(h), ha="center", va="bottom", fontsize=S.T_CHICO)
        filas.append([f"celdas_base:victimas_con_grado:{k}", S.casilla(h), "víctimas con ese número de medios con nota"])
    ax.set_xticks(ks)
    ax.set_xlabel("Medios con nota localizada")
    ax.set_ylabel("Víctimas")
    ax.set_ylim(0, max(hs) * 1.15)
    fig.text(0.012, 0.975, "a. Víctimas según su número de medios", fontsize=S.T_TITULO, fontweight="bold", va="top")
    # (b) cada medio
    y = np.arange(len(medios))[::-1]
    for yi, m in zip(y, medios):
        n1 = int((M[medios.index(m)] == 1).sum())
        n0 = int((M[medios.index(m)] == 0).sum())
        na = int((M[medios.index(m)] == -1).sum())
        bx.barh(yi, n1, color=S.VERDE, height=0.7)
        bx.barh(yi, n0, left=n1, color=S.GRIS_CERO, edgecolor=S.BORDE_CERO, linewidth=0.3, height=0.7)
        bx.barh(yi, na, left=n1 + n0, color=S.AMBAR, height=0.7)
        bx.text(-6, yi, S.num(n1), ha="right", va="center", fontsize=S.T_CHICO, color=S.VERDE, fontweight="bold")
        if na > 0:
            bx.text(n1 + n0 + na + 4, yi, S.num(na), ha="left", va="center", fontsize=S.T_CHICO, color="#94640f")
        filas += [[f"celdas_base:{m}:nota", n1, "víctimas con nota en el medio"],
                  [f"celdas_base:{m}:cero", n0, "celdas en cero"],
                  [f"celdas_base:{m}:sin_observar", na, "celdas sin observar"]]
    bx.set_yticks(y)
    bx.set_yticklabels([nombres[m] for m in medios], fontsize=S.T_CHICO)
    bx.tick_params(axis="y", length=0, pad=22)
    bx.spines["left"].set_visible(False)
    bx.set_xlim(0, 470)
    bx.set_xticks([0, 100, 200, 300, 418])
    bx.set_xlabel("Víctimas (418 por medio)")
    fig.text(0.40, 0.975, "b. Cada medio: nota, cero y sin observar", fontsize=S.T_TITULO, fontweight="bold", va="top")
    S.guardar(fig, "ext01", filas)


if __name__ == "__main__":
    dibujar()
    print("ext01 lista;", E.informe_usadas())
