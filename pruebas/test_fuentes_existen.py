"""Cada guion del mando carga archivos que existen: los source() de R y los sys.path.insert de Python.

Prueba estática (no corre los guiones). Recorre los guiones de reproducir.ETAPAS y, en R, también los archivos que
ellos cargan con source(), hasta agotar la cadena.
"""

import re
import sys

from conftest import RAIZ

sys.path.insert(0, str(RAIZ))
import reproducir  # noqa: E402

CADENA = r'((?:\s*"[^"]+"\s*,?)+)'
FUENTE_REPO = re.compile(r'source\(file\.path\(Sys\.getenv\("MN_REPO",\s*"\."\)\s*,' + CADENA + r"\)")
FUENTE_RAIZ = re.compile(r"source\(file\.path\((RAIZ|COMUN)\s*," + CADENA + r"\)")
BASE_R = {"RAIZ": (), "COMUN": ("analisis", "comun")}
PARTES = re.compile(r'"([^"]+)"')
PADRES = re.compile(r'sys\.path\.insert\(0,\s*str\((?:pathlib\.|__import__\("pathlib"\)\.)?Path\(__file__\)\.resolve\(\)'
                    r'\.parents\[(\d)\]((?:\s*/\s*"[^"]+")*)\)\)')
DESDE_RAIZ = re.compile(r'sys\.path\.insert\(0,\s*str\(RAIZ((?:\s*/\s*"[^"]+")*)\)\)')


def _guiones() -> list:
    rutas = []
    for guiones in reproducir.ETAPAS.values():
        for _, orden, _ in guiones:
            ruta = reproducir.ruta_del_guion(orden)
            if ruta:
                rutas.append(RAIZ / ruta)
    return rutas


def _faltantes_r(inicio, faltan: list, vistos: set) -> None:
    if inicio in vistos or not inicio.exists():
        return
    vistos.add(inicio)
    texto = inicio.read_text(encoding="utf-8", errors="replace")
    destinos = [RAIZ.joinpath(*PARTES.findall(m.group(1))) for m in FUENTE_REPO.finditer(texto)]
    destinos += [RAIZ.joinpath(*BASE_R[m.group(1)], *PARTES.findall(m.group(2))) for m in FUENTE_RAIZ.finditer(texto)]
    for destino in destinos:
        if not destino.exists():
            faltan.append(f"{inicio.relative_to(RAIZ).as_posix()} -> {destino.relative_to(RAIZ).as_posix()}")
        else:
            _faltantes_r(destino, faltan, vistos)


def test_guiones_del_mando_existen():
    """Salvo los documentos que se compilan aparte, todo guion del mando está en el repositorio."""
    opcionales = {RAIZ / g for g in reproducir.OPCIONALES.values()}
    faltan = [g.relative_to(RAIZ).as_posix() for g in _guiones() if not g.exists() and g not in opcionales]
    assert faltan == []


def test_source_de_r_existe():
    faltan, vistos = [], set()
    for guion in _guiones():
        if guion.suffix == ".R":
            _faltantes_r(guion, faltan, vistos)
    assert len(vistos) > 10
    assert faltan == [], faltan[:20]


def test_sys_path_de_python_existe():
    faltan, revisadas = [], 0
    for guion in _guiones():
        if guion.suffix != ".py" or not guion.exists():
            continue
        texto = guion.read_text(encoding="utf-8")
        for m in PADRES.finditer(texto):
            destino = guion.resolve().parents[int(m.group(1))].joinpath(*PARTES.findall(m.group(2)))
            revisadas += 1
            if not destino.exists():
                faltan.append(f"{guion.relative_to(RAIZ).as_posix()} -> {destino}")
        for m in DESDE_RAIZ.finditer(texto):
            destino = RAIZ.joinpath(*PARTES.findall(m.group(1)))
            revisadas += 1
            if not destino.exists():
                faltan.append(f"{guion.relative_to(RAIZ).as_posix()} -> {destino}")
    assert revisadas > 10
    assert faltan == [], faltan
