"""Figura 4. La cifra y sus distancias en un eje de víctimas: conteo, identificación, escenarios de medición y, bajo
una raya, otros estimandos.

Entradas: cifras/cifras.csv (sinNota, cotaInferior, escenarios de lectura, revisión de ceros, marco ampliado,
escenario acumulado).
Salida: salida/fig04.pdf, fig04.png, fig04_datos.csv.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402


def sensibilidad(medida, mascara="base"):
    """Valor de resultados/sensibilidad/k3_cota_ceros_por_corte.csv (columnas mascara, medida, valor). La Figura 4
    usa el régimen de la base. Si la tabla no existe, devuelve None y la marca no se dibuja."""
    import csv
    p = os.path.join(E.RAIZ, "resultados", "sensibilidad", "k3_cota_ceros_por_corte.csv")
    if not os.path.exists(p):
        return None
    E.USADAS["k3_cota_ceros_por_corte.csv"] = os.path.relpath(p, E.RAIZ)
    with open(p, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["mascara"] == mascara and r["medida"] == medida:
                return float(r["valor"])
    return None


def dibujar():
    c = E.cifra
    N = int(c("victimas"))
    sn, cota = c("sinNota"), c("cotaInferior")
    emin, emax = c("escenarioAbajoMin"), c("escenarioArribaMax")
    # envolvente de los escenarios combinados (lectura y celdas sin observar): mínimo de todas las combinaciones (K3)
    econ = sensibilidad("escenario10_mas_sin_observar")
    if econ is None:
        econ = c("escenarioAbajoConSinObservar")
    censo = c("escenarioCensoSinNota")
    msin, mcota = c("exMarcoMixSin"), c("exMarcoMixCota")
    mtodo = c("mTodo")
    assert (N, sn, cota, emin, emax, econ, censo, msin, mcota, mtodo) == (418, 64, 28, 53, 68, 23, 61, 53, 17, 38)

    fig, ax = plt.subplots(figsize=(S.ANCHO, 7.4 * S.CM))
    fig.subplots_adjust(left=0.278, right=0.985, top=0.86, bottom=0.14)
    filas_y = [6.35, 5.0, 4.0, 3.0, 1.55, 0.55]
    y_raya = 2.28
    # referencia vertical en el conteo
    ax.axvline(sn, ymin=0, ymax=1, color=S.VERDE, lw=0.6, ls=(0, (3, 2)), zorder=0, alpha=0.8)

    # 1. Conteo con su intervalo de identificación
    y = filas_y[0]
    S.identificacion(ax, y, cota, sn, alto=0.40)
    S.conteo(ax, sn, y, s=40)
    ax.text(cota - 0.8, y, S.num(cota), ha="right", va="center", fontsize=S.T_BASE, color=S.TINTA)
    ax.text(sn + 1.4, y, "{} ({})".format(S.num(sn), S.pct(100 * sn / N)), ha="left", va="center",
            fontsize=S.T_BASE, fontweight="bold", color=S.VERDE)
    # 2. Escenarios de lectura
    y = filas_y[1]
    S.escenario(ax, y, emin, emax, alto=0.34)
    S.conteo(ax, sn, y, s=26)
    ax.text(emin - 0.8, y, S.num(emin), ha="right", va="center", fontsize=S.T_BASE)
    ax.text(emax + 0.8, y, S.num(emax), ha="left", va="center", fontsize=S.T_BASE)
    # 3. Lectura y celdas sin observar a la vez
    y = filas_y[2]
    S.escenario(ax, y, econ, emax, alto=0.34)
    S.conteo(ax, sn, y, s=26)
    ax.text(econ - 0.8, y, S.num(econ), ha="right", va="center", fontsize=S.T_BASE)
    ax.text(emax + 0.8, y, S.num(emax), ha="left", va="center", fontsize=S.T_BASE)
    # 4. Búsqueda del nombre en el cuerpo de las notas: un resultado puntual, con un segmento punteado desde 64
    y = filas_y[3]
    ax.annotate("", xy=(censo + 0.6, y), xytext=(sn, y),
                arrowprops=dict(arrowstyle="-|>", color=S.TINTA_SUAVE, lw=0.8, ls=(0, (2, 1.5)), shrinkA=0, shrinkB=0,
                                mutation_scale=7))
    S.conteo(ax, censo, y, color=S.TINTA_SUAVE, s=30)
    ax.text(censo - 1.2, y, S.num(censo), ha="right", va="center", fontsize=S.T_BASE)

    # marca de la cota con la otra convención (las 100 celdas por corte como sin observar), si existe el cálculo
    otra = sensibilidad("cota_0_corte_sin_observar")
    if otra is not None:
        ax.scatter([otra], [filas_y[0]], marker="|", s=110, color=S.VERDE, linewidth=1.5, zorder=6)
        ax.text(1.0, filas_y[0] - 0.3, "{} si las 100 celdas con candidatas sin resolver\ncuentan como sin observar".format(
            S.num(otra)), ha="left", va="top", fontsize=S.T_CHICO, color=S.VERDE, linespacing=1.0)

    # raya y otros estimandos
    ax.axhline(y_raya, color="#9aa1a6", lw=0.6, xmin=0, xmax=1)
    ax.text(0.5, y_raya - 0.12, "Otros estimandos: otra lista de medios u otra búsqueda",
            ha="left", va="top", fontsize=S.T_CHICO, color=S.AZUL, style="italic",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    y = filas_y[4]
    S.identificacion(ax, y, mcota, msin, color=S.AZUL_CLARO, alto=0.40)
    S.otro_estimando(ax, msin, y, s=36)
    ax.text(mcota - 0.8, y, S.num(mcota), ha="right", va="center", fontsize=S.T_BASE)
    ax.text(msin + 1.4, y, "{} ({})".format(S.num(msin), S.pct(100 * msin / N)), ha="left", va="center",
            fontsize=S.T_BASE, fontweight="bold", color=S.AZUL,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    y = filas_y[5]
    S.otro_estimando(ax, mtodo, y, s=36)
    ax.text(mtodo + 1.4, y, "{} ({}), sin cota propia".format(S.num(mtodo), S.pct(100 * mtodo / N)), ha="left",
            va="center", fontsize=S.T_BASE, fontweight="bold", color=S.AZUL,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6))

    etiquetas = [
        "Conteo bajo el protocolo; con\narchivo completo, entre 28 y 64",
        "Escenarios de lectura (todos los\npares de una clase de duda)",
        "Envolvente de escenarios: lectura\ny celdas sin observar a la vez",
        "Nombre buscado en el cuerpo\nde las notas descargadas",
        "Marco ampliado: más la capa\nregional, con su cota",
        "Escenario acumulado\nde fuentes y búsqueda",
    ]
    ax.set_yticks(filas_y)
    ax.set_yticklabels(etiquetas, fontsize=S.T_CHICO, linespacing=1.0)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.set_ylim(0.0, 6.9)
    ax.set_xlim(0, 82)
    ax.set_xticks(range(0, 81, 10))
    ax.set_xlabel("Víctimas de la lista ({}) sin nota localizada bajo el protocolo".format(S.num(N)))
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", color="#eef0f1", lw=0.6, zorder=0)
    ax.set_axisbelow(True)
    # eje superior en porcentaje de la lista
    top = ax.secondary_xaxis("top", functions=(lambda v: 100 * v / N, lambda p: p * N / 100))
    top.set_xticks([0, 5, 10, 15, 20])
    top.xaxis.set_major_formatter(S.formato_coma(0))
    top.set_xlabel("% de la lista", fontsize=S.T_CHICO, color=S.TINTA_SUAVE, labelpad=2)
    top.tick_params(labelsize=S.T_CHICO, colors=S.TINTA_SUAVE)
    top.spines["top"].set_color("#9aa1a6")

    filas = [[E.k("sinNota"), sn, "punto lleno: conteo"], [E.k("sinNotaPct"), round(100 * sn / N, 1), "porcentaje de 418"],
             [E.k("cotaInferior"), cota, "barra de identificación, extremo inferior"],
             [E.k("escenarioAbajoMin"), emin, "escenario de lectura, mínimo"],
             [E.k("escenarioArribaMax"), emax, "escenario de lectura, máximo"],
             ["senEscenarioMinimo", econ, "envolvente de escenarios combinados, mínimo (k3_cota_ceros_por_corte: escenario10_mas_sin_observar)"],
             [E.k("escenarioCensoSinNota"), censo, "punto: resultado de la búsqueda en el cuerpo de las notas"],
             [E.k("exMarcoMixSin"), msin, "rombo: marco ampliado"], [E.k("exMarcoMixCota"), mcota, "cota del marco ampliado"],
             [E.k("exMarcoMixPct"), round(100 * msin / N, 1), "porcentaje de 418"],
             *([["senCotaCorteSinObservar", otra, "marca en la fila 1 (k3_cota_ceros_por_corte: cota_0_corte_sin_observar)"]] if otra is not None else []),
             [E.k("mTodo"), mtodo, "rombo: escenario acumulado"], ["calculado:mTodo/cifVictimas", round(100 * mtodo / N, 1), "porcentaje de 418"]]
    S.guardar(fig, "fig04", filas)


if __name__ == "__main__":
    dibujar()
    print("fig04 lista;", E.informe_usadas())
