"""C6. Víctimas sin nota localizada y cota inferior con la máscara de la red.

La cifra central usa la máscara de la base (255 celdas sin observar): 64 víctimas sin nota y una cota inferior de 28
(las sin nota con sus once celdas observadas). La red y los modelos usan la máscara de la red, que además deja sin
observar todas las celdas de El Heraldo de las víctimas de 2024 con hecho anterior al 6 de septiembre de 2024 (regla
de ``mascara_simetrica`` en ``analisis/comun/red_comun.R``): 288 celdas sin observar. Este guion cuenta, con esa
máscara, las víctimas sin nota y las que además tienen sus once celdas observadas. Sin aleatoriedad.

Salidas: ``resultados/para_figuras/cota_mascaras.csv`` y ``resultados/cifras_generadas/nuevas_c6_cota.csv``.
Uso: python analisis/a01_base_y_cifra/c6_cota_mascara_red.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from rutas import BASE, CIFRAS_GENERADAS, PARA_FIGURAS  # noqa: E402

MEDIOS11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas",
            "colombiainforma", "verdadabierta"]
FECHA_HERALDO = "2024-09-06"
GUION = "analisis/a01_base_y_cifra/c6_cota_mascara_red.py"


def leer(nombre: str) -> list[dict]:
    """Lee un CSV de la base."""
    with (BASE / nombre).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def contar() -> dict[str, dict[str, int]]:
    """Cuenta celdas y víctimas con las dos máscaras."""
    victimas = {v["id_victima"]: v for v in leer("victimas_v10.csv") if v["anio"] in ("2024", "2025")}
    estado: dict[str, dict[str, str]] = {i: {} for i in victimas}
    for c in leer("celdas_v10.csv"):
        if c["id_victima"] in victimas and c["capa"] == "nacional" and c["medio"] in MEDIOS11:
            codigo = c["codigo_celda"]
            estado[c["id_victima"]][c["medio"]] = "nota" if codigo == "1" else ("cero" if codigo.startswith("0") else "na")
    salida = {}
    for mascara in ("base", "red"):
        sin_nota = cota = celdas_na = aristas = 0
        for i, celdas in estado.items():
            assert len(celdas) == len(MEDIOS11)
            v = victimas[i]
            efectivo = dict(celdas)
            if mascara == "red" and v["anio"] == "2024" and v["fecha"] < FECHA_HERALDO:
                efectivo["heraldo"] = "na"
            notas = sum(e == "nota" for e in efectivo.values())
            na = sum(e == "na" for e in efectivo.values())
            aristas += notas
            celdas_na += na
            if notas == 0:
                sin_nota += 1
                cota += na == 0
        salida[mascara] = {"victimas": len(victimas), "sin_nota": sin_nota, "cota_inferior": cota,
                           "celdas_sin_observar": celdas_na, "aristas": aristas}
    return salida


def main() -> None:
    """Escribe la tabla y las macros."""
    r = contar()
    with (PARA_FIGURAS / "cota_mascaras.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["mascara", "victimas", "sin_nota", "cota_inferior", "celdas_sin_observar", "aristas"])
        for m, d in r.items():
            w.writerow([m, d["victimas"], d["sin_nota"], d["cota_inferior"], d["celdas_sin_observar"], d["aristas"]])
    red = r["red"]
    filas = [
        ("cotaInferiorMascaraRed", red["cota_inferior"], "víctimas", "418", "sin nota con las once celdas observadas"),
        ("sinNotaMascaraRed", red["sin_nota"], "víctimas", "418", "sin nota con la máscara de la red"),
        ("celdasSinObservarMascaraRed", red["celdas_sin_observar"], "celdas", "4598", "celdas sin observar"),
        ("aristasMascaraRed", red["aristas"], "aristas", "", "celdas con nota observadas"),
    ]
    with (CIFRAS_GENERADAS / "nuevas_c6_cota.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["clave", "valor", "texto", "unidad", "denominador", "clase", "metodo", "semilla", "guion", "origen"])
        for clave, valor, unidad, den, metodo in filas:
            w.writerow([clave, valor, str(valor), unidad, den, "conteo", metodo, "no aplica", GUION,
                        "resultados/para_figuras/cota_mascaras.csv"])
    for m, d in r.items():
        print(m, d)


if __name__ == "__main__":
    main()
