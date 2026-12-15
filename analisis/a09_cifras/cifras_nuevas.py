"""Macros de los cálculos nuevos C2 (escalera) y C3 (tabla por año), leídas de sus tablas.

Lee ``resultados/para_figuras/escalera_peldanos.csv`` (``analisis/a02_red/21_escalera.R``) y
``resultados/para_figuras/tabla_por_anio.csv`` (``analisis/a02_red/22_tabla_por_anio.R``) y escribe
``resultados/cifras_generadas/nuevas_c2_escalera.csv`` y ``nuevas_c3_por_anio.csv`` con el formato del registro
(clave, valor, texto, unidad, denominador, clase, metodo, semilla, guion, origen). Las macros de C1 y C6 las escriben
sus propios guiones. Sin aleatoriedad.

Nombres: ``esc`` + peldaño (Cero, Uno, Dos, Tres, Hecho) + estadístico (NodfVic, NodfMed, HomHecho, HomRegion,
Cercania) + medida (Media, De, Inf, Sup, Obs, Z); ``anio`` + columna (Veinticuatro, Veinticinco, Nucleo) + medida
(+ Media o Z para las que tienen nulo).
"""

from __future__ import annotations

import csv
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from rutas import CIFRAS_GENERADAS, PARA_FIGURAS  # noqa: E402

COLUMNAS = ["clave", "valor", "texto", "unidad", "denominador", "clase", "metodo", "semilla", "guion", "origen"]
PELDANOS = {"0": "Cero", "1": "Uno", "2": "Dos", "3": "Tres", "4": "Hecho"}
ESTADISTICOS = {"v_nodf_col": ("NodfVic", 2), "v_nodf_fil": ("NodfMed", 2), "hom_hecho": ("HomHecho", 4),
                "hom_region": ("HomRegion", 3), "cercania": ("Cercania", 1)}
COLUMNA_ANIO = {"2024": "Veinticuatro", "2025": "Veinticinco", "nucleo": "Nucleo"}
MEDIDAS_ANIO = {"victimas": ("Victimas", 0), "hechos": ("Hechos", 0), "celdas_observadas": ("CeldasObs", 0),
                "aristas": ("Aristas", 0), "densidad": ("Densidad", 3), "grado_medio_victima": ("GradoMedio", 2),
                "grado_de_victima": ("GradoDe", 2), "sin_nota": ("SinNota", 0), "asortatividad": ("Asort", 2),
                "v_nodf_col": ("NodfVic", 2), "v_nodf_fil": ("NodfMed", 2), "hom_hecho": ("HomHecho", 4),
                "hom_region": ("HomRegion", 3), "cercania": ("Cercania", 0)}


def texto(x: float, decimales: int) -> str:
    """Coma decimal con llaves, espacio fino de miles y signo menos tipográfico, redondeo mitad hacia arriba."""
    q = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP)
    s = f"{abs(q):,.{decimales}f}".replace(",", "\u0001").replace(".", "{,}").replace("\u0001", "\\,")
    return ("$-$" if q < 0 else "") + s


def leer(nombre: str) -> list[dict]:
    """Lee una tabla de ``resultados/para_figuras``."""
    with (PARA_FIGURAS / nombre).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def escribir(nombre: str, filas: list[dict]) -> None:
    """Escribe un archivo de macros nuevas."""
    with (CIFRAS_GENERADAS / nombre).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS)
        w.writeheader()
        w.writerows(filas)


def escalera() -> list[dict]:
    """Macros de la escalera de nulos (C2 y peldaños de la caché)."""
    filas = []
    for r in leer("escalera_peldanos.csv"):
        peldano = PELDANOS[r["peldano"]]
        nombre, dec = ESTADISTICOS[r["estadistico"]]
        semilla = "2026121521" if r["peldano"] in ("0", "1", "2") else "20762212, 20763212, 20764212 y 20765212 (caché)"
        clase = "banda del nulo (95 % central)"
        for medida, col, d in (("Media", "media", dec), ("De", "de", dec + 1), ("Inf", "q025", dec), ("Sup", "q975", dec),
                               ("Obs", "observado", dec), ("Z", "z", 1)):
            filas.append({"clave": f"esc{peldano}{nombre}{medida}", "valor": r[col], "texto": texto(r[col], d),
                          "unidad": "", "denominador": f"{r['redes']} redes", "clase": clase if medida in ("Inf", "Sup") else "",
                          "metodo": f"peldaño {r['peldano']} ({r['peldano_nombre']}), {col}", "semilla": semilla,
                          "guion": "analisis/a02_red/21_escalera.R", "origen": "resultados/para_figuras/escalera_peldanos.csv"})
    return filas


def por_anio() -> list[dict]:
    """Macros de la Tabla 2 por año (C3)."""
    filas = []
    for r in leer("tabla_por_anio.csv"):
        col = COLUMNA_ANIO[r["columna"]]
        nombre, dec = MEDIDAS_ANIO[r["medida"]]
        base = {"unidad": "", "denominador": "", "clase": "", "guion": "analisis/a02_red/22_tabla_por_anio.R",
                "origen": "resultados/para_figuras/tabla_por_anio.csv"}
        filas.append(base | {"clave": f"anio{col}{nombre}", "valor": r["valor"], "texto": texto(r["valor"], dec),
                             "metodo": f"{r['columna']}, {r['medida']}, máscara de la red", "semilla": "no aplica"})
        if r["nulo_media"] not in ("", "NA"):
            semilla = {"2024": "2026121522", "2025": "2026121523"}.get(r["columna"], "20762212, 20763212, 20764212 y 20765212 (caché)")
            for medida, c, d in (("Media", "nulo_media", dec if dec else 1), ("Z", "z", 1)):
                filas.append(base | {"clave": f"anio{col}{nombre}{medida}", "valor": r[c], "texto": texto(r[c], d),
                                     "metodo": f"{r['columna']}, {r['medida']}, nulo de lazos ({r['redes']} redes), {c}",
                                     "semilla": semilla, "denominador": f"{r['redes']} redes"})
    return filas


def main() -> None:
    """Escribe las macros de C2 y C3."""
    e, a = escalera(), por_anio()
    escribir("nuevas_c2_escalera.csv", e)
    escribir("nuevas_c3_por_anio.csv", a)
    print(f"macros nuevas: escalera {len(e)}, por año {len(a)}")


if __name__ == "__main__":
    main()
