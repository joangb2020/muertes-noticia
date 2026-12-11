"""Rutas relativas a la raíz del repositorio.

La raíz se toma de la variable de entorno MN_REPO si existe; si no, es la carpeta que contiene a analisis/.
"""
import os
import pathlib

RAIZ = pathlib.Path(os.environ.get("MN_REPO", pathlib.Path(__file__).resolve().parents[1]))
BASE = RAIZ / "datos" / "base"
TERRITORIO = RAIZ / "datos" / "territorio"
RESULTADOS = RAIZ / "resultados"
RESULTADOS.mkdir(exist_ok=True)
