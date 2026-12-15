# Tabla de cifras canónicas del núcleo. Las cifras de conteo se recalculan aquí desde la base (solo lectura de
# datos/base); las de Monte Carlo, de remuestreo y de modelos se leen de las salidas de los guiones de
# analisis/a01_base_y_cifra y analisis/a02_red que las producen (01 y 02 para el nulo, 03 para la cercanía, 06 para el flujo de lectura, 07 para la dirección del
# error), cada una con su guion, su semilla y su rango entre cadenas. Escribe cifras_canonicas.csv (clave, valor, unidad,
# denominador, guion, semilla, rango) y cifras_canonicas.tex (una macro por cifra; nombres solo con letras).
# Solo agregados. Uso: python -I -X utf8 08_cifras_canonicas.py
import json, re, pandas as pd, numpy as np
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "comun"))
from rutas import BASE, ANALISIS  # noqa: E402
B = str(BASE) + "/"; DIR_RE = str(ANALISIS / "a01_base_y_cifra") + "/"
M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
filas = []
def pon(clave, valor, unidad="", denominador="", guion="08_cifras_canonicas.py", semilla="", rango="", nota=""):
    assert re.fullmatch(r"[A-Za-z]+", clave), clave
    assert clave not in {f["clave"] for f in filas}, clave
    filas.append(dict(clave=clave, valor=valor, unidad=unidad, denominador=denominador, guion=guion, semilla=semilla, rango=rango, nota=nota))

# ---------------------------------------------------------------- base: víctimas, hechos, celdas
V = pd.read_csv(B + "victimas_v10.csv", dtype=str, keep_default_na=False); V = V[V.anio.isin(["2024", "2025"])].copy()
C = pd.read_csv(B + "celdas_v10.csv", dtype=str, keep_default_na=False)
C = C[(C.anio.isin(["2024", "2025"])) & (C.capa == "nacional") & (C.medio.isin(M11))].copy()
V["fecha"] = pd.to_datetime(V.fecha)
pon("victimas", len(V), "víctimas"); pon("lideres", int((V.rol == "Líder").sum()), "víctimas", "418")
pon("firmantes", int((V.rol == "Firmante").sum()), "víctimas", "418")
pon("victimasDosMilVeinticuatro", int((V.anio == "2024").sum()), "víctimas"); pon("victimasDosMilVeinticinco", int((V.anio == "2025").sum()), "víctimas")
nh = V.groupby("id_hecho").size()
pon("hechos", len(nh), "hechos"); pon("hechosUnaVictima", int((nh == 1).sum()), "hechos"); pon("hechosVariasVictimas", int((nh > 1).sum()), "hechos")
pon("victimasEnHechosColectivos", int(nh[nh > 1].sum()), "víctimas")
pon("paresVictimasMismoHecho", int((nh * (nh - 1) / 2).sum()), "pares de víctimas", nota="pares de víctimas que comparten hecho")
pon("medios", len(M11), "medios"); pon("celdas", len(C), "celdas", "418 x 11")
cc = C.codigo_celda.value_counts()
pon("celdasNota", int(cc["1"]), "celdas (aristas)", "4 598", nota="celdas con nota; no son notas")
pon("ceroLeido", int(cc["0_leido"]), "celdas"); pon("ceroSinCandidata", int(cc["0_sin_candidatas"]), "celdas"); pon("ceroPorCorte", int(cc["0_corte"]), "celdas")
pon("ceros", int(cc["0_leido"] + cc["0_sin_candidatas"] + cc["0_corte"]), "celdas")
pon("sinArchivo", int(cc["NA_sin_archivo"]), "celdas"); pon("sinResolver", int(cc["NA_pendiente"]), "celdas")
pon("sinObservar", int(cc["NA_sin_archivo"] + cc["NA_pendiente"]), "celdas", "4 598")
obs = int(len(C) - cc["NA_sin_archivo"] - cc["NA_pendiente"]); pon("celdasObservadas", obs, "celdas")
pon("densidad", round(cc["1"] / obs, 4), "proporción", "celdas observadas")
C["uno"] = C.codigo_celda == "1"; C["na"] = C.codigo_celda.str.startswith("NA")
g = C.groupby("id_victima").uno.sum(); na = C.groupby("id_victima").na.sum()
pon("gradoMedio", round(g.mean(), 2), "medios por víctima", "418"); pon("gradoDesviacion", round(g.std(ddof=1), 2), "medios por víctima")
sin = g == 0
pon("sinNota", int(sin.sum()), "víctimas", "418", nota="víctimas de la lista sin nota localizada (bajo el protocolo)")
pon("sinNotaPct", round(100 * sin.mean(), 1), "%", "418")
pon("sinNotaConSinObservar", int((sin & (na > 0)).sum()), "víctimas")
cota = int((sin & (na == 0)).sum()); pon("cotaInferior", cota, "víctimas", "418"); pon("cotaInferiorPct", round(100 * cota / len(V), 1), "%", "418")
pon("conNota", int((~sin).sum()), "víctimas")
pon("gradoUno", int((g == 1).sum()), "víctimas"); pon("gradoDosACinco", int(((g >= 2) & (g <= 5)).sum()), "víctimas"); pon("gradoSeisOMas", int((g >= 6).sum()), "víctimas")
an = V.set_index("id_victima").anio
for a, nom in (("2024", "DosMilVeinticuatro"), ("2025", "DosMilVeinticinco")):
    s = an[an == a].index
    pon("sinNota" + nom, int(sin[s].sum()), "víctimas", str(len(s))); pon("sinNotaPct" + nom, round(100 * sin[s].mean(), 1), "%", str(len(s)))
    pon("celdasNota" + nom, int(C[C.anio == a].uno.sum()), "celdas")
# celdas que deciden la cota (pivote): sin observar en víctimas sin nota
piv = C[C.na & C.id_victima.isin(sin[sin].index)]
pon("celdasPivote", len(piv), "celdas"); pon("celdasPivoteHeraldo", int((piv.medio == "heraldo").sum()), "celdas")
pon("celdasPivoteHeraldoDosMilVeinticuatro", int(((piv.medio == "heraldo") & (piv.anio == "2024")).sum()), "celdas")
pon("celdasPivoteHeraldoDosMilVeinticinco", int(((piv.medio == "heraldo") & (piv.anio == "2025")).sum()), "celdas")
pon("celdasPivoteOtros", int((piv.medio != "heraldo").sum()), "celdas")
pon("victimasPivoteHeraldo", int(piv[piv.medio == "heraldo"].id_victima.nunique()), "víctimas")
pon("heraldoSinObservar", int(C[(C.medio == "heraldo")].na.sum()), "celdas")
# sin las celdas de El Heraldo de 2024
C2 = C[~((C.medio == "heraldo") & (C.anio == "2024"))]
g2 = C2.groupby("id_victima").uno.sum(); na2 = C2.groupby("id_victima").na.sum()
pon("sinNotaSinHeraldoDosMilVeinticuatro", int((g2 == 0).sum()), "víctimas"); pon("cotaSinHeraldoDosMilVeinticuatro", int(((g2 == 0) & (na2 == 0)).sum()), "víctimas")
# El Heraldo 2024 antes del 6 de septiembre
vh = V[(V.anio == "2024") & (V.fecha < "2024-09-06")].id_victima
hz = C[(C.medio == "heraldo") & C.id_victima.isin(vh)]
pon("heraldoAntesVictimas", len(hz), "víctimas"); pon("heraldoAntesNota", int(hz.uno.sum()), "celdas"); pon("heraldoAntesCero", int(hz.codigo_celda.str.startswith("0").sum()), "celdas")
pon("heraldoAntesSinObservar", int(hz.na.sum()), "celdas")
pon("heraldoAntesNotaCaribe", int(hz[hz.uno].id_victima.isin(V[V.region == "Caribe"].id_victima).sum()), "celdas")
# máscara simétrica
Cs = C.copy(); Cs.loc[(Cs.medio == "heraldo") & Cs.id_victima.isin(vh), ["uno", "na"]] = [False, True]
pon("simetricaCeldasNota", int(Cs.uno.sum()), "celdas", nota="máscara simétrica de El Heraldo"); pon("simetricaSinObservar", int(Cs.na.sum()), "celdas")
pon("simetricaDensidad", round(Cs.uno.sum() / (~Cs.na).sum(), 4), "proporción")
# captura: cota de Chao con el factor (t - 1)/t, con los once medios y sin El Heraldo (control de la revisión metodológica, menor 16)
def chao(gr, t):
    f1, f2 = int((gr == 1).sum()), int((gr == 2).sum()); return f1, f2, (t - 1) / t * f1 ** 2 / (2 * f2)
f1, f2, ch = chao(g, 11); pon("chaoFuno", f1, "víctimas"); pon("chaoFdos", f2, "víctimas"); pon("chaoOnce", round(ch, 1), "víctimas", nota="verdad 64")
g10 = C[C.medio != "heraldo"].groupby("id_victima").uno.sum(); f1b, f2b, chb = chao(g10, 10)
pon("chaoDiezSinHeraldo", round(chb, 1), "víctimas", nota="control sin El Heraldo"); pon("sinNotaDiezSinHeraldo", int((g10 == 0).sum()), "víctimas", "418", nota="verdad del control")
# coincidencia dentro del hecho (pedida por la revisión metodológica): pares de víctimas del mismo hecho; tres medidas
Ym = C.pivot(index="id_victima", columns="medio", values="codigo_celda")
hv = V.set_index("id_victima").id_hecho
pares = [(a, b) for h, grp in hv.groupby(hv) for i, a in enumerate(grp.index) for b in grp.index[i + 1:]]
fila_igual = celda_acuerdo = celdas_comunes = acuerdo_pos = union_pos = 0
for a, b in pares:
    ra, rb = Ym.loc[a], Ym.loc[b]; ok = ~ra.str.startswith("NA") & ~rb.str.startswith("NA")
    ya, yb = (ra[ok] == "1"), (rb[ok] == "1")
    fila_igual += int((ya == yb).all()); celda_acuerdo += int((ya == yb).sum()); celdas_comunes += int(ok.sum())
    acuerdo_pos += int((ya & yb).sum()); union_pos += int((ya | yb).sum())
pon("coincidenciaPares", len(pares), "pares de víctimas del mismo hecho")
pon("coincidenciaFilaIgual", fila_igual, "pares", str(len(pares)), nota="fila idéntica en las celdas observadas por las dos (definición de s2_funciones.R, línea 110)")
pon("coincidenciaCeldaACelda", round(celda_acuerdo / celdas_comunes, 3), "proporción", "celdas observadas por las dos víctimas")
pon("coincidenciaPositiva", round(acuerdo_pos / union_pos, 3), "proporción", "celdas con nota en alguna de las dos (Jaccard)")
dens = cc["1"] / obs
pon("coincidenciaCeldaEsperadaBernoulli", round(dens ** 2 + (1 - dens) ** 2, 4), "proporción", nota="esperanza celda a celda bajo M0; la fila idéntica tiene esperanza de su potencia en 11")
pon("coincidenciaFilaEsperadaBernoulli", round((dens ** 2 + (1 - dens) ** 2) ** 11, 4), "proporción")
# ---------------------------------------------------------------- flujo de lectura (06)
f6 = json.load(open(DIR_RE + "tablas/06_flujo_lectura.json", encoding="utf-8")); G6 = "06_flujo_lectura.py"
for k, c in [("pares_candidatos", "paresCandidatos"), ("notas_distintas", "notasCandidatas"), ("con_texto", "paresConTexto"), ("leidos", "paresLeidos"),
             ("leidos_por_B", "paresLectorB"), ("desacuerdos_A_B_4_codigos", "desacuerdos"), ("desacuerdos_con_adjudicacion_registrada", "adjudicadosConCodigoFinal"),
             ("todos_adj_gana_no_vacio", "adjudicadorEligio"), ("todos_codigo_adjudicado_no_vacio", "paresConCodigoAdjudicado"),
             ("leidos_sin_codigo_final", "leidosSinCodigoFinal"), ("pares_final_1", "paresCodigoUno"), ("celdas_nota_con_un_solo_par1", "celdasNotaUnSoloPar")]:
    pon(c, f6[k], "pares" if "par" in c.lower() or c in ("desacuerdos", "leidosSinCodigoFinal", "adjudicadorEligio") else "", guion=G6)
pon("paresSinLeer", f6["pares_candidatos"] - f6["leidos"], "pares", guion=G6)
pon("paresConTextoSinLeer", f6["con_texto"] - f6["leidos"], "pares", guion=G6, nota="explica 17 546 frente a 17 539")
pon("paresSoloLectorA", f6["leidos"] - f6["leidos_por_B"], "pares", guion=G6)
pon("kappaBinario", round(f6["kappa_binario"]["kappa"], 3), "", "4 286 pares con A y B", G6); pon("acuerdoBinario", round(f6["kappa_binario"]["po"], 3), "", "4 286", G6)
pon("acuerdoAzarBinario", round(f6["kappa_binario"]["pe"], 3), "", "4 286", G6); pon("kappaCuatroCodigos", round(f6["kappa_4_codigos"]["kappa"], 3), "", "4 286", G6)
pon("acuerdoCuatroCodigos", round(f6["kappa_4_codigos"]["po"], 3), "", "4 286", G6); pon("desacuerdosBinarios", f6["kappa_binario"]["desacuerdos_binarios"], "pares", "4 286", G6)
k6 = json.load(open(DIR_RE + "tablas/06b_kappa.json", encoding="utf-8")); G6b = "06b_kappa.py"
pon("kappaBinarioInf", k6["kappa_binario_ic95_hechos"][0], "", "2 000 réplicas por hechos", G6b, "20261217")
pon("kappaBinarioSup", k6["kappa_binario_ic95_hechos"][1], "", "2 000 réplicas por hechos", G6b, "20261217")
pon("kappaCuatroInf", k6["kappa_4_ic95_hechos"][0], "", "2 000 réplicas por hechos", G6b, "20261217")
pon("kappaCuatroSup", k6["kappa_4_ic95_hechos"][1], "", "2 000 réplicas por hechos", G6b, "20261217")
pon("kappaHechos", k6["hechos"], "hechos", guion=G6b); pon("kappaVictimas", k6["victimas"], "víctimas", guion=G6b)
pon("adjudicadorEligioAEnDesacuerdos", f6["desacuerdos_adjudicador_eligio_A"], "pares", "390", G6, nota="235 si se cuentan los 6 pares adjudicados fuera de los desacuerdos")
pon("adjudicadorEligioBEnDesacuerdos", f6["desacuerdos_adjudicador_eligio_B"], "pares", "390", G6, nota="116 con los 6 de fuera")
pon("adjudicadorOtroEnDesacuerdos", f6["desacuerdos_adjudicador_eligio_otro"], "pares", "390", G6)
# ---------------------------------------------------------------- brecha PDET (09)
f9 = json.load(open(DIR_RE + "tablas/09_brechas_error_diferencial.json", encoding="utf-8")); G9 = "09_brechas_error_diferencial.py"
pon("pdetSinNota", f9["PDET"]["1"]["sin_nota"], "víctimas", "219", G9); pon("noPdetSinNota", f9["PDET"]["0"]["sin_nota"], "víctimas", "199", G9)
pon("pdetBrecha", f9["PDET"]["brecha_puntos"], "puntos", "", G9)
pon("pdetBrechaInfMunicipios", f9["PDET"]["brecha_ic95_municipios"][0], "puntos", "5 000 réplicas por 207 municipios", G9, "20261216",
    "1,6 con otra semilla (B_territorio, 20261211); 0,6 con 1 000 réplicas")
pon("pdetBrechaSupMunicipios", f9["PDET"]["brecha_ic95_municipios"][1], "puntos", "5 000 réplicas por 207 municipios", G9, "20261216", "16,8 con otra semilla")
pon("pdetFraccionQueBorra", f9["PDET"]["borra_falsos_negativos_en_1"]["fraccion_de_las_cubiertas"], "proporción", "víctimas PDET con cobertura verdadera", G9)
# ---------------------------------------------------------------- dirección del error (07)
f7 = json.load(open(DIR_RE + "tablas/07_direccion_error.json", encoding="utf-8")); G7 = "07_direccion_error.py"
fr = f7["fragilidad_de_las_354"]
pon("conNotaUnaNota", fr["una_sola_nota"], "víctimas", "354", G7); pon("conNotaUnMedio", fr["un_solo_medio"], "víctimas", "354", G7)
pon("conNotaSinDobleLectura", fr["ningun_1_con_doble_lectura_sobre_cuerpo (adjudicado, solo reglas o solo titular)"], "víctimas", "354", G7)
e = f7["escenarios_sin_nota"]
pon("escenarioArribaMax", max(e["escenario 1 arriba: solo cuentan unos con doble lectura sobre cuerpo"], e["escenario 2 arriba: se retiran los unos adjudicados"]), "víctimas", "418", G7)
pon("escenarioAbajoX", e["escenario 6 abajo: además todo X pasa a 1"], "víctimas", "418", G7); pon("escenarioAbajoMin", e["escenario 10 abajo: escenario 9 y además todo M pasa a 1"], "víctimas", "418", G7)
pon("escenarioAbajoConSinObservar", e["escenario 7 abajo: escenario 6 y además toda celda sin observar es nota (cota inferior ampliada)"], "víctimas", "418", G7)
# escenario externo, NO es la base: ceros falsos medidos en la revisión de ceros (censo de cuerpos ya descargados), que no se pasaron a la base
G3 = "revision_de_ceros (censo de cuerpos, f9_censo.csv); no está en la base"
cen = pd.read_csv(DIR_RE + "revision_de_ceros/f9_censo.csv").iloc[0]
pon("escenarioCensoCerosFalsos", int(cen.celdas_que_cambian), "celdas", "3 268 ceros", G3, "20261213", nota="ESCENARIO, no cifra de la base")
pon("escenarioCensoSinNota", int(cen.sin_nota_resultante), "víctimas", "418", G3, "20261213", "61 también con la búsqueda generosa (0 de 264, sup. 1,7 %)",
    nota="ESCENARIO, no cifra de la base; la cifra de la base es sinNota = 64")
# ---------------------------------------------------------------- red: familia de contrastes (01 y 02)
nombre_mac = {"nodf_v": "NodfVictima", "nodf_col_v": "NodfEntreVictimas", "nodf_fil_v": "NodfEntreMedios", "asort_v": "AsortVictima", "c4_v": "CiclosVictima",
              "alt_v": "SoloAltVictima", "jac_v": "JaccardCapas", "pares_v": "ZdosVictima", "nodf_h": "NodfHecho", "asort_h": "AsortHecho", "c4_h": "CiclosHecho",
              "alt_h": "SoloAltHecho", "pares_h": "ZdosHecho", "pares_anio_v1": "ZdosVictimaVeinticuatro", "pares_anio_v2": "ZdosVictimaVeinticinco",
              "pares_anio_h1": "ZdosHechoVeinticuatro", "pares_anio_h2": "ZdosHechoVeinticinco", "hom_hecho": "HomHecho", "hom_region": "HomRegion",
              "hom_rol": "HomRol", "hom_sector": "HomSector", "hom_region_sin_reg": "HomRegionSinReg", "hom_region_una": "HomRegionUna",
              "modularidad": "Modularidad", "cercania": "Cercania", "modularidad_semilla1": "ModularidadSemillaUno", "nac_dist": "DistNacionales",
              "g2_v": "GdosVictima", "g2_h": "GdosHecho", "g2_v1": "GdosVictimaVeinticuatro", "g2_v2": "GdosVictimaVeinticinco", "g2_h1": "GdosHechoVeinticuatro",
              "g2_h2": "GdosHechoVeinticinco", "z25_v": "ZdosCincoVictima", "z25_h": "ZdosCincoHecho", "solo_com_v": "SoloComVictima", "solo_reg_v": "SoloRegVictima"}
for msc, pre in (("simetrica", "red"), ("actual", "redActual")):
    f = DIR_RE + f"tablas/familia_{msc}_contrastes.csv"
    T = pd.read_csv(f); R = pd.read_csv(DIR_RE + f"tablas/familia_{msc}_correcciones.csv"); Gl = pd.read_csv(DIR_RE + f"tablas/familia_{msc}_global.csv")
    G = "01_nulo_familia.R y 02_familia_tabla.R"; sem = "20261211 + %s 1000 k, k = 1 a 4" % ("100000 +" if msc == "actual" else "")
    for _, r in T.iterrows():
        m = pre + nombre_mac[r.id]; rg = f"p entre cadenas {r.p_min_cadenas:.4f} a {r.p_max_cadenas:.4f}"
        pon(m + "Obs", float(r.observado), "", "", G, sem); pon(m + "Nulo", float(r.nulo_media), "", f"{int(r.B)} redes", G, sem)
        pon(m + "Z", round(float(r.z), 2), "", "", G, sem); pon(m + "P", float(r.p), "", f"{int(r.B)} redes", G, sem, rg)
    for fam in ("Fam24", "Fam25", "Fam25G"):
        Rf = R[R.familia == fam]; gl = Gl[Gl.familia == fam].iloc[0]; fl = {"Fam24": "Veinticuatro", "Fam25": "Veinticinco", "Fam25G": "VeinticincoG"}[fam]
        pon(pre + "Familia" + fl + "Bonferroni", int(Rf.pasa_bonferroni.sum()), "contrastes", str(len(Rf)), G, sem)
        pon(pre + "Familia" + fl + "Holm", int(Rf.pasa_holm.sum()), "contrastes", str(len(Rf)), G, sem)
        pon(pre + "Familia" + fl + "WestfallYoung", int(Rf.pasa_wy.sum()), "contrastes", str(len(Rf)), G, sem)
        pon(pre + "Familia" + fl + "BajoCincoPorCiento", int(gl.rechazos_05), "contrastes", str(len(Rf)), G, sem)
        pon(pre + "Familia" + fl + "PGlobal", float(gl.p_global_rechazos), "", "", G, sem, nota="número de p bajo 0,05 frente a su distribución nula conjunta")
# ---------------------------------------------------------------- cercanía (03)
f3u = DIR_RE + "tablas/03_cercania_unidad.csv"
U = pd.read_csv(f3u); M = pd.read_csv(DIR_RE + "tablas/03_cercania_modelos.csv")
for msc, pre in (("simetrica", "cerc"), ("actual", "cercActual")):
    u = U[U.mascara == msc].iloc[0]
    pon(pre + "Aristas", int(u.aristas_total), "aristas", guion="03_cercania.R"); pon(pre + "AristasSuRegion", int(u.aristas_en_su_region), "aristas", str(int(u.aristas_total)), "03_cercania.R")
    pon(pre + "PctAristas", round(100 * u.pct_aristas_en_su_region, 1), "%", "aristas", "03_cercania.R")
    Tf = pd.read_csv(DIR_RE + f"tablas/familia_{msc}_contrastes.csv"); cn = Tf[Tf.id == "cercania"].iloc[0]
    pon(pre + "PctAristasNulo", round(100 * cn.nulo_media / u.aristas_total, 1), "%", "aristas; media de 20 000 redes", "01 y 02", "ver red*")
    pon(pre + "Victimas", int(u.victimas_con_nota_en_alguno), "víctimas", guion="03_cercania.R")
    pon(pre + "VictimasSuRegion", int(u.victimas_con_nota_de_su_regional), "víctimas", str(int(u.victimas_con_nota_en_alguno)), "03_cercania.R")
    pon(pre + "PctVictimas", round(100 * u.pct_victimas_con_nota_de_su_regional, 1), "%", "víctimas", "03_cercania.R")
    mp = M[(M.mascara == msc) & (M.especificacion == "principal: región, efectos de medio")].iloc[0]
    pon(pre + "OR", round(mp.OR, 2), "razón de odds", f"{int(mp.victimas_informativas)} víctimas, {int(mp.celdas)} celdas", "03_cercania.R", "20261212")
    pon(pre + "ORinfWald", round(mp.li_wald, 2), "", "", "03_cercania.R"); pon(pre + "ORsupWald", round(mp.ls_wald, 2), "", "", "03_cercania.R")
    pon(pre + "ORinfHechos", round(mp.li_boot_hechos, 2), "", "1 000 réplicas por hechos", "03_cercania.R", "20261212")
    pon(pre + "ORsupHechos", round(mp.ls_boot_hechos, 2), "", "1 000 réplicas por hechos", "03_cercania.R", "20261212")
# ---------------------------------------------------------------- salida
D = pd.DataFrame(filas); D.to_csv(DIR_RE + "cifras_canonicas.csv", index=False, encoding="utf-8")
def tex(v):
    if isinstance(v, (int, np.integer)) or (isinstance(v, float) and float(v).is_integer() and abs(v) >= 1):
        s = f"{int(round(v)):,}".replace(",", "\\,"); return s.replace("-", "$-$")
    v = float(v); s = f"{v:.4f}".rstrip("0").rstrip(".")   # hasta cuatro decimales, sin ceros a la derecha
    return s.replace(".", "{,}").replace("-", "$-$")
with open(DIR_RE + "cifras_canonicas.tex", "w", encoding="utf-8") as fh:
    fh.write("% Cifras canónicas del núcleo, generadas por 08_cifras_canonicas.py. No editar a mano.\n")
    for r in filas: fh.write("\\newcommand{\\cif%s}{%s}%% %s %s\n" % (r["clave"][0].upper() + r["clave"][1:], tex(r["valor"]), r["unidad"], r["guion"]))
print(len(filas), "cifras"); print(D[["clave", "valor", "denominador"]].head(80).to_string())
