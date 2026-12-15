"""Figura 1. Matriz de incidencia 11 medios por 418 víctimas (núcleo 2024 y 2025) en tres estados, víctimas ordenadas
por grado y sin ningún identificador; medios nombrados con su número exacto de víctimas con nota.
(a) La red observada y (b) una red del nulo, las dos con la máscara de la red (1 042 aristas, 288 sin observar).
Entradas: red_barajada_estados.csv (C4: estado observado y barajado por celda); celdas_base.csv para comprobar la base.
Salida: salida/fig01.pdf, fig01.png, fig01_datos.csv. Sin identificadores de víctima en ninguna salida.
"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402

CMAP = ListedColormap([S.AMBAR, S.GRIS_CERO, S.VERDE])  # -1 sin observar, 0 cero, 1 nota


def matriz_observada():
    cel = [r for r in E.leer_csv("celdas_v10.csv")
           if r["marco"] == "once medios" and r["anio"] in ("2024", "2025") and r["capa"] == "nacional"]
    nombres = {r["medio"]: r["nombre"] for r in E.leer_csv("medios_v10.csv")}
    est = lambda c: 1 if c == "1" else (-1 if c.startswith("NA") else 0)
    Z = collections.defaultdict(dict)
    for r in cel:
        Z[r["id_victima"]][r["medio"]] = est(r["codigo_celda"])
    ids = sorted(Z)
    medios = sorted({m for v in ids for m in Z[v]}, key=lambda m: -sum(Z[v][m] == 1 for v in ids))
    M = np.array([[Z[v][m] for v in ids] for m in medios])
    assert M.shape == (11, 418)
    return M, medios, nombres


def ordenar_columnas(M):
    """Orden por grado (de más medios con nota a ninguno); los empates, por el patrón de filas (lexicográfico) y por
    el número de celdas sin observar, para que la forma se lea sin depender de ningún identificador."""
    uno = (M == 1).astype(int)
    grado = uno.sum(0)
    nna = (M == -1).sum(0)
    claves = [tuple([-grado[j]] + list(-uno[:, j]) + [nna[j]]) for j in range(M.shape[1])]
    return sorted(range(M.shape[1]), key=lambda j: claves[j])


def panel(ax, X, medios, nombres, titulo, llave=True):
    n_f, n_c = X.shape
    ax.pcolormesh(np.arange(n_c + 1), np.arange(n_f + 1), X[::-1], cmap=CMAP, vmin=-1, vmax=1,
                  edgecolors="none", antialiased=False, rasterized=False)
    grados_m = (X == 1).sum(1)
    ax.set_yticks(np.arange(n_f) + 0.5)
    ax.set_yticklabels([nombres[m] for m in medios][::-1], fontsize=S.T_CHICO)
    for i, g in enumerate(grados_m[::-1]):
        ax.text(n_c + 4, i + 0.5, S.num(g), ha="left", va="center", fontsize=S.T_CHICO, color=S.TINTA)
    ax.text(n_c + 4, n_f + 0.25, "con nota", ha="left", va="bottom", fontsize=S.T_CHICO, color=S.TINTA_SUAVE)
    ax.set_xlim(0, n_c)
    ax.set_ylim(0, n_f)
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0, pad=2)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(titulo, fontsize=S.T_TITULO, loc="left", pad=17 if llave else 4)
    sin = int(((X == 1).sum(0) == 0).sum())
    if llave:
        a, b = n_c - sin, n_c
        yb = n_f + 0.25
        ax.plot([a + 0.5, a + 0.5, b - 0.5, b - 0.5], [yb, yb + 0.35, yb + 0.35, yb], color=S.TINTA, lw=0.7,
                clip_on=False)
        ax.plot([(a + b) / 2, (a + b) / 2], [yb + 0.35, yb + 0.6], color=S.TINTA, lw=0.7, clip_on=False)
        ax.text(a - 3, yb + 0.48, "{} víctimas sin nota localizada".format(S.num(sin)), ha="right", va="center",
                fontsize=S.T_CHICO, color=S.TINTA, fontweight="bold", clip_on=False)
    return grados_m, sin


def dibujar():
    """(a) y (b) con la misma máscara, la de la red (1 042 aristas, 288 celdas sin observar), para que sean comparables.
    El régimen de la base (1 075 nota, 3 268 cero, 255 sin observar; El Heraldo con 88) se comprueba y queda en el CSV."""
    M, medios, nombres = matriz_observada()
    assert (int((M == 1).sum()), int((M == 0).sum()), int((M == -1).sum())) == (1075, 3268, 255)
    A, _ = matriz_barajada(medios, "estado_observado")
    B, _ = matriz_barajada(medios, "estado_barajado")
    assert ((A == 1).sum(0) == (B == 1).sum(0)).all() and ((A == 1).sum(1) == (B == 1).sum(1)).all()
    assert ((A == -1) == (B == -1)).all()

    fig = plt.figure(figsize=(S.ANCHO, 11.0 * S.CM))
    gs = fig.add_gridspec(2, 1, hspace=0.42, left=0.165, right=0.925, top=0.895, bottom=0.115)
    ax = fig.add_subplot(gs[0])
    # una sola permutación para los dos paneles: grado (con la máscara de la red, igual en los dos) y, para desempatar,
    # la posición interna de C4 (no se dibuja). Se comprueba la máscara celda a celda tras permutar.
    grado = (A == 1).sum(0)
    orden = sorted(range(A.shape[1]), key=lambda j: (-grado[j], j))
    Ao, Bo = A[:, orden], B[:, orden]
    assert ((Ao == -1) == (Bo == -1)).all(), "las máscaras de (a) y (b) difieren"
    assert ((Ao == 1).sum(0) == (Bo == 1).sum(0)).all(), "los grados de las columnas difieren"
    g_a, sin_a = panel(ax, Ao, medios, nombres, "a. Red observada: 11 medios por 418 víctimas, ordenada por grados")
    filas = [[E.k("sinNota"), sin_a, "llave sobre las columnas sin nota (a), máscara de la red"],
             ["red_barajada_estados:observado:nota", int((A == 1).sum()), "celdas con nota (a), máscara de la red"],
             ["red_barajada_estados:observado:cero", int((A == 0).sum()), "celdas en cero (a)"],
             ["red_barajada_estados:observado:sin_observar", int((A == -1).sum()), "celdas sin observar (a), máscara de la red"],
             [E.k("celdasNota"), int((M == 1).sum()), "régimen de la base (no dibujado): celdas con nota"],
             [E.k("ceros"), int((M == 0).sum()), "régimen de la base (no dibujado): celdas en cero"],
             [E.k("sinObservar"), int((M == -1).sum()), "régimen de la base (no dibujado): sin observar"]]
    assert sin_a == 64
    for m, g in zip(medios, g_a):
        filas.append([f"red_barajada_estados:observado:grado_medio:{m}", int(g), f"víctimas con nota en {nombres[m]} (a)"])
    for m in medios:
        filas.append([f"celdas_base:grado_medio:{m}", int((M[medios.index(m)] == 1).sum()),
                      f"víctimas con nota en {nombres[m]}, régimen de la base (no dibujado)"])
    gv = (Ao == 1).sum(0)
    for k, n in sorted(collections.Counter(gv.tolist()).items()):
        filas.append([f"red_barajada_estados:observado:victimas_con_grado:{k}", S.casilla(n), "columnas de (a) con ese número de medios con nota"])
    bx = fig.add_subplot(gs[1])
    g_b, sin_b = panel(bx, Bo, medios, nombres, "b. Una red del nulo con los mismos grados y las mismas celdas sin observar")
    filas += [["red_barajada_estados:barajado:sin_nota", sin_b, "llave (b)"],
              ["red_barajada_estados:barajado:nota", int((B == 1).sum()), "celdas con nota (b)"],
              ["red_barajada_estados:barajado:sin_observar", int((B == -1).sum()), "celdas sin observar (b)"]]
    for m, g in zip(medios, g_b):
        filas.append([f"red_barajada_estados:barajado:grado_medio:{m}", int(g), f"víctimas con nota en {nombres[m]} (b)"])
    ultimo = bx
    ultimo.set_xlabel("Víctimas por grado, de más medios con nota a ninguno; mismo orden en los dos paneles (sin identificadores)",
                      fontsize=S.T_CHICO, labelpad=3)
    fig.legend(handles=[Patch(fc=S.VERDE, label="nota"), Patch(fc=S.GRIS_CERO, ec=S.BORDE_CERO, lw=0.5, label="cero"),
                        Patch(fc=S.AMBAR, label="sin observar")],
               loc="lower center", ncol=3, frameon=False, fontsize=S.T_CHICO, bbox_to_anchor=(0.545, 0.0),
               handlelength=1.4, handleheight=0.9, columnspacing=1.2)
    S.guardar(fig, "fig01", filas)


def matriz_barajada(medios, columna="estado_barajado"):
    """C4: una fila por celda (posición de la víctima, medio, estado con la máscara de la red), sin identificadores.
    columna = estado_observado para la red observada, estado_barajado para la red del nulo."""
    filas = E.leer_csv("red_barajada_estados.csv")
    mapa = {"nota": 1, "cero": 0, "sin_observar": -1, "sin observar": -1}
    n = max(int(r["posicion"]) for r in filas)
    B = np.zeros((len(medios), n), dtype=int)
    idx = {m: i for i, m in enumerate(medios)}
    for r in filas:
        B[idx[r["medio"]], int(r["posicion"]) - 1] = mapa[r[columna]]
    return B, medios


if __name__ == "__main__":
    dibujar()
    print("fig01 lista;", E.informe_usadas())
