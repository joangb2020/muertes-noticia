# g12: cifras del capitulo como macros LaTeX (cifras_grupos.tex) y en CSV (cifras_grupos.csv), leidas de las salidas
# publicas de los guiones g03 a g10. Ninguna cifra del capitulo se escribe a mano.
import os, json, csv
import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "tablas")
C = {}
# paginas del anexo de I3 (pp. PDF 52 a 72) cuya imagen se comparo con lo extraido (revision_ojo\, REVISION_EXTRACCION.md)
PAGINAS_REVISADAS = [52, 55, 57, 66, 68, 72]
PAGINAS_ANEXO = list(range(52, 73))
VENTANA_REGLAS = 90          # caracteres, g05 (VENT)
NUMEROS = {0: "ninguna", 1: "una", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho",
           9: "nueve", 10: "diez", 21: "veintiuna"}


def coma(x, d=1):
    if isinstance(x, (int, np.integer)):
        return f"{int(x):,}".replace(",", "\\,")
    t = f"{abs(x):.{d}f}".replace(".", "{,}")
    return ("$-$" if x < 0 else "") + t


def J(n):
    return json.load(open(os.path.join(TAB, n), encoding="utf-8"))


def pon(nombre, valor, fuente):
    assert nombre not in C, "macro repetida: " + nombre
    C[nombre] = (str(valor), fuente)


def tri(clave, est, lo, hi, fuente, d=2):
    pon(clave, coma(float(est), d), fuente); pon(clave + "Inf", coma(float(lo), d), fuente); pon(clave + "Sup", coma(float(hi), d), fuente)


# ------------------------------------------------------------------ g03 extraccion
ext = pd.read_csv(os.path.join(TAB, "presencia_indepaz_municipio_extraccion.csv"))
pon("gaFilasExtraidas", coma(len(ext)), "g03")
pon("gaPaginasRevisadas", NUMEROS[len(PAGINAS_REVISADAS)], "g12 (lista de paginas revisadas)")
pon("gaPaginasAnexo", NUMEROS[len(PAGINAS_ANEXO)], "g12")
cnt = ext.groupby("tabla").divipola.nunique()
for t, n in [(2, "Narco"), (8, "Posfarc"), (17, "Eln")]:
    pon(f"gaMun{n}Uno", str(int(cnt[t])), f"g03, tabla {t} de I3")

# ------------------------------------------------------------------ g04 medidas
r4 = J("g04_resumen.json")
pon("gaMunAlguna", str(r4["municipios_alguna_familia_2022"]), "g04")
pon("gaMunDisputa", str(r4["municipios_dos_o_mas_2022"]), "g04")
pon("gaMunTotal", coma(int(r4["municipios"])), "g04")
ac = pd.read_csv(os.path.join(TAB, "g04_acuerdo_municipal_indepaz_ucdp.csv"), dtype={"indepaz": str, "ucdp": str})
FAM = [("Clan del Golfo", "Clan"), ("Disidencias", "Dis"), ("ELN", "Eln")]
for f, n in FAM:
    for uc, k in [("2022", "Mismo"), ("2223", "Dos"), ("2225", "")]:
        x = ac[(ac.familia == f) & (ac.indepaz == "2022") & (ac.ucdp == uc)].iloc[0]
        pon(f"gaKappaMun{k}{n}", coma(float(x.kappa), 2), "g04")
x = ac[(ac.familia == "Otros narcoparamilitares") & (ac.indepaz == "2022") & (ac.ucdp == "2225")].iloc[0]
pon("gaKappaMunOtros", coma(float(x.kappa), 2), "g04")
dd = pd.read_csv(os.path.join(TAB, "g04_acuerdo_departamental.csv"))
tasas = []
for f, n in FAM:
    x = dd[dd.familia == f].set_index("par").spearman
    for par, k in [("tasas: Indepaz frente a UCDP", "IU"), ("tasas: Indepaz frente a prensa", "IP"), ("tasas: UCDP frente a prensa", "UP")]:
        pon(f"gaRhoTasa{k}{n}", coma(float(x[par]), 2), "g04"); tasas.append(float(x[par]))
pon("gaRhoTasaMin", coma(min(tasas), 2), "g04"); pon("gaRhoTasaMax", coma(max(tasas), 2), "g04")
for f, n in [("Disidencias", "Dis"), ("ELN", "Eln")]:
    x = dd[(dd.familia == f) & dd.par.str.startswith("I5 acciones 2023 frente a Indepaz")]
    pon(f"gaRhoIcinco{n}", coma(float(x.spearman.iloc[0]), 2), "g04")
tv = pd.read_csv(os.path.join(TAB, "g04_acuerdo_victimas_nucleo.csv"))
for f, n in FAM:
    for par, k in [("Indepaz frente a prensa", "IP"), ("UCDP frente a prensa", "UP")]:
        x = tv[(tv.familia == f) & (tv.par == par)].iloc[0]
        pon(f"gaKappaVic{k}{n}", coma(float(x.kappa), 2), "g04")
pon("gaVicConCuerpo", str(int(tv.victimas.iloc[0])), "g04")

# ------------------------------------------------------------------ g07 atribucion
a = J("g07_acuerdo.json")
pon("gaUnidades", str(a["unidades"]), "g07"); pon("gaAcuerdoAB", coma(100 * a["acuerdo_bruto"], 1), "g07")
tri("gaKappaTres", a["kappa_tres_codigos"], *a["kappa_tres_codigos_ic95"], "g07")
pon("gaKappaAtr", coma(a["kappa_atribuye"], 2), "g07")
f7 = J("g07_final.json")
pon("gaDesacuerdos", str(f7["desacuerdos"]), "g07"); pon("gaFinalA", str(f7["adjudicador_eligio_reglas"]), "g07")
pon("gaFinalB", str(f7["adjudicador_eligio_modelo_local"]), "g07"); pon("gaFinAtribuye", str(f7["final_atribuye"]), "g07")
pon("gaVicMencion", str(f7["victimas_con_mencion"]), "g07"); pon("gaVicAtribucion", str(f7["victimas_con_atribucion"]), "g07b")
q = f7["quien_atribuye_solo_modelo_local_pct"]
pon("gaQuienNota", str(q["la nota"]), "g07b"); pon("gaQuienAutoridades", str(q["autoridades"]), "g07b")
pon("gaQuienComunidad", str(q["comunidad u organizaciones"]), "g07b")
gg = pd.read_csv(os.path.join(TAB, "g07_codigo_final_por_grupo.csv")).set_index("grupo")
for g, n in [("EMC", "Emc"), ("ELN", "Eln")]:
    pon(f"gaPctAtr{n}Fin", coma(float(gg.loc[g, "pct_atribuye_final"]), 1), "g07b")
    pon(f"gaPctAtr{n}B", coma(float(gg.loc[g, "pct_atribuye_modelo_local"]), 1), "g07b")
    pon(f"gaPctAtr{n}A", coma(float(gg.loc[g, "pct_atribuye_reglas"]), 1), "g07b")
dif = f7["diferencias_por_grupo_ic95_puntos"]
pon("gaDifEmcElnFinInf", coma(dif["final: EMC menos ELN"][0], 1), "g07b"); pon("gaDifEmcElnFinSup", coma(dif["final: EMC menos ELN"][1], 1), "g07b")
pon("gaDifEmcElnAInf", coma(dif["reglas: EMC menos ELN"][0], 1), "g07b"); pon("gaDifEmcElnASup", coma(dif["reglas: EMC menos ELN"][1], 1), "g07b")
pon("gaVentanaReglas", str(VENTANA_REGLAS), "g05")

# ------------------------------------------------------------------ g08 y g08b modelos
m = pd.read_csv(os.path.join(TAB, "g08_modelos.csv"))


def mod(nombre, muestra, desenlace, termino, errores="hecho"):
    return m[(m.modelo == nombre) & (m.muestra == muestra) & (m.desenlace == desenlace) & (m.termino == termino) & (m.errores == errores)].iloc[0]


SN = "sin nota (protocolo)"
for clave, args in [("gaOrDisputa", ("Logística, disputa (dos o tres familias)", "núcleo", SN, "disputa (dos o tres familias)")),
                    ("gaOrDisputaCota", ("Logística, disputa (dos o tres familias)", "núcleo", "sin nota (cota inferior)", "disputa (dos o tres familias)")),
                    ("gaOrIntens", ("Logística, intensidad de continuidad (por desviación estándar)", "núcleo", SN, "intensidad (una desviación estándar)")),
                    ("gaOrDosVeinte", ("Logística, categorías Indepaz 2021 o 2022", "núcleo", SN, "dos o tres familias (frente a ninguna)")),
                    ("gaOrUcdpDos", ("Logística, UCDP (365 días previos), contraste", "núcleo", SN, "UCDP: dos o más (frente a ninguno)")),
                    ("gaOrMediosDisputa", ("Binomial, medios con nota, disputa", "núcleo", "medios con nota (por celda observada)", "disputa (dos o tres familias)"))]:
    x = mod(*args); tri(clave, x.estimacion, x.ic_inf, x.ic_sup, "g08")
x = mod("Logística, disputa (dos o tres familias)", "núcleo", "sin nota (cota inferior)", "disputa (dos o tres familias)")
pon("gaEventosCota", str(int(x.eventos)), "g08")
r8 = J("g08_resumen.json")
b = r8["remuestreo_hecho_modelo_principal"]["disputa"]
pon("gaBootDisputaInf", coma(b[0], 2), "g08"); pon("gaBootDisputaSup", coma(b[1], 2), "g08")
de = pd.read_csv(os.path.join(TAB, "g08_descriptivo.csv")).set_index("categoria")
for cat, n in [("dos o tres (disputa)", "Disputa"), ("ninguna o una familia", "NingunaUna")]:
    tri(f"gaPctSin{n}", de.loc[cat, "pct_sin_nota"], de.loc[cat, "ic_inf"], de.loc[cat, "ic_sup"], "g08", 1)
full = pd.read_csv(os.path.join(AQUI, "LOCAL", "g08_descriptivo_completo_LOCAL.csv")).set_index("categoria")
pon("gaNcatNinguna", str(int(full.loc["ninguna familia", "victimas"])), "g08 (solo el numero de victimas, sin el sin nota)")
cu = pd.read_csv(os.path.join(TAB, "g08b_curva.csv")).set_index("especificacion")
orr = cu[cu.escala == "razón de odds"].estimacion
pon("gaCurvaMin", coma(float(orr.min()), 2), "g08b"); pon("gaCurvaMax", coma(float(orr.max()), 2), "g08b")
pon("gaCurvaSin", coma(float(cu.loc["sin controles", "estimacion"]), 2), "g08b")
x = cu.loc["año, rol y PDET"]; tri("gaCurvaPdet", x.estimacion, x.ic_inf, x.ic_sup, "g08b")
pon("gaCurvaHecho", coma(float(cu.loc["principal más hecho de varias víctimas y figura pública", "estimacion"]), 2), "g08b")
x = cu.loc["lineal, principal sin efectos fijos de departamento"]; tri("gaLpmSinEf", x.estimacion, x.ic_inf, x.ic_sup, "g08b", 1)
x = cu.loc["lineal, principal con efectos fijos de departamento"]; tri("gaLpmConEf", x.estimacion, x.ic_inf, x.ic_sup, "g08b", 1)
x = cu.loc["logística condicional por departamento"]; tri("gaCondDep", x.estimacion, x.ic_inf, x.ic_sup, "g08b")
pe = pd.read_csv(os.path.join(TAB, "g08b_periodos.csv"))
for panel, n in [("cinco medios", "Cinco"), ("ocho medios", "Ocho")]:
    for per, k in [("núcleo (2024 y 2025)", "Nuc"), ("fuera del núcleo", "Fue")]:
        x = pe[(pe.panel == panel) & (pe.periodo == per)].iloc[0]
        tri(f"gaPer{n}{k}", x.razon_odds, x.ic_inf, x.ic_sup, "g08b")
rb = J("g08b_resumen.json")["paneles"]
for mk, n in [("P5", "Cinco"), ("P8", "Ocho")]:
    tri(f"gaInt{n}", rb[mk]["interaccion_razon"], *rb[mk]["interaccion_ic"], "g08b")
    pon(f"gaPanel{n}N", coma(int(rb[mk]["victimas_con_municipio"])), "g08b")
    pon(f"gaPanel{n}Focho", coma(int(rb[mk]["victimas_F8"])), "g08b")

# ------------------------------------------------------------------ g09c red (nulo por departamento)
r9 = J("g09c_resumen.json")
MG = pd.read_csv(os.path.join(TAB, "g09c_medio_familia.csv"), dtype={"observado": str, "victimas_del_medio": str})
pon("gaRedes", coma(int(r9["indepaz"]["redes_por_corrida"])), "g09c"); pon("gaCasillas", str(r9["indepaz"]["casillas"]), "g09c")
for v, n in [("indepaz", "Indepaz"), ("nombra", "Nombra"), ("atribuye", "Atribuye")]:
    pon(f"gaRedVicFam{n}", str(r9[v]["victimas_con_familia"]), "g09c")
ART = {"Clan del Golfo": "al Clan del Golfo", "Disidencias": "a las disidencias", "ELN": "al ELN"}


def texto_estables(v):
    d = MG[(MG.version == v) & (MG.estable_departamento == 1)]
    if not len(d):
        return "ninguna casilla pasa la corrección en las tres semillas"
    partes = []
    for r in d.itertuples():
        if r.observado == "<5":
            partes.append(f"{r.medio} cubre menos víctimas ligadas {ART[r.familia]} de las que esperaría el nulo (menos de cinco)")
        else:
            verbo = "más" if r.razon_departamento_s1 > 1 else "menos"
            partes.append(f"{r.medio} cubre {verbo} víctimas ligadas {ART[r.familia]} ({coma(float(r.razon_departamento_s1), 2)} de lo esperado; $q$ de hasta {coma(float(r.q_departamento_max), 3)})")
    n = len(partes)
    cab = "solo una casilla pasa la corrección en las tres semillas: " if n == 1 else f"{NUMEROS.get(n, n)} casillas pasan la corrección en las tres semillas: "
    return cab + "; ".join(partes)


pon("gaEstablesIndepazTexto", texto_estables("indepaz"), "g09c")
pon("gaEstablesAtribuyeTexto", texto_estables("atribuye"), "g09c")
nac = int(r9["indepaz"]["casillas_q_menor_0_10_por_corrida"]["nacional_s1"])
pon("gaNacionalIndepaz", NUMEROS.get(nac, str(nac)), "g09c")
# casillas que pasan con el nulo nacional y no con el estratificado (se lee la tabla completa: solo nombres, sin conteos)
LM = pd.read_csv(os.path.join(AQUI, "LOCAL", "g09c_medio_familia_LOCAL.csv"))
y = LM[(LM.version == "indepaz") & (LM.q_nacional_s1 < 0.10) & (LM.estable_departamento == 0)]
nombres = [f"{r.medio} con {r.familia.replace('Disidencias', 'las disidencias').replace('ELN', 'el ELN').replace('Clan del Golfo', 'el Clan del Golfo')}" for r in y.itertuples()]
pon("gaSoloNacionalTexto", " y ".join(nombres) if nombres else "ninguna", "g09c")
EN = pd.read_csv(os.path.join(TAB, "g09c_encuadre.csv"), dtype={"observado": str})
for clave, medio in [("gaEncInfobaeClan", "Infobae"), ("gaEncCaracolClan", "Caracol Radio")]:
    x = EN[(EN.version == "nombra") & (EN.medio == medio) & (EN.familia == "Clan del Golfo")].iloc[0]
    pon(clave, coma(float(x.razon), 2), "g09c")
nq = int(r9["nombra_encuadre"]["casillas_q_menor_0_10"]); aq = int(r9["atribuye_encuadre"]["casillas_q_menor_0_10"])
pon("gaEncQNombraTexto", f"{NUMEROS.get(nq, nq)} casilla" + ("s" if nq != 1 else ""), "g09c")
pon("gaEncQAtribuyeTexto", "ninguna casilla pasa la corrección" if aq == 0 else f"{NUMEROS.get(aq, aq)} casilla" + ("s pasan" if aq != 1 else " pasa") + " la corrección", "g09c")
dp = J("g09_resumen.json")["departamento_por_familia_prensa_frente_a_indepaz"]
pon("gaJacDep", coma(dp["atribuye"]["jaccard"], 2), "g09"); pon("gaJacDepNulo", coma(dp["atribuye"]["jaccard_nulo_media"], 2), "g09")
pon("gaJacDepP", coma(dp["atribuye"]["p"], 2), "g09")
pon("gaJacDepNombra", coma(dp["nombra"]["jaccard"], 2), "g09"); pon("gaJacDepNombraNulo", coma(dp["nombra"]["jaccard_nulo_media"], 2), "g09")
pon("gaJacDepNombraP", coma(dp["nombra"]["p"], 3), "g09")

# ------------------------------------------------------------------ g10 masacres
r10 = J("g10_masacres.json")
pon("gaMasacres", str(r10["masacres"]), "g10")
dsp, pdt = r10["disputa"], r10["pdet"]
pon("gaMasDisputaPct", coma(dsp["pct_masacres"], 1), "g10"); pon("gaVicDisputaPct", coma(dsp["pct_victimas"], 1), "g10")
tri("gaMasDif", dsp["diferencia_puntos"], *dsp["ic95_remuestreo_municipios"], "g10", 1)
pon("gaMasMunDisp", coma(dsp["pct_municipios_con_masacre"], 1), "g10"); pon("gaVicMunDisp", coma(dsp["pct_municipios_con_victima"], 1), "g10")
pon("gaMasPdetPct", coma(pdt["pct_masacres"], 1), "g10"); pon("gaVicPdetPct", coma(pdt["pct_victimas"], 1), "g10")
tri("gaMasPdetDif", pdt["diferencia_puntos"], *pdt["ic95_remuestreo_municipios"], "g10", 1)

with open(os.path.join(AQUI, "cifras_grupos.tex"), "w", encoding="utf-8") as fh:
    fh.write("% Generado por g12_cifras.py: no editar a mano.\n")
    for k, (v, fu) in C.items():
        fh.write(f"\\newcommand{{\\{k}}}{{{v}}} % {fu}\n")
with open(os.path.join(AQUI, "cifras_grupos.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["clave", "valor", "fuente"])
    for k, (v, fu) in C.items():
        w.writerow([k, v.replace("{,}", ",").replace("\\,", " ").replace("$-$", "-"), fu])
print(len(C), "macros")
