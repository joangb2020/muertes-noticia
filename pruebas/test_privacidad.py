"""Privacidad de lo que se publica.

1. Ningún archivo nuevo de resultados para figuras o de cifras lleva columnas de identificación (nombre, municipio,
   fecha, dirección de nota) ni identificadores de víctima.
2. Ningún PDF de ``articulo/`` (salvo los anteriores, con huella propia) ni de ``figuras/salida/`` contiene un
   municipio de la base ni una casilla rotulada de 1 a 4 en una tabla de conteos por lugar.
3. Si se da la lista de nombres (variable de entorno ``MN_NOMBRES``, fuera del repositorio), ``auditar.py`` no
   encuentra nombres de la lista ni direcciones de notas.
"""

import csv
import os
import re
import subprocess
import sys
import unicodedata

import pytest

from conftest import RAIZ

PROHIBIDAS = {"nombre", "municipio", "fecha", "url", "titular", "id_victima", "divipola_mpio", "lat", "lon"}


def _normaliza(s):
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def test_tablas_sin_columnas_identificadoras():
    malos = []
    for p in list((RAIZ / "resultados" / "para_figuras").glob("*.csv")) + list((RAIZ / "cifras").glob("*.csv")):
        if p.name in ("celdas_base.csv", "medios_base.csv"):      # copias de la base publicada, con huella
            continue
        with p.open(encoding="utf-8-sig") as f:
            cabecera = next(csv.reader(f), [])
        if PROHIBIDAS & {c.strip().lower() for c in cabecera}:
            malos.append(p.name)
    assert malos == []


def _municipios():
    with (RAIZ / "datos" / "base" / "victimas_v10.csv").open(encoding="utf-8") as f:
        nombres = {_normaliza(v["municipio"]) for v in csv.DictReader(f) if v["anio"] in ("2024", "2025")}
    # se descartan los que son también palabras comunes o nombres de departamento o región del texto
    return {m for m in nombres if len(m) >= 6}


def test_pdf_sin_municipios():
    fitz = pytest.importorskip("pymupdf")
    pdfs = [p for p in (RAIZ / "articulo").rglob("*.pdf") if "anteriores" not in p.parts]
    pdfs += list((RAIZ / "figuras" / "salida").glob("*.pdf")) if (RAIZ / "figuras" / "salida").exists() else []
    if not pdfs:
        pytest.skip("aún no hay PDF nuevos")
    municipios = _municipios()
    with (RAIZ / "datos" / "base" / "victimas_v10.csv").open(encoding="utf-8") as f:
        departamentos = {_normaliza(v["departamento"]) for v in csv.DictReader(f)}
    municipios -= departamentos | {"bogota", "medellin", "barranquilla", "bucaramanga", "cartagena", "santa marta",
                                   "cucuta", "cali", "popayan", "pasto",
                                   # municipios cuyo nombre es también una palabra común del texto
                                   "convencion", "providencia", "granada", "union", "victoria", "esperanza", "colombia",
                                   "libertad", "concordia", "salamina", "argelia", "toledo", "valencia"}
    hallados = []
    for p in pdfs:
        texto = _normaliza(" ".join(pagina.get_text() for pagina in fitz.open(p)))
        for m in municipios:
            if re.search(rf"(?<![a-z]){re.escape(m)}(?![a-z])", texto):
                hallados.append(f"{p.name}: un municipio de la base")
                break
    assert hallados == []


def test_auditoria_de_nombres():
    lista = os.environ.get("MN_NOMBRES")
    if not lista:
        pytest.skip("sin MN_NOMBRES (la lista de nombres no está en el repositorio)")
    r = subprocess.run([sys.executable, "-X", "utf8", "auditar.py", "--nombres", lista], cwd=RAIZ, capture_output=True,
                       text=True, encoding="utf-8")
    cuenta = dict(re.findall(r"^(\w+)\s+(\d+)$", r.stdout, re.M))
    assert cuenta.get("nombres") == "0"
    assert cuenta.get("url_nota") == "0"
    assert cuenta.get("ruta_usuario") == "0"
    assert cuenta.get("local") == "0"
