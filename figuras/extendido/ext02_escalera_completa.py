"""Extendido, figura 2. La escalera de nulos completa en una tabla de z: cada fila un estadístico, cada columna un
peldaño, cada celda el z del observado frente a ese nulo (media y desviación del nulo); en gris, |z| < 2.

Entrada: escalera_peldanos.csv (C2: peldaños 0 a 2 por permutaciones exactas, 2 000 redes; 3 y 4 de la cadena de
lazos, 20 000 redes). Salida: salida/ext02.pdf, ext02.png, ext02_datos.csv.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402

ESTAD = [("v_nodf_col", "NODF entre víctimas"), ("v_nodf_fil", "NODF entre medios"), ("hom_hecho", "Homofilia por hecho"),
         ("hom_region", "Homofilia por región"), ("cercania", "Cercanía regional")]
PELD = [(0, "0. Solo la\ndensidad"), (1, "1. Efecto\ndel medio"), (2, "2. Heterogeneidad\nentre víctimas"),
        (3, "3. Ambos\ngrados"), (4, "4. El hecho\ncomo nodo")]


def dibujar():
    esc = E.leer_csv("escalera_peldanos.csv")
    t = {(r["estadistico"], int(float(r["peldano"]))): r for r in esc}
    fig, ax = plt.subplots(figsize=(S.ANCHO, 6.2 * S.CM))
    fig.subplots_adjust(left=0.215, right=0.99, top=0.80, bottom=0.03)
    filas = []
    for i, (e, nom) in enumerate(ESTAD):
        y = len(ESTAD) - 1 - i
        for j, (p, _l) in enumerate(PELD):
            r = t.get((e, p))
            if r is None:
                ax.text(j + 0.5, y + 0.5, "no aplica", ha="center", va="center", fontsize=S.T_CHICO, color=S.GRIS_MEDIO)
                continue
            z = float(r["z"])
            fuerte = abs(z) >= 2
            ax.add_patch(Rectangle((j + 0.04, y + 0.06), 0.92, 0.88, facecolor="#e7f0ee" if fuerte else "#f3f4f5",
                                   edgecolor="none"))
            ax.text(j + 0.5, y + 0.5, S.num(z, 1), ha="center", va="center", fontsize=S.T_BASE,
                    color=S.VERDE if fuerte else S.GRIS_MEDIO, fontweight="bold" if fuerte else "normal")
            filas.append([f"escalera_peldanos:{e}:peldano{p}:z", round(z, 3), "z del observado frente al peldaño"])
    ax.set_xlim(0, len(PELD))
    ax.set_ylim(0, len(ESTAD))
    ax.set_yticks([len(ESTAD) - 1 - i + 0.5 for i in range(len(ESTAD))])
    ax.set_yticklabels([n for _, n in ESTAD], fontsize=S.T_BASE)
    ax.xaxis.tick_top()
    ax.set_xticks([j + 0.5 for j in range(len(PELD))])
    ax.set_xticklabels([l for _, l in PELD], fontsize=S.T_CHICO, linespacing=1.0)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.text(0.012, 0.985, "z del observado en cada peldaño de la escalera (en gris, |z| menor que 2)",
             fontsize=S.T_TITULO, fontweight="bold", va="top")
    S.guardar(fig, "ext02", filas)


if __name__ == "__main__":
    dibujar()
    print("ext02 lista;", E.informe_usadas())
