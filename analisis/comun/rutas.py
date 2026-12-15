"""Rutas del repositorio para los guiones de Python.

La raíz se toma de la variable de entorno ``MN_REPO`` (``reproducir.py`` la fija); si no está, es la carpeta que
contiene ``reproducir.py``, buscada hacia arriba desde este archivo. Ningún guion escribe rutas absolutas.
"""

from __future__ import annotations

import os
from pathlib import Path


def raiz_repositorio() -> Path:
    """Devuelve la raíz del repositorio."""
    desde_entorno = os.environ.get("MN_REPO")
    if desde_entorno:
        return Path(desde_entorno).resolve()
    for carpeta in Path(__file__).resolve().parents:
        if (carpeta / "reproducir.py").exists():
            return carpeta
    raise FileNotFoundError("No se encontró la raíz del repositorio: fije MN_REPO.")


RAIZ = raiz_repositorio()
ANALISIS = RAIZ / "analisis"
BASE = RAIZ / "datos" / "base"
TERRITORIO = RAIZ / "datos" / "territorio"
RESULTADOS = RAIZ / "resultados"
PARA_FIGURAS = RESULTADOS / "para_figuras"
CIFRAS_GENERADAS = RESULTADOS / "cifras_generadas"
TABLAS_TEX = RESULTADOS / "tablas_tex"
CIFRAS = RAIZ / "cifras"
for _carpeta in (RESULTADOS, PARA_FIGURAS, CIFRAS_GENERADAS, TABLAS_TEX):
    _carpeta.mkdir(parents=True, exist_ok=True)
