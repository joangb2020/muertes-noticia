"""Escribe las tablas largas del documento extendido desde las salidas versionadas de los guiones del repositorio.

Uso: python hacer_tablas.py  (lo llama compilar.py antes de pdflatex)

No calcula nada nuevo salvo formato y dos derivaciones aritméticas declaradas (las sumas del NODF del ejemplo, que salen
de la matriz del ejemplo, y la diferencia estimación menos conteo de captura y recaptura). Cada tabla dice en su
cabecera de qué archivo sale. Las casillas de víctimas de 1 a 4 se escriben «<5».
Salida: tablas/generadas/*.tex
"""
from __future__ import annotations

import csv
import itertools
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent.parent.parent
SAL = AQUI / "generadas"
SAL.mkdir(exist_ok=True)

NULO_LAZOS = REPO / "analisis/a02_red/nulo_lazos/tablas"
MDM = REPO / "analisis/a03_modelos/modelos_dos_mascaras/tablas"
RES = REPO / "resultados"


def leer(p: Path) -> list[dict]:
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(x, d=2, miles=True) -> str:
    """Número con coma decimal y espacio fino de miles, en modo texto de LaTeX."""
    if x in (None, "", "NA"):
        return ""
    if isinstance(x, str):
        if x.strip().startswith("<"):
            return r"$<$" + x.strip()[1:]
        x = float(x)
    neg = x < 0
    s = f"{abs(x):,.{d}f}"
    s = s.replace(",", "X").replace(".", "{,}").replace("X", r"\,")
    if not miles:
        s = s.replace(r"\,", "")
    return ("$-$" if neg else "") + s


def pval(p: float) -> str:
    if p < 0.001:
        return num(p, 4)
    if p < 0.01:
        return num(p, 4)
    return num(p, 3)


def cabecera(f, origen: str):
    f.write(f"% Generado por articulo/extendido/tablas/hacer_tablas.py desde {origen}. No editar a mano.\n")


# ---------------------------------------------------------------- 1. Los 37 estadísticos contra el nulo de lazos
ETIQ = {
    # id: (etiqueta, nodo, ecuación o definición)
    "nodf_v": ("NODF total", "víctima", r"\eqref{eq:nodf}"),
    "nodf_col_v": ("NODF entre víctimas", "víctima", r"\eqref{eq:nodf}"),
    "nodf_fil_v": ("NODF entre medios", "víctima", r"\eqref{eq:nodf}"),
    "asort_v": ("Asortatividad de grado", "víctima", r"\eqref{eq:asort}"),
    "c4_v": ("Ciclos de cuatro", "víctima", r"\eqref{eq:ciclos}"),
    "alt_v": ("Víctimas con nota solo en independientes", "víctima", "conteo"),
    "jac_v": ("Jaccard de capas comercial e independiente", "víctima", r"\eqref{eq:jaccard}"),
    "pares_v": ("Suma de $z^2$ de pares de medios", "víctima", r"\eqref{eq:spares}"),
    "nodf_h": ("NODF total", "hecho", r"\eqref{eq:nodf}"),
    "asort_h": ("Asortatividad de grado", "hecho", r"\eqref{eq:asort}"),
    "c4_h": ("Ciclos de cuatro", "hecho", r"\eqref{eq:ciclos}"),
    "alt_h": ("Hechos con nota solo en independientes", "hecho", "conteo"),
    "pares_h": ("Suma de $z^2$ de pares de medios", "hecho", r"\eqref{eq:spares}"),
    "pares_anio_v1": ("Suma de $z^2$ de pares, 2024", "víctima", r"\eqref{eq:spares}"),
    "pares_anio_v2": ("Suma de $z^2$ de pares, 2025", "víctima", r"\eqref{eq:spares}"),
    "pares_anio_h1": ("Suma de $z^2$ de pares, 2024", "hecho", r"\eqref{eq:spares}"),
    "pares_anio_h2": ("Suma de $z^2$ de pares, 2025", "hecho", r"\eqref{eq:spares}"),
    "hom_hecho": ("Homofilia por hecho", "víctima", r"\eqref{eq:homofilia}"),
    "hom_region": ("Homofilia por región", "víctima", r"\eqref{eq:homofilia}"),
    "hom_rol": ("Homofilia por rol", "víctima", r"\eqref{eq:homofilia}"),
    "hom_sector": ("Homofilia por sector", "víctima", r"\eqref{eq:homofilia}"),
    "hom_region_sin_reg": ("Homofilia por región sin los dos regionales", "víctima", r"\eqref{eq:homofilia}"),
    "hom_region_una": ("Ídem, solo hechos de una víctima", "víctima", r"\eqref{eq:homofilia}"),
    "modularidad": ("Modularidad, mejor de cinco particiones", "víctima", r"\eqref{eq:modularidad}"),
    "cercania": ("Cercanía regional (aristas)", "víctima", r"\eqref{eq:cercania}"),
    "modularidad_semilla1": ("Modularidad, una partición", "víctima", r"\eqref{eq:modularidad}"),
    "nac_dist": ("Distancia media a Bogotá, nueve nacionales (km)", "víctima", "media"),
    "g2_v": ("$G^2$ de pares de medios", "víctima", r"\eqref{eq:gdos}"),
    "g2_h": ("$G^2$ de pares de medios", "hecho", r"\eqref{eq:gdos}"),
    "g2_v1": ("$G^2$ de pares, 2024", "víctima", r"\eqref{eq:gdos}"),
    "g2_v2": ("$G^2$ de pares, 2025", "víctima", r"\eqref{eq:gdos}"),
    "g2_h1": ("$G^2$ de pares, 2024", "hecho", r"\eqref{eq:gdos}"),
    "g2_h2": ("$G^2$ de pares, 2025", "hecho", r"\eqref{eq:gdos}"),
    "z25_v": ("Suma de $z^2$, pares con media nula de 5 o más", "víctima", r"\eqref{eq:spares}"),
    "z25_h": ("Suma de $z^2$, pares con media nula de 5 o más", "hecho", r"\eqref{eq:spares}"),
    "solo_com_v": ("Víctimas con nota solo en comerciales", "víctima", "conteo"),
    "solo_reg_v": ("Víctimas con nota solo en regionales", "víctima", "conteo"),
}


def decimales(i: str) -> int:
    if i.startswith("hom_"):
        return 4
    if i in ("asort_v", "asort_h", "modularidad", "modularidad_semilla1", "jac_v"):
        return 3
    if i in ("c4_v", "c4_h"):
        return 0
    return 2


def tabla_contrastes():
    filas = [r for r in leer(NULO_LAZOS / "v2_03_contrastes.csv") if r["nulo"] == "lz_emp"]
    corr = {r["id"]: r for r in leer(NULO_LAZOS / "v2_03_correcciones.csv") if r["familia"] == "F25" and r["nulo"] == "lz_emp"}
    assert len(filas) == 37 and len(corr) == 25
    orden = [r["id"] for r in filas]
    fam = [i for i in orden if i in corr]
    fuera = [i for i in orden if i not in corr]
    with open(SAL / "tab_contrastes37.tex", "w", encoding="utf-8") as f:
        cabecera(f, "analisis/a02_red/nulo_lazos/tablas/v2_03_contrastes.csv y v2_03_correcciones.csv (nulo de lazos)")
        for bloque, ids in (("En la familia de 25", fam), ("Calculados y fuera de la familia", fuera)):
            f.write(r"\multicolumn{10}{l}{\textit{" + bloque + r"}}\\" + "\n")
            for i in ids:
                r = next(x for x in filas if x["id"] == i)
                et, nodo, ec = ETIQ[i]
                d = decimales(i)
                p = float(r["p"])
                ee = float(r["ee_p_lotes"]) if r["ee_p_lotes"] not in ("", "NA") else 0.0
                if int(r["n_mayor_igual"]) == 0 or int(r["n_menor_igual"]) == 0:
                    err = r"$\le$\," + num(float(r["cota95_p_si_cero"]), 5)
                else:
                    err = num(ee, 4)
                if i in corr:
                    c = corr[i]
                    if c["pasa_holm"] == "TRUE":
                        aj = "pasa"
                    elif i == "hom_region_sin_reg":
                        aj = "borde"
                    else:
                        aj = "no"
                    aj += " (" + num(float(c["p_holm"]), 3) + ")"
                else:
                    aj = "pasa" if p <= 0.05 / 37 else "no"
                o = float(r["observado"])
                do = 0 if (o == int(o) and i in ("alt_v", "alt_h", "solo_com_v", "solo_reg_v", "cercania", "c4_v", "c4_h")) else d
                f.write(" & ".join([et, nodo, ec, num(o, do), num(float(r["nulo_media"]), d),
                                    num(float(r["nulo_de"]), d if d else 0), num(float(r["z"]), 2), pval(p), err, aj]) + r" \\" + "\n")


# ---------------------------------------------------------------- 2. La cadena frente a la enumeración
def tabla_cadena():
    filas = leer(RES / "sensibilidad/k5_cadena_uniforme.csv")
    with open(SAL / "tab_cadena.tex", "w", encoding="utf-8") as f:
        cabecera(f, "resultados/sensibilidad/k5_cadena_uniforme.csv")
        for r, letra in zip(filas, "abc"):
            f.write(" & ".join([letra, f"{r['medios']} $\\times$ {r['nodos']}", r["celdas_prohibidas"], r["matrices"],
                                r["alcanzables_solo_2x2"], r["alcanzables_con_lazos"], r["no_visitadas"],
                                num(float(r["ji2"]), 1) + f" ({r['gl']})", num(float(r["p"]), 3),
                                num(float(r["aceptacion_2x2"]), 2), num(float(r["aceptacion_lazo"]), 2)]) + r" \\" + "\n")


# ---------------------------------------------------------------- 3. Escenarios de lectura, uno por uno
ESC = [
    ("escenario 0 base", "Base", "El protocolo tal como está"),
    ("escenario 1 arriba: solo cuentan unos con doble lectura sobre cuerpo", "1, arriba", "Solo cuentan los unos con dos lecturas sobre el cuerpo de la nota"),
    ("escenario 2 arriba: se retiran los unos adjudicados", "2, arriba", "Se retiran los unos que decidió el adjudicador"),
    ("escenario 3 arriba: se retiran los unos del archivo de Internet (solo lector de reglas)", "3, arriba", "Se retiran los unos leídos en la copia del archivo de Internet"),
    ("escenario 4 arriba: se retiran los unos de solo titular", "4, arriba", "Se retiran los unos leídos solo por el titular"),
    ("escenario 5 abajo: todo par pendiente con un voto de 1 pasa a 1", "5, abajo", "Todo desacuerdo sin código final con un voto de 1 pasa a 1"),
    ("escenario 6 abajo: además todo X pasa a 1", "6, abajo", "Además, todo X pasa a 1"),
    ("escenario 9 abajo: escenario 6 y además todo par de solo titular con el nombre detectado (A o B en M o X) pasa a 1", "9, abajo", "Escenario 6 y todo par de solo titular con el nombre detectado pasa a 1"),
    ("escenario 10 abajo: escenario 9 y además todo M pasa a 1", "10, abajo", "Escenario 9 y todo M pasa a 1"),
]


def tabla_escenarios():
    d = json.load(open(RES / "para_figuras/direccion_error.json", encoding="utf-8"))["escenarios_sin_nota"]
    k3 = {(r["mascara"], r["medida"]): r["valor"] for r in leer(RES / "sensibilidad/k3_cota_ceros_por_corte.csv")}
    with open(SAL / "tab_escenarios.tex", "w", encoding="utf-8") as f:
        cabecera(f, "resultados/para_figuras/direccion_error.json y resultados/sensibilidad/k3_cota_ceros_por_corte.csv")
        for clave, nombre, texto in ESC:
            f.write(f"{nombre} & {texto} & {d[clave]} \\\\\n")
        f.write(r"\midrule" + "\n")
        f.write(f"Cota & Toda celda sin observar es nota & {d['Cota inferior del protocolo (toda celda sin observar es nota)']} \\\\\n")
        f.write(f"Cota, corte & Además, los ceros por corte cuentan como sin observar & {k3[('base', 'cota_0_corte_sin_observar')]} \\\\\n")
        f.write(f"6 y cota & Escenario 6 y toda celda sin observar es nota & {k3[('base', 'escenario7_publicado')]} \\\\\n")
        f.write(f"10 y cota & Escenario 10 y toda celda sin observar es nota & {k3[('base', 'escenario10_mas_sin_observar')]} \\\\\n")
        f.write(f"10, cota y corte & Además, los ceros por corte cuentan como nota & {k3[('base', 'escenario10_mas_sin_observar_y_0_corte')]} \\\\\n")


# ---------------------------------------------------------------- 4. Embudo: destino de los desacuerdos
def tabla_embudo():
    k = {r["medida"]: r["valor"] for r in leer(RES / "sensibilidad/k8_embudo_lectura.csv")}
    celdas = [("1", "con nota"), ("0_leido", "cero leído"), ("0_corte", "cero por corte"), ("NA_pendiente", "sin decidir"),
              ("NA_sin_archivo", "sin archivo")]
    destinos = [("adjudicado", "Decididos por el adjudicador"), ("pendiente_adjudicacion", "Sin adjudicar"),
                ("pendiente_wayback", "Copia del archivo, sin código final"),
                ("wayback", "Con el código de la copia del archivo")]
    with open(SAL / "tab_embudo.tex", "w", encoding="utf-8") as f:
        cabecera(f, "resultados/sensibilidad/k8_embudo_lectura.csv")
        for d, nombre in destinos:
            fila = [nombre, num(k[f"desacuerdos_fuente_{d}"], 0)]
            for c, _ in celdas:
                fila.append(num(k.get(f"desacuerdos_{d}_en_celda_{c}", "0"), 0))
            f.write(" & ".join(fila) + r" \\" + "\n")


# ---------------------------------------------------------------- 5. Bondad de ajuste de la logística mixta (máscara de la red)
EST_M2 = [("sin_nota", "Sin nota", 1), ("seis_o_mas", "Seis medios o más", 1), ("coincidencia_hecho", "Coincidencia en el hecho", 2),
          ("cercania", "Cercanía (aristas)", 1), ("nodf_proy", "NODF total", 1), ("nodf", "NODF total, 418 víctimas", 1)]
MOD_M2 = [("M1", "$L_0$"), ("M2", "$L_\\sigma$"), ("M2c", "$L_{\\sigma c}$"), ("M4h", "$L_h$")]


def tabla_gof_m2():
    filas = [r for r in leer(MDM / "01_simetrica_bondad_ajuste.csv") if r["mascara"] == "simetrica"]
    g = {(r["modelo"], r["estadistico"]): r for r in filas}
    with open(SAL / "tab_gof_mixta.tex", "w", encoding="utf-8") as f:
        cabecera(f, "analisis/a03_modelos/modelos_dos_mascaras/tablas/01_simetrica_bondad_ajuste.csv")
        for e, nombre, d in EST_M2:
            obs = float(g[("M1", e)]["observado"])
            celdas = [nombre, num(obs, 3 if e == "coincidencia_hecho" else (0 if e in ("sin_nota", "seis_o_mas", "cercania") else 2))]
            for m, _ in MOD_M2:
                r = g[(m, e)]
                med, lo, hi = float(r["media_sim"]), float(r["q025"]), float(r["q975"])
                marca = "" if lo <= obs <= hi else "$^{\\dagger}$"
                if m == "M4h" and e == "coincidencia_hecho":
                    marca = "$^{*}$"
                celdas.append(f"{num(med, d)} ({num(lo, d)} a {num(hi, d)}){marca}")
            f.write(" & ".join(celdas) + r" \\" + "\n")


# ---------------------------------------------------------------- 6. Otros modelos ajustados (máscara de la base)
MOD_FAM = [("M0", "Una probabilidad"), ("M1", "Efecto del medio"), ("M2", "Medio y heterogeneidad entre víctimas"),
           ("M3", "Ídem, con covariables"), ("M4", "Ídem, con efecto del hecho"), ("M4h", "Ídem, por hechos"),
           ("M5", "Bloques estocásticos (2 por 4, ICL)"), ("M6p d1", "Espacio latente, $d=1$"),
           ("M6p d2", "Espacio latente, $d=2$"), ("ERGM E1", "ERGM, medio y covariables"),
           ("ERGM E2", "ERGM, con grado geométrico")]
EST_FAM = [("sin_nota", 0), ("seis_o_mas", 0), ("nodf_proy", 1), ("coincidencia_hecho", 2), ("suma_z2", 0)]
PRED = {"M0": "M0", "M1": "M1", "M2": "M2", "M3": "M3", "M4": "M4", "M4h": "M4h", "M5": "M5", "M6p d1": "M6p d1", "M6p d2": "M6p d2"}


def tabla_familia():
    g = {(r["modelo"], r["estadistico"]): r for r in leer(RES / "modelos/tabla_gof_larga.csv")}
    pr = {r["modelo"]: r for r in leer(RES / "modelos/tabla_prediccion.csv") if r["corte"] == "hechos completos"}
    with open(SAL / "tab_familia_modelos.tex", "w", encoding="utf-8") as f:
        cabecera(f, "resultados/modelos/tabla_gof_larga.csv y tabla_prediccion.csv (máscara de la base)")
        obs = ["Observado"] + [num(float(g[("M0", e)]["observado"]), d) for e, d in EST_FAM] + [""]
        f.write(" & ".join(obs) + r" \\ \midrule" + "\n")
        for m, nombre in MOD_FAM:
            celdas = [nombre]
            for e, d in EST_FAM:
                r = g[(m, e)]
                marca = ""
                if r["c"] == "TRUE":
                    marca = "$^{\\ddagger}$"
                elif float(r["p_dos_colas"]) <= 0.05:
                    marca = "$^{\\dagger}$"
                celdas.append(num(float(r["media_sim"]), d) + marca)
            celdas.append(num(float(pr[m]["AUC-ROC"]), 3) if m in pr else "")
            f.write(" & ".join(celdas) + r" \\" + "\n")


# ---------------------------------------------------------------- 7. Captura y recaptura: ficha de siete y 52 especificaciones
SIETE = [("Mt", "Efecto por medio ($M_t$)", "Perfil de verosimilitud"),
         ("M0", "Capturabilidad igual ($M_0$)", "Perfil de verosimilitud"),
         ("lcmcr", "Clases latentes bayesianas", "Credibilidad del 95\\,\\% (mediana a posteriori)"),
         ("chao", "Cota inferior de Chao", "Log-normal de Chao"),
         ("Mth Darroch", "Cuasisimetría de Darroch ($M_{th}$)", "Perfil de verosimilitud"),
         ("cobertura", "Cobertura de muestra", "Remuestreo de seudopoblación"),
         ("rasch_ht", "Rasch con efecto normal", "Delta log-normal, verosimilitud truncada")]
TRAT = {"i": "i", "ii": "ii", "iii": "iii", "reg_i": "19 listas, i", "reg_iii": "19 listas, iii"}


def tabla_captura():
    filas = leer(RES / "para_figuras/captura_estimadores.csv")
    assert len(filas) == 52
    with open(SAL / "tab_captura7.tex", "w", encoding="utf-8") as f:
        cabecera(f, "resultados/para_figuras/captura_estimadores.csv (tratamiento i)")
        for i, nombre, metodo in SIETE:
            r = next(x for x in filas if x["id"] == i and x["tratamiento"] == "i")
            f0, lo, hi, v = float(r["f0"]), float(r["lo"]), float(r["hi"]), float(r["verdad"])
            d = 0 if i == "lcmcr" else 1
            f.write(" & ".join([nombre, f"{num(f0, d)} ({num(lo, d)} a {num(hi, d)})", "sí" if lo <= v <= hi else "no", metodo]) + r" \\" + "\n")
    filas.sort(key=lambda r: float(r["error"]))
    with open(SAL / "tab_captura52.tex", "w", encoding="utf-8") as f:
        cabecera(f, "resultados/para_figuras/captura_estimadores.csv (las 52 filas, ordenadas por el error)")
        for r in filas:
            f0, lo, hi, v, e = (float(r[k]) for k in ("f0", "lo", "hi", "verdad", "error"))
            metodo = r["metodo"].replace("(= ", "(").replace(" y otros 1993", ", 1993")
            metodo = metodo.replace("Mth", "$M_{th}$").replace("Mt ", "$M_t$ ").replace("M0", "$M_0$").replace("Mh ", "$M_h$ ")
            if metodo.endswith("Mt"):
                metodo = metodo[:-2] + "$M_t$"
            f.write(" & ".join([metodo, TRAT[r["tratamiento"]], num(v, 0), f"{num(f0, 1)} ({num(lo, 1)} a {num(hi, 1)})", num(e, 1)]) + r" \\" + "\n")


# ---------------------------------------------------------------- 8. Masacres: dos series de razones de odds por año
def tabla_masacres():
    m11 = {r["anio"]: r for r in leer(REPO / "analisis/a05_masacres/masacres/tablas/m11_contraste_por_anio.csv")}
    p12 = {r["anio"]: r for r in leer(REPO / "analisis/a05_masacres/masacres_parte3/tablas/p12_por_anio.csv")}
    with open(SAL / "tab_masacres_anio.tex", "w", encoding="utf-8") as f:
        cabecera(f, "analisis/a05_masacres/masacres/tablas/m11_contraste_por_anio.csv y masacres_parte3/tablas/p12_por_anio.csv")
        for a in ("2022", "2023", "2024", "2025", "2026"):
            c1 = ""
            if a in m11:
                r = m11[a]
                c1 = f"{num(float(r['odds_ratio']), 2)} ({num(float(r['ic_lo']), 2)} a {num(float(r['ic_hi']), 2)})"
            r = p12[a]
            c2 = f"{num(float(r['odds_ratio']), 2)} ({num(float(r['ic_lo']), 2)} a {num(float(r['ic_hi']), 2)})"
            f.write(" & ".join([a, r["masacres"], r["medios_panel"], c1, c2]) + r" \\" + "\n")


# ---------------------------------------------------------------- 9. Modelo por hecho con detección imperfecta
def tabla_bayes():
    b = {(r["variante"], r["par"]): r for r in leer(RES / "modelos/bayes_hecho_resumen.csv")}
    prev = [("B1h", "$Se=1$ fija"), ("B2h", r"$\mathrm{Beta}(87,1)$"), ("B3h", r"$\mathrm{Beta}(1,1)$")]
    with open(SAL / "tab_bayes.tex", "w", encoding="utf-8") as f:
        cabecera(f, "resultados/modelos/bayes_hecho_resumen.csv (guion analisis/a03_modelos/modelos/05b_bayes_hecho.R)")
        for v, nombre in prev:
            se, sc, su = b[(v, "Se")], b[(v, "sin_cob")], b[(v, "su")]
            cse = "1" if v == "B1h" else f"{num(float(se['media']), 3)} ({num(float(se['q025']), 3)} a {num(float(se['q975']), 3)})"
            f.write(" & ".join([nombre, cse, f"{num(float(sc['media']), 1)} ({num(float(sc['q025']), 0)} a {num(float(sc['q975']), 0)})",
                                f"{num(float(su['media']), 2)} ({num(float(su['q025']), 2)} a {num(float(su['q975']), 2)})"]) + r" \\" + "\n")


# ---------------------------------------------------------------- 10. Cifra y guion
def tabla_cifra_guion():
    usadas = (REPO / "articulo/corto/macros_usadas.txt").read_text(encoding="utf-8").split()
    reg = {}
    for p in (REPO / "cifras/cifras.csv", RES / "cifras_generadas/cifras_sensibilidad.csv"):
        if not p.exists():
            continue
        for r in leer(p):
            reg[r["clave"]] = r
    elegidas = [("Víctimas de la lista", "nVic"), ("Víctimas sin nota localizada", "nSinNota"),
                ("Extremo inferior del intervalo de identificación", "nCotaInf"),
                ("Ídem, con los ceros por corte sin observar", "senCotaCorteSinObservar"),
                ("Escenarios de lectura, mínimo", "escAbajo"), ("Escenarios de lectura, máximo", "escArriba"),
                ("Envolvente con las celdas sin observar, mínimo", "senEscenarioMinimo"), ("Kappa binario", "kappaBin"),
                ("NODF total observado", "redNodfObs"), ("$z$ de la homofilia por hecho", "vdZHecho"),
                ("$z$ de la homofilia por región", "vdZRegion"), ("$z$ de la cercanía regional", "vdZCercania"),
                ("Razón de odds de la cercanía", "cifCercOR"), ("Ganancia predictiva de $L_\\sigma$ sobre $L_0$", "senGananciaMdos"),
                ("Ganancia de la cercanía", "senGananciaCerc"), ("Captura, menor estimación", "capMt"),
                ("Captura, mayor estimación", "capRasch"), ("Marco ampliado: sin nota", "exMarcoMixSin"),
                ("Escenario acumulado: sin nota", "mTodo"), ("Brecha PDET (puntos)", "pdetDif"),
                ("Masacres, razón de odds anual mínima", "anMasORMin"), ("Panel de cinco medios, mínimo (\\%)", "anPcincoMin")]
    with open(SAL / "tab_cifra_guion.tex", "w", encoding="utf-8") as f:
        cabecera(f, "cifras/cifras.csv y resultados/cifras_generadas/cifras_sensibilidad.csv")
        etapas = {"a01": "base y cifra", "a02": "red", "a03": "modelos", "a04": "captura", "a05": "masacres",
                  "a06": "años", "a07": "texto", "a09": "cifras", "a10": "sensibilidad"}
        for desc, k in elegidas:
            r = reg[k]
            carpeta = r["guion"].split("/")[1][:3] if r["guion"].startswith("analisis/") else ""
            f.write(f"{desc} & \\{k} & \\texttt{{{k}}} & {etapas.get(carpeta, 'cifras')} \\\\\n")
    (SAL / "n_macros_corto.tex").write_text(f"\\newcommand{{\\extMacrosCorto}}{{{len(usadas)}}}\n", encoding="utf-8")


# ---------------------------------------------------------------- 11. Cuentas del ejemplo del NODF y estabilidad de los bloques
def cuentas():
    filas = leer(RES / "para_figuras/juguete_matriz.csv")
    vic = sorted({int(r["victima"]) for r in filas})
    med = sorted({r["medio"] for r in filas})
    Y = {(int(r["victima"]), r["medio"]): int(r["valor"]) for r in filas}
    N = {**{("v", i): {j for j in med if Y[(i, j)]} for i in vic}, **{("m", j): {i for i in vic if Y[(i, j)]} for j in med}}

    def aportes(nodos):
        nodos = [a for a in nodos if len(N[a]) > 0]
        tot = 0.0
        for a, b in itertools.combinations(nodos, 2):
            ka, kb = len(N[a]), len(N[b])
            tot += 0.0 if ka == kb else len(N[a] & N[b]) / min(ka, kb)
        return tot, len(nodos) * (len(nodos) - 1) // 2

    sm, pm = aportes([("m", j) for j in med])
    sv, pv = aportes([("v", i) for i in vic])
    total = 100 * (sm + sv) / (pm + pv)
    ari = {r["nivel"]: r for r in leer(RES / "bloques/A_m5_ari.csv")}
    nb = {r["bloques_victimas_x_medios"]: r["replicas"] for r in leer(RES / "bloques/A_m5_numero_bloques.csv")}
    with open(SAL / "cifras_extendido.tex", "w", encoding="utf-8") as f:
        cabecera(f, "resultados/para_figuras/juguete_matriz.csv y resultados/bloques/A_m5_*.csv")
        f.write(f"\\newcommand{{\\extJugSumaMedios}}{{{num(sm, 2)}}}\n\\newcommand{{\\extJugParesMedios}}{{{pm}}}\n")
        f.write(f"\\newcommand{{\\extJugSumaVictimas}}{{{num(sv, 2)}}}\n\\newcommand{{\\extJugParesVictimas}}{{{pv}}}\n")
        f.write(f"\\newcommand{{\\extJugSumaTotal}}{{{num(sm + sv, 2)}}}\n\\newcommand{{\\extJugPares}}{{{pm + pv}}}\n")
        f.write(f"\\newcommand{{\\extJugNodfTotal}}{{{num(total, 2)}}}\n")
        f.write(f"\\newcommand{{\\extJugNodfMedios}}{{{num(100 * sm / pm, 2)}}}\n\\newcommand{{\\extJugNodfVictimas}}{{{num(100 * sv / pv, 2)}}}\n")
        f.write(f"\\newcommand{{\\extJugVictimasConNota}}{{{len([i for i in vic if N[('v', i)]])}}}\n")
        f.write(f"\\newcommand{{\\extAriVictimas}}{{{num(float(ari['victimas']['mediana']), 2)}}}\n")
        f.write(f"\\newcommand{{\\extAriMedios}}{{{num(float(ari['medios']['mediana']), 2)}}}\n")
        f.write(f"\\newcommand{{\\extAriReplicas}}{{{ari['victimas']['replicas']}}}\n")
        f.write(f"\\newcommand{{\\extBloquesDosPorCuatro}}{{{nb['2 x 4']}}}\n")
    return total


def main():
    tabla_contrastes()
    tabla_cadena()
    tabla_escenarios()
    tabla_embudo()
    tabla_gof_m2()
    tabla_familia()
    tabla_captura()
    tabla_masacres()
    tabla_bayes()
    tabla_cifra_guion()
    t = cuentas()
    print(f"Tablas escritas en {SAL}; NODF total del ejemplo {t:.2f}")


if __name__ == "__main__":
    main()
