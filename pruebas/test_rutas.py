"""Ningún guion que entra al mando, ninguna figura y el propio mando llevan rutas absolutas ni marcadores de ruta."""

import re
import sys

from conftest import RAIZ

sys.path.insert(0, str(RAIZ))
import reproducir  # noqa: E402

PROHIBIDO = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]{1,2}[A-Za-z]|<raiz_de_trabajo>|<carpeta_de_estudios>|<carpeta_modelos_previos>"
                       r"|Users[\\/]|MuertesNoticia")


def _archivos():
    vistos = {RAIZ / "reproducir.py", RAIZ / "comprobar.py"}
    for guiones in reproducir.ETAPAS.values():
        for _, orden, _ in guiones:
            ruta = reproducir.ruta_del_guion(orden)
            if ruta and (RAIZ / ruta).exists():
                vistos.add(RAIZ / ruta)
    vistos |= set((RAIZ / "analisis" / "comun").glob("*.py")) | set((RAIZ / "analisis" / "comun").glob("*.R"))
    vistos |= set((RAIZ / "analisis" / "a02_red" / "nulo_lazos").glob("v2_comun.R"))
    vistos |= set((RAIZ / "cifras").glob("*.py"))
    vistos |= {p for p in (RAIZ / "figuras").rglob("*.py") if "__pycache__" not in p.parts}
    return sorted(vistos)


def test_sin_rutas_absolutas():
    malos = []
    for p in _archivos():
        for i, linea in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if PROHIBIDO.search(linea):
                malos.append(f"{p.relative_to(RAIZ).as_posix()}:{i}")
    assert malos == [], malos[:20]
