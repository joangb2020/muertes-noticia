"""Figura 5. (a) Escalera de nulos: cada peldaño fija márgenes distintos de la red; banda gris = 95 % central del nulo,
raya = su media, línea verde = observado. (b) Los 25 valores p de la familia declarada (nulo de márgenes fijos,
cadena de lazos, 20 000 redes), ordenados, con su error de Monte Carlo, la escalera de Holm, Bonferroni y el valor p
mínimo 2/(B + 1).

Entradas: escalera_peldanos.csv (C2, peldaños 0 a 2), nulo_contrastes.csv y nulo_correcciones.csv (nulo lz_emp,
familia F25; peldaño 3), nulo_lazos_estadisticos.csv (C5; el hecho como nodo, solo para los dos NODF).
Salida: salida/fig05.pdf, fig05.png, fig05a_datos.csv, fig05b_datos.csv.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402

NULO, FAMILIA = "lz_emp", "F25"
DESTACADOS = {"hom_hecho": "Homofilia por hecho", "hom_region": "Homofilia por región",
              "cercania": "Cercanía regional", "hom_region_sin_reg": "Región sin los dos diarios regionales"}
# nombres cortos de los 25 contrastes para el eje de la Figura 5b
CORTOS = {
    "nodf_v": "NODF total", "nodf_col_v": "NODF entre víctimas", "nodf_fil_v": "NODF entre medios",
    "asort_v": "Asortatividad de grado", "c4_v": "Ciclos de cuatro", "alt_v": "Víctimas solo en independientes",
    "jac_v": "Jaccard entre grupos de medios", "pares_v": "Asociación entre pares de medios",
    "nodf_h": "NODF total, hecho como nodo", "asort_h": "Asortatividad, hecho como nodo",
    "c4_h": "Ciclos de cuatro, hecho como nodo", "alt_h": "Solo en independientes, hecho como nodo",
    "pares_h": "Pares de medios, hecho como nodo", "pares_anio_v1": "Pares de medios, 2024",
    "pares_anio_v2": "Pares de medios, 2025", "pares_anio_h1": "Pares de medios, 2024, hecho",
    "pares_anio_h2": "Pares de medios, 2025, hecho", "hom_hecho": "Homofilia por hecho",
    "hom_region": "Homofilia por región", "hom_rol": "Homofilia por rol", "hom_sector": "Homofilia por sector",
    "hom_region_sin_reg": "Región sin los dos diarios regionales", "hom_region_una": "Región, hechos de una víctima",
    "modularidad": "Modularidad (Barber)", "cercania": "Cercanía regional"}
ESCALERA_EST = [("v_nodf_col", "nodf_col_v", "NODF entre\nvíctimas", 1), ("v_nodf_fil", "nodf_fil_v", "NODF entre\nmedios", 1),
                ("hom_hecho", "hom_hecho", "Homofilia por\nhecho (por mil)", 4),
                ("hom_region", "hom_region", "Homofilia\npor región", 3), ("cercania", "cercania", "Cercanía\nregional", 0)]
PELDANOS = [(0, "0. Solo la densidad"), (1, "1. Efecto del medio"), (2, "2. Heterogeneidad\nentre víctimas"),
            (3, "3. Ambos grados"), (4, "4. El hecho como nodo")]


def datos_holm():
    con = {r["id"]: r for r in E.leer_csv("v2_03_contrastes.csv") if r["nulo"] == NULO}
    cor = [r for r in E.leer_csv("v2_03_correcciones.csv") if r["nulo"] == NULO and r["familia"] == FAMILIA]
    assert len(cor) == 25, len(cor)
    B = int(float(next(iter(con.values()))["B"]))
    return con, cor, B


def panel_holm(bx, con, cor, B):
    """Horizontal: una fila por contraste (el menor p arriba), p en escala logarítmica."""
    m = len(cor)
    filas = sorted(cor, key=lambda r: (float(r["p"]), r["id"]))
    pmin = 2 / (B + 1)
    filas_csv = []
    ks = np.arange(1, m + 1)
    ys = m - ks  # rango 1 arriba
    umbral = np.array([0.05 / (m - k + 1) for k in ks])
    # escalera de Holm: umbral del rango k en la fila k
    xs_e, ys_e = [], []
    for y, u in zip(ys, umbral):
        xs_e += [u, u]
        ys_e += [y + 0.5, y - 0.5]
    bx.plot(xs_e, ys_e, color=S.NARANJA, lw=1.0, zorder=2)
    bx.axvline(0.05 / m, color=S.TINTA_SUAVE, lw=0.8, ls=(0, (4, 2)), zorder=2)
    bx.axvline(pmin, color=S.GRIS_MEDIO, lw=0.8, ls=(0, (1, 1.5)), zorder=2)
    ytop = m - 0.35
    bx.text(pmin, ytop, "valor p mínimo\n2/(B + 1)", ha="center", va="bottom", fontsize=S.T_CHICO, color=S.TINTA_SUAVE,
            linespacing=0.95, bbox=dict(facecolor="white", edgecolor="none", pad=0.3), zorder=5)
    bx.text(0.05 / m * 1.15, ytop, "Bonferroni: 0,05/25", ha="left", va="bottom", fontsize=S.T_CHICO, color=S.TINTA_SUAVE,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.3), zorder=5)
    bx.text(umbral[-1] * 1.2, ys[-1] + 0.9, "Holm", ha="left", va="center", fontsize=S.T_CHICO, color=S.NARANJA,
            fontweight="bold")
    for k, y, r in zip(ks, ys, filas):
        cid = r["id"]
        c = con[cid]
        p = float(r["p"])
        ee = float(c["ee_p_lotes"]) if c["ee_p_lotes"] not in ("", "NA") else 0.0
        if ee > 0:
            lo, hi = max(p - ee, pmin * 0.5), p + ee
            nota_b = "p ± error por lotes"
        else:
            lo, hi = p, float(c["cota95_p_si_cero"])
            nota_b = "0 de B redes llegan: de 2/(B + 1) a la cota superior del 95 % (no es error por lotes)"
        pasa = r["pasa_holm"] == "TRUE"
        col = S.AZUL if pasa else (S.NARANJA if cid == "hom_region_sin_reg" else S.GRIS_MEDIO)
        if ee > 0:
            S.bigote_mc(bx, y, lo, hi, color=col, remate=0.22, lw=0.8, vertical=False)
        else:
            # cero excedencias: no hay error por lotes; se dibuja la cota superior del 95 % del valor p
            bx.plot([lo, hi], [y, y], color=col, lw=0.9, ls=(0, (1.5, 1.2)), zorder=4)
            bx.scatter([hi], [y], marker="|", s=40, color=col, linewidth=1.2, zorder=4)
        borde = cid == "hom_region_sin_reg"
        S.conteo(bx, p, y, color=col, s=18 if col == S.GRIS_MEDIO else 24, marker="s" if borde else "o")
        filas_csv += [[f"v2_03_correcciones:{FAMILIA}:{NULO}:{cid}:p", p, f"rango {k}; {CORTOS[cid]}"],
                      [f"v2_03_contrastes:{NULO}:{cid}:bigote_inf", lo, nota_b],
                      [f"v2_03_contrastes:{NULO}:{cid}:bigote_sup", hi, nota_b],
                      [f"v2_03_correcciones:{FAMILIA}:{NULO}:{cid}:pasa_holm", int(pasa), "1 si pasa Holm"]]
    bx.set_xscale("log")
    bx.set_xlim(4e-5, 1.0)
    bx.set_ylim(-0.7, m + 0.9)
    bx.set_xticks([1e-4, 1e-3, 1e-2, 1e-1, 1])
    bx.xaxis.set_major_formatter(S.formato_coma())
    bx.xaxis.set_minor_formatter(plt.NullFormatter())
    bx.set_yticks(ys)
    bx.set_yticklabels([CORTOS[r["id"]] for r in filas], fontsize=S.T_CHICO)
    for lab, r in zip(bx.get_yticklabels(), filas):
        if r["pasa_holm"] == "TRUE":
            lab.set_color(S.AZUL)
            lab.set_fontweight("bold")
        elif r["id"] == "hom_region_sin_reg":
            lab.set_color(S.NARANJA)
            lab.set_fontweight("bold")
    bx.tick_params(axis="y", length=0, pad=2)
    bx.spines["left"].set_visible(False)
    bx.set_xlabel("Valor p de dos colas (escala logarítmica)")
    bx.grid(axis="x", color="#eef0f1", lw=0.6, which="major")
    bx.set_axisbelow(True)
    yb = [y for y, r in zip(ys, filas) if r["id"] == "hom_region_sin_reg"][0]
    pb = float([r for r in filas if r["id"] == "hom_region_sin_reg"][0]["p"])
    bx.text(0.0032, yb, "al borde del umbral de Holm (0,05/22)", fontsize=S.T_CHICO, color=S.NARANJA, ha="left",
            va="center")
    bx.text(0.0032, ys[0], "0 de {} redes llegan; punteado:".format(S.num(B)), fontsize=S.T_CHICO,
            color=S.AZUL, ha="left", va="center")
    bx.text(0.0032, ys[1], "cota superior aprox. del 95 % del valor p;", fontsize=S.T_CHICO, color=S.AZUL, ha="left",
            va="center")
    bx.text(0.0032, ys[2], "pasan Holm y Bonferroni", fontsize=S.T_CHICO, color=S.AZUL, ha="left", va="center")
    filas_csv += [["calculado:valor_p_minimo", pmin, "2/(B + 1), B = {}".format(B)], ["calculado:umbral_bonferroni", 0.05 / m, "0,05/25"]]
    return filas_csv


def panel_escalera(fig, gsa, con):
    """Una columna por estadístico, una fila por peldaño. Todo de escalera_peldanos.csv (C2: peldaños 0 a 2 por
    permutaciones exactas, 2 000 redes; 3 y 4 de la cadena de lazos, 20 000 redes). Se comprueba que el peldaño 3
    coincida con la tabla de contrastes del nulo."""
    esc = E.leer_csv("escalera_peldanos.csv")
    filas_csv = []
    ga = gsa.subgridspec(1, len(ESCALERA_EST), wspace=0.24)
    ny = len(PELDANOS)
    for j, (clave, cid, nom, dec) in enumerate(ESCALERA_EST):
        ax = fig.add_subplot(ga[j])
        filas = {int(float(r["peldano"])): r for r in esc if r["estadistico"] == clave}
        c = con[cid]
        r3 = filas[3]
        assert abs(float(r3["q025"]) - float(c["q025"])) < 1e-9 and abs(float(r3["observado"]) - float(c["observado"])) < 1e-9
        obs = float(r3["observado"])
        todos = [float(f[q]) for f in filas.values() for q in ("q025", "q975", "observado")]
        lo_all, hi_all = min(todos), max(todos)
        pad = 0.08 * (hi_all - lo_all)
        for pel, _ in PELDANOS:
            y = ny - 1 - pel
            if pel not in filas:
                ax.text((lo_all + hi_all) / 2, y, "no se define" if clave == "hom_hecho" else "no calculado", ha="center", va="center", fontsize=S.T_CHICO,
                        color=S.GRIS_MEDIO)
                continue
            f = filas[pel]
            med, q1, q2, ob = (float(f[x]) for x in ("media", "q025", "q975", "observado"))
            dentro = q1 <= ob <= q2
            ax.add_patch(Rectangle((q1, y - 0.28), max(q2 - q1, 0.004 * (hi_all - lo_all)), 0.56,
                                   facecolor=S.GRIS_NULO, edgecolor="none" if not dentro else S.TINTA_SUAVE,
                                   linewidth=0.7, zorder=1))
            ax.plot([med, med], [y - 0.28, y + 0.28], color=S.TINTA_SUAVE, lw=0.8, zorder=2)
            if abs(ob - obs) > 1e-9:  # el hecho como nodo tiene su propio observado
                ax.plot([ob, ob], [y - 0.4, y + 0.4], color=S.VERDE, lw=1.4, zorder=3)
            filas_csv += [[f"escalera_peldanos:{clave}:peldano{pel}:q025", round(q1, 6), "banda 95 % central"],
                          [f"escalera_peldanos:{clave}:peldano{pel}:q975", round(q2, 6), "banda 95 % central"],
                          [f"escalera_peldanos:{clave}:peldano{pel}:media", round(med, 6), "media del nulo"],
                          [f"escalera_peldanos:{clave}:peldano{pel}:observado", round(ob, 6), "observado"],
                          [f"escalera_peldanos:{clave}:peldano{pel}:dentro", int(dentro), "1 si el observado cae en la banda"]]
        y_hecho = 0 if 4 in filas else None
        ax.plot([obs, obs], [(0.5 if y_hecho is not None else -0.6), ny - 0.45], color=S.VERDE, lw=1.4, zorder=3)
        ax.set_xlim(lo_all - pad, hi_all + pad)
        ax.set_ylim(-0.6, ny - 0.45)
        ax.set_yticks(range(ny))
        ax.set_yticklabels([lab for _, lab in PELDANOS][::-1] if j == 0 else [], fontsize=S.T_CHICO)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        ax.xaxis.set_major_locator(plt.MaxNLocator(3, min_n_ticks=2))
        if clave.startswith("hom_hecho"):
            ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _p: S.num(v * 1000, 1)))
            txt = S.num(obs * 1000, 2)
        else:
            ax.xaxis.set_major_formatter(S.formato_coma(3 if dec == 3 else 0))
            txt = S.num(obs, 1 if dec == 1 else (3 if dec == 3 else 0))
        ax.set_title(nom, fontsize=S.T_CHICO, fontweight="normal", loc="center", pad=12, linespacing=1.0)
        ax.text(0.5, 1.0, txt, ha="center", va="bottom", fontsize=S.T_CHICO, color=S.VERDE,
                fontweight="bold", transform=ax.transAxes)
        for yy in range(ny):
            ax.axhline(yy, color="#f1f3f4", lw=0.5, zorder=0)
    return filas_csv


def dibujar():
    con, cor, B = datos_holm()
    hay_a = E.existe("escalera_peldanos.csv")
    fig = plt.figure(figsize=(S.ANCHO, (14.9 if hay_a else 9.5) * S.CM))
    if hay_a:
        gsa = fig.add_gridspec(1, 1, left=0.20, right=0.985, top=0.886, bottom=0.685)[0]
        gsb = fig.add_gridspec(1, 1, left=0.37, right=0.975, top=0.545, bottom=0.075)[0]
        fa = panel_escalera(fig, gsa, con)
        fig.text(0.012, 0.985, "a. Escalera de nulos: las filas indican la restricción y las columnas, el estadístico", fontsize=S.T_TITULO,
                 fontweight="bold", ha="left", va="top")
        fig.text(0.012, 0.637, "Fila 4: con el hecho como nodo, el observado es propio (raya verde corta); región y cercanía "
                 "no se calcularon.", fontsize=S.T_CHICO, color=S.TINTA_SUAVE, va="top")
        yb = 0.597
    else:
        gsb = fig.add_gridspec(1, 1, left=0.335, right=0.975, top=0.93, bottom=0.11)[0]
        fa = None
        yb = 0.985
    bx = fig.add_subplot(gsb)
    fb = panel_holm(bx, con, cor, B)
    fig.text(0.012, yb, "b. Los 25 contrastes de la familia, ordenados por su valor p, con la corrección de Holm",
             fontsize=S.T_TITULO, fontweight="bold", ha="left", va="top")
    lotes = {"fig05b": fb}
    if fa is not None:
        lotes["fig05a"] = fa
    S.guardar(fig, "fig05", filas_por_archivo=lotes)


if __name__ == "__main__":
    dibujar()
    print("fig05 lista;", E.informe_usadas())
