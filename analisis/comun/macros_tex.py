"""Lectura y escritura de macros LaTeX de cifras (``\\newcommand{\\nombre}{texto}``).

Las cifras del documento viven como macros sin argumentos. Este módulo las lee respetando llaves anidadas
(``44{,}6``) e ignora los comentarios de línea, y las escribe de vuelta con el mismo formato.
"""

from __future__ import annotations

import re
from pathlib import Path

_INICIO = re.compile(r"\\newcommand\s*\{\\([A-Za-z]+)\}\s*\{")


def _quitar_comentarios(texto: str) -> str:
    """Quita los comentarios de línea (``%`` no escapado) y conserva los saltos de línea."""
    lineas = []
    for linea in texto.splitlines():
        corte = re.search(r"(?<!\\)%", linea)
        lineas.append(linea[: corte.start()] if corte else linea)
    return "\n".join(lineas)


def leer_macros_de_texto(texto: str) -> list[tuple[str, str]]:
    """Devuelve las parejas (nombre, texto) de cada ``\\newcommand`` sin argumentos, en orden de aparición."""
    limpio = _quitar_comentarios(texto)
    salida = []
    posicion = 0
    while True:
        hallado = _INICIO.search(limpio, posicion)
        if not hallado:
            break
        profundidad, i = 1, hallado.end()
        while profundidad:
            caracter = limpio[i]
            if caracter == "\\":
                i += 2
                continue
            profundidad += {"{": 1, "}": -1}.get(caracter, 0)
            i += 1
        salida.append((hallado.group(1), limpio[hallado.end(): i - 1]))
        posicion = i
    return salida


def leer_macros(ruta: Path) -> list[tuple[str, str]]:
    """Lee las macros de un archivo ``.tex`` en UTF-8."""
    return leer_macros_de_texto(Path(ruta).read_text(encoding="utf-8"))


def comentarios_de_macros(ruta: Path) -> dict[str, str]:
    """Devuelve, para cada macro definida en una línea, el comentario que la acompaña en esa línea (o vacío)."""
    salida = {}
    for linea in Path(ruta).read_text(encoding="utf-8").splitlines():
        hallado = _INICIO.search(linea)
        if not hallado:
            continue
        corte = re.search(r"(?<!\\)%", linea[hallado.end():])
        salida[hallado.group(1)] = linea[hallado.end() + corte.end():].strip() if corte else ""
    return salida


def linea_macro(nombre: str, texto: str, comentario: str = "") -> str:
    """Escribe una línea ``\\newcommand{\\nombre}{texto}`` con un comentario opcional."""
    cola = f" % {comentario}" if comentario else ""
    return f"\\newcommand{{\\{nombre}}}{{{texto}}}{cola}"
