"""Cifras del documento que antes se escribían a mano (las 66 macros de ``cifras_f11.tex``).

Cada macro se calcula o se lee de la tabla que anotaba su comentario: la base congelada, las tablas del reanálisis
(flujo de lectura, kappa, brechas, cercanía), la escalera del marco ampliado, la bondad de ajuste de los modelos y los
estimadores de captura y recaptura. Las que remiten a otra macro se escriben como alias. Las que no tienen tabla que
las sostenga en el repositorio se copian de la referencia congelada y quedan marcadas «sin guion» (se listan en
``cifras/NUEVAS.md``). Sin aleatoriedad.

Salidas: ``resultados/cifras_generadas/cifras_documento.tex`` y ``cifras_documento.csv`` (clave, texto, valor,
origen, estado).
"""

from __future__ import annotations

import csv
import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from macros_tex import linea_macro  # noqa: E402
from rutas import ANALISIS, BASE, CIFRAS, CIFRAS_GENERADAS  # noqa: E402

MEDIOS11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas",
            "colombiainforma", "verdadabierta"]
TABLAS_RE = ANALISIS / "a01_base_y_cifra" / "tablas"
GUION = "analisis/a09_cifras/cifras_documento.py"

# Las que remiten a otra macro: se conservan como alias.
ALIAS = {
    "nCand": "cifParesCandidatos", "nLeidos": "cifParesLeidos", "nLeidosB": "cifParesLectorB",
    "nSoloA": "cifParesSoloLectorA", "nDesac": "cifDesacuerdos", "nAdjud": "cifAdjudicadosConCodigoFinal",
    "nSinCodigo": "cifLeidosSinCodigoFinal", "escArriba": "cifEscenarioArribaMax", "escAbajo": "cifEscenarioAbajoMin",
    "escFtres": "cifEscenarioFtresSinNota", "cerosFalsosCenso": "cifEscenarioFtresCerosFalsos",
}
# Sin tabla en el repositorio que las sostenga (se explica en cifras/NUEVAS.md).
SIN_GUION = {
    "nNotasUno": "el comentario dice «notas distintas con código 1 (T1)»; la tabla del flujo da 1 196 "
                 "(notas_distintas_final_1), no 1 195",
    "pdetDifIC": "intervalo por remuestreo de hechos del estudio de territorio; su tabla vive fuera del repositorio",
    "pdetOR": "razón de odds del estudio de territorio; su tabla vive fuera del repositorio",
    "pdetORIC": "intervalo de la razón de odds del estudio de territorio; su tabla vive fuera del repositorio",
}


def num(x: float, decimales: int = 0, miles: bool = True) -> str:
    """Número con coma decimal y espacio fino de miles, redondeo mitad hacia arriba (como en las macros)."""
    q = Decimal(str(x)).quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP)
    texto = f"{abs(q):,.{decimales}f}" if miles else f"{abs(q):.{decimales}f}"
    texto = texto.replace(",", "\u0001").replace(".", ",").replace("\u0001", "\\,")
    return ("$-$" if q < 0 else "") + texto


def leer_csv(ruta: Path) -> list[dict]:
    """Lee un CSV en UTF-8 (con o sin BOM)."""
    with ruta.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def celdas_nucleo() -> dict[str, int]:
    """Cuenta los códigos de celda del núcleo (2024 y 2025, once medios nacionales)."""
    cuenta: dict[str, int] = {}
    for fila in leer_csv(BASE / "celdas_v10.csv"):
        if fila["anio"] in ("2024", "2025") and fila["capa"] == "nacional" and fila["medio"] in MEDIOS11:
            cuenta[fila["codigo_celda"]] = cuenta.get(fila["codigo_celda"], 0) + 1
    return cuenta


def adjudicaciones() -> dict[str, int]:
    """Cuenta quién gana la adjudicación en los desacuerdos entre los dos lectores (núcleo, cuatro códigos)."""
    cuenta = {"A": 0, "B": 0, "otro": 0}
    for fila in leer_csv(BASE / "pares_v10.csv"):
        if (fila["anio"] in ("2024", "2025") and fila["capa"] == "nacional" and fila["medio"] in MEDIOS11
                and fila["codigo_A"] and fila["codigo_B"] and fila["codigo_A"] != fila["codigo_B"]
                and fila["adj_gana"] in cuenta):
            cuenta[fila["adj_gana"]] += 1
    return cuenta


def calcular() -> list[dict]:
    """Devuelve las 66 filas (clave, texto, valor, origen, estado) en el orden del archivo original."""
    filas: list[dict] = []

    def pon(clave, texto, valor, origen, estado="guion"):
        filas.append({"clave": clave, "texto": texto, "valor": valor, "origen": origen, "estado": estado})

    cel = celdas_nucleo()
    total = sum(cel.values())
    unos = cel["1"]
    ceros = cel["0_leido"] + cel["0_corte"] + cel["0_sin_candidatas"]
    na = cel["NA_sin_archivo"] + cel["NA_pendiente"]
    anc = json.loads((ANALISIS.parent / "resultados" / "cifras_ancla.json").read_text(encoding="utf-8"))
    pon("nVic", num(anc["victimas"]), anc["victimas"], "resultados/cifras_ancla.json victimas")
    pon("nHechos", num(anc["hechos"]), anc["hechos"], "resultados/cifras_ancla.json hechos")
    pon("nCeldas", num(total), total, "datos/base/celdas_v10.csv, núcleo")
    pon("nObs", num(total - na), total - na, "datos/base/celdas_v10.csv, núcleo, observadas")
    pon("nUnos", num(unos), unos, "datos/base/celdas_v10.csv codigo_celda = 1")
    pon("nCeros", num(ceros), ceros, "datos/base/celdas_v10.csv codigo_celda 0_*")
    pon("nNA", num(na), na, "datos/base/celdas_v10.csv codigo_celda NA_*")
    pon("nSinNota", num(anc["sin_nota"]), anc["sin_nota"], "resultados/cifras_ancla.json sin_nota")
    pon("pSinNota", num(anc["pct_sin_nota"], 1), anc["pct_sin_nota"], "resultados/cifras_ancla.json pct_sin_nota")
    pon("nCotaInf", num(anc["cota_inferior"]), anc["cota_inferior"], "resultados/cifras_ancla.json cota_inferior")
    pon("pCotaInf", num(anc["pct_cota_inferior"], 1), anc["pct_cota_inferior"],
        "resultados/cifras_ancla.json pct_cota_inferior")
    con_nota = anc["victimas"] - anc["sin_nota"]
    pon("nConNota", num(con_nota), con_nota, "resultados/cifras_ancla.json victimas menos sin_nota")
    pon("nNotasUno", None, None, "", "sin guion")

    flujo = json.loads((TABLAS_RE / "06_flujo_lectura.json").read_text(encoding="utf-8"))
    kappa = json.loads((TABLAS_RE / "06b_kappa.json").read_text(encoding="utf-8"))
    adj = adjudicaciones()
    pon("nCand", None, None, "alias", "alias")
    pon("nNotasCand", num(flujo["notas_distintas"]), flujo["notas_distintas"],
        "a01_base_y_cifra/tablas/06_flujo_lectura.json notas_distintas")
    for clave in ("nLeidos", "nLeidosB", "nSoloA", "nDesac", "nAdjud"):
        pon(clave, None, None, "alias", "alias")
    pon("nAdjA", num(adj["A"]), adj["A"], "datos/base/pares_v10.csv adj_gana = A en los desacuerdos")
    pon("nAdjB", num(adj["B"]), adj["B"], "datos/base/pares_v10.csv adj_gana = B en los desacuerdos")
    pon("nAdjOtro", num(adj["otro"]), adj["otro"], "datos/base/pares_v10.csv adj_gana = otro en los desacuerdos")
    pon("nSinCodigo", None, None, "alias", "alias")
    pon("acuerdoBin", num(kappa["acuerdo_binario"] * 100, 1), kappa["acuerdo_binario"] * 100,
        "a01_base_y_cifra/tablas/06b_kappa.json acuerdo_binario")
    pon("pEsperado", num(kappa["azar_binario"], 3), kappa["azar_binario"], "a01_base_y_cifra/tablas/06b_kappa.json azar_binario")
    pon("kappaBin", num(kappa["kappa_binario"], 2), kappa["kappa_binario"],
        "a01_base_y_cifra/tablas/06b_kappa.json kappa_binario")
    pon("kappaCuatro", num(kappa["kappa_4"], 2), kappa["kappa_4"], "a01_base_y_cifra/tablas/06b_kappa.json kappa_4")
    for clave in ("escArriba", "escAbajo", "escFtres", "cerosFalsosCenso"):
        pon(clave, None, None, "alias", "alias")

    for clave, codigo in (("nCeroSinCand", "0_sin_candidatas"), ("nCeroLeido", "0_leido"), ("nCeroCorte", "0_corte"),
                          ("nSinArchivo", "NA_sin_archivo"), ("nSinDecidir", "NA_pendiente")):
        pon(clave, num(cel[codigo]), cel[codigo], f"datos/base/celdas_v10.csv codigo_celda = {codigo}")

    unidad = {f["mascara"]: f for f in leer_csv(TABLAS_RE / "03_cercania_unidad.csv")}["actual"]
    canon = {f["clave"]: f for f in leer_csv(ANALISIS / "a01_base_y_cifra" / "cifras_canonicas.csv")}
    pon("cerAristas", num(unidad["aristas_en_su_region"]), int(unidad["aristas_en_su_region"]),
        "a01_base_y_cifra/tablas/03_cercania_unidad.csv actual aristas_en_su_region")
    pon("cerTotal", num(unidad["aristas_total"]), int(unidad["aristas_total"]),
        "a01_base_y_cifra/tablas/03_cercania_unidad.csv actual aristas_total")
    pct = float(unidad["pct_aristas_en_su_region"]) * 100
    pon("cerObs", num(pct, 1), pct, "a01_base_y_cifra/tablas/03_cercania_unidad.csv actual pct_aristas_en_su_region")
    nulo = float(canon["cercActualPctAristasNulo"]["valor"])
    pon("cerNulo", num(nulo, 1), nulo, "a01_base_y_cifra/cifras_canonicas.csv cercActualPctAristasNulo")

    br = json.loads((TABLAS_RE / "09_brechas_error_diferencial.json").read_text(encoding="utf-8"))["PDET"]
    origen_br = "a01_base_y_cifra/tablas/09_brechas_error_diferencial.json PDET"
    pon("pdetSin", num(br["1"]["sin_nota"]), br["1"]["sin_nota"], origen_br + " 1 sin_nota")
    pon("pdetN", num(br["1"]["victimas"]), br["1"]["victimas"], origen_br + " 1 victimas")
    pon("pdetP", num(br["1"]["pct_sin_nota"], 1), br["1"]["pct_sin_nota"], origen_br + " 1 pct_sin_nota")
    pon("nopdetSin", num(br["0"]["sin_nota"]), br["0"]["sin_nota"], origen_br + " 0 sin_nota")
    pon("nopdetN", num(br["0"]["victimas"]), br["0"]["victimas"], origen_br + " 0 victimas")
    pon("nopdetP", num(br["0"]["pct_sin_nota"], 1), br["0"]["pct_sin_nota"], origen_br + " 0 pct_sin_nota")
    pon("pdetDif", num(br["brecha_puntos"], 1), br["brecha_puntos"], origen_br + " brecha_puntos")
    pon("pdetDifIC", None, None, "", "sin guion")
    lo, hi = br["brecha_ic95_municipios"]
    pon("pdetDifICmun", f"{num(lo, 1)} a {num(hi, 1)}", f"{lo};{hi}", origen_br + " brecha_ic95_municipios")
    pon("pdetOR", None, None, "", "sin guion")
    pon("pdetORIC", None, None, "", "sin guion")

    escalera = {f["paso"]: f for f in leer_csv(ANALISIS / "a01_base_y_cifra" / "marco_ampliado" / "escalera.csv")}
    for clave, paso in (("mRelee", "1"), ("mGdelt", "2"), ("mMC", "3"), ("mRegional", "4"), ("mTodo", "5")):
        v = int(escalera[paso]["sin_nota"])
        pon(clave, num(v), v, f"a01_base_y_cifra/marco_ampliado/escalera.csv paso {paso} sin_nota")

    bondad = {(f["mascara"], f["modelo"], f["estadistico"]): f for f in
              leer_csv(ANALISIS / "a03_modelos" / "modelos_dos_mascaras" / "tablas" / "01_actual_bondad_ajuste.csv")}
    for clave, estad in (("gofMdosSin", "sin_nota"), ("gofMdosSeis", "seis_o_mas")):
        v = float(bondad[("actual", "M2", estad)]["media_sim"])
        pon(clave, num(v), v, f"a03_modelos/modelos_dos_mascaras/tablas/01_actual_bondad_ajuste.csv actual M2 {estad}")

    cap = {(f["id"], f["tratamiento"]): f for f in
           leer_csv(ANALISIS / "a04_captura" / "resultados" / "p3_tabla_estimadores.csv")}
    origen_cap = "a04_captura/resultados/p3_tabla_estimadores.csv tratamiento i"
    for clave, ident, dec in (("capMcero", "M0", 1), ("capMt", "Mt", 1), ("capLC", "lcmcr", 0), ("capChao", "chao", 1),
                              ("capCob", "cobertura", 1), ("capDarroch", "Mth Darroch", 1), ("capRasch", "rasch_ht", 1)):
        v = float(cap[(ident, "i")]["f0"])
        pon(clave, num(v, dec), v, f"{origen_cap} {ident} f0")
    return filas


def main() -> None:
    """Escribe el .tex y el .csv de las cifras del documento."""
    referencia = {f["clave"]: f["texto"] for f in leer_csv(CIFRAS / "referencia_punto_cero.csv")
                  if f["tipo"] == "macro" and f["archivo"] == "cifras_f11.tex"}
    filas = calcular()
    for fila in filas:
        if fila["estado"] == "alias":
            fila["texto"] = "\\" + ALIAS[fila["clave"]]
            fila["origen"] = f"alias de \\{ALIAS[fila['clave']]}"
        elif fila["estado"] == "sin guion":
            fila["texto"] = referencia[fila["clave"]]
            fila["origen"] = "referencia congelada: " + SIN_GUION[fila["clave"]]
    lineas = ["% Generado por analisis/a09_cifras/cifras_documento.py. No editar a mano."]
    lineas += [linea_macro(f["clave"], f["texto"], f["origen"]) for f in filas]
    (CIFRAS_GENERADAS / "cifras_documento.tex").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    with (CIFRAS_GENERADAS / "cifras_documento.csv").open("w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=["clave", "texto", "valor", "origen", "estado"])
        escritor.writeheader()
        escritor.writerows(filas)
    print(f"cifras del documento: {len(filas)}; sin guion: {sum(f['estado'] == 'sin guion' for f in filas)}; "
          f"alias: {sum(f['estado'] == 'alias' for f in filas)}")


if __name__ == "__main__":
    main()
