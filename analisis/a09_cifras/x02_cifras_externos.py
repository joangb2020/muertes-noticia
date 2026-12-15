# x02: genera resultados/cifras_generadas/cifras_externos.tex y las tablas resultados/tablas_tex/*.tex a partir de las salidas
# de V1, V3, V4 y F15. No escribir esos archivos a mano: correr este guion.
# Uso: python -I -X utf8 x02_cifras_externos.py
import csv, json, math
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import sys  # noqa: E401
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from rutas import ANALISIS, CIFRAS_GENERADAS, TABLAS_TEX  # noqa: E402

AQUI = ANALISIS / "historico" / "integracion"              # x01_flujo.json
V3 = ANALISIS / "a01_base_y_cifra" / "conciliacion"
V4 = ANALISIS / "a07_texto_y_grupos" / "texto_tiempo" / "tablas"
F15 = ANALISIS / "a07_texto_y_grupos" / "grupos_armados" / "tablas"


def num(x, d=0):
    """Número con coma decimal y espacio fino de miles; signo menos de LaTeX."""
    # Redondeo «mitad hacia arriba» sobre el decimal escrito (0,985 -> 0,99; 0,2475 -> 0,248), como en las salidas.
    q = Decimal(str(x).replace(",", ".")).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    s = f"{abs(q):,.{d}f}".replace(",", "\u0001").replace(".", "{,}").replace("\u0001", "\\,")
    return ("$-$" if q < 0 else "") + s


def lee(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


M = {}   # macro -> (valor, fuente)


def pon(nombre, valor, fuente):
    assert nombre not in M, nombre
    M[nombre] = (valor, fuente)


# --- V1: embudo de lectura (x01_flujo.json, rehecho con el filtro de V1)
fl = json.loads((AQUI / "x01_flujo.json").read_text(encoding="utf-8"))
for k, n in [("soloA_ampliada", "exSoloAAmpliada"), ("soloA_archivo", "exSoloAArchivo"), ("soloA_cero", "exSoloACero"),
             ("soloA_x", "exSoloAX"), ("soloA_titular", "exSoloATitular"), ("sinleer_archivo", "exSinLeerArchivo"),
             ("sinleer_resto", "exSinLeerResto"), ("sinleer_resto_nota", "exSinLeerRestoNota"),
             ("sinleer_resto_sinobs", "exSinLeerRestoSinObs"), ("sinleer_resto_corte", "exSinLeerRestoCorte"),
             ("sinleer_resto_contexto", "exSinLeerRestoTexto")]:
    pon(n, num(fl[k]), f"x01_flujo.json {k}")
# V1, valores verificados contra salidas (VEREDICTOS.md de V1; la salida citada al lado)
pon("exEvalPares", "474", "V1 v1_02_particion.py sobre eval_pares.csv")
pon("exKish", "212", "revision_de_ceros f9_salida.txt (n efectivo de Kish 211,8)")
pon("exDirNoBajadas", "31", "revision_de_ceros f5_salida.txt (tope de 250 peticiones)")
pon("exCerVicInf", "5,2", "F9 salidas 03_cercania.txt (víctimas, 200 réplicas)")
pon("exCerVicSup", "15,5", "ídem")
pon("exCerWaldSup", "16,5", "ídem (Wald)")
pon("exCuatroNulo", "56\\,107", "F9 familia_simetrica_contrastes.csv fila c4_v (56 106,8)")

# --- V3: contraste de marco (v3_02_marco_puro.csv)
mp = lee(V3 / "v3_02_marco_puro.csv")
nom = ["Base", "Mix", "ComOnce", "ComMix"]
for r, n in zip(mp, nom):
    pon(f"exMarco{n}Sin", num(r["sin_nota"]), "v3_02_marco_puro.csv sin_nota")
    pon(f"exMarco{n}Pct", r["pct"], "v3_02_marco_puro.csv pct")
    pon(f"exMarco{n}Cota", num(r["cota_inferior"]), "v3_02_marco_puro.csv cota_inferior")
    pon(f"exMarco{n}CotaPct", r["pct_cota"], "v3_02_marco_puro.csv pct_cota")
pon("exEfectoMarco", str(int(mp[2]["sin_nota"]) - int(mp[3]["sin_nota"])), "85 - 72, v3_02_marco_puro.csv")
pon("exEfectoMarcoMix", str(int(mp[0]["sin_nota"]) - int(mp[1]["sin_nota"])), "64 - 53")
pon("exEfectoProtocolo", str(int(mp[2]["sin_nota"]) - int(mp[0]["sin_nota"])), "85 - 64")
with open(TABLAS_TEX / "tab_marco_puro.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por x02_cifras_externos.py desde conciliacion\\v3_02_marco_puro.csv. No editar a mano.\n")
    etiquetas = ["Once medios, protocolo de la base", "Once medios y capa regional, cada capa con su protocolo",
                 "Once medios, protocolo común", "Once medios y capa regional, protocolo común"]
    for r, e in zip(mp, etiquetas):
        f.write(f"{e} & {num(r['sin_nota'])} ({r['pct']}) & {num(r['cota_inferior'])} ({r['pct_cota']}) & "
                f"{num(r['con_nota'])} de {num(r['observadas'])} & {r['densidad']} \\\\\n")

# --- V3: en qué difiere el protocolo de la capa regional y partición de las 26 (v3_02_agregados.csv, v3_01_agregados.csv)
ag = {(r["seccion"], r["medida"].strip()): r["valor"] for r in lee(V3 / "v3_02_agregados.csv")}
dos = lambda m: [int(x.split(":")[1]) for x in ag[("a protocolo", m)].split("|")]
for m, n in [("pares candidatos en el núcleo", "Cand"), ("de búsqueda ampliada (tipo ampliada)", "Ampliada"),
             ("del archivo de Internet (tipo wayback)", "Archivo"), ("pares decididos por la confirmación del cuerpo", "Cuerpo"),
             ("pares tocados por la lectura dirigida, colateral o núcleo completo", "Dirigida"), ("celdas", "Celdas")]:
    o, g = dos(m)
    pon(f"exProtOnce{n}", num(o), f"v3_02_agregados.csv «{m}» (once)")
    pon(f"exProtReg{n}", num(g), f"ídem (capa regional)")
o, g = dos("fuera del alcance del medio (NA estructural)")
pon("exProtRegAlcance", num(dos("celdas")[1] - g), "celdas de la capa regional menos las fuera del alcance")
pon("exHeraldoArchivo", num(ag[("b once bajo protocolo común", "celdas de El Heraldo observadas solo por el archivo de Internet (pasan a sin archivo)")]), "v3_02_agregados.csv")
pon("exAlcanceUno", num(ag[("d alcance", "sin nota en los once (base): con alguna celda regional observada")]), "v3_02_agregados.csv")
pon("exAlcanceSinRN", num(ag[("d alcance", "sin nota en los once (base): con celda observada de un regional distinto de Radio Nacional")]), "ídem")
pon("exSepRegional", num(ag[("f separación", "de las 26 que ganan nota en la escalera, con nota en la capa regional")]), "ídem")
pon("exSepSoloOtras", num(ag[("f separación", "de las 26, sin nota en la capa regional (solo catálogos externos, mapas locales o archivo)")]), "ídem")
a1 = {(r["seccion"], r["medida"].strip()): r["valor"] for r in lee(V3 / "v3_01_agregados.csv")}
pon("exGananCuerpo", num(a1[("1 particion de las 26", "algun_1_con_cuerpo = 1")]), "v3_01_agregados.csv")
pon("exGananTitular", num(a1[("1 particion de las 26", "solo_titular = 1")]), "ídem")
pon("exGananRegional", num(a1[("1 particion de las 26", "tipo_principal = regional")]), "ídem")
pon("exGananNacional", num(a1[("1 particion de las 26", "tipo_principal = nacional fuera del marco")]), "ídem")
pon("exGananLocal", num(a1[("1 particion de las 26", "tipo_principal = local pequeño")]), "ídem")

# --- V3: estabilidad de las cuatro conclusiones (v3_04a y v3_04b)
ca = {r["escenario"].split()[0]: r for r in lee(V3 / "v3_04a_conclusiones.csv")}
cb = {r["escenario"]: r for r in lee(V3 / "v3_04b_cercania_nulo.csv")}
filas = [("E0", "Base"), ("E1", "Con las 22 celdas de la revisión de ceros"),
         ("E1a", "Ídem, sin las que sostiene solo la adjudicación"), ("E2", "Sin los unos del adjudicador"),
         ("E3", "Los X como nota"), ("E4", "Los M como nota"), ("E5", "Sin los unos de solo titular"),
         ("E6", "Ceros de solo titular con el nombre como nota"), ("EA", "Todo hacia arriba (E2 y E5)"),
         ("EB", "Todo hacia abajo (E1, E3, E4 y E6)")]
sust = [k for k, _ in filas]
with open(TABLAS_TEX / "tab_estabilidad.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por x02_cifras_externos.py desde conciliacion\\v3_04a_conclusiones.csv y v3_04b_cercania_nulo.csv.\n")
    for k, e in filas:
        a, b = ca[k], cb[k]
        f.write(f"{k} & {e} & {a['celdas_que_cambian']} & {num(a['sin_nota'])} & {num(a['brecha_pdet_puntos'], 1)} & "
                f"{num(a['densidad'], 3)} & {num(b['OR_cercania'], 1)} ({num(b['OR_li_wald'], 1)} a {num(b['OR_ls_wald'], 1)}) & "
                f"{num(b['cercania_z'], 1)}; {num(b['hecho_z'], 1)}; {num(b['region_z'], 1)} \\\\\n")
v = lambda col, src: [float(src[k][col]) for k in sust]
pon("exEscSinMin", num(min(v("sin_nota", ca))), "v3_04a, escenarios E0 a EB")
pon("exEscSinMax", num(max(v("sin_nota", ca))), "ídem")
pon("exEscBrechaMin", num(min(v("brecha_pdet_puntos", ca)), 1), "ídem")
pon("exEscBrechaMax", num(max(v("brecha_pdet_puntos", ca)), 1), "ídem")
pon("exEscDensMin", num(min(v("densidad", ca)), 3), "ídem")
pon("exEscDensMax", num(max(v("densidad", ca)), 3), "ídem")
pon("exEscORMin", num(min(v("OR_cercania", cb)), 1), "v3_04b")
pon("exEscORMax", num(max(v("OR_cercania", cb)), 1), "v3_04b")
pon("exEscRedes", num(cb["E0"]["redes"]), "v3_04b redes por escenario")
pon("exEscCotaUno", num(ca["E1"]["cota_inferior"]), "v3_04a E1 cota_inferior")

# --- V4: Bradley y Terry (bt_fuerzas_reestimadas.csv; máxima verosimilitud, ocho medios con victorias)
bt = {r["medio"]: r for r in lee(V4 / "bt_fuerzas_reestimadas.csv")}
for k, n in [("caracol", "Caracol"), ("blu", "Blu"), ("espectador", "Espectador")]:
    pon(f"exBt{n}", num(bt[k]["mle_centrada8"], 2), "bt_fuerzas_reestimadas.csv mle_centrada8")
    pon(f"exBt{n}Inf", num(bt[k]["mle_inf"], 2), "mle_inf")
    pon(f"exBt{n}Sup", num(bt[k]["mle_sup"], 2), "mle_sup")
d = float(bt["caracol"]["mle_centrada8"]) - float(bt["blu"]["mle_centrada8"])
pon("exBtDifCB", num(d, 2), "diferencia de fuerzas Caracol menos Blu")
pon("exBtPctCB", num(100 / (1 + math.exp(-d))), "1/(1+e^-d)")
d2 = float(bt["caracol"]["mle_centrada8"]) - float(bt["espectador"]["mle_centrada8"])
pon("exBtPctCE", num(100 / (1 + math.exp(-d2))), "ídem, Caracol frente a El Espectador")
with open(TABLAS_TEX / "bt_fuerzas.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["medio", "fuerza", "inf", "sup", "gana", "pierde"])
    for k, r in bt.items():
        w.writerow([k, r["mle_centrada8"], r["mle_inf"], r["mle_sup"], r["gana"], r["pierde"]])
dav = {r["medio"]: r for r in lee(V4 / "bt_intervalos_ponderada_davidson.csv")}
pon("exBtPondHeraldo", num(dav["heraldo"]["ponderada_hecho"], 2), "bt_intervalos_ponderada_davidson.csv")
pon("exBtPondBlu", num(dav["blu"]["ponderada_hecho"], 2), "ídem")

# --- V4: vocabulario (vocabulario_A_v4.json, vocabulario_B_v4.json)
va = json.loads((V4 / "vocabulario_A_v4.json").read_text(encoding="utf-8"))["vocabulario_A"]
vb = json.loads((V4 / "vocabulario_B_v4.json").read_text(encoding="utf-8"))["comunidad_ancla_disidencias"]
pct = lambda x: num(100 * x, 1)
pub = va["publicada"]
pon("exVocAFir", pct(pub["firmante"]["uso"]), "vocabulario_A_v4.json publicada")
pon("exVocALid", pct(pub["lider"]["uso"]), "ídem")
pon("exVocADif", pct(pub["diferencia"]["valor"]), "ídem")
pon("exVocADifInf", pct(pub["diferencia"]["ic95"][0]), "ídem")
pon("exVocADifSup", pct(pub["diferencia"]["ic95"][1]), "ídem")
tres = [k for k in va if k not in ("publicada", "sin_palabra_de_rol")]
assert len(tres) == 1, tres
s3 = va[tres[0]]
pon("exVocTFir", pct(s3["firmante"]["uso"]), f"vocabulario_A_v4.json {tres[0]}")
pon("exVocTLid", pct(s3["lider"]["uso"]), "ídem")
pon("exVocTDifInf", pct(s3["diferencia"]["ic95"][0]), "ídem")
pon("exVocTDifSup", pct(s3["diferencia"]["ic95"][1]), "ídem")
pon("exVocBFir", pct(vb["firmante"]["uso"]), "vocabulario_B_v4.json")
pon("exVocBLid", pct(vb["lider"]["uso"]), "ídem")
pon("exVocBDifInf", pct(vb["diferencia"]["ic95"][0]), "ídem")
pon("exVocBDifSup", pct(vb["diferencia"]["ic95"][1]), "ídem")

# --- V4: nulo completo de la red de palabras (red_palabras_v4.json)
rp = json.loads((V4 / "red_palabras_v4.json").read_text(encoding="utf-8"))
nc, ni, ob = rp["nulo_completo"], rp["nulo_igual_densidad"], rp["observada"]
pon("exPalReplicas", num(rp["B"]), "red_palabras_v4.json B")
pon("exPalAristasNulo", num(nc["aristas"]["nulo_media"]), "nulo_completo aristas media")
pon("exPalAristasMax", num(nc["aristas"]["nulo_max"]), "nulo_completo aristas máximo")
pon("exPalAristas", num(ob["aristas"]), "observada")
pon("exPalModNulo", num(ni["modularidad"]["nulo_media"], 3), "nulo_igual_densidad")
pon("exPalModMax", num(ni["modularidad"]["nulo_max"], 3), "ídem")
pon("exPalMod", num(ob["modularidad"], 3), "observada")
pon("exPalTransNulo", num(ni["transitividad"]["nulo_media"], 3), "ídem")
pon("exPalTransMax", num(ni["transitividad"]["nulo_max"], 3), "ídem")
pon("exPalTrans", num(ob["transitividad"], 3), "observada")
pon("exPalSopNulo", num(100 * ni["soporte_triangulos"]["nulo_media"]), "ídem, en %")
pon("exPalSopMax", num(100 * ni["soporte_triangulos"]["nulo_max"]), "ídem, en %")
pon("exPalSop", num(100 * ob["soporte_triangulos"]), "observada, en %")

# --- V4: primera nota (primera_nota_v4.csv)
pn = {r["indicador"]: r["valor"] for r in lee(V4 / "primera_nota_v4.csv")}
pon("exPnVicConNota", num(pn["víctimas con nota fechada"]), "primera_nota_v4.csv")
pon("exPnVic", num(pn["victimas P8 (2023-10 a 2026-09, celdas observadas)"]), "ídem")
pon("exPnCero", num(pn["% de las víctimas con nota, hasta el día 0"], 0), "ídem")
pon("exPnTres", num(pn["% de las víctimas con nota, hasta el día 3"], 0), "ídem")

# --- Grupos armados: acuerdo departamental con conteos como sensibilidad (F15 g04_acuerdo_departamental.csv)
ad = [r for r in lee(F15 / "g04_acuerdo_departamental.csv")
      if not r["par"].startswith("tasas") and not r["par"].startswith("I5")
      and r["familia"] in ("Clan del Golfo", "Disidencias", "ELN")]
rho = [float(r["spearman"]) for r in ad]
pon("exRhoConteoMin", num(min(rho), 2), "g04_acuerdo_departamental.csv, filas con conteos")
pon("exRhoConteoMax", num(max(rho), 2), "ídem")

with open(CIFRAS_GENERADAS / "cifras_externos.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por verificaciones\\integracion\\x02_cifras_externos.py: no editar a mano.\n")
    for k, (val, src) in M.items():
        f.write(f"\\newcommand{{\\{k}}}{{{val}}} % {src}\n")
print(len(M), "macros;", "tablas en", TABLAS_TEX)
