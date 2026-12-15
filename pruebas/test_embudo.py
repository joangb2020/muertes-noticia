"""Las identidades del embudo de lectura cuadran con la base y con el registro de cifras."""

import csv
import json

from conftest import RAIZ

MEDIOS11 = {"espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas",
            "colombiainforma", "verdadabierta"}


def _cifras():
    with (RAIZ / "cifras" / "cifras.csv").open(encoding="utf-8") as f:
        return {fila["clave"]: fila for fila in csv.DictReader(f)}


def _entero(texto):
    return int(texto.replace("\\,", ""))


def test_pares():
    """Pares candidatos = leídos + no leídos sin archivo + no leídos por otras razones; desacuerdos ≥ adjudicados."""
    flujo = json.loads((RAIZ / "analisis" / "a01_base_y_cifra" / "tablas" / "06_flujo_lectura.json").read_text(encoding="utf-8"))
    c = _cifras()
    assert flujo["pares_candidatos"] == 21477
    assert flujo["leidos"] == 17539
    assert flujo["pares_candidatos"] == flujo["leidos"] + _entero(c["exSinLeerArchivo"]["texto"]) + _entero(c["exSinLeerResto"]["texto"])
    assert flujo["leidos_por_A_y_B"] == 4286
    assert flujo["desacuerdos_A_B_4_codigos"] == 769
    assert flujo["desacuerdos_con_adjudicacion_registrada"] == 390 <= 769


def test_celdas():
    """4 598 celdas = 1 075 con nota + 3 268 en cero + 255 sin observar, con sus partes."""
    cuenta = {}
    with (RAIZ / "datos" / "base" / "celdas_v10.csv").open(encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            if fila["anio"] in ("2024", "2025") and fila["capa"] == "nacional" and fila["medio"] in MEDIOS11:
                cuenta[fila["codigo_celda"]] = cuenta.get(fila["codigo_celda"], 0) + 1
    ceros = cuenta["0_leido"] + cuenta["0_sin_candidatas"] + cuenta["0_corte"]
    sin_obs = cuenta["NA_sin_archivo"] + cuenta["NA_pendiente"]
    assert sum(cuenta.values()) == 4598 == cuenta["1"] + ceros + sin_obs
    assert (cuenta["1"], ceros, sin_obs) == (1075, 3268, 255)
    assert (cuenta["0_leido"], cuenta["0_sin_candidatas"], cuenta["0_corte"]) == (2193, 975, 100)
    assert (cuenta["NA_sin_archivo"], cuenta["NA_pendiente"]) == (209, 46)
