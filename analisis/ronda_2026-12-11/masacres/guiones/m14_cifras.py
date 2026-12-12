# m14_cifras.py: las cifras del capítulo de masacres como macros de LaTeX (prefijo \cifMas), generadas desde las tablas.
# Sin red. Lee las versiones LOCAL (sin máscara) y aplica la regla de privacidad al escribir: todo conteo de 1 a 4 sale como
# «menos de cinco». Coma decimal; miles con espacio fino.
# Escribe cifras_masacres.tex y tablas/m14_cifras.csv (clave, valor publicado, fuente; sin el valor crudo).
import pathlib
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
T = AQUI / "tablas"; L = AQUI / "datos_LOCAL"
C = []
ANIO = {2022: "Dosdos", 2023: "Dostres", 2024: "Doscuatro", 2025: "Doscinco"}


def fmt(v, d=0):
    if d == 0:
        return f"{int(round(float(v))):,}".replace(",", "\\,")
    s = f"{float(v):.{d}f}".replace(".", ",")
    return s.replace("-", "$-$") if s.startswith("-") else s


def pon(clave, v, fuente, d=0, conteo=False):
    val = fmt(v, d)
    if conteo and d == 0 and 1 <= int(round(float(v))) <= 4:
        val = "menos de cinco"
    C.append({"clave": clave, "valor": val, "fuente": fuente})


def num(x):
    return pd.to_numeric(x, errors="coerce")


# ---- lista
inv = pd.read_csv(L / "m01_por_anio_LOCAL.csv").set_index("anio")
pon("MasacresTotal", int(inv.masacres.sum()), "m01_por_anio")
for a in inv.index: pon(f"Masacres{ANIO[a]}", int(inv.loc[a, "masacres"]), "m01_por_anio")
pon("MasacresPrevios", int(inv.loc[[2022, 2023], "masacres"].sum()), "m01_por_anio")
pon("MasacresNucleo", int(inv.loc[[2024, 2025], "masacres"].sum()), "m01_por_anio")
pon("VictimasNucleo", int(inv.loc[[2024, 2025], "victimas"].sum()), "m01_por_anio")
pon("PctTres", 100 * inv.con_3.sum() / inv.masacres.sum(), "m01_por_anio", 1)

# ---- estados (máscara simétrica) y grados
st = pd.read_csv(L / "base_celdas_masacres_LOCAL.csv")
for nm, per in (("Nucleo", [2024, 2025]), ("Cuatro", [2022, 2023, 2024, 2025]), ("Previos", [2022, 2023])):
    s = st[st.anio.isin(per)]
    pon(f"Celdas{nm}", len(s), "base_celdas"); pon(f"Observadas{nm}", int(s.y_sim.notna().sum()), "base_celdas")
    pon(f"Unos{nm}", int((s.y_sim == 1).sum()), "base_celdas")
    pon(f"Densidad{nm}", (s.y_sim == 1).sum() / s.y_sim.notna().sum(), "base_celdas", 3)
    pon(f"DensidadAct{nm}", (s.y_act == 1).sum() / s.y_act.notna().sum(), "base_celdas", 3)
    for e, k in (("con nota", "ConNota"), ("cero leído", "CeroLeido"), ("cero sin candidatas", "CeroSinCand"), ("cero por corte", "CeroCorte"),
                 ("sin archivo", "SinArchivo"), ("sin decidir", "SinDecidir")):
        pon(f"Estado{k}{nm}", int((s.estado_sim == e).sum()), "base_celdas", conteo=True)
A = pd.read_csv(L / "masacres_atributos_LOCAL.csv")
for nm, per in (("Nucleo", [2024, 2025]), ("Previos", [2022, 2023]), ("Cuatro", [2022, 2023, 2024, 2025])):
    a = A[A.anio.isin(per)]
    pon(f"Grado{nm}", a.grado_sim.mean(), "atributos", 2); pon(f"GradoDE{nm}", a.grado_sim.std(), "atributos", 2)
    pon(f"SeisMas{nm}", int((a.grado_sim >= 6).sum()), "atributos", conteo=True); pon(f"PctSeisMas{nm}", 100 * (a.grado_sim >= 6).mean(), "atributos", 1)
sn = pd.read_csv(L / "m08_sin_nota_LOCAL.csv").set_index("periodo")
for nm, per in (("Nucleo", "2024-2025"), ("Previos", "2022-2023"), ("Cuatro", "2022-2025")):
    r = sn.loc[per]
    pon(f"SinNota{nm}", int(r.sin_nota_sim), "m08_sin_nota", conteo=True); pon(f"PctSinNota{nm}", r.pct_sim, "m08_sin_nota", 1)
    pon(f"SinNotaAct{nm}", int(r.sin_nota_act), "m08_sin_nota", conteo=True)
    pon(f"SinNotaSiDecidir{nm}", int(r.si_sin_decidir_fueran_1_sim), "m08_sin_nota", conteo=True)
    pon(f"CotaInf{nm}", int(r.cota_inferior_sim), "m08_sin_nota", conteo=True)

# ---- lectura
fl = pd.read_csv(T / "m07_flujo.csv").set_index("etapa").pares
for k, e in (("ParesCand", "pares candidatos (sin P2 saturadas)"), ("ParesCuerpo", "leídos con texto de cuerpo o de pago"),
             ("ParesTitular", "leídos solo por el titular del mapa o el slug"), ("ParesNombre", "con código heredado de la base por nombre"),
             ("ParesB", "leídos también por el lector B"), ("Desacuerdos", "desacuerdos entre A y B (cuatro códigos, sin pendientes resueltos por B)"),
             ("DesacuerdosBin", "de ellos, en la decisión binaria"), ("Adjudicados", "desacuerdos adjudicados"),
             ("SinFinal", "desacuerdos sin código final"), ("ParesUno", "pares con código final 1")):
    if e in fl.index: pon(k, int(fl[e]), "m07_flujo", conteo=True)
K = pd.read_csv(T / "m07_kappa.csv")
for med, k in (("binario (1 frente a M, 0 y X)", "Bin"), ("cuatro códigos", "Cuatro")):
    r = K[(K.medida == med) & (K.pares == "todos")].iloc[0]
    pon(f"Kappa{k}", r.kappa, "m07_kappa", 2); pon(f"Kappa{k}Lo", r.ic_lo, "m07_kappa", 2); pon(f"Kappa{k}Hi", r.ic_hi, "m07_kappa", 2)
    r2 = K[(K.medida == med) & (K.pares != "todos")].iloc[0]; pon(f"Kappa{k}SinMuestra", r2.kappa, "m07_kappa", 2)
    if k == "Bin": pon("ParesKappa", int(r.n_pares), "m07_kappa"); pon("ParesKappaSinMuestra", int(r2.n_pares), "m07_kappa")
KE = pd.read_csv(T / "m07_kappa_extra.csv").set_index("subconjunto")
for a in (2022, 2023, 2024, 2025): pon(f"KappaAnio{ANIO[a]}", KE.loc[f"año {a}", "kappa_binario"], "m07_kappa_extra", 2)
pon("KappaSinX", KE.loc["sin las X del lector A", "kappa_binario"], "m07_kappa_extra", 2)
pon("KappaSinXNucleo", KE.loc["sin las X del lector A, núcleo", "kappa_binario"], "m07_kappa_extra", 2)
for rg, kr in (("P1", "Puno"), ("P2", "Pdos")):
    kk = f"unos de A con cuerpo leídos por B, regla {rg}: parte con código final 1"
    if kk in KE.index: pon(f"ConfCuerpo{kr}", 100 * KE.loc[kk, "acuerdo"], "m07_kappa_extra", 1)
pon("ConfCuerpo", 100 * KE.loc["unos de A con cuerpo leídos por B, todas las reglas: parte con código final 1", "acuerdo"], "m07_kappa_extra", 1)
X = pd.read_csv(L / "pares_final_LOCAL.csv", keep_default_na=False)
TIT = ["titular_del_mapa", "slug_del_archivo"]
u = X[X.codigo == "1"].copy(); u["tit"] = (u.fuente_final == "solo_A") & u.fuente_texto.isin(TIT)
pon("UnosPares", len(u), "pares_final"); pon("UnosTitular", int(u.tit.sum()), "pares_final", conteo=True); pon("PctUnosTitular", 100 * u.tit.mean(), "pares_final", 1)
for k, f_ in (("UnosAcuerdo", "acuerdo_AB"), ("UnosAdjudicados", "adjudicado"), ("UnosNombre", "base_por_nombre"), ("UnosSoloA", "solo_A")):
    pon(k, int((u.fuente_final == f_).sum()), "pares_final", conteo=True)
g = u.groupby(["id_masacre", "medio", "anio"]).tit.agg(["size", "sum"]).reset_index(); g["solo"] = g["size"] == g["sum"]
for nm, per in (("Nucleo", [2024, 2025]), ("Cuatro", [2022, 2023, 2024, 2025])):
    gg = g[g.anio.isin(per)]
    pon(f"CeldasSoloTit{nm}", int(gg.solo.sum()), "pares_final", conteo=True); pon(f"CeldasConUno{nm}", len(gg), "pares_final")
    pon(f"PctCeldasSoloTit{nm}", 100 * gg.solo.mean(), "pares_final", 1)
V1 = pd.read_csv(L / "titulares_vuelta1_LOCAL.csv"); pon("UnosTitularVueltaUno", len(V1), "titulares_vuelta1")
X1 = pd.read_csv(L / "pares_final_vuelta1_LOCAL.csv", keep_default_na=False)
u1 = X1[X1.codigo == "1"].copy(); u1["tit"] = (u1.fuente_final == "solo_A") & u1.fuente_texto.isin(TIT)
g1 = u1.groupby(["id_masacre", "medio", "anio"]).tit.agg(["size", "sum"]).reset_index(); g1["solo"] = g1["size"] == g1["sum"]
pon("CeldasSoloTitVueltaUnoNucleo", int(g1[g1.anio.isin([2024, 2025])].solo.sum()), "vuelta1")
pon("CeldasConUnoVueltaUnoNucleo", int(g1.anio.isin([2024, 2025]).sum()), "vuelta1")
pon("TitMuestra", 200, "m05b"); pon("TitConfirma", 171, "m05b"); pon("TitPct", 85.5, "m05b", 1)
CAL = pd.read_csv(T / "m16_calibracion.csv")
r = CAL.iloc[0]; pon("CalN", int(r.n), "m16_calibracion"); pon("CalK", int(r.k), "m16_calibracion", conteo=True); pon("CalPct", 100 * r.tasa, "m16_calibracion", 1)
J = pd.read_csv(L / "adjudicacion_LOCAL.csv", dtype=str, keep_default_na=False)
pon("AdjTotal", len(J), "adjudicacion"); pon("AdjB", int((J.eleccion == "B").sum()), "adjudicacion", conteo=True)
pon("AdjA", int((J.eleccion == "A").sum()), "adjudicacion", conteo=True); pon("AdjOtro", int((J.eleccion == "otro").sum()), "adjudicacion", conteo=True)
pon("AdjUno", int((J.codigo_adjudicado == "1").sum()), "adjudicacion", conteo=True)
BL = pd.read_csv(L / "bajadas_titulares_LOCAL.csv")
pon("BajadasDos", len(BL), "bajadas_titulares"); pon("BajadasDosOk", int((BL.http == 200).sum()), "bajadas_titulares")

# ---- escenarios
ES = pd.read_csv(L / "m16_escenarios_LOCAL.csv").set_index("escenario")
for e in ES.index:
    k = {"S0": "Cero", "S1": "Uno", "S2": "Dos", "S3": "Tres"}[e[:2]]
    r = ES.loc[e]
    pon(f"Esc{k}DensidadNucleo", r.densidad_nucleo, "m16", 3); pon(f"Esc{k}DensidadCuatro", r.densidad_cuatro, "m16", 3)
    if k == "Uno":
        pon("EscUnoSinNotaNucleo", r.sin_nota_nucleo, "m16", 1); pon("EscUnoSinNotaCuatro", r.sin_nota_cuatro, "m16", 1)
        pon("EscUnoOR", r.or_nucleo, "m16", 2); pon("EscUnoORLo", r.or_nucleo_p025, "m16", 2); pon("EscUnoORHi", r.or_nucleo_p975, "m16", 2)
    else:
        pon(f"Esc{k}SinNotaNucleo", r.sin_nota_nucleo, "m16", conteo=True); pon(f"Esc{k}SinNotaCuatro", r.sin_nota_cuatro, "m16", conteo=True)
        pon(f"Esc{k}PctSinNotaNucleo", 100 * r.sin_nota_nucleo / 154, "m16", 1)
        pon(f"Esc{k}OR", r.or_nucleo, "m16", 2); pon(f"Esc{k}ORLo", r.or_lo, "m16", 2); pon(f"Esc{k}ORHi", r.or_hi, "m16", 2)
r = ES[ES.index.str.startswith("S3")].iloc[0]
pon("AdjSinMarca", int(r.unos_adjudicados_sin_marca), "m16", conteo=True)
pon("CeldasSoloAdjSinMarcaNucleo", int(r.celdas_que_dependen_solo_de_ellos_nucleo), "m16", conteo=True)
pon("CeldasSoloAdjSinMarcaCuatro", int(r.celdas_que_dependen_solo_de_ellos_cuatro), "m16", conteo=True)

# ---- contraste
ct = pd.read_csv(T / "m11_contraste.csv").set_index("marco")
for nm, k in (("núcleo 2024-2025, once medios", "Nucleo"), ("cuatro años, once medios", "Cuatro"), ("cuatro años, panel largo P5", "Pcinco"),
              ("2022-2023, once medios", "Previos")):
    r = ct.loc[nm]
    pon(f"OR{k}", r.odds_ratio, "m11_contraste", 2); pon(f"OR{k}Lo", r.ic_lo, "m11_contraste", 2); pon(f"OR{k}Hi", r.ic_hi, "m11_contraste", 2)
    pon(f"OR{k}DosLo", r.ic_lo_dos_sentidos, "m11_contraste", 2); pon(f"OR{k}DosHi", r.ic_hi_dos_sentidos, "m11_contraste", 2)
    pon(f"MediosMas{k}", r.medios_masacre, "m11_contraste", 2); pon(f"MediosHecho{k}", r.medios_hecho, "m11_contraste", 2)
    pon(f"HechosLista{k}", int(r.hechos_lista), "m11_contraste"); pon(f"DifEstr{k}", 100 * r.dif_estratificada_prop, "m11_contraste", 1)
    pon(f"DepQuitados{k}", int(r.departamentos_sin_variacion_quitados), "m11_contraste")
r = ct.loc["cuatro años, once medios"]
pon("InterPMin", min(r.interaccion_2023_p, r.interaccion_2024_p, r.interaccion_2025_p), "m11_contraste", 2)
pa = pd.read_csv(T / "m11_contraste_por_anio.csv").set_index("anio")
for a in pa.index: pon(f"ORAnio{ANIO[a]}", pa.loc[a, "odds_ratio"], "m11_por_anio", 2)
SE = pd.read_csv(T / "m11_sensibilidad.csv")
for sen, k in (("corte de masacres sin observar", "CorteMas"), ("corte sin observar en las dos redes", "CorteDos"), ("sin la regla N", "SinN")):
    for per, kp in (("núcleo 2024-2025", "Nucleo"), ("2022-2023", "Previos")):
        r = SE[(SE.sensibilidad == sen) & (SE.periodo == per)].iloc[0]
        pon(f"OR{k}{kp}", r.odds_ratio, "m11_sensibilidad", 2); pon(f"OR{k}{kp}Lo", r.ic_lo, "m11_sensibilidad", 2); pon(f"OR{k}{kp}Hi", r.ic_hi, "m11_sensibilidad", 2)
TM = pd.read_csv(T / "m11_por_tipo_de_medio.csv")
for per, kp in (("núcleo 2024-2025", "Nucleo"), ("cuatro años", "Cuatro")):
    for t, kt in (("comercial", "Com"), ("regional", "Reg"), ("alternativo", "Alt")):
        r = TM[(TM.periodo == per) & (TM.tipo_medio == t)].iloc[0]
        pon(f"OR{kt}{kp}", r.odds_ratio, "m11_tipo_medio", 2); pon(f"OR{kt}{kp}Lo", r.ic_lo, "m11_tipo_medio", 2); pon(f"OR{kt}{kp}Hi", r.ic_hi, "m11_tipo_medio", 2)
    r = TM[(TM.periodo == per) & TM.tipo_medio.str.startswith("interacción")].iloc[0]
    pon(f"LRTipo{kp}", r.ic_lo, "m11_tipo_medio", 1)
    C.append({"clave": f"PTipo{kp}", "valor": ("menor que 0{,}0001" if r.p < 1e-4 else fmt(r.p, 4)), "fuente": "m11_tipo_medio"})
SP = pd.read_csv(T / "m11_spearman.csv").set_index("periodo")
pon("SpearmanNucleo", SP.loc["2024-2025", "spearman"], "m11_spearman", 2); pon("SpearmanPrevios", SP.loc["2022-2023", "spearman"], "m11_spearman", 2)
tp = pd.read_csv(T / "m11_tipo_masacre.csv")
for lect, kl in (("con la regla N", ""), ("sin la regla N", "SinN")):
    for nm, k in (("número de víctimas (4 o más)", "Cuatromas"), ("municipio capital", "Capital"), ("con una víctima de la lista de líderes y firmantes", "Lista")):
        r = tp[(tp.lectura == lect) & (tp.termino == nm)].iloc[0]
        pon(f"ORTipo{k}{kl}", r.odds_ratio, "m11_tipo_masacre", 2); pon(f"ORTipo{k}{kl}Lo", r.ic_lo, "m11_tipo_masacre", 2); pon(f"ORTipo{k}{kl}Hi", r.ic_hi, "m11_tipo_masacre", 2)
dl = pd.read_csv(L / "m11_dos_listas_resumen_LOCAL.csv").iloc[0]
for k, kk in (("victimas", "Victimas"), ("masacres", "Masacres"), ("victimas_nucleo", "VictimasNucleo"), ("masacres_nucleo", "MasacresNucleo"),
              ("notas_1_victima", "NotasVictima"), ("de_ellas_1_masacre_sin_regla_N", "NotasSinN"), ("celdas_victima_1", "CeldasVictima"),
              ("celdas_masacre_1_sin_victima_1", "CeldasSoloMasacre"), ("pareadas_celdas", "Pareadas"),
              ("pareadas_solo_masacre_con_N", "ParSoloMasacre"), ("pareadas_solo_victima_con_N", "ParSoloVictima"),
              ("pareadas_solo_masacre_sin_N", "ParSoloMasacreSinN"), ("pareadas_solo_victima_sin_N", "ParSoloVictimaSinN")):
    pon(f"DosListas{kk}", int(dl[k]), "m11_dos_listas", conteo=True)
pon("DosListasPctCeldas", dl.pct_celdas_comunes, "m11_dos_listas", 1)
pon("DosListasPctNotasSinN", dl.pct_notas_comunes_sin_regla_N, "m11_dos_listas", 1)
for k, kk in (("pareadas_pct_victima", "ParPctVictima"), ("pareadas_pct_masacre_con_N", "ParPctMasacre"), ("pareadas_pct_masacre_sin_N", "ParPctMasacreSinN"),
              ("pareadas_or_marginal_con_N", "ParOR"), ("pareadas_or_marginal_sin_N", "ParORSinN")):
    pon(f"DosListas{kk}", dl[k], "m11_dos_listas", 2 if "OR" in kk else 1)

# ---- red
for red, k in (("n24_simetrica", "Nucleo"), ("n4_simetrica", "Cuatro"), ("n24_actual", "NucleoAct")):
    F = pd.read_csv(L / f"salidas_LOCAL/m09_familia_{red}_LOCAL.csv").set_index("clave")
    pon(f"Familia{k}Holm", int(F.pasa_holm.sum()), red); pon(f"Familia{k}WY", int(F.pasa_wy.sum()), red); pon(f"Familia{k}Redes", int(F.redes.iloc[0]), red)
    for c, n in (("nodf", "Nodf"), ("cercania", "Cerc"), ("hom_region", "HomReg"), ("hom_departamento", "HomDep"), ("hom_region_sin_reg", "HomRegSin"), ("asort", "Asort"), ("Qmax", "Mod")):
        r = F.loc[c]; d = 1 if c == "cercania" else (2 if c == "nodf" else 4)
        pon(f"Fam{k}{n}Obs", r.observado, red, 0 if c == "cercania" else d); pon(f"Fam{k}{n}Nulo", r.nulo_media, red, d)
        pon(f"Fam{k}{n}Z", r.z, red, 2); pon(f"Fam{k}{n}P", r.p, red, 4)
R9 = pd.read_csv(T / "m09b_resolucion.csv")
for B, kb in ((500, "Quinientas"), (1000, "Mil"), (2000, "Dosmil")):
    for c, n in (("hom_region", "HomReg"), ("hom_departamento", "HomDep"), ("cercania", "Cerc")):
        r = R9[(R9.redes == B) & (R9.submuestras.astype(str) == "200") & (R9.contraste == c)]
        pon(f"Resol{kb}{n}", r.pasa_holm_pct.iloc[0] if len(r) else 0, "m09b", 0)
for c, n in (("hom_region", "HomReg"), ("hom_departamento", "HomDep"), ("cercania", "Cerc")):
    r = R9[R9.submuestras.astype(str).str.startswith("cadena") & (R9.contraste == c)]
    pon(f"ResolCadenas{n}", int((r.pasa_holm_pct == 100).sum()), "m09b")
    r = R9[(R9.redes == 5000) & (R9.submuestras.astype(str) == "200") & (R9.contraste == c)]
    pon(f"ResolCincomil{n}", r.pasa_holm_pct.iloc[0] if len(r) else 0, "m09b", 0)
F = pd.read_csv(L / "salidas_LOCAL/m09_familia_n24_simetrica_LOCAL.csv").set_index("clave")
pon("FamNucleoHomRegPHolm", F.loc["hom_region", "p_holm"], "n24", 3); pon("FamNucleoHomDepPHolm", F.loc["hom_departamento", "p_holm"], "n24", 3)
pon("FamNucleoCercPHolm", F.loc["cercania", "p_holm"], "n24", 4)
PF = pd.read_csv(T / "m10_cercania_perfil.csv").set_index("red")
for red, k in (("n24", "Nucleo"), ("n4", "Cuatro")):
    r = PF.loc[red]
    pon(f"CercOR{k}", r.OR, "m10_perfil", 1); pon(f"CercOR{k}Lo", r.perfil_lo, "m10_perfil", 1)
    C.append({"clave": f"CercOR{k}Hi", "valor": ("infinito" if not np.isfinite(r.perfil_hi) else fmt(r.perfil_hi, 0)), "fuente": "m10_perfil"})
    pon(f"CercFirth{k}", r.firth, "m10_perfil", 1)
DE = pd.read_csv(T / "m10_cercania_descriptivo.csv").set_index("red")
for red, k in (("n24", "Nucleo"), ("n4", "Cuatro")):
    r = DE.loc[red]
    pon(f"CercCeldas{k}", int(r.regionales_celdas_su_region), "m10_descriptivo", conteo=True)
    pon(f"CercPctSu{k}", r.regionales_pct_su_region, "m10_descriptivo", 0); pon(f"CercPctFuera{k}", r.regionales_pct_fuera, "m10_descriptivo", 0)
    pon(f"CercOtrosSu{k}", r.otros_pct_masacres_de_esas_regiones, "m10_descriptivo", 0); pon(f"CercOtrosFuera{k}", r.otros_pct_masacres_de_fuera, "m10_descriptivo", 0)
fu = pd.read_csv(T / "m12_fuera_de_lista.csv")
pon("FueraEpisodios", int(num(fu.episodios_fuera).sum()), "m12")

# ---- cifras de la red de líderes y firmantes (cifras canónicas de F9; solo lectura)
F9 = pd.read_csv(MN / "<carpeta_de_estudios>/reanalisis/cifras_canonicas.csv").drop_duplicates("clave").set_index("clave").valor
for k, kk, d in (("victimas", "LidVictimas", 0), ("sinNota", "LidSinNota", 0), ("sinNotaPct", "LidSinNotaPct", 1), ("cotaInferior", "LidCota", 0),
                 ("kappaBinario", "LidKappa", 2), ("cercOR", "LidCercOR", 1)):
    pon(kk, float(F9[k]), "F9 cifras_canonicas", d)
pd.DataFrame(C).to_csv(T / "m14_cifras.csv", index=False)
lin = ["% cifras_masacres.tex: generado por guiones/m14_cifras.py (no editar a mano). Prefijo \\cifMas."]
for r in C:
    lin.append(f"\\newcommand{{\\cifMas{r['clave']}}}{{{r['valor']}}}")
(AQUI / "cifras_masacres.tex").write_text("\n".join(lin) + "\n", encoding="utf-8")
print(len(C), "macros")
