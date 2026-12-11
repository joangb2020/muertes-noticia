"""Comprueba la base y las cifras ancla del núcleo. Sale con código 1 si algo no coincide.

Uso: python comprobar.py

1. Huellas: cada archivo de datos/base debe tener los bytes y la huella SHA-256 de datos/base/MANIFIESTO.json, y no
   debe haber archivos de datos que el manifiesto no liste.
2. Cifras ancla del núcleo (2024 y 2025, once medios), calculadas desde datos/base con analisis/cifras_ancla.py.
"""
import hashlib
import json
import pathlib
import sys

RAIZ = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "analisis"))
import cifras_ancla  # noqa: E402

ESPERADAS = {
    "victimas": 418,
    "lideres": 348,
    "firmantes": 70,
    "hechos": 398,
    "medios": 11,
    "celdas": 4598,
    "celdas_con_nota": 1075,
    "celdas_en_cero": 3268,
    "celdas_sin_observar": 255,
    "sin_nota": 64,
    "pct_sin_nota": 15.3,
    "cota_inferior": 28,
    "pct_cota_inferior": 6.7,
    "un_solo_medio": 91,
    "seis_o_mas": 43,
    "celdas_fuera_de_victimas": 0,
}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    fallas = 0
    base = RAIZ / "datos" / "base"
    man = json.loads((base / "MANIFIESTO.json").read_text(encoding="utf-8"))
    listados = set()
    print("== Huellas de datos/base ==")
    for e in man["archivos"]:
        p = base / e["archivo"]
        listados.add(e["archivo"])
        if not p.exists():
            print(f"FALTA     {e['archivo']}")
            fallas += 1
            continue
        ok = p.stat().st_size == e["bytes"] and sha256(p) == e["sha256"]
        print(f"{'ok' if ok else 'DISTINTO':9s} {e['archivo']}")
        fallas += not ok
    for p in base.iterdir():
        if p.is_file() and p.name != "MANIFIESTO.json" and p.name not in listados:
            print(f"SOBRA     {p.name}")
            fallas += 1
    print("== Cifras ancla del núcleo ==")
    r = cifras_ancla.calcular()
    for k, v in ESPERADAS.items():
        ok = r.get(k) == v
        print(f"{'ok' if ok else 'NO':3s} {k:26s} esperada {v:>8}  obtenida {r.get(k)!s:>8}")
        fallas += not ok
    print("resultado:", "todo coincide" if not fallas else f"{fallas} diferencias")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
