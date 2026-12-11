"""Resumen por sitio de las bitácoras de peticiones que escribe prensa_web.py.

Uso: python herramientas/resumen_bitacoras.py CARPETA_DE_BITACORAS SALIDA.csv

Las bitácoras llevan la dirección de cada página pedida y no se distribuyen. Este resumen conserva solo, por sitio,
cuántas peticiones fueron a la red, cuántas se sirvieron desde la caché local y cómo respondió el sitio.
"""
import collections
import csv
import pathlib
import sys


def clase(http):
    h = (http or "").strip()
    if h in ("200", "200.0"):
        return "200"
    if h.startswith("3"):
        return "3xx"
    if h.startswith("404"):
        return "404"
    if h.startswith("4"):
        return "otro_4xx"
    if h.startswith("5"):
        return "5xx"
    if h in ("", "0", "0.0", "None"):
        return "sin_respuesta"
    return "otra"


def main(carpeta, salida):
    red = collections.Counter()
    cache = collections.Counter()
    cod = collections.defaultdict(collections.Counter)
    tareas = collections.defaultdict(set)
    n_arch = 0
    for p in sorted(pathlib.Path(carpeta).glob("*.csv")):
        with open(p, encoding="utf-8", newline="") as f:
            r = csv.DictReader(f)
            if not r.fieldnames or "host" not in r.fieldnames or "desde_cache" not in r.fieldnames:
                continue
            n_arch += 1
            for fila in r:
                h = (fila.get("host") or "").lower()
                if fila.get("desde_cache") == "1":
                    cache[h] += 1
                    continue
                red[h] += 1
                cod[h][clase(fila.get("http"))] += 1
                tareas[h].add(p.stem)
    clases = ["200", "3xx", "404", "otro_4xx", "5xx", "sin_respuesta", "otra"]
    with open(salida, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["sitio", "peticiones_red", "desde_cache", "tareas"] + ["http_" + c for c in clases])
        for h in sorted(set(red) | set(cache), key=lambda x: -red[x]):
            w.writerow([h, red[h], cache[h], len(tareas[h])] + [cod[h][c] for c in clases])
    print(f"bitácoras leídas: {n_arch}; sitios: {len(set(red) | set(cache))}; peticiones de red: {sum(red.values())}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
