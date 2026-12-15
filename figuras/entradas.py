"""Única tabla de rutas de entrada de las figuras.

Orden de búsqueda de cada archivo:
  1. resultados/para_figuras/<archivo>   (entrada acordada)
  2. cualquier copia dentro de analisis/  (por nombre, para seguir la reorganización de carpetas)
Las cifras salen de cifras/cifras.csv (clave, valor).
Todas las rutas son relativas a la raíz del repositorio.
"""
import csv
import glob
import json
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARA_FIGURAS = os.path.join(RAIZ, "resultados", "para_figuras")
CIFRAS_CSV = os.path.join(RAIZ, "cifras", "cifras.csv")
BASE = os.path.join(RAIZ, "datos", "base")

# Copias provisionales fuera del repositorio: vacío. Todo se lee dentro del repositorio.
PROVISIONAL = []

USADAS = {}


# Nombre estable en resultados/para_figuras/ de cada tabla de origen (ver resultados/para_figuras/LEEME.md)
ALIAS = {
    "06_flujo_lectura.json": "flujo_lectura.json",
    "07_direccion_error.json": "direccion_error.json",
    "01_simetrica_bondad_ajuste.csv": "modelos_bondad_ajuste.csv",
    "p3_tabla_estimadores.csv": "captura_estimadores.csv",
    "v2_03_contrastes.csv": "nulo_contrastes.csv",
    "v2_03_correcciones.csv": "nulo_correcciones.csv",
    "celdas_v10.csv": "celdas_base.csv",
    "medios_v10.csv": "medios_base.csv",
}


def ruta(archivo, subcarpeta_preferida=None):
    """Devuelve la ruta del archivo de entrada según el orden de búsqueda."""
    cands = [os.path.join(PARA_FIGURAS, ALIAS.get(archivo, archivo)), os.path.join(PARA_FIGURAS, archivo)]
    patron = os.path.join(RAIZ, "analisis", "**", archivo)
    halladas = sorted(glob.glob(patron, recursive=True))
    if subcarpeta_preferida:
        halladas.sort(key=lambda p: subcarpeta_preferida not in p.replace("\\", "/"))
    cands += halladas
    for c in cands:
        if os.path.exists(c):
            USADAS[archivo] = os.path.relpath(c, RAIZ)
            return c
    raise FileNotFoundError(f"No se encuentra {archivo} (buscado en resultados/para_figuras y analisis)")


def existe(archivo):
    try:
        ruta(archivo)
        return True
    except FileNotFoundError:
        return False


def leer_csv(archivo, **kw):
    with open(ruta(archivo, **kw), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def leer_json(archivo, **kw):
    with open(ruta(archivo, **kw), encoding="utf-8") as f:
        return json.load(f)


def leer_base(archivo):
    p = os.path.join(BASE, archivo)
    USADAS[archivo] = os.path.relpath(p, RAIZ)
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- cifras
_CIFRAS = None


def _num(s):
    s = str(s).strip().replace("\u00a0", "").replace(" ", "")
    if re.fullmatch(r"-?\d+(,\d+)?", s):
        s = s.replace(",", ".")
    return float(s)


def _cargar_cifras():
    global _CIFRAS
    if _CIFRAS is not None:
        return _CIFRAS
    _CIFRAS = {}
    fuentes = []
    if os.path.exists(CIFRAS_CSV):
        fuentes.append(CIFRAS_CSV)
    else:
        # mientras cifras/cifras.csv no exista: las canónicas del reanálisis dentro del repositorio
        fuentes += sorted(glob.glob(os.path.join(RAIZ, "analisis", "**", "cifras_canonicas.csv"), recursive=True))
    for fu in fuentes:
        with open(fu, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                k = r.get("clave")
                if k and k not in _CIFRAS:
                    try:
                        _CIFRAS[k] = _num(r["valor"])
                    except (ValueError, TypeError):
                        pass
        USADAS.setdefault("cifras", os.path.relpath(fu, RAIZ))
    # macros de LaTeX como último recurso (cifras/cifras.tex o las de las copias provisionales)
    texs = [os.path.join(RAIZ, "cifras", "cifras.tex")]
    for patron in texs:
        for fu in sorted(glob.glob(patron)):
            with open(fu, encoding="utf-8") as f:
                for m in re.finditer(r"\\newcommand\{\\(\w+)\}\{([^{}]*)\}", f.read()):
                    if m.group(1) not in _CIFRAS:
                        try:
                            _CIFRAS[m.group(1)] = _num(m.group(2))
                        except ValueError:
                            pass
    return _CIFRAS


def k(clave):
    """Clave de cifras/cifras.csv para un nombre canónico: la misma, o con el prefijo «cif» de las canónicas
    (sinNota -> cifSinNota)."""
    c = _cargar_cifras()
    if clave in c:
        return clave
    alt = "cif" + clave[:1].upper() + clave[1:]
    if alt in c:
        return alt
    raise KeyError(f"La cifra {clave} no está en cifras/cifras.csv")


def cifra(clave):
    return _cargar_cifras()[k(clave)]


def informe_usadas():
    return dict(USADAS)
