"""En el texto del artículo corto no quedan cifras escritas a mano: toda cifra sale de una macro del registro.

Se quitan comentarios, entornos de figura y de tabla con su formato, referencias, citas, etiquetas, dimensiones y
argumentos de formato, y se buscan números. Lista blanca: años (1990 a 2030), días de una fecha («6 de septiembre»),
numeración de partes (Modelo 3, Figura 2, peldaño 1, sin distinguir mayúsculas), constantes de método que el texto
nombra (0,05; 95 %; 2,5 y 97,5; 0 y 100 del rango del NODF; 1 y 2 en fórmulas) y rótulos con letra y número (M1, M2c).
Si el artículo aún no existe, la prueba se salta.
"""

import re

import pytest

from conftest import RAIZ

CORTO = RAIZ / "articulo" / "corto"
BLANCA = {"0,05", "0{,}05", "95", "2,5", "2{,}5", "97,5", "97{,}5", "0", "100", "1", "2"}
QUITAR = [
    r"\\(label|ref|eqref|autoref|cref|Cref|cite[a-z]*|parencite|textcite|includegraphics|input|include|url|href|"
    r"bibliography|addbibresource|setlength|vspace|hspace|newcommand|renewcommand|providecommand|usepackage|"
    r"documentclass|geometry|definecolor|color|textcolor|setcounter|addtocounter|hypersetup|resizebox|rule|"
    r"multicolumn|multirow|arraystretch|linespread|selectfont|fontsize)\*?(\[[^\]]*\])*(\{[^{}]*\})*",
    r"\\begin\{(tabular|tabularx|longtable|array)\}(\[[^\]]*\])?\{[^{}]*(\{[^{}]*\}[^{}]*)*\}",
    r"\[[^\]]*(width|height|scale|angle|trim)[^\]]*\]",
    r"_\{[^{}]*\}|_\d",
    r"\\figura\{[^{}]*\}\{[^{}]*\}",
    r"\\enlacetexto\{[^{}]*\}",
    r"\\[A-Za-z]+",
]
# Un número suelto: no pegado a letras ni a otro número (quedan fuera rótulos como M2c, qwen3 u 8b), ni con punto
# decimal (anchos y versiones), ni seguido de una unidad de longitud.
NUMERO = re.compile(r"(?<![A-Za-z\d.])\d+(?:\{,\}\d+|,\d+)?(?![A-Za-z\d.])")


# Numeración de partes del texto (Modelo 3, Figura 2, Tabla 1, Sección 4, Paso 2).
NUMERACION = re.compile(r"(Modelo|Modelos|Figura|Figuras|Tabla|Tablas|Secci[oó]n|Paso|Peldaño)[~ ]*$", re.IGNORECASE)
# Fechas («6 de septiembre de 2024»): el día no es una cifra del estudio.
FECHA = re.compile(r"^[\s~]*de[\s~]+(enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\b",
                   re.IGNORECASE)


def _limpio(texto):
    sin_coment = "\n".join(re.sub(r"(?<!\\)%.*", "", linea) for linea in texto.splitlines())
    for patron in QUITAR:
        sin_coment = re.sub(patron, " ", sin_coment)
    return sin_coment


def test_sin_numeros_sueltos():
    archivos = [p for p in CORTO.rglob("*.tex") if "cifras_provisionales" not in p.parts
                and p.name not in ("macros_pedidas.tex", "preambulo.tex")]
    if not archivos:
        pytest.skip("aún no hay articulo/corto/*.tex")
    sueltos = []
    for p in archivos:
        for i, linea in enumerate(_limpio(p.read_text(encoding="utf-8")).splitlines(), 1):
            for m in NUMERO.finditer(linea):
                n = m.group(0)
                if n in BLANCA or re.fullmatch(r"(199\d|20[0-3]\d)", n):
                    continue
                if NUMERACION.search(linea[: m.start()]) or FECHA.match(linea[m.end():]):
                    continue
                sueltos.append(f"{p.relative_to(RAIZ).as_posix()}:{i}: {n}")
    assert sueltos == [], f"{len(sueltos)} cifras fuera de macro, por ejemplo: {sueltos[:15]}"
