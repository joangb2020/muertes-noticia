"""Extendido, figura 3. Curva de especificaciones de captura y recaptura: cada estimador en cada tratamiento de la
celda sin observar, ordenado por su error frente al conteo de referencia (estimación menos conteo), con su intervalo
del 95 %.

Tratamientos: (i) la celda sin observar como cero; (ii) sin El Heraldo en 2024, años por separado y sumados;
(iii) verosimilitud que omite la celda (solo modelos condicionales); reg_i y reg_iii: los mismos con las 19 listas
(once medios y ocho regionales), frente a su propio conteo (53).
Entrada: captura_estimadores.csv. Salida: salida/ext03.pdf, ext03.png, ext03_datos.csv.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402

COLOR = {"i": S.AZUL, "ii": S.NARANJA, "iii": S.TINTA, "reg_i": S.VERDE, "reg_iii": S.GRIS_MEDIO}
NOMBRE = {"i": "(i) sin observar como cero", "ii": "(ii) sin El Heraldo en 2024", "iii": "(iii) se omite la celda",
          "reg_i": "19 listas, como (i)", "reg_iii": "19 listas, como (iii)"}


def dibujar():
    t = E.leer_csv("p3_tabla_estimadores.csv")
    err = np.array([float(r["f0"]) - float(r["verdad"]) for r in t])
    lo = np.array([float(r["lo"]) - float(r["verdad"]) for r in t])
    hi = np.array([float(r["hi"]) - float(r["verdad"]) for r in t])
    orden = np.argsort(err)
    fig, ax = plt.subplots(figsize=(S.ANCHO, 7.6 * S.CM))
    fig.subplots_adjust(left=0.085, right=0.99, top=0.90, bottom=0.11)
    filas = []
    for x, i in enumerate(orden):
        r = t[i]
        c = COLOR[r["tratamiento"]]
        ax.plot([x, x], [lo[i], hi[i]], color=c, lw=0.9, alpha=0.9)
        ax.scatter([x], [err[i]], s=14, color=c, edgecolor="white", linewidth=0.4, zorder=3)
        filas += [[f"p3_tabla_estimadores:{r['tratamiento']}:{r['id']}:error", round(err[i], 2), "estimación menos conteo"],
                  [f"p3_tabla_estimadores:{r['tratamiento']}:{r['id']}:lo", round(lo[i], 2), "intervalo del 95 %, menos conteo"],
                  [f"p3_tabla_estimadores:{r['tratamiento']}:{r['id']}:hi", round(hi[i], 2), "intervalo del 95 %, menos conteo"]]
    ax.axhline(0, color=S.VERDE, lw=1.0)
    ax.text(0.5, 3, "conteo de referencia (64; 53 con 19 listas)", ha="left", va="bottom", fontsize=S.T_CHICO,
            color=S.VERDE, bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
    ax.set_xlim(-1, len(t))
    ax.set_xticks([])
    ax.set_xlabel("{} especificaciones (estimador y tratamiento), ordenadas por su error".format(len(t)))
    ax.set_ylabel("Estimación menos conteo (víctimas)")
    ax.yaxis.set_major_formatter(S.formato_coma(0))
    ax.grid(axis="y", color="#eef0f1", lw=0.6)
    ax.set_axisbelow(True)
    presentes = [k for k in COLOR if any(r["tratamiento"] == k for r in t)]
    ax.legend(handles=[Line2D([0], [0], marker="o", color=COLOR[k], lw=0.9, markersize=4, label=NOMBRE[k]) for k in presentes],
              loc="upper left", frameon=False, fontsize=S.T_CHICO, ncol=2, handlelength=1.5, columnspacing=1.2)
    fig.text(0.012, 0.985, "Captura y recaptura: todas las especificaciones frente al conteo conocido",
             fontsize=S.T_TITULO, fontweight="bold", va="top")
    filas.append(["p3_tabla_estimadores:especificaciones", len(t), "filas dibujadas"])
    S.guardar(fig, "ext03", filas)


if __name__ == "__main__":
    dibujar()
    print("ext03 lista;", E.informe_usadas())
