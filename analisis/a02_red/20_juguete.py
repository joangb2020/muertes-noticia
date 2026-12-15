"""C1. El juguete: una matriz de 8 víctimas por 4 medios y todas las matrices con sus mismos grados.

Grados de víctima (3, 2, 2, 3, 1, 1, 1, 0) y de medio (5, 4, 3, 1); sin celdas sin observar. Se enumeran todas las
matrices 0/1 con esos márgenes (enumeración completa, sin muestreo), se calcula el NODF de cada una con la convención
del repositorio (``analisis/comun/nodf.py``, igual a ``c04_nodf``) y se toma como matriz observada la primera, en el
orden de la enumeración, de NODF máximo. El valor p exacto es la fracción de matrices con NODF mayor o igual que el
observado (una cola: el NODF observado es el máximo). Además se calcula a mano el aporte de un par de víctimas, para
el texto. Sin aleatoriedad (semilla: no aplica).

Salidas:
    datos/juguete/matriz_8x4.csv                     la matriz observada (víctimas en filas, medios en columnas)
    resultados/para_figuras/juguete_matriz.csv       la misma, en formato largo, con los grados
    resultados/para_figuras/juguete_enumeracion.csv  una fila por matriz: índice, NODF total, entre víctimas, entre medios
    resultados/para_figuras/juguete_resumen.csv      matrices, NODF observado, media nula, cuántas llegan, p exacto
    resultados/cifras_generadas/nuevas_c1_juguete.csv  macros jug*
Uso: python analisis/a02_red/20_juguete.py
"""

from __future__ import annotations

import csv
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from nodf import nodf  # noqa: E402
from rutas import CIFRAS_GENERADAS, PARA_FIGURAS, RAIZ  # noqa: E402

GRADOS_VICTIMA = (3, 2, 2, 3, 1, 1, 1, 0)
GRADOS_MEDIO = (5, 4, 3, 1)
MEDIOS = ("A", "B", "C", "D")
GUION = "analisis/a02_red/20_juguete.py"


def enumerar(grados_victima: tuple[int, ...], grados_medio: tuple[int, ...]) -> list[list[list[int]]]:
    """Todas las matrices medios × víctimas con esos márgenes, por recorrido de las víctimas una a una."""
    m = len(grados_medio)
    salida: list[list[list[int]]] = []

    def recorrer(j: int, columnas: list[tuple[int, ...]], resto: list[int]) -> None:
        if j == len(grados_victima):
            if not any(resto):
                salida.append([[col[i] for col in columnas] for i in range(m)])
            return
        for medios in combinations(range(m), grados_victima[j]):
            if all(resto[i] > 0 for i in medios):
                nuevo = resto.copy()
                for i in medios:
                    nuevo[i] -= 1
                recorrer(j + 1, columnas + [tuple(1 if i in medios else 0 for i in range(m))], nuevo)

    recorrer(0, [], list(grados_medio))
    return salida


def par_a_mano(z: list[list[int]]) -> dict:
    """Aporte de un par de víctimas con grados distintos (la primera de grado 3 y la primera de grado 2)."""
    columnas = list(zip(*z))
    mayor = GRADOS_VICTIMA.index(3)
    menor = GRADOS_VICTIMA.index(2)
    comunes = sum(a & b for a, b in zip(columnas[mayor], columnas[menor]))
    return {"mayor": mayor + 1, "menor": menor + 1, "comunes": comunes, "grado_menor": GRADOS_VICTIMA[menor],
            "aporte": 100.0 * comunes / GRADOS_VICTIMA[menor]}


def texto(x: float, decimales: int) -> str:
    """Número con coma decimal y llaves, como las macros del documento."""
    return f"{x:.{decimales}f}".replace(".", "{,}")


def main() -> None:
    """Enumera, calcula y escribe las salidas."""
    matrices = enumerar(GRADOS_VICTIMA, GRADOS_MEDIO)
    valores = [nodf(z) for z in matrices]
    totales = [v["nodf"] for v in valores]
    maximo = max(totales)
    observado = next(i for i, t in enumerate(totales) if abs(t - maximo) < 1e-9)
    z = matrices[observado]
    llegan = sum(t >= totales[observado] - 1e-9 for t in totales)
    p_exacto = llegan / len(matrices)
    media = sum(totales) / len(totales)
    par = par_a_mano(z)

    (RAIZ / "datos" / "juguete").mkdir(parents=True, exist_ok=True)
    with (RAIZ / "datos" / "juguete" / "matriz_8x4.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["victima", *MEDIOS])
        for j in range(len(GRADOS_VICTIMA)):
            w.writerow([j + 1, *(z[i][j] for i in range(len(MEDIOS)))])
    with (PARA_FIGURAS / "juguete_matriz.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["victima", "medio", "valor", "grado_victima", "grado_medio"])
        for j, gv in enumerate(GRADOS_VICTIMA):
            for i, gm in enumerate(GRADOS_MEDIO):
                w.writerow([j + 1, MEDIOS[i], z[i][j], gv, gm])
    with (PARA_FIGURAS / "juguete_enumeracion.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["indice", "nodf", "nodf_victimas", "nodf_medios", "observada", "celdas"])
        for k, (zk, v) in enumerate(zip(matrices, valores)):
            celdas = "".join(str(zk[i][j]) for j in range(len(GRADOS_VICTIMA)) for i in range(len(MEDIOS)))
            w.writerow([k + 1, round(v["nodf"], 6), round(v["nodf_col"], 6), round(v["nodf_fil"], 6),
                        int(k == observado), celdas])
    resumen = {"matrices": len(matrices), "nodf_observado": totales[observado],
               "nodf_victimas_observado": valores[observado]["nodf_col"],
               "nodf_medios_observado": valores[observado]["nodf_fil"], "media_nula": media,
               "minimo": min(totales), "maximo": maximo, "llegan": llegan, "p_exacto": p_exacto,
               "par_mayor": par["mayor"], "par_menor": par["menor"], "par_comunes": par["comunes"],
               "par_aporte": par["aporte"]}
    with (PARA_FIGURAS / "juguete_resumen.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["medida", "valor"])
        w.writerows(resumen.items())
    macros = [
        ("jugMatrices", len(matrices), str(len(matrices)), "matrices", "", "enumeración completa"),
        ("jugNodfObs", totales[observado], texto(totales[observado], 2), "NODF", "", "observado (máximo)"),
        ("jugNodfMedia", media, texto(media, 2), "NODF", "matrices", "media de la distribución exacta"),
        ("jugNodfMin", min(totales), texto(min(totales), 2), "NODF", "matrices", "mínimo de la distribución exacta"),
        ("jugLlegan", llegan, str(llegan), "matrices", str(len(matrices)), "matrices con NODF mayor o igual"),
        ("jugP", p_exacto, texto(p_exacto, 3), "", "", "p exacto de una cola, llegan / matrices"),
        ("jugParComunes", par["comunes"], str(par["comunes"]), "medios", "", "par a mano: medios compartidos"),
        ("jugParAporte", par["aporte"], texto(par["aporte"], 1), "%", "", "par a mano: aporte al NODF"),
    ]
    with (CIFRAS_GENERADAS / "nuevas_c1_juguete.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["clave", "valor", "texto", "unidad", "denominador", "clase", "metodo", "semilla", "guion", "origen"])
        for clave, valor, txt, unidad, den, metodo in macros:
            w.writerow([clave, valor, txt, unidad, den, "conteo exacto", metodo, "no aplica", GUION,
                        "resultados/para_figuras/juguete_resumen.csv"])
    for k, v in resumen.items():
        print(f"{k:26s} {v}")


if __name__ == "__main__":
    main()
