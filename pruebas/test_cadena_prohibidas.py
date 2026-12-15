"""La cadena de lazos muestrea de manera uniforme con celdas prohibidas, en casos enumerables.

Corre ``analisis/a10_sensibilidad/05_cadena_uniforme_prohibidas.R`` con Rscript (alrededor de un minuto) y lee su
tabla. En cada caso: el conjunto de matrices con los márgenes y la máscara se enumera por fuerza bruta; la cadena del
análisis (``lazos_pasos``) lo visita entero, no sale de él y sus frecuencias son compatibles con la uniforme (ji
cuadrado, semilla fija). En el primer caso los intercambios 2 x 2 solos no conectan el conjunto; en todos, con los lazos sí.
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
def casos():
    """Corre el guion de R y devuelve sus filas."""
    salida = subprocess.run([RS, "analisis/a10_sensibilidad/05_cadena_uniforme_prohibidas.R"], cwd=RAIZ,
                            capture_output=True, text=True, env=dict(os.environ, MN_REPO=str(RAIZ)))
    assert salida.returncode == 0, salida.stdout[-2000:] + salida.stderr[-2000:]
    with (RAIZ / "resultados" / "sensibilidad" / "k5_cadena_uniforme.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_hay_tres_casos(casos):
    assert len(casos) == 3


def test_tamano_enumerable(casos):
    for c in casos:
        assert 30 <= int(c["matrices"]) <= 300
        assert int(c["celdas_prohibidas"]) > 0


def test_intercambios_de_cuatro_celdas_no_bastan_y_los_lazos_si(casos):
    a = casos[0]
    assert int(a["alcanzables_solo_2x2"]) < int(a["matrices"])
    for c in casos:
        assert int(c["alcanzables_con_lazos"]) == int(c["matrices"])


def test_frecuencias_compatibles_con_la_uniforme(casos):
    for c in casos:
        assert int(c["no_visitadas"]) == 0
        assert int(c["fuera_del_conjunto"]) == 0
        assert float(c["p"]) > 0.001
