"""Las macros de cifras que usa el artículo corto están definidas en el registro, y las que el artículo declara como
suyas (``articulo/corto/macros_usadas.txt``) se usan.

Se consideran macros de cifras los comandos cuyo nombre está en ``cifras/cifras.csv`` o en
``articulo/corto/macros_pedidas.tex``. Una macro de ``macros_pedidas.tex`` que el registro no define se informa como
pendiente del registro. Si el artículo aún no existe, la prueba se salta.
"""

import csv
import re
import sys

import pytest

from conftest import RAIZ

sys.path.insert(0, str(RAIZ / "analisis" / "comun"))
CORTO = RAIZ / "articulo" / "corto"
COMANDO = re.compile(r"\\([A-Za-z]+)")


def _tex_del_corto():
    archivos = [p for p in CORTO.rglob("*.tex") if "cifras_provisionales" not in p.parts and p.name != "macros_pedidas.tex"]
    texto = ""
    for p in archivos:
        texto += "\n".join(re.sub(r"(?<!\\)%.*", "", linea) for linea in p.read_text(encoding="utf-8").splitlines())
    return texto


def _registro():
    with (RAIZ / "cifras" / "cifras.csv").open(encoding="utf-8") as f:
        return {fila["clave"] for fila in csv.DictReader(f)}


def _pedidas():
    ruta = CORTO / "macros_pedidas.tex"
    if not ruta.exists():
        return set()
    return set(re.findall(r"\\providecommand\{\\([A-Za-z]+)\}", ruta.read_text(encoding="utf-8")))


def test_macros_del_corto_definidas_en_el_registro():
    if not (CORTO / "articulo.tex").exists():
        pytest.skip("aún no hay articulo/corto/articulo.tex")
    usados = set(COMANDO.findall(_tex_del_corto()))
    registro = _registro()
    sin_registro = sorted((usados & _pedidas()) - registro)
    assert sin_registro == [], f"macros del corto que el registro no define: {sin_registro}"


def test_macros_declaradas_se_usan():
    lista = CORTO / "macros_usadas.txt"
    if not lista.exists():
        pytest.skip("aún no hay articulo/corto/macros_usadas.txt")
    declaradas = {x.strip() for x in lista.read_text(encoding="utf-8").splitlines() if x.strip()}
    usados = set(COMANDO.findall(_tex_del_corto()))
    registro = _registro() | _pedidas()
    assert sorted(declaradas - registro) == [], "declaradas que nadie define"
    assert sorted(declaradas - usados) == [], "declaradas que el artículo no usa"
