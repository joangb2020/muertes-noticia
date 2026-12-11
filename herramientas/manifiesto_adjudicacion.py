"""Manifiesto de huellas de los lotes, respuestas y claves de la adjudicación.

Uso: python herramientas/manifiesto_adjudicacion.py CARPETA_DE_LOTES CARPETA_DE_CLAVES SALIDA.csv

Los lotes y las respuestas llevan texto de las notas y no se distribuyen. Este manifiesto deja, por archivo, su ruta
relativa, sus bytes y su huella SHA-256, para poder comprobar más tarde que las copias locales no cambiaron.
"""
import csv
import hashlib
import pathlib
import sys


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(lotes, claves, salida):
    filas = []
    for rotulo, carpeta in (("lotes", pathlib.Path(lotes)), ("claves", pathlib.Path(claves))):
        for p in sorted(carpeta.rglob("*")):
            if p.is_file():
                filas.append([f"{rotulo}/{p.relative_to(carpeta).as_posix()}", p.stat().st_size, sha256(p)])
    with open(salida, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["archivo", "bytes", "sha256"])
        w.writerows(filas)
    print(len(filas), "archivos")


if __name__ == "__main__":
    main(*sys.argv[1:4])
