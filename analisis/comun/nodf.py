"""NODF con la convención del repositorio (la de ``c04_nodf`` en ``analisis/comun/red_comun.R``).

La matriz va con los medios en las filas y los nodos (víctimas o hechos) en las columnas. Las columnas vacías se
quitan antes de contar. Para cada par de filas (o de columnas) con grados distintos, la menor aporta el porcentaje de
sus unos que también están en la mayor; los pares de igual grado aportan cero pero cuentan en el denominador, que es
n (n − 1) / 2. El NODF total suma los aportes de filas y columnas y divide por la suma de los dos denominadores.
"""

from __future__ import annotations

from itertools import combinations

Matriz = list[list[int]]


def _aportes(filas: Matriz) -> tuple[float, int]:
    """Suma de aportes (en porcentaje) y número de pares de un conjunto de vectores 0/1."""
    grados = [sum(f) for f in filas]
    suma = 0.0
    for i, j in combinations(range(len(filas)), 2):
        mayor, menor = (i, j) if grados[i] > grados[j] else (j, i)
        if grados[mayor] == grados[menor] or grados[menor] == 0:
            continue
        comunes = sum(a & b for a, b in zip(filas[mayor], filas[menor]))
        suma += 100.0 * comunes / grados[menor]
    n = len(filas)
    return suma, n * (n - 1) // 2


def nodf(z: Matriz) -> dict[str, float]:
    """NODF entre columnas (``nodf_col``), entre filas (``nodf_fil``) y total (``nodf``), como ``c04_nodf``."""
    columnas = [list(c) for c in zip(*z) if sum(c) > 0]
    filas = [list(f) for f in zip(*columnas)] if columnas else [[] for _ in z]
    s_fil, n_fil = _aportes(filas)
    s_col, n_col = _aportes(columnas)
    return {"nodf_col": s_col / n_col, "nodf_fil": s_fil / n_fil, "nodf": (s_fil + s_col) / (n_fil + n_col)}
