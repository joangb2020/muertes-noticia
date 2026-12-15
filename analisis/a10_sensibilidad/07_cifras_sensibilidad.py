"""Macros ``sen*`` de las sensibilidades y comprobaciones de ``analisis/a10_sensibilidad``.

Lee las tablas de ``resultados/sensibilidad`` (k1 a k6 y k8) y escribe ``resultados/cifras_generadas/
cifras_sensibilidad.tex`` y ``.csv`` con el formato de ``cifras/cifras.csv`` (clave, valor, texto, unidad,
denominador, clase, metodo, semilla, guion, origen, grupo). Casillas de víctimas de 1 a 4 como «<5». Sin aleatoriedad.
Uso: python -I -X utf8 analisis/a10_sensibilidad/07_cifras_sensibilidad.py (después de los guiones 01 a 06).
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from macros_tex import linea_macro  # noqa: E402
from rutas import ANALISIS, CIFRAS_GENERADAS, RESULTADOS  # noqa: E402

S = RESULTADOS / "sensibilidad"
G = "analisis/a10_sensibilidad/"
FILAS: list[dict] = []


def texto_num(x: float, dec: int) -> str:
    """Número con coma decimal, espacio fino de miles y signo menos de LaTeX."""
    s = f"{abs(x):,.{dec}f}".replace(",", "X").replace(".", "{,}").replace("X", "\\,")
    return ("$-$" if x < 0 and float(f"{abs(x):.{dec}f}") != 0 else "") + s


def pon(clave: str, valor, dec: int = 0, unidad: str = "", denominador: str = "", metodo: str = "", semilla: str = "",
        guion: str = "", origen: str = "", victimas: bool = False) -> None:
    """Registra una macro."""
    assert re.fullmatch(r"sen[A-Za-z]+", clave), clave
    v = float(valor)
    txt = "<5" if victimas and 1 <= v <= 4 else texto_num(v, dec)
    FILAS.append({"clave": clave, "valor": v if txt != "<5" else "", "texto": txt, "unidad": unidad,
                  "denominador": denominador, "clase": "", "metodo": metodo, "semilla": semilla, "guion": G + guion,
                  "origen": origen, "grupo": "sensibilidad"})


def leer(nombre: str) -> list[dict]:
    """Lee una tabla de resultados/sensibilidad."""
    with (S / nombre).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main() -> None:
    """Escribe las macros."""
    # K1
    g1, o1 = "01_validacion_hechos_penalizada.R", "resultados/sensibilidad/k1_ganancia_y_auc.csv"
    T = {(r["variante"], r["comparacion"]): r for r in leer("k1_ganancia_y_auc.csv")}
    nombres = {"pen_s2.5": "", "pen_s5": "SCinco", "pen_s10": "SDiez", "publicado_lme4": "SinPenalizar"}
    for var, suf in nombres.items():
        for comp, base in (("M2 - M1", "Mdos"), ("M2c - M2", "Cerc")):
            r = T[(var, comp)]
            met = "suma de diferencias de log-verosimilitud de fila; IC 95 % por remuestreo de hechos, 1 000 réplicas"
            pon(f"senGanancia{base}{suf}", r["ganancia_total"], 1, "log natural", "418", met, "20261215", g1, o1)
            pon(f"senGanancia{base}{suf}Li", r["li"], 1, "log natural", "418", met, "20261215", g1, o1)
            pon(f"senGanancia{base}{suf}Ls", r["ls"], 1, "log natural", "418", met, "20261215", g1, o1)
            pon(f"senGanancia{base}{suf}PorVictima", r["por_victima"], 2, "log natural por víctima", "418", met, "20261215", g1, o1)
            pon(f"senDifAuc{base}{suf}", r["dif_auc"], 4, "AUC", "", "AUC agrupado; IC pareado por hechos", "20261214", g1, o1)
            pon(f"senDifAuc{base}{suf}Li", r["dif_auc_li"], 4, "AUC", "", "AUC agrupado; IC pareado por hechos", "20261214", g1, o1)
            pon(f"senDifAuc{base}{suf}Ls", r["dif_auc_ls"], 4, "AUC", "", "AUC agrupado; IC pareado por hechos", "20261214", g1, o1)
    r = T[("pen_s2.5", "M2 - M1")]
    pon("senAucMediaMuno", r["auc_media_pliegues_2"], 3, "AUC", "", "media de pliegues", "", g1, o1)
    pon("senAucMediaMdos", r["auc_media_pliegues_1"], 3, "AUC", "", "media de pliegues", "", g1, o1)
    pon("senPenalizacionDe", 2.5, 1, "logit", "", "desviación de la previa normal de los efectos de medio", "", g1, o1)
    D = [x for x in leer("k1_medio_sin_positivos.csv")]
    pon("senPliegueSinPositivos", D[0]["pliegue"], 0, "pliegue", "10", "", "2026", g1, "resultados/sensibilidad/k1_medio_sin_positivos.csv")
    for x in D:
        if x["modelo"] == "M1" and x["variante"] in ("publicado_lme4", "pen_s2.5"):
            suf = "Publicado" if x["variante"] == "publicado_lme4" else "Penalizado"
            pon(f"senInterceptoSeparado{suf}", x["intercepto_medio"], 1, "logit", "", "M1, medio sin positivos en entrenamiento", "", g1,
                "resultados/sensibilidad/k1_medio_sin_positivos.csv")
    # K2
    g2, o2 = "02_captura_matriz.R", "resultados/sensibilidad/k2_captura_matriz.csv"
    for x in leer("k2_captura_matriz.csv"):
        if x["matriz"].startswith("máscara"):
            nom = {"Chao": "Chao", "M0": "Mcero", "Mt": "Mt"}[x["metodo"]]
            pon(f"senCaptura{nom}Red", x["f0"], 1, "víctimas sin nota", "", x["intervalo"], "", g2, o2)
            pon(f"senCaptura{nom}RedLi", x["li"], 1, "víctimas sin nota", "", x["intervalo"], "", g2, o2)
            pon(f"senCaptura{nom}RedLs", x["ls"], 1, "víctimas sin nota", "", x["intervalo"], "", g2, o2)
    est = list(csv.DictReader((ANALISIS / "a04_captura" / "resultados" / "p3_tabla_estimadores.csv").open(encoding="utf-8")))
    siete = {"Mt", "M0", "lcmcr", "chao", "Mth Darroch", "cobertura", "rasch_ht"}
    n64 = sum(1 for e in est if e["tratamiento"] == "i" and e["id"] in siete and float(e["lo"]) <= 64 <= float(e["hi"]))
    pon("senCapturaContienenSesentaYCuatro", n64, 0, "estimadores", "7", "intervalo del 95 % de cada método", "", g2,
        "analisis/a04_captura/resultados/p3_tabla_estimadores.csv")
    # K3
    g3, o3 = "03_cota_ceros_por_corte.py", "resultados/sensibilidad/k3_cota_ceros_por_corte.csv"
    k3 = {(x["mascara"], x["medida"]): x["valor"] for x in leer("k3_cota_ceros_por_corte.csv")}
    for clave, medida, masc in (("senCeldasCorte", "celdas_0_corte_nucleo", "ambas"), ("senSinNotaConCorte", "sin_nota_con_0_corte", "ambas"),
                                ("senCotaCorteSinObservar", "cota_0_corte_sin_observar", "base"),
                                ("senEscenarioMinimoCorte", "escenario10_mas_sin_observar_y_0_corte", "base"),
                                ("senEscenarioMinimo", "escenario10_mas_sin_observar", "base"),
                                ("senSinObservarSinNota", "celdas_sin_observar_sin_nota", "base"),
                                ("senSinObservarSinNotaVictimas", "victimas_sin_nota_con_sin_observar", "base"),
                                ("senSinObservarHeraldo", "sin_observar_heraldo", "base")):
        pon(clave, k3[(masc, medida)], 0, "víctimas o celdas", "", "", "", g3, o3, victimas=True)
    # K4 (lectura de tablas existentes)
    g4 = "07_cifras_sensibilidad.py"
    o4 = "analisis/a02_red/nulo_lazos/tablas/v2_03_contrastes.csv"
    con = [x for x in csv.DictReader((ANALISIS / "a02_red" / "nulo_lazos" / "tablas" / "v2_03_contrastes.csv").open(encoding="utf-8")) if x["nulo"] == "lz_emp"]
    pon("senEstadisticosNulo", len(con), 0, "estadísticos", "", "nulo de lazos", "", g4, o4)
    pon("senPasanBonferroniTreintaYSiete", sum(float(x["p"]) <= 0.05 / len(con) for x in con), 0, "estadísticos", str(len(con)), "Bonferroni, m = 37", "", g4, o4)
    nd = next(x for x in con if x["id"] == "nac_dist")
    pon("senNacDistP", nd["p"], 4, "p", "", "dos colas, nulo de lazos", "", g4, o4)
    pon("senRhatMax", max(float(x["rhat"]) for x in con), 4, "", "", "R-hat de cuatro cadenas", "", g4, o4)
    pon("senEssMin", min(float(x["ess"]) for x in con), 0, "redes", "20000", "tamaño efectivo por lotes", "", g4, o4)
    for i, nom in (("hom_hecho", "HomHecho"), ("hom_region", "HomRegion"), ("cercania", "Cercania")):
        x = next(c for c in con if c["id"] == i)
        pon(f"senCotaP{nom}", x["cota95_p_si_cero"], 5, "p", "", "2 · 3 / tamaño efectivo", "", g4, o4)
    # K5
    g5, o5 = "05_cadena_uniforme_prohibidas.R", "resultados/sensibilidad/k5_cadena_uniforme.csv"
    for x, nom in zip(leer("k5_cadena_uniforme.csv"), ("A", "B", "C")):
        pon(f"senCadenaMatrices{nom}", x["matrices"], 0, "matrices", "", "enumeración completa", "", g5, o5)
        pon(f"senCadenaJiP{nom}", x["p"], 2, "p", "", "ji cuadrado frente a la uniforme", x["semilla"], g5, o5)
        pon(f"senCadenaDosPorDos{nom}", x["alcanzables_solo_2x2"], 0, "matrices", x["matrices"], "búsqueda en anchura", "", g5, o5)
    # K6
    g6, o6 = "06_conteos_frases.py", "resultados/sensibilidad/k6_conteos_frases.csv"
    k6 = {x["medida"]: x["valor"] for x in leer("k6_conteos_frases.csv")}

    def num(s: str, k: int = 0) -> float:
        return float(re.findall(r"-?\d+(?:\.\d+)?", s)[k])

    pon("senColombiaInforma", k6["ci_victimas_con_nota"], 0, "víctimas", "418", "", "", g6, o6, victimas=True)
    FILAS.append({"clave": "senColombiaInformaSinComerciales", "valor": "", "texto": k6["ci_sin_comerciales"], "unidad": "víctimas",
                  "denominador": k6["ci_victimas_con_nota"], "clase": "", "metodo": "", "semilla": "", "guion": G + g6, "origen": o6, "grupo": "sensibilidad"})
    pon("senSoloIndependientes", k6["solo_independientes_obs"], 0, "víctimas", "418", "", "", g6, o6, victimas=True)
    pon("senSoloIndependientesNulo", k6["solo_independientes_nulo_media"], 1, "víctimas", "", "media del nulo de lazos", "", g6, o6)
    pon("senSoloIndependientesP", k6["solo_independientes_p"], 3, "p", "", "dos colas", "", g6, o6)
    pon("senAristasVerdadAbierta", k6["aristas_verdadabierta"], 0, "aristas", "", "", "", g6, o6)
    pon("senAristasLasDosOrillas", k6["aristas_las2orillas"], 0, "aristas", "", "", "", g6, o6)
    for i, nom in (("efecto_cercania", "Cercania"), ("efecto_hom_hecho", "HomHecho"), ("efecto_hom_region", "HomRegion")):
        pon(f"senRazon{nom}", num(k6[i].split("razón")[1]), 2, "razón observado sobre media del nulo", "", "", "", g6, o6)
    pon("senCercaniaNulo", num(k6["efecto_cercania"], 1), 1, "aristas", "", "media del nulo de lazos", "", g6, o6)
    pon("senColectivos", k6["hechos_colectivos"], 0, "hechos", "398", "", "", g6, o6)
    pon("senColectivosVictimas", k6["victimas_en_colectivos"], 0, "víctimas", "418", "", "", g6, o6)
    pon("senColectivosPares", k6["pares_en_colectivos"], 0, "pares", "", "", "", g6, o6)
    pon("senParesMayor", k6["pares_del_mayor"], 0, "pares", k6["pares_en_colectivos"], "", "", g6, o6)
    pon("senCoincidenciaSinMayor", num(k6["coincidencia_sin_mayor"]), 0, "pares", str(int(num(k6["coincidencia_sin_mayor"], 1))), "", "", g6, o6)
    pon("senCoincidenciaSinMayorDe", num(k6["coincidencia_sin_mayor"], 1), 0, "pares", "", "", "", g6, o6)
    pdif = k6["pdet_diferencia"]
    pon("senPdetBrecha", num(pdif), 1, "puntos", "", "", "", g6, o6)
    pon("senPdetBrechaLi", num(pdif, 1), 1, "puntos", "", "intervalo de identificación", "", g6, o6)
    pon("senPdetBrechaLs", num(pdif, 2), 1, "puntos", "", "intervalo de identificación", "", g6, o6)
    pon("senListaFilas", k6["lista_filas_2024_2025"], 0, "filas", "", "", "", g6, o6)
    pon("senListaDuplicados", k6["lista_duplicados"], 0, "filas", k6["lista_filas_2024_2025"], "", "", g6, o6)
    pon("senNodfEntreVictimasTodas", num(k6["nodf_418"]), 2, "NODF", "", "las 418 víctimas en el denominador", "", g6, o6)
    pon("senNodfTotalTodas", num(k6["nodf_418"], 1), 2, "NODF", "", "las 418 víctimas en el denominador", "", g6, o6)
    for clave, a in (("senVentanaDiaDelHecho", "ventana_0_21"), ("senVentanaSieteDias", "ventana_-3_7"), ("senVentanaCatorceDias", "ventana_-3_14")):
        pon(clave, k6[a], 0, "víctimas sin nota", "418", "", "", g6, o6, victimas=True)
    # K8
    g8, o8 = "04_embudo_lectura.py", "resultados/sensibilidad/k8_embudo_lectura.csv"
    k8 = {x["medida"]: x["valor"] for x in leer("k8_embudo_lectura.csv")}
    pon("senDesacuerdosNoAdjudicados", k8["desacuerdos_no_adjudicados"], 0, "pares", k8["desacuerdos"], "", "", g8, o8)
    pon("senNoAdjudicadosEnCeldaConNota", k8["no_adjudicados_en_celdas_con_1"], 0, "pares", k8["desacuerdos_no_adjudicados"], "", "", g8, o8)
    pon("senAcuerdoCrudo", 100 * float(k8["acuerdo_crudo_binario"]), 1, "%", "4286", "", "", g8, o8)
    pon("senAcuerdoAzar", k8["acuerdo_esperado_binario"], 3, "", "4286", "", "", g8, o8)

    claves = [f["clave"] for f in FILAS]
    assert len(claves) == len(set(claves)), "claves repetidas"
    CIFRAS_GENERADAS.mkdir(parents=True, exist_ok=True)
    campos = ["clave", "valor", "texto", "unidad", "denominador", "clase", "metodo", "semilla", "guion", "origen", "grupo"]
    with (CIFRAS_GENERADAS / "cifras_sensibilidad.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(FILAS)
    lineas = ["% cifras_sensibilidad.tex: generado por analisis/a10_sensibilidad/07_cifras_sensibilidad.py. No editar a mano."]
    lineas += [linea_macro(x["clave"], x["texto"].replace("<5", "$<$5")) for x in FILAS]
    (CIFRAS_GENERADAS / "cifras_sensibilidad.tex").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(len(FILAS), "macros")
    for x in FILAS:
        print(x["clave"], x["texto"])


if __name__ == "__main__":
    main()
