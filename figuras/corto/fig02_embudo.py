"""Figura 2. Del archivo a la celda: embudo de la lectura en bandas proporcionales y los estados de las 4 598 celdas.

Entradas: 06_flujo_lectura.json (conteos de pares) y cifras/cifras.csv (celdas y kappa).
Salida: salida/fig02.pdf, fig02.png, fig02_datos.csv.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402


def dibujar():
    fl = E.leer_json("06_flujo_lectura.json")
    c = E.cifra
    pares = [
        ("paresCandidatos", fl["pares_candidatos"], "pares candidatos nota y víctima ({} notas)".format(S.num(fl["notas_distintas"]))),
        ("paresLeidos", fl["leidos"], "leídos por el lector de reglas ({} sin leer)".format(S.num(fl["pares_candidatos"] - fl["leidos"]))),
        ("paresLectorB", fl["leidos_por_B"], "leídos también por el segundo lector"),
        ("desacuerdos", fl["desacuerdos_A_B_4_codigos"], "desacuerdos en cuatro categorías entre los dos lectores"),
        ("06_flujo_lectura.json:desacuerdos_con_adjudicacion_registrada", fl["desacuerdos_con_adjudicacion_registrada"],
         "con adjudicación registrada ({} sin ella)".format(S.num(fl["desacuerdos_A_B_4_codigos"] - fl["desacuerdos_con_adjudicacion_registrada"]))),
    ]
    # comprobaciones contra el registro de cifras
    assert pares[0][1] == c("paresCandidatos") and pares[1][1] == c("paresLeidos")
    assert pares[2][1] == c("paresLectorB") and pares[3][1] == c("desacuerdos")
    assert pares[4][1] == 390

    cel = {k: int(c(k)) for k in ("celdas", "celdasNota", "ceroLeido", "ceroSinCandidata", "ceroPorCorte",
                                   "ceros", "sinArchivo", "sinResolver", "sinObservar")}
    assert cel["ceros"] == cel["ceroLeido"] + cel["ceroSinCandidata"] + cel["ceroPorCorte"]
    assert cel["sinObservar"] == cel["sinArchivo"] + cel["sinResolver"]
    assert cel["celdas"] == cel["celdasNota"] + cel["ceros"] + cel["sinObservar"]
    k, ki, ks = c("kappaBinario"), c("kappaBinarioInf"), c("kappaBinarioSup")
    p1 = fl["pares_final_1"]

    fig = plt.figure(figsize=(S.ANCHO, 10.0 * S.CM))
    gs = fig.add_gridspec(2, 1, height_ratios=[3.0, 1.45], hspace=0.12)
    fig.subplots_adjust(left=0.012, right=0.995, top=0.95, bottom=0.01)
    ax = fig.add_subplot(gs[0])
    bx = fig.add_subplot(gs[1])

    # ---------------- (a) embudo de pares, centrado, ancho proporcional
    tot = pares[0][1]
    W = 0.27              # ancho de la banda mayor en coordenadas del eje
    cx = W / 2 + 0.005    # centro del embudo
    h = 0.60
    nfil = len(pares) + 1
    ys = [nfil - 1 - i for i in range(len(pares))]
    XN, XT = W + 0.095, W + 0.108
    for i, ((clave, n, txt), y) in enumerate(zip(pares, ys)):
        w = max(W * n / tot, 0.0025)
        ax.add_patch(Rectangle((cx - w / 2, y - h / 2), w, h, facecolor=S.TINTA_SUAVE, edgecolor="none", zorder=3))
        if i + 1 < len(pares):
            w2 = W * pares[i + 1][1] / tot
            y2 = ys[i + 1]
            ax.add_patch(Polygon([(cx - w / 2, y - h / 2), (cx + w / 2, y - h / 2), (cx + w2 / 2, y2 + h / 2),
                                  (cx - w2 / 2, y2 + h / 2)], closed=True, facecolor="#e6e9eb", edgecolor="none", zorder=1))
        ax.text(XN, y, S.num(n), ha="right", va="center", fontsize=S.T_BASE, fontweight="bold", color=S.TINTA)
        ax.text(XT, y, txt, ha="left", va="center", fontsize=S.T_BASE, color=S.TINTA)
    # fila del kappa: glifo de remuestreo en la columna del embudo, sobre su propia escala
    yk = 0
    ax.plot([0.005, W + 0.005], [yk, yk], color="white", lw=0)
    lo_e, hi_e = 0.75, 0.95
    esc = lambda v: 0.005 + W * (v - lo_e) / (hi_e - lo_e)
    ax.plot([esc(lo_e), esc(hi_e)], [yk - 0.32, yk - 0.32], color="#9aa1a6", lw=0.6)
    for t in (0.75, 0.80, 0.85, 0.90, 0.95):
        ax.plot([esc(t), esc(t)], [yk - 0.32, yk - 0.40], color="#9aa1a6", lw=0.6)
        ax.text(esc(t), yk - 0.47, S.num(t, 2), ha="center", va="top", fontsize=S.T_CHICO, color=S.TINTA_SUAVE)
    S.remuestreo(ax, yk, esc(ki), esc(ks), remate=0.13, lw=1.0)
    S.conteo(ax, esc(k), yk, color=S.TINTA, s=20)
    ax.text(XN, yk, S.num(k, 2), ha="right", va="center", fontsize=S.T_BASE, fontweight="bold", color=S.TINTA)
    ax.text(XT, yk, "kappa binario en esos {} pares (de {} a {}; 2 000 réplicas\npor hechos); acuerdo {}, {} desacuerdos binarios".format(
        S.num(fl["leidos_por_B"]), S.num(ki, 2), S.num(ks, 2), S.pct(100 * fl["kappa_binario"]["po"]),
        S.num(fl["kappa_binario"]["desacuerdos_binarios"])), ha="left", va="center", fontsize=S.T_BASE, color=S.TINTA, linespacing=1.1)
    ax.text(0.005, -1.15, "Códigos de lectura: 1, la nota trata de la muerte de la víctima; M, la nombra sin tratar de su muerte; "
            "0, no trata de ella;\nX, podría ser ella pero los datos no alcanzan. Binario: 1 frente a los otros tres.",
            ha="left", va="top", fontsize=S.T_CHICO, color=S.TINTA_SUAVE, linespacing=1.1)
    ax.set_xlim(0, 1.0)
    ax.set_ylim(-2.15, nfil - 0.55)
    ax.axis("off")
    ax.set_title("a. Del archivo a la lectura: pares nota y víctima, en bandas de ancho proporcional",
                 fontsize=S.T_TITULO, loc="left", x=0.0)

    # ---------------- (b) las 4 598 celdas en una barra apilada
    seg = [
        ("celdasNota", cel["celdasNota"], S.VERDE, None, "con nota"),
        ("ceroLeido", cel["ceroLeido"], "#c3c9cd", None, "por lectura"),
        ("ceroSinCandidata", cel["ceroSinCandidata"], "#dde1e4", None, "sin candidatas"),
        ("ceroPorCorte", cel["ceroPorCorte"], "#f2f3f4", "////", "por corte"),
        ("sinArchivo", cel["sinArchivo"], S.AMBAR, None, "sin archivo"),
        ("sinResolver", cel["sinResolver"], "#f3d9a4", "////", "sin decidir"),
    ]
    x0 = 0
    pos = {}
    for clave, n, col, hat, lab in seg:
        bx.add_patch(Rectangle((x0, 0), n, 1, facecolor=col, edgecolor="white" if hat is None else "#8d959b",
                               linewidth=0.8 if hat is None else 0.4, hatch=hat, zorder=2))
        pos[clave] = (x0, n)
        x0 += n
    T = cel["celdas"]
    grupos = [("con nota", cel["celdasNota"], 0, S.VERDE),
              ("en cero", cel["ceros"], cel["celdasNota"], S.TINTA_SUAVE),
              ("sin observar", cel["sinObservar"], cel["celdasNota"] + cel["ceros"], "#94640f")]
    for lab, n, a, col in grupos:
        bx.plot([a + 8, a + n - 8], [1.16, 1.16], color=col, lw=1.2, solid_capstyle="butt")
        bx.text(a + n / 2, 1.28, f"{S.num(n)} {lab}", ha="center", va="bottom", fontsize=S.T_BASE, fontweight="bold", color=col)
    for clave in ("celdasNota", "ceroLeido", "ceroSinCandidata"):
        a, n = pos[clave]
        lab = [s for s in seg if s[0] == clave][0][4]
        bx.text(a + n / 2, 0.5, f"{S.num(n)}\n{lab}", ha="center", va="center", fontsize=S.T_CHICO,
                color="white" if clave == "celdasNota" else S.TINTA, linespacing=1.05)
    xt = T + 45
    for clave, yv in (("sinResolver", -0.20), ("sinArchivo", -0.54), ("ceroPorCorte", -0.88)):
        a, n = pos[clave]
        lab = [s for s in seg if s[0] == clave][0][4]
        xm = a + n / 2
        bx.plot([xm, xm, xt - 15], [-0.02, yv, yv], color=S.TINTA_SUAVE, lw=0.5)
        bx.text(xt, yv, f"{S.num(n)} {lab}", ha="left", va="center", fontsize=S.T_CHICO, color=S.TINTA)
    fuera = fl["pares_final_1_fuera_ventana"]
    assert fl["celdas_con_par1_en_ventana"] == cel["celdasNota"], "las celdas con nota no son las de los pares en ventana"
    bx.text(0, -0.36, "De los {} pares con código 1, {} fuera de la ventana por la\nfecha de su página; los otros {} caen en estas {} celdas.".format(
                S.num(p1), "uno queda" if fuera == 1 else S.num(fuera) + " quedan", S.num(p1 - fuera), S.num(cel["celdasNota"])),
            ha="left", va="center", fontsize=S.T_CHICO, color=S.TINTA_SUAVE)
    bx.set_xlim(0, T * 1.255)
    bx.set_ylim(-1.08, 1.75)
    bx.axis("off")
    bx.set_title("b. Las {} celdas víctima y medio (418 por 11), cada una en uno de tres estados".format(S.num(T)),
                 fontsize=S.T_TITULO, loc="left", x=0.0)

    filas = [[cl if ":" in cl else E.k(cl), n, "pares; " + t] for cl, n, t in pares]
    filas += [[E.k("notasCandidatas"), fl["notas_distintas"], "notas distintas"],
              [E.k("paresSinLeer"), fl["pares_candidatos"] - fl["leidos"], "pares sin leer"],
              [E.k("paresCodigoUno"), p1, "pares en 1"],
              ["06_flujo_lectura.json:pares_final_1_fuera_ventana", fuera, "pares en 1 fuera de la ventana"]]
    filas += [[E.k(k_), v, "celdas"] for k_, v in cel.items()]
    filas += [[E.k("kappaBinario"), round(k, 3), "punto"], [E.k("kappaBinarioInf"), round(ki, 3), "remuestreo por hechos"],
              [E.k("kappaBinarioSup"), round(ks, 3), "remuestreo por hechos"]]
    S.guardar(fig, "fig02", filas)


if __name__ == "__main__":
    dibujar()
    print("fig02 lista;", E.informe_usadas())
