"""Cifras ancla del núcleo (2024 y 2025, once medios) calculadas desde datos/base.

Escribe resultados/cifras_ancla.json. Solo usa la biblioteca estándar.
"""
import csv
import json
import sys

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "comun"))
from rutas import BASE, RESULTADOS  # noqa: E402

ANIOS = {"2024", "2025"}


def leer(nombre):
    with open(BASE / nombre, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def calcular():
    vic = [v for v in leer("victimas_v10.csv") if v["anio"] in ANIOS]
    ids = {v["id_victima"] for v in vic}
    cel = [c for c in leer("celdas_v10.csv") if c["marco"] == "once medios" and c["anio"] in ANIOS]
    medios = sorted({c["medio"] for c in cel})

    unos, ceros, na = {}, {}, {}
    for c in cel:
        i = c["id_victima"]
        z = c["z_corte"]
        if z == "":
            na[i] = na.get(i, 0) + 1
        elif float(z) == 1:
            unos[i] = unos.get(i, 0) + 1
        else:
            ceros[i] = ceros.get(i, 0) + 1

    n_unos = sum(unos.values())
    n_ceros = sum(ceros.values())
    n_na = sum(na.values())
    sin_nota = [i for i in ids if unos.get(i, 0) == 0]
    cota_inf = [i for i in sin_nota if na.get(i, 0) == 0]
    n = len(ids)
    return {
        "victimas": n,
        "lideres": sum(v["rol"] == "Líder" for v in vic),
        "firmantes": sum(v["rol"] == "Firmante" for v in vic),
        "hechos": len({v["id_hecho"] for v in vic}),
        "medios": len(medios),
        "celdas": len(cel),
        "celdas_con_nota": n_unos,
        "celdas_en_cero": n_ceros,
        "celdas_sin_observar": n_na,
        "sin_nota": len(sin_nota),
        "pct_sin_nota": round(100 * len(sin_nota) / n, 1),
        "cota_inferior": len(cota_inf),
        "pct_cota_inferior": round(100 * len(cota_inf) / n, 1),
        "un_solo_medio": sum(unos.get(i, 0) == 1 for i in ids),
        "seis_o_mas": sum(unos.get(i, 0) >= 6 for i in ids),
        "celdas_fuera_de_victimas": sum(c["id_victima"] not in ids for c in cel),
    }


if __name__ == "__main__":
    r = calcular()
    (RESULTADOS / "cifras_ancla.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in r.items():
        print(f"{k}: {v}")
