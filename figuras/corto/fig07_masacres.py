"""Figura 7. Masacres y hechos de la lista con el mismo instrumento, núcleo 2024 y 2025.
(a) Por medio: porcentaje de hechos observados con nota localizada en la red de hechos de la lista y en la de masacres,
    en mancuernas, con los once medios en tres capas.
(b) Razón de odds de nota de una masacre frente a un hecho de la lista (logit con efectos fijos de año, departamento y
    medio; intervalo de Wald del 95 % con errores agrupados por hecho), para los once medios y por capa.

Entradas (todas versionadas en el repositorio):
  - analisis/a05_masacres/masacres/tablas/m11_por_medio.csv (lo escribe m11_contraste.py; filas del periodo 2024-2025,
    tipo «hecho de la lista»): columnas size (celdas observadas, una por hecho y medio), sum (con nota) y pct. Son los
    386 hechos de la lista del núcleo que no coinciden con una masacre, con las celdas de F8 colapsadas a hecho. Es la
    tabla sobre la que m11 calcula el Spearman de 0,95 entre redes. La casilla de Las2orillas viene como «<5» (de 1 a 4
    hechos con nota) y no se puede rehacer exacta con datos versionados: se dibuja como círculo hueco en el máximo
    posible, 4/385.
  - analisis/a05_masacres/masacres/tablas/base_masacres.csv y base_celdas_masacres.csv (lado de las masacres): las 154
    masacres de 2024 y 2025, celdas observadas con la máscara simétrica (y_sim no vacío) y con nota (y_sim = 1),
    sumadas por medio. Es la misma cuenta que m11_por_medio.csv (tipo «masacre»); el guion comprueba que coinciden en
    cada medio sin casilla «<5» y usa el conteo exacto de la base pública en los dos medios donde m11 escribe «<5».
  - datos/base/medios_v10.csv (por medios_base.csv): nombre completo de cada medio.
  - cifras/cifras.csv: razones de odds de (b): cifMasORNucleo, cifMasORComNucleo, cifMasORRegNucleo, cifMasORAltNucleo,
    cada una con Lo y Hi. Se comprueban contra m11_por_tipo_de_medio.csv y m11_contraste.csv.
Salida: salida/fig07.pdf, fig07.png, fig07_datos.csv.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FixedLocator, NullLocator  # noqa: E402
from matplotlib.transforms import blended_transform_factory  # noqa: E402

import entradas as E  # noqa: E402
import estilo as S  # noqa: E402

TABLAS = os.path.join(E.RAIZ, "analisis", "a05_masacres", "masacres", "tablas")
CAPAS = [("Comerciales nacionales", ["caracol", "infobae", "blu", "espectador", "cambio"]),
         ("Diarios regionales", ["heraldo", "vanguardia"]),
         ("Independientes", ["colombiainforma", "lasilla", "las2orillas", "verdadabierta"])]
# (b): (clave del registro, rótulo, tipo_medio en m11_por_tipo_de_medio.csv)
RAZONES = [("cifMasORNucleo", "Los once medios", None),
           ("cifMasORComNucleo", "Comerciales", "comercial"),
           ("cifMasORRegNucleo", "Regionales", "regional"),
           ("cifMasORAltNucleo", "Independientes", "alternativo")]
COLOR_MAS = S.AZUL


def _csv(nombre):
    import csv
    p = os.path.join(TABLAS, nombre)
    E.USADAS[nombre] = os.path.relpath(p, E.RAIZ)
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def datos_por_medio():
    """{medio: dict(n_lis, k_lis, pct_lis, n_mas, k_mas, pct_mas, lis_menor5)} del núcleo 2024 y 2025."""
    m11 = {(r["medio"], r["tipo"]): r for r in _csv("m11_por_medio.csv") if r["periodo"] == "2024-2025"}
    anio = {r["id_publico"]: r["anio"] for r in _csv("base_masacres.csv")}
    mas = {}
    for r in _csv("base_celdas_masacres.csv"):
        if anio[r["id_publico"]] in ("2024", "2025") and r["y_sim"] != "":
            n, k = mas.get(r["medio"], (0, 0))
            mas[r["medio"]] = (n + 1, k + (float(r["y_sim"]) == 1))
    out = {}
    for _capa, medios in CAPAS:
        for m in medios:
            lis, rm = m11[(m, "hecho de la lista")], m11[(m, "masacre")]
            n_mas, k_mas = mas[m]
            assert int(rm["size"]) == n_mas, (m, rm["size"], n_mas)
            if rm["sum"] != "<5":
                assert int(rm["sum"]) == k_mas, (m, rm["sum"], k_mas)
            else:
                assert 1 <= k_mas <= 4, (m, k_mas)
            n_lis = int(lis["size"])
            menor5 = lis["sum"] == "<5"
            k_lis = None if menor5 else int(lis["sum"])
            out[m] = dict(n_lis=n_lis, k_lis=k_lis, lis_menor5=menor5,
                          pct_lis=100 * (4 if menor5 else k_lis) / n_lis,
                          n_mas=n_mas, k_mas=k_mas, pct_mas=100 * k_mas / n_mas)
    return out


def razones():
    tipo = {r["tipo_medio"]: r for r in _csv("m11_por_tipo_de_medio.csv") if r["periodo"] == "núcleo 2024-2025"}
    total = [r for r in _csv("m11_contraste.csv") if r["marco"].startswith("núcleo 2024-2025")][0]
    out = []
    for clave, rot, t in RAZONES:
        o, lo, hi = E.cifra(clave), E.cifra(clave + "Lo"), E.cifra(clave + "Hi")
        ref = tipo[t] if t else total
        for v, col in ((o, "odds_ratio"), (lo, "ic_lo"), (hi, "ic_hi")):
            assert abs(float(ref[col]) - v) < 0.006, (clave, col, ref[col], v)
        out.append((clave, rot, o, lo, hi))
    return out


def dibujar():
    pm = datos_por_medio()
    nombres = {r["medio"]: r["nombre"] for r in E.leer_csv("medios_v10.csv")}
    ors = razones()

    fig = plt.figure(figsize=(S.ANCHO, 6.6 * S.CM))
    ax = fig.add_axes([0.165, 0.155, 0.325, 0.70])
    bx = fig.add_axes([0.665, 0.155, 0.175, 0.70])

    # ---------------- (a) mancuernas por medio
    filas = []
    y = 0.0
    ys, rot_y = [], []
    cabeceras = []
    for g, (capa, medios) in enumerate(CAPAS):
        if g:
            y -= 0.75
        cabeceras.append((capa, y))
        y -= 1.0
        for m in medios:
            d = pm[m]
            ys.append(y)
            rot_y.append(nombres[m])
            ax.plot([d["pct_lis"], d["pct_mas"]], [y, y], color="#b9bec2", lw=1.6, zorder=2, solid_capstyle="round")
            if d["lis_menor5"]:
                ax.scatter([d["pct_lis"]], [y], s=30, facecolor="none", edgecolor=S.VERDE, linewidth=1.0, zorder=6)
            else:
                S.conteo(ax, d["pct_lis"], y, color=S.VERDE, s=30, z=6)
            S.conteo(ax, d["pct_mas"], y, color=COLOR_MAS, s=30, z=5)
            if max(d["pct_lis"], d["pct_mas"]) < 2:
                # puntos casi superpuestos: los conteos exactos a la derecha
                # (lejos de los puntos y alineados al borde derecho, para que no se lean como una leyenda)
                ax.text(91, y, "{} hechos y {} {} con nota".format("<5" if d["lis_menor5"] else S.num(d["k_lis"]),
                                                       S.num(d["k_mas"]), "masacre" if d["k_mas"] == 1 else "masacres"),
                        ha="right", va="center", fontsize=S.T_CHICO, color=S.TINTA_SUAVE, style="italic", zorder=3,
                        bbox=dict(facecolor="white", edgecolor="none", pad=0.4))
            base = f"m11_por_medio:2024-2025:{m}:hecho de la lista"
            if d["lis_menor5"]:
                filas += [[base + ":size", d["n_lis"], f"{nombres[m]}: hechos de la lista observados"],
                          [base + ":sum", "<5", f"{nombres[m]}: con nota (casilla de 1 a 4)"],
                          [f"calculado:4/{base}:size", round(d["pct_lis"], 1),
                           f"{nombres[m]}: círculo hueco en el máximo posible (%)"]]
            else:
                filas += [[base + ":size", d["n_lis"], f"{nombres[m]}: hechos de la lista observados"],
                          [base + ":sum", d["k_lis"], f"{nombres[m]}: hechos de la lista con nota"],
                          [base + ":pct", round(d["pct_lis"], 1), f"{nombres[m]}: punto verde (%)"]]
            bm = f"base_celdas_masacres:2024-2025:{m}"
            filas += [[bm + ":observadas", d["n_mas"], f"{nombres[m]}: masacres observadas (y_sim no vacío)"],
                      [bm + ":con_nota", d["k_mas"], f"{nombres[m]}: masacres con nota (y_sim = 1)"],
                      [bm + ":pct", round(d["pct_mas"], 1), f"{nombres[m]}: punto azul (%)"]]
            y -= 1.0
    y_min = y + 0.4
    ax.set_yticks(ys)
    ax.set_yticklabels(rot_y, fontsize=S.T_BASE)
    ax.tick_params(axis="y", length=0, pad=3)
    for capa, yc in cabeceras:
        ax.text(0.012, yc - 0.12, capa, transform=blended_transform_factory(fig.transFigure, ax.transData),
                ha="left", va="center", fontsize=S.T_CHICO, color=S.TINTA_SUAVE, style="italic")
    ax.set_ylim(y_min, 0.35)
    ax.set_xlim(-2.5, 92)
    ax.set_xticks(range(0, 81, 20))
    ax.xaxis.set_major_formatter(S.formato_coma(0))
    ax.set_xlabel("Hechos con nota localizada (%)")
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", color="#eef0f1", lw=0.6, zorder=0)
    ax.set_axisbelow(True)
    # rótulos directos de los dos puntos, en la cabecera de la primera capa, sobre la fila de Caracol Radio
    d0 = pm[CAPAS[0][1][0]]
    yc0 = cabeceras[0][1] - 0.12
    ax.text(d0["pct_lis"] + 1.0, yc0, "hechos de la lista", ha="right", va="center", fontsize=S.T_CHICO,
            color=S.VERDE, fontweight="bold")
    ax.text(d0["pct_mas"], yc0, "masacres", ha="center", va="center", fontsize=S.T_CHICO,
            color=COLOR_MAS, fontweight="bold")
    fig.text(0.012, 0.975, "a. Nota localizada, por medio", fontsize=S.T_TITULO,
             fontweight="bold", ha="left", va="top")

    # ---------------- (b) razones de odds
    ny = len(ors)
    for i, (clave, rot, o, lo, hi) in enumerate(ors):
        yy = ny - 1 - i
        S.remuestreo(bx, yy, lo, hi, color=COLOR_MAS, remate=0.13, lw=1.0)
        S.conteo(bx, o, yy, color=COLOR_MAS, s=30)
        bx.text(0.985, yy, "{} ({} a {})".format(S.num(o, 2), S.num(lo, 2), S.num(hi, 2)),
                transform=blended_transform_factory(fig.transFigure, bx.transData),
                ha="right", va="center", fontsize=S.T_CHICO, color=S.TINTA)
        filas += [[E.k(clave), f"{o:.2f}", f"(b) {rot}: razón de odds"],
                  [E.k(clave + "Lo"), f"{lo:.2f}", f"(b) {rot}: extremo inferior del 95 %"],
                  [E.k(clave + "Hi"), f"{hi:.2f}", f"(b) {rot}: extremo superior del 95 %"]]
    bx.axvline(1, color=S.GRIS_MEDIO, lw=0.8, ls=(0, (3, 2)), zorder=1)
    bx.set_xscale("log")
    bx.set_xlim(0.36, 6.5)
    bx.xaxis.set_major_locator(FixedLocator([0.5, 1, 2, 4]))
    bx.xaxis.set_minor_locator(NullLocator())
    bx.xaxis.set_major_formatter(S.formato_coma())
    bx.set_yticks(range(ny))
    bx.set_yticklabels([r for _c, r, *_x in ors][::-1], fontsize=S.T_BASE)
    bx.tick_params(axis="y", length=0, pad=3)
    bx.set_ylim(-0.55, ny - 0.25)
    bx.spines["left"].set_visible(False)
    bx.grid(axis="x", color="#eef0f1", lw=0.6, zorder=0)
    bx.set_axisbelow(True)
    bx.set_xlabel("Razón de odds (escala log.)")
    fig.text(0.52, 0.975, "b. Masacre frente a hecho de la lista", fontsize=S.T_TITULO, fontweight="bold",
             ha="left", va="top")
    S.guardar(fig, "fig07", filas)


if __name__ == "__main__":
    dibujar()
    print("fig07 lista;", E.informe_usadas())
