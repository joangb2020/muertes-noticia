"""El NODF de la implementación coincide con el cálculo a mano y la enumeración del juguete da 188 matrices."""

import csv
import importlib.util

from conftest import RAIZ
from nodf import nodf


def _juguete():
    spec = importlib.util.spec_from_file_location("juguete", RAIZ / "analisis" / "a02_red" / "20_juguete.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def test_nodf_a_mano():
    """Matriz escalonada perfecta: NODF 100; dos filas disjuntas de igual grado: aportan cero."""
    assert nodf([[1, 1, 1], [1, 1, 0], [1, 0, 0]])["nodf"] == 100.0
    assert nodf([[1, 0], [0, 1]])["nodf"] == 0.0
    # Filas de grados 3 y 2 que comparten 1 de los 2 unos de la menor: 50; columnas de grados 2, 1, 1, 1:
    # la primera contiene a las otras tres (3 pares de 100) y los tres pares de grado 1 aportan cero; denominador 6.
    r = nodf([[1, 1, 1, 0], [1, 0, 0, 1]])
    assert r["nodf_fil"] == 50.0
    assert abs(r["nodf_col"] - 300 / 6) < 1e-12
    assert abs(r["nodf"] - 350 / 7) < 1e-12


def test_columna_vacia_fuera():
    """La columna sin unos se quita antes de contar (convención de c04_nodf)."""
    con, sin = nodf([[1, 1, 0], [1, 0, 0]]), nodf([[1, 1], [1, 0]])
    assert con == sin


def test_enumeracion_juguete():
    """188 matrices con los márgenes del juguete, todas distintas y con esos márgenes."""
    j = _juguete()
    matrices = j.enumerar(j.GRADOS_VICTIMA, j.GRADOS_MEDIO)
    assert len(matrices) == 188
    assert len({str(z) for z in matrices}) == 188
    for z in matrices:
        assert tuple(sum(f) for f in z) == j.GRADOS_MEDIO
        assert tuple(sum(c) for c in zip(*z)) == j.GRADOS_VICTIMA


def test_resumen_escrito():
    """El resumen escrito coincide con lo que da la implementación (24 de 188 llegan al máximo)."""
    with (RAIZ / "resultados" / "para_figuras" / "juguete_resumen.csv").open(encoding="utf-8") as f:
        r = {fila["medida"]: float(fila["valor"]) for fila in csv.DictReader(f)}
    j = _juguete()
    totales = [nodf(z)["nodf"] for z in j.enumerar(j.GRADOS_VICTIMA, j.GRADOS_MEDIO)]
    assert r["matrices"] == 188
    assert abs(r["nodf_observado"] - max(totales)) < 1e-9
    assert r["llegan"] == sum(t >= max(totales) - 1e-9 for t in totales) == 24
    assert abs(r["p_exacto"] - 24 / 188) < 1e-12
