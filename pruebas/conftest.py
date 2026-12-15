"""Configuración común de las pruebas: rutas de importación y la raíz del repositorio."""

import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
os.environ.setdefault("MN_REPO", str(RAIZ))
for carpeta in (RAIZ / "analisis" / "comun", RAIZ / "cifras", RAIZ / "pruebas", RAIZ / "analisis" / "a02_red"):
    sys.path.insert(0, str(carpeta))
