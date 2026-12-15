"""Perfil del recuento: víctimas del núcleo y víctimas sin nota localizada por región, rol, tipo de municipio y de hecho.

Lee ``datos/base/victimas_v10.csv`` y ``datos/base/celdas_v10.csv`` (once medios, 2024 y 2025, régimen de observación
de la base, el mismo de ``analisis/a01_base_y_cifra/cifras_ancla.py``) y cuenta, en cada grupo, las víctimas, las que
no tienen ninguna celda con nota y su porcentaje. Solo agregados: una casilla de 1 a 4 se escribe «menos de cinco» y
su porcentaje no se informa. Comprueba que los grupos suman el total y el recuento del registro. Sin aleatoriedad.

Salida: ``resultados/cifras_generadas/nuevas_c10_perfil.csv`` (formato del registro) y
``resultados/cifras_generadas/perfil_sin_nota.csv`` (la tabla, para leerla sin LaTeX).
"""

from __future__ import annotations

import csv
import sys
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from rutas import BASE, CIFRAS_GENERADAS  # noqa: E402

COLUMNAS = ["clave", "valor", "texto", "unidad", "denominador", "clase", "metodo", "semilla", "guion", "origen"]
GUION = "analisis/a09_cifras/cifras_perfil.py"
ORIGEN = "datos/base/victimas_v10.csv y celdas_v10.csv"
ANIOS = {"2024", "2025"}
MINIMO = 5   # casillas de 1 a 4 no se publican

# (dimensión, sufijo de la macro, rótulo de la tabla, condición sobre la fila de víctima)
GRUPOS = [
    ("Región", "Caribe", "Caribe", lambda v: v["region"] == "Caribe"),
    ("Región", "Suroccidente", "Suroccidente", lambda v: v["region"] == "Suroccidente"),
    ("Región", "AntioquiaChoco", "Antioquia y Chocó", lambda v: v["region"] == "Antioquia y Chocó"),
    ("Región", "CentroSurOriente", "Centro, sur y oriente", lambda v: v["region"] == "Centro, sur y oriente"),
    ("Región", "Nororiente", "Nororiente", lambda v: v["region"] == "Nororiente"),
    ("Rol", "Lider", "Líder social", lambda v: v["rol"] == "Líder"),
    ("Rol", "Firmante", "Firmante del Acuerdo", lambda v: v["rol"] == "Firmante"),
    ("Municipio", "Capital", "Capital de departamento", lambda v: v["capital_dep"] == "1"),
    ("Municipio", "NoCapital", "Otro municipio", lambda v: v["capital_dep"] == "0"),
    ("Hecho", "HechoUna", "Con una víctima", lambda v: float(v["victimas_hecho"]) == 1),
    ("Hecho", "HechoVarias", "Con dos o más víctimas", lambda v: float(v["victimas_hecho"]) >= 2),
]


def leer(nombre: str) -> list[dict]:
    """Lee una tabla de la base en UTF-8."""
    with (BASE / nombre).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def texto(x: float, decimales: int = 0) -> str:
    """Coma decimal con llaves y redondeo mitad hacia arriba, como el resto del registro."""
    q = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP)
    return f"{q:.{decimales}f}".replace(".", "{,}")


def main() -> None:
    """Cuenta y escribe el perfil."""
    victimas = [v for v in leer("victimas_v10.csv") if v["anio"] in ANIOS]
    celdas = [c for c in leer("celdas_v10.csv") if c["marco"] == "once medios" and c["anio"] in ANIOS]
    con_nota = Counter(c["id_victima"] for c in celdas if c["z_corte"] != "" and float(c["z_corte"]) == 1)
    sin_nota = {v["id_victima"] for v in victimas if con_nota.get(v["id_victima"], 0) == 0}

    filas, tabla, sumas = [], [], Counter()
    for dimension, sufijo, rotulo, condicion in GRUPOS:
        grupo = [v for v in victimas if condicion(v)]
        n, s = len(grupo), sum(v["id_victima"] in sin_nota for v in grupo)
        sumas[dimension, "n"] += n
        sumas[dimension, "sin"] += s
        oculto = 0 < s < MINIMO
        pct = None if oculto else 100 * s / n
        base = {"unidad": "víctimas", "denominador": "", "clase": "conteo", "semilla": "no aplica", "guion": GUION,
                "origen": ORIGEN}
        filas.append({**base, "clave": f"perfil{sufijo}N", "valor": n, "texto": texto(n),
                      "metodo": f"víctimas del núcleo: {rotulo}"})
        filas.append({**base, "clave": f"perfil{sufijo}Sin", "valor": "" if oculto else s,
                      "texto": "menos de cinco" if oculto else texto(s), "denominador": n,
                      "metodo": f"sin nota localizada: {rotulo}"})
        filas.append({**base, "clave": f"perfil{sufijo}Pct", "valor": "" if oculto else round(pct, 1),
                      "texto": "" if oculto else texto(pct, 1), "unidad": "%", "denominador": n,
                      "metodo": f"porcentaje sin nota localizada: {rotulo}"})
        tabla.append({"dimension": dimension, "grupo": rotulo, "victimas": n,
                      "sin_nota": "menos de cinco" if oculto else s, "pct_sin_nota": "" if oculto else round(pct, 1)})

    # cada dimensión reparte a todas las víctimas y a todas las que no tienen nota
    for dimension in {g[0] for g in GRUPOS}:
        assert sumas[dimension, "n"] == len(victimas), (dimension, sumas[dimension, "n"])
        assert sumas[dimension, "sin"] == len(sin_nota), (dimension, sumas[dimension, "sin"])
    # las personas que figuran en las dos listas se cuentan como firmantes
    assert all(v["rol"] == "Firmante" for v in victimas if v["tambien_lider"] == "1")

    CIFRAS_GENERADAS.mkdir(parents=True, exist_ok=True)
    with (CIFRAS_GENERADAS / "nuevas_c10_perfil.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS, lineterminator="\n")
        w.writeheader()
        w.writerows(filas)
    with (CIFRAS_GENERADAS / "perfil_sin_nota.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tabla[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(tabla)
    print(f"perfil: {len(victimas)} víctimas, {len(sin_nota)} sin nota, {len(filas)} macros")
    for t in tabla:
        print(f"  {t['dimension']:10s} {t['grupo']:26s} {t['victimas']:4d} {t['sin_nota']!s:>14s} {t['pct_sin_nota']!s:>6s}")


if __name__ == "__main__":
    main()
