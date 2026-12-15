"""Cada número de figuras/salida/*_datos.csv coincide con su clave en cifras/cifras.csv.

Formato acordado: columnas ``clave`` y ``valor_dibujado`` (otras columnas se ignoran). Las filas sin clave no se
revisan, y tampoco las que remiten a una celda de tabla (clave con «:», como ``escalera_peldanos:v_nodf_col:...``):
esas se cuentan aparte como referencias a tablas. Los conteos deben ser exactos; las proporciones se comparan con el redondeo del valor dibujado (tantos
decimales como traiga). Si las figuras aún no existen, la prueba se salta.
"""

import csv
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _decimal(texto):
    limpio = str(texto).replace("\\,", "").replace("{,}", ".").replace("$-$", "-").replace(" ", "").replace(",", ".")
    return Decimal(limpio)


REFERENCIAS_A_TABLAS = [0]


def revisar():
    """Devuelve (lista de discrepancias, número de archivos revisados)."""
    salida = RAIZ / "figuras" / "salida"
    archivos = sorted(salida.glob("*_datos.csv")) if salida.exists() else []
    with (RAIZ / "cifras" / "cifras.csv").open(encoding="utf-8") as f:
        cifras = {fila["clave"]: fila for fila in csv.DictReader(f)}
    malos = []
    REFERENCIAS_A_TABLAS[0] = 0
    for ruta in archivos:
        with ruta.open(encoding="utf-8-sig") as f:
            lector = csv.DictReader(f)
            if not lector.fieldnames or "clave" not in lector.fieldnames or "valor_dibujado" not in lector.fieldnames:
                malos.append(f"{ruta.name}: faltan las columnas clave y valor_dibujado")
                continue
            for fila in lector:
                clave = (fila["clave"] or "").strip()
                if not clave:
                    continue
                if ":" in clave:
                    REFERENCIAS_A_TABLAS[0] += 1
                    continue
                if clave not in cifras:
                    malos.append(f"{ruta.name}: la clave {clave} no está en cifras.csv")
                    continue
                try:
                    dibujado = _decimal(fila["valor_dibujado"])
                    referencia = cifras[clave]["valor"] or cifras[clave]["texto"]
                    valor = _decimal(referencia)
                except Exception:
                    malos.append(f"{ruta.name}: {clave} no es comparable ({fila['valor_dibujado']!r})")
                    continue
                exponente = dibujado.as_tuple().exponent
                redondeado = valor.quantize(Decimal(1).scaleb(exponente), rounding=ROUND_HALF_UP)
                if redondeado != dibujado:
                    malos.append(f"{ruta.name}: {clave} dibujado {dibujado}, registro {valor}")
    return malos, len(archivos)


def test_figuras_csv():
    import pytest

    malos, revisados = revisar()
    if revisados == 0:
        pytest.skip("aún no hay figuras/salida/*_datos.csv")
    assert malos == [], malos[:20]
