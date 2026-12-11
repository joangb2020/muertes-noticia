"""Escribe datos/base/MANIFIESTO.json: bytes, filas y huella SHA-256 de cada archivo de la base.

Uso: python herramientas/manifiesto_base.py
Se corre una sola vez, al fijar la versión de la base; comprobar.py lo lee después para verificar que nada cambió.
"""
import csv
import hashlib
import json
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parents[1]
BASE = RAIZ / "datos" / "base"

# Huella de los archivos en la versión de origen de la base (2026-12-03). Todos se copian sin cambios salvo
# comparacion_resumen.json, en el que se renombraron cuatro claves de texto (sin cambiar ningún valor).
ORIGEN = {
    "comparacion_resumen.json": "cuatro claves de texto renombradas (el rótulo de tanda pasa a «ampliación»); valores sin cambios; "
                                "SHA-256 del archivo de origen: 3c059d0d9d25775bcd0e5b81dba4fb649f4c3753569ac81aeef7d3830716fc00",
}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def filas(p):
    if p.suffix != ".csv":
        return None
    with open(p, encoding="utf-8", newline="") as f:
        return sum(1 for _ in csv.reader(f)) - 1


def main():
    archivos = []
    for p in sorted(BASE.iterdir()):
        if p.name == "MANIFIESTO.json" or not p.is_file() or p.suffix not in (".csv", ".json"):
            continue
        e = {"archivo": p.name, "bytes": p.stat().st_size, "sha256": sha256(p), "filas": filas(p)}
        if p.name in ORIGEN:
            e["nota"] = ORIGEN[p.name]
        archivos.append(e)
    man = {
        "base": "base ampliada v12, 2022 a 2026",
        "fecha_de_la_base": "2026-12-03",
        "regla_de_festivos": "festivo",
        "heraldo_archivo_de_internet": True,
        "lectura": "automática: lector de reglas (A), modelo de lenguaje local qwen3:8b con la instrucción b_v3 (B) y "
                   "adjudicador automático de desacuerdos (modelo de lenguaje; ver METODO.md); ninguna lectura humana",
        "distribucion": "reservada: identificadores y atributos derivados de la lista de Indepaz (ver DATOS.md)",
        "archivos": archivos,
    }
    (BASE / "MANIFIESTO.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(archivos), "archivos")


if __name__ == "__main__":
    main()
