"""La cadena de lazos visita el juguete con frecuencias compatibles con la uniforme; en el contraejemplo con celdas
prohibidas, la bola curva no sale de la matriz inicial y la cadena de lazos llega a las dos.

Corre ``analisis/a02_red/20b_juguete_cadena.R`` con Rscript (unos segundos) y lee su tabla.
"""

import csv
import os
import subprocess
import sys

import pytest

from conftest import RAIZ

sys.path.insert(0, str(RAIZ))
from reproducir import RS  # noqa: E402


@pytest.fixture(scope="module")
def resultado():
    """Corre el guion de R y devuelve la tabla prueba -> valor."""
    salida = subprocess.run([RS, "analisis/a02_red/20b_juguete_cadena.R"], cwd=RAIZ, capture_output=True, text=True,
                            env=dict(os.environ, MN_REPO=str(RAIZ)))
    assert salida.returncode == 0, salida.stdout[-2000:] + salida.stderr[-2000:]
    with (RAIZ / "resultados" / "para_figuras" / "juguete_cadena.csv").open(encoding="utf-8") as f:
        return {fila["prueba"]: float(fila["valor"]) for fila in csv.DictReader(f)}


def test_nodf_python_igual_a_r(resultado):
    assert resultado["matrices_juguete"] == 188
    assert resultado["dif_max_nodf_python_r"] < 1e-5


def test_lazos_uniforme_en_el_juguete(resultado):
    assert resultado["lazos_juguete_no_visitadas"] == 0
    assert resultado["lazos_juguete_fuera"] == 0
    assert resultado["lazos_juguete_ji2_p"] > 0.001


def test_bola_curva_bloqueada_en_el_contraejemplo(resultado):
    assert resultado["contraejemplo_lazos_de_grado_3"] >= 1
    assert resultado["contraejemplo_distintas_lazos"] == 2
    assert resultado["contraejemplo_distintas_bola_curva"] == 1
