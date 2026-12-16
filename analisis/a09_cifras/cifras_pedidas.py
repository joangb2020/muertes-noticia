"""Macros que pide el artículo corto y que no salían de ningún generador, leídas de sus tablas y guiones.

Parámetros del nulo de lazos (de la caché, vía ``resultados/para_figuras/nulo_lazos_parametros.csv``), familia de
contrastes y correcciones (``analisis/a02_red/nulo_lazos/tablas/v2_03_*.csv``, nulo ``lz_emp``, familia F25), NODF de
la red, cercanía sin cada medio y réplicas (``analisis/a01_base_y_cifra/tablas/03_cercania_modelos.csv``), bondad de
ajuste y varianza de la sociabilidad con la máscara de la red (``analisis/a03_modelos/modelos_dos_mascaras/tablas/``),
intervalo del kappa (``06b_kappa.json``) y el número de réplicas de los remuestreos, leído de la línea del guion que
las fija. También escribe con los nombres que usa el artículo las cifras de C1 a C3 (juguete, Tabla 2 y escalera).
Sin aleatoriedad.

Salida: ``resultados/cifras_generadas/nuevas_c9_pedidas.csv`` (formato del registro).
"""

from __future__ import annotations

import csv
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from rutas import ANALISIS, CIFRAS_GENERADAS, PARA_FIGURAS  # noqa: E402

COLUMNAS = ["clave", "valor", "texto", "unidad", "denominador", "clase", "metodo", "semilla", "guion", "origen"]
GUION = "analisis/a09_cifras/cifras_pedidas.py"
NULO = ANALISIS / "a02_red" / "nulo_lazos" / "tablas"
MDM = ANALISIS / "a03_modelos" / "modelos_dos_mascaras" / "tablas"
RE = ANALISIS / "a01_base_y_cifra" / "tablas"


def texto(x: float, decimales: int = 0) -> str:
    """Coma decimal con llaves, espacio fino de miles y signo menos tipográfico, redondeo mitad hacia arriba."""
    q = Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP)
    s = f"{abs(q):,.{decimales}f}".replace(",", "\u0001").replace(".", "{,}").replace("\u0001", "\\,")
    return ("$-$" if q < 0 else "") + s


def leer(ruta: Path) -> list[dict]:
    """Lee un CSV en UTF-8."""
    with ruta.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def constante(guion: Path, patron: str) -> int:
    """Lee un número fijado en la línea de un guion (por ejemplo, las réplicas de un remuestreo)."""
    hallado = re.search(patron, guion.read_text(encoding="utf-8"))
    if not hallado:
        raise ValueError(f"no se encontró {patron!r} en {guion.name}")
    return int(hallado.group(1))


def main() -> None:
    """Calcula y escribe las macros pedidas."""
    filas: list[dict] = []

    def pon(clave, valor, decimales, origen, metodo="", clase=""):
        filas.append({"clave": clave, "valor": valor, "texto": texto(valor, decimales), "unidad": "", "denominador": "",
                      "clase": clase, "metodo": metodo, "semilla": "no aplica", "guion": GUION, "origen": origen})

    par = leer(PARA_FIGURAS / "nulo_lazos_parametros.csv")
    o_par = "resultados/para_figuras/nulo_lazos_parametros.csv"
    redes = sum(int(p["redes"]) for p in par)
    pon("nulB", redes, 0, o_par, "redes del nulo de lazos, cuatro cadenas")
    pon("nulPorCadena", int(par[0]["redes"]), 0, o_par, "redes por cadena")
    pon("nulCalentamiento", int(par[0]["calentamiento"]), 0, o_par, "pasos de calentamiento")
    pon("nulEntre", int(par[0]["entre"]), 0, o_par, "pasos entre redes guardadas")
    pon("nulPMin", 2 / (redes + 1), 4, o_par, "valor p mínimo de dos colas, 2/(B + 1)")
    tablas_r = ANALISIS / "a02_red" / "nulo_lazos" / "v2_03_tablas.R"
    pon("nulLotes", constante(tablas_r, r"lotes <- function\(x, L = (\d+)\)"), 0, "analisis/a02_red/nulo_lazos/v2_03_tablas.R",
        "lotes del error de Monte Carlo")

    cor = [r for r in leer(NULO / "v2_03_correcciones.csv") if r["nulo"] == "lz_emp"]
    f25 = [r for r in cor if r["familia"] == "F25"]
    f24 = [r for r in cor if r["familia"] == "F24"]
    o_cor = "analisis/a02_red/nulo_lazos/tablas/v2_03_correcciones.csv"
    pon("famN", len(f25), 0, o_cor, "contrastes de la familia F25")
    pon("famNFija", len(f24), 0, o_cor, "contrastes de la familia F24 (fijada antes)")
    pon("famBonf", 0.05 / len(f25), 3, o_cor, "umbral de Bonferroni 0,05/m")
    pon("famHolmDenom", len(f25) - 3, 0, o_cor, "denominador de Holm en el cuarto paso")
    pon("famHolmCuarto", 0.05 / (len(f25) - 3), 5, o_cor, "umbral de Holm en el cuarto paso")
    sinreg = next(r for r in f25 if r["id"] == "hom_region_sin_reg")
    pon("vdPSinRegHolm", float(sinreg["p_holm"]), 3, o_cor, "p de Holm, región sin regionales")
    con = {r["id"]: r for r in leer(NULO / "v2_03_contrastes.csv") if r["nulo"] == "lz_emp"}
    o_con = "analisis/a02_red/nulo_lazos/tablas/v2_03_contrastes.csv"
    pon("vdPSinRegEE", float(con["hom_region_sin_reg"]["ee_p_lotes"]), 4, o_con, "error de Monte Carlo del p por lotes",
        "error de Monte Carlo")
    pon("redNodfObs", float(con["nodf_v"]["observado"]), 2, o_con, "NODF total observado")
    pon("redNodfNulo", float(con["nodf_v"]["nulo_media"]), 2, o_con, "NODF total, media del nulo")
    pon("redNodfP", float(con["nodf_v"]["p"]), 3, o_con, "NODF total, p de dos colas")
    pon("redNodfMedObs", float(con["nodf_fil_v"]["observado"]), 2, o_con, "NODF entre medios observado")
    pon("redModularidadP", float(con["modularidad"]["p"]), 3, o_con, "modularidad de Barber sobre Louvain, p de dos colas")

    # estadísticos calculados contra el mismo nulo que no están en la familia F25
    en_familia = {r["id"] for r in f25}
    fuera = [r for r in con.values() if r["id"] not in en_familia]
    umbral_todos = 0.05 / len(con)
    pasan = [r for r in fuera if float(r["p"]) <= umbral_todos]
    assert {r["id"] for r in pasan} == {"z25_v", "nac_dist"}, sorted(r["id"] for r in pasan)
    pon("fueraN", len(fuera), 0, o_con, "estadísticos calculados fuera de la familia F25")
    pon("fueraBonfTodos", umbral_todos, 5, o_con, "umbral de Bonferroni con todos los estadísticos calculados")
    pon("fueraDistObs", float(con["nac_dist"]["observado"]), 0, o_con,
        "distancia media a Bogotá de las aristas de los nueve medios nacionales, km, observada")
    pon("fueraDistNulo", float(con["nac_dist"]["nulo_media"]), 0, o_con,
        "distancia media a Bogotá de las aristas de los nueve medios nacionales, km, media del nulo")
    pon("fueraDistP", float(con["nac_dist"]["p"]), 4, o_con, "distancia a Bogotá, p de dos colas")
    assert int(con["z25_v"]["n_mayor_igual"]) == 0   # ninguna red del nulo alcanza la suma de z² de pares de medios

    cer = [r for r in leer(RE / "03_cercania_modelos.csv") if r["mascara"] == "simetrica"]
    sin = [float(r["OR"]) for r in cer if r["especificacion"].startswith("sin ")]
    o_cer = "analisis/a01_base_y_cifra/tablas/03_cercania_modelos.csv"
    pon("cercORSinMedioMin", min(sin), 1, o_cer, "razón de odds de cercanía retirando cada medio, mínimo")
    pon("cercORSinMedioMax", max(sin), 1, o_cer, "razón de odds de cercanía retirando cada medio, máximo")
    principal = next(r for r in cer if r["especificacion"].startswith("principal"))
    pon("cercBoot", int(principal["R_boot"]), 0, o_cer, "réplicas por hechos completos")
    pon("cercORInfHechos", float(principal["li_boot_hechos"]), 1, o_cer,
        "razón de odds de cercanía, límite inferior por hechos", "remuestreo por hechos (95 %)")

    bondad = {(r["modelo"], r["estadistico"]): r for r in leer(MDM / "01_simetrica_bondad_ajuste.csv")}
    o_bon = "analisis/a03_modelos/modelos_dos_mascaras/tablas/01_simetrica_bondad_ajuste.csv"
    pon("gofB", int(bondad[("M2", "sin_nota")]["B"]), 0, o_bon, "redes simuladas por modelo")
    pon("gofMdosSinNota", float(bondad[("M2", "sin_nota")]["media_sim"]), 1, o_bon, "M2, sin nota, media simulada")
    pon("gofMdosSinNotaLo", float(bondad[("M2", "sin_nota")]["q025"]), 1, o_bon, "M2, sin nota, percentil 2,5",
        "banda de simulación")
    pon("gofMdosSinNotaHi", float(bondad[("M2", "sin_nota")]["q975"]), 1, o_bon, "M2, sin nota, percentil 97,5",
        "banda de simulación")
    pon("gofMunoSinNota", float(bondad[("M1", "sin_nota")]["media_sim"]), 1, o_bon, "M1, sin nota, media simulada")
    pon("gofMdosCoinc", float(bondad[("M2", "coincidencia_hecho")]["media_sim"]), 2, o_bon,
        "M2, coincidencia dentro del hecho, media simulada")
    ajuste = {r["modelo"]: r for r in leer(MDM / "01_simetrica_ajuste.csv")}
    pon("gofMdosVar", float(ajuste["M2"]["var_victima"]), 2, "analisis/a03_modelos/modelos_dos_mascaras/tablas/01_simetrica_ajuste.csv",
        "M2, varianza de la sociabilidad")

    kappa = json.loads((RE / "06b_kappa.json").read_text(encoding="utf-8"))
    lo, hi = kappa["kappa_binario_ic95_hechos"]
    pon("kappaBinInf", lo, 2, "analisis/a01_base_y_cifra/tablas/06b_kappa.json", "kappa binario, límite inferior",
        "remuestreo por hechos (95 %)")
    pon("kappaBinSup", hi, 2, "analisis/a01_base_y_cifra/tablas/06b_kappa.json", "kappa binario, límite superior",
        "remuestreo por hechos (95 %)")
    a01 = ANALISIS / "a01_base_y_cifra"
    pon("kappaBoot", constante(a01 / "06b_kappa.py", r"for _ in range\((\d+)\)"), 0,
        "analisis/a01_base_y_cifra/06b_kappa.py", "réplicas por hechos del kappa")
    pon("pdetBoot", constante(a01 / "09_brechas_error_diferencial.py", r"for _ in range\((\d+)\)"), 0,
        "analisis/a01_base_y_cifra/09_brechas_error_diferencial.py", "réplicas por municipios de la brecha")
    pon("filaBoot", constante(ANALISIS / "a03_modelos" / "modelos_dos_mascaras" / "guiones" / "01_modelos_mascara.R",
                              r"bs <- t\(replicate\((\d+),"), 0,
        "analisis/a03_modelos/modelos_dos_mascaras/guiones/01_modelos_mascara.R", "réplicas por hechos de la ganancia")
    pon("capBoot", constante(ANALISIS / "a04_captura" / "guiones" / "r_bateria.R", r"lcm_largo = TRUE, B = (\d+)\)"), 0,
        "analisis/a04_captura/guiones/r_bateria.R", "réplicas de víctimas del intervalo de cobertura de muestra")
    pon("instBoot", constante(ANALISIS / "a05_masacres" / "masacres_parte3" / "guiones" / "p03_instrumento_cobertura.py",
                              r"for _ in range\((\d+)\)"), 0,
        "analisis/a05_masacres/masacres_parte3/guiones/p03_instrumento_cobertura.py",
        "réplicas de víctimas de la razón del instrumento")

    # Nombres del artículo para C1 a C3
    jug = {r["medida"]: float(r["valor"]) for r in leer(PARA_FIGURAS / "juguete_resumen.csv")}
    o_jug = "resultados/para_figuras/juguete_resumen.csv"
    pon("jugMediaNula", jug["media_nula"], 2, o_jug, "media de la distribución exacta del NODF")
    pon("jugMasAltas", int(jug["llegan"]), 0, o_jug, "matrices con NODF mayor o igual al observado")
    sufijo = {"2024": "Uno", "2025": "Dos", "nucleo": "Nuc"}
    medidas = {"victimas": ("Vic", 0), "hechos": ("Hec", 0), "celdas_observadas": ("Obs", 0), "aristas": ("Ari", 0),
               "densidad": ("Den", 3), "grado_medio_victima": ("Gme", 2), "grado_de_victima": ("Gde", 2),
               "sin_nota": ("Sin", 0), "asortatividad": ("Aso", 3)}
    nulos = {"v_nodf_col": ("NodfV", 2), "v_nodf_fil": ("NodfM", 2), "cercania": ("Cer", 0)}
    o_tab = "resultados/para_figuras/tabla_por_anio.csv"
    redes_anio = None
    for r in leer(PARA_FIGURAS / "tabla_por_anio.csv"):
        s = sufijo[r["columna"]]
        if r["medida"] in medidas:
            n, d = medidas[r["medida"]]
            pon(f"tab{n}{s}", float(r["valor"]), d, o_tab, f"{r['columna']}, {r['medida']}")
        elif r["medida"] in nulos:
            n, d = nulos[r["medida"]]
            pon(f"tab{n}{s}", float(r["valor"]), d, o_tab, f"{r['columna']}, {r['medida']}")
            pon(f"tab{n}Nulo{s}", float(r["nulo_media"]), d if d else 1, o_tab, f"{r['columna']}, {r['medida']}, media del nulo")
            pon(f"tab{n}Z{s}", float(r["z"]), 1, o_tab, f"{r['columna']}, {r['medida']}, z")
        else:
            n = {"hom_hecho": "Hhe", "hom_region": "Hre"}[r["medida"]]
            pon(f"tab{n}Z{s}", float(r["z"]), 1, o_tab, f"{r['columna']}, {r['medida']}, z")
        if r["columna"] == "2024" and r["redes"] not in ("", "NA"):
            redes_anio = int(float(r["redes"]))
    pon("tabRedesAnio", redes_anio, 0, o_tab, "redes del nulo por año")
    pon("nulRedesAnio", redes_anio, 0, o_tab, "redes del nulo por año (nombre del artículo)")
    esc = {(r["peldano"], r["estadistico"]): r for r in leer(PARA_FIGURAS / "escalera_peldanos.csv")}
    o_esc = "resultados/para_figuras/escalera_peldanos.csv"
    pon("escNodfDensidad", float(esc[("0", "v_nodf_col")]["media"]), 1, o_esc, "NODF entre víctimas, peldaño 0, media")
    pon("escNodfApertura", float(esc[("1", "v_nodf_col")]["media"]), 1, o_esc, "NODF entre víctimas, peldaño 1, media")
    pon("escNodfVictima", float(esc[("2", "v_nodf_col")]["media"]), 1, o_esc, "NODF entre víctimas, peldaño 2, media")
    pon("escHechoVictimaZ", float(esc[("2", "hom_hecho")]["z"]), 1, o_esc, "homofilia por hecho, peldaño 2, z")

    with (CIFRAS_GENERADAS / "nuevas_c9_pedidas.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNAS)
        w.writeheader()
        w.writerows(filas)
    print(f"macros pedidas: {len(filas)}")


if __name__ == "__main__":
    main()
