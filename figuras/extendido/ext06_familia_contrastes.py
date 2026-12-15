"""Extendido, figura 6. Todos los contrastes del nulo de márgenes fijos con tres corridas: bola curva de F9, bola
curva con la caché nueva y cadena de lazos (la del documento). Una fila por contraste; z del observado frente a cada
corrida. Los 25 de la familia declarada van en negrita.

Entradas: nulo_contrastes.csv, nulo_correcciones.csv. Salida: salida/ext06.pdf, ext06.png, ext06_datos.csv.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "corto"))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402
from fig05_escalera_holm import CORTOS  # noqa: E402

CORRIDAS = [("F9", "bola curva (F9)", S.GRIS_MEDIO, "s"), ("cb_emp", "bola curva, caché nueva", S.NARANJA, "^"),
            ("lz_emp", "cadena de lazos", S.AZUL, "o")]


EXTRA = {"z25_v": "Suma de z², pares de media 5 o más", "z25_h": "Suma de z², pares de media 5 o más, hecho",
         "g2_v": "G² de pares", "g2_h": "G² de pares, hecho", "g2_v1": "G² de pares, 2024", "g2_v2": "G² de pares, 2025",
         "g2_h1": "G² de pares, 2024, hecho", "g2_h2": "G² de pares, 2025, hecho",
         "nac_dist": "Distancia a la capital, nacionales", "modularidad_semilla1": "Modularidad (Louvain, semilla 1)",
         "solo_com_v": "Víctimas solo en comerciales", "solo_reg_v": "Víctimas solo en regionales"}


def dibujar():
    con = E.leer_csv("v2_03_contrastes.csv")
    fam = {r["id"] for r in E.leer_csv("v2_03_correcciones.csv") if r["familia"] == "F25" and r["nulo"] == "lz_emp"}
    z = {(r["nulo"], r["id"]): float(r["z"]) for r in con if r["z"] not in ("", "NA")}
    ids = [r["id"] for r in con if r["nulo"] == "lz_emp"]
    nombres = {r["id"]: r["contraste"] for r in con}
    ids.sort(key=lambda i: z.get(("lz_emp", i), 0))
    n = len(ids)
    fig, ax = plt.subplots(figsize=(S.ANCHO, 13.5 * S.CM))
    fig.subplots_adjust(left=0.36, right=0.985, top=0.93, bottom=0.07)
    filas = []
    for y, i in enumerate(ids):
        for k, (nul, _lab, col, mk) in enumerate(CORRIDAS):
            if (nul, i) in z:
                ax.scatter([z[(nul, i)]], [y + (k - 1) * 0.18], s=14, marker=mk, color=col, edgecolor="white",
                           linewidth=0.3, zorder=3)
                filas.append([f"v2_03_contrastes:{nul}:{i}:z", round(z[(nul, i)], 3), "z"])
    ax.axvspan(-2, 2, color=S.GRIS_NULO, alpha=0.5, lw=0, zorder=0)
    ax.axvline(0, color=S.GRIS_MEDIO, lw=0.6)
    ax.set_yticks(range(n))
    etiquetas = [CORTOS.get(i, EXTRA.get(i, nombres[i])) for i in ids]
    ax.set_yticklabels(etiquetas, fontsize=S.T_CHICO)
    for lab, i in zip(ax.get_yticklabels(), ids):
        if i in fam:
            lab.set_fontweight("bold")
    ax.tick_params(axis="y", length=0, pad=2)
    ax.spines["left"].set_visible(False)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_xlabel("z del observado frente al nulo (banda: |z| menor que 2)")
    ax.xaxis.set_major_formatter(S.formato_coma(0))
    ax.grid(axis="x", color="#eef0f1", lw=0.6)
    ax.legend(handles=[Line2D([0], [0], marker=mk, color="none", markerfacecolor=col, markersize=5, label=lab)
                       for _n, lab, col, mk in CORRIDAS], loc="lower right", frameon=False, fontsize=S.T_CHICO)
    fig.text(0.012, 0.985, "Todos los contrastes con tres corridas del nulo (en negrita, los 25 de la familia)",
             fontsize=S.T_TITULO, fontweight="bold", va="top")
    S.guardar(fig, "ext06", filas)


if __name__ == "__main__":
    dibujar()
    print("ext06 lista;", E.informe_usadas())
