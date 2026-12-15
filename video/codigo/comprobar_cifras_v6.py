"""Comprueba cada cifra que el video v6 dice o escribe contra el registro de cifras del repositorio.

1. Cifras dichas: el campo «cifras» de cada frase de guion_v6.json (clave del registro, texto). El texto debe
   aparecer en el subtítulo y coincidir con el valor del registro redondeado a los decimales que muestra («unas 17»:
   redondeo al entero).
2. Cifras escritas en pantalla: la lista ESCRITAS de abajo, una fila por número dibujado en escenas_v6.py, con su
   clave del registro (o la cuenta que lo produce a partir de cifras del registro).
3. Densidad de cifras: números por minuto en los subtítulos de la v6 frente a la 5.1.
Escribe ..\\comprobacion_cifras_v6.md y termina con código 1 si alguna no cuadra.
Uso: python -I -X utf8 comprobar_cifras_v6.py
"""
import csv, json, os, re, sys

A = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(A, "..", ".."))
V51 = os.path.abspath(os.path.join(A, "guion_anterior_no_distribuido.json"))
CIF = {}
for p in [os.path.join(REPO, "resultados", "cifras_generadas", "cifras_sensibilidad.csv"), os.path.join(REPO, "cifras", "cifras.csv")]:
    with open(p, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            try:
                CIF.setdefault(r["clave"], float(r["valor"]))       # primero el valor sin redondear de sensibilidad
            except (TypeError, ValueError):
                pass
FIG = {}
for n in ("fig04", "fig06b"):
    with open(os.path.join(REPO, "figuras", "salida", f"{n}_datos.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            FIG[r["clave"]] = float(r["valor_dibujado"])
AG = json.load(open(os.path.join(A, "..", "datos", "agregados_v6.json"), encoding="utf-8"))


def num(t):
    return float(t.replace(" ", "").replace(" ", "").replace(",", "."))


def cuadra(valor, texto):
    t = texto.strip()
    if t.startswith("unas "):
        return round(valor) == num(t[5:])
    dec = len(t.split(",")[1]) if "," in t else 0
    return abs(round(valor, dec) - num(t)) < 1e-9


def v(clave):
    if clave in CIF:
        return CIF[clave]
    if clave in FIG:
        return FIG[clave]
    raise KeyError(clave)


G = json.load(open(os.path.join(A, "guion_v6.json"), encoding="utf-8"))
filas, malas = [], []
for e in G["escenas"]:
    for fr in e["frases"]:
        for clave, texto in fr["cifras"]:
            val = v(clave)
            ok = cuadra(val, texto) and texto in fr["texto"].replace(" ", " ")
            filas.append((e["clave"], "dicha", clave, texto, f"{val:g}", "sí" if ok else "NO"))
            if not ok:
                malas.append((e["clave"], clave, texto, val))

JU = AG["juguete"]
_JM = JU["M"]
_g1, _g2 = sum(r[0] for r in _JM), sum(r[1] for r in _JM)
PAR12 = sum(r[0] * r[1] for r in _JM) / min(_g1, _g2)          # víctimas 1 y 2 del ejemplo: comparten 2 de 2
_run, HOLM_NODF = 0.0, None
for _d in AG["familia"]:
    _run = max(_run, min(1.0, (int(v("famN")) - _d["rango"] + 1) * _d["p"]))
    if _d["id"] == "nodf_v":
        HOLM_NODF = _run
assert abs(HOLM_NODF - 0.263986800659967) < 1e-12   # igual a p_holm de nodf_v (F25, lz_emp) en analisis/a02_red/nulo_lazos/tablas/v2_03_correcciones.csv
# (escena, clave o cuenta, texto escrito, valor que lo produce)
ESCRITAS = [
    ("e01", "nVic", "418", v("nVic")), ("e01", "cifLideres", "348", v("cifLideres")), ("e01", "cifFirmantes", "70", v("cifFirmantes")),
    ("e02", "nVic", "418", v("nVic")), ("e02", "cifMedios", "11", v("cifMedios")), ("e02", "nCeldas", "4 598", v("nCeldas")),
    ("e02", "nUnos", "1 075", v("nUnos")), ("e02", "nCeros", "3 268", v("nCeros")), ("e02", "nNA", "255", v("nNA")),
    ("e03", "nSinNota", "64", v("nSinNota")), ("e03", "pSinNota", "15,3", v("pSinNota")), ("e03", "nCotaInf", "28", v("nCotaInf")),
    ("e03", "cifSinNotaConSinObservar", "36", v("cifSinNotaConSinObservar")),
    ("e04", "cifSinNota", "64", v("cifSinNota")), ("e04", "cifSinNotaPct", "15,3", v("cifSinNotaPct")), ("e04", "cifCotaInferior", "28", v("cifCotaInferior")),
    ("e04", "cifEscenarioAbajoMin", "53", v("cifEscenarioAbajoMin")),
    ("e04", "cifEscenarioArribaMax", "68", v("cifEscenarioArribaMax")), ("e04", "senEscenarioMinimo", "23", v("senEscenarioMinimo")),
    ("e05", "aporte del par de víctimas 1 y 2: 2/2 (recalculado de juguete_matriz.csv)", "1", PAR12),
    ("e05", "aportes de los 6 pares de medios (datos_v6.py)", "3,75", JU["aporte_medios"]),
    ("e05", "aportes de los 21 pares de víctimas (datos_v6.py)", "12,5", JU["aporte_victimas"]),
    ("e05", "suma de aportes", "16,25", JU["aporte_medios"] + JU["aporte_victimas"]),
    ("e05", "pares (también dicho)", "27", JU["pares_medios"] + JU["pares_victimas"]), ("e05", "jugNodfObs", "60,19", v("jugNodfObs")),
    ("e05", "jugMatrices", "188", v("jugMatrices")), ("e05", "jugLlegan", "24", v("jugLlegan")), ("e05", "jugNodfMedia", "55,38", v("jugNodfMedia")),
    ("e06", "anioNucleoNodfVic", "56,20", v("anioNucleoNodfVic")), ("e06", "redNodfNulo", "56,97", v("redNodfNulo")),
    ("e06", "redNodfObs", "56,21", v("redNodfObs")), ("e06", "nulB", "20 000", v("nulB")),
    ("e06", "aristasMascaraRed", "1 042", v("aristasMascaraRed")), ("e06", "celdasSinObservarMascaraRed", "288", v("celdasSinObservarMascaraRed")),
    ("e06", "redNodfP (p bilateral)", "0,0187", v("redNodfP")),
    ("e06", "p de Holm de nodf_v (rango 12; recalculado de fig05b_datos.csv)", "0,264", HOLM_NODF),
    ("e07", "anioNucleoHomHecho × 1000", "2,23", 1000 * v("anioNucleoHomHecho")), ("e07", "anioNucleoHomHechoMedia × 1000", "1,81", 1000 * v("anioNucleoHomHechoMedia")),
    ("e07", "anioNucleoHomRegion", "0,233", v("anioNucleoHomRegion")), ("e07", "anioNucleoHomRegionMedia", "0,223", v("anioNucleoHomRegionMedia")),
    ("e07", "anioNucleoCercania", "44", v("anioNucleoCercania")), ("e07", "anioNucleoCercaniaMedia", "20,9", v("anioNucleoCercaniaMedia")),
    ("e07", "vdZHecho", "6,8", v("vdZHecho")), ("e07", "vdZRegion", "7,3", v("vdZRegion")), ("e07", "vdZCercania", "7,7", v("vdZCercania")),
    ("e07", "cifHechosVariasVictimas", "12", v("cifHechosVariasVictimas")), ("e07", "nulB", "20 000", v("nulB")),
    ("e08", "famN", "25", v("famN")), ("e08", "famBonf", "0,002", v("famBonf")), ("e08", "famHolmDenom", "22", v("famHolmDenom")),
    ("e08", "famN - 1 (umbral del segundo)", "24", v("famN") - 1), ("e08", "famN - 2 (umbral del tercero)", "23", v("famN") - 2),
    ("e08", "famHolmCuarto", "0,00227", v("famHolmCuarto")), ("e08", "vdPSinRegMin", "0,0021", v("vdPSinRegMin")),
    ("e08", "vdPSinRegMax (vdPSinReg: cadena de lazos)", "0,0023", v("vdPSinReg")), ("e08", "pruebas que no se listan", "21", v("famN") - 4),
    ("e09", "cifCercAristasSuRegion", "44", v("cifCercAristasSuRegion")), ("e09", "cifCercAristas", "156", v("cifCercAristas")),
    ("e09", "cifCercPctAristas", "28,2", v("cifCercPctAristas")), ("e09", "cifCercPctAristasNulo", "13,4", v("cifCercPctAristasNulo")),
    ("e09", "nulB", "20 000", v("nulB")), ("e09", "cifCercOR", "9,1", v("cifCercOR")), ("e09", "cercORInfHechos", "5,0", v("cercORInfHechos")),
    ("e09", "cifCercORsupHechos", "17,6", v("cifCercORsupHechos")), ("e09", "cercBoot", "1 000", v("cercBoot")),
    ("e10", "nSinNota (máscara de la red)", "64", AG["gof"]["sin_nota"]["obs"]), ("e10", "gofB", "500", v("gofB")),
    ("e10", "gofMdosSinNotaLo", "57,5", v("gofMdosSinNotaLo")), ("e10", "gofMdosSinNotaHi", "86,0", v("gofMdosSinNotaHi")),
    ("e10", "nSinNota", "64", v("nSinNota")),
    ("e10", "gCoincObs (fig06a_datos.csv)", "0,98", AG["gof"]["coincidencia_hecho"]["obs"]),
    ("e10", "coincidencia simulada por Lσ, media (fig06a_datos.csv)", "0,10", AG["gof"]["coincidencia_hecho"]["M2"][1]),
    ("e10", "cifCoincidenciaFilaIgual", "42", v("cifCoincidenciaFilaIgual")),
    ("e10", "cifParesVictimasMismoHecho", "43", v("cifParesVictimasMismoHecho")),
    ("e11", "nConNota", "354", v("nConNota")), ("e11", "cifMedios", "11", v("cifMedios")), ("e11", "nSinNota", "64", v("nSinNota")),
    ("e11", "nCotaInf", "28", v("nCotaInf")), ("e11", "capMt", "6,1", v("capMt")), ("e11", "capMcero", "12,0", v("capMcero")),
    ("e11", "capLC", "17", v("capLC")), ("e11", "capChao", "52,3", v("capChao")), ("e11", "capDarroch", "66,5", v("capDarroch")),
    ("e11", "capCob", "68,5", v("capCob")), ("e11", "capRasch", "96,3", v("capRasch")),
    ("e11", "intervalos que contienen 64 (Figura 6b)", "4", AG["captura_contienen"]),
    ("e12", "nSinNota", "64", v("nSinNota")), ("e12", "nVic", "418", v("nVic")), ("e12", "pSinNota", "15,3", v("pSinNota")),
    ("e12", "nCotaInf", "28", v("nCotaInf")),
]
for esc, clave, texto, val in ESCRITAS:
    ok = cuadra(val, texto)
    filas.append((esc, "escrita", clave, texto, f"{val:g}", "sí" if ok else "NO"))
    if not ok:
        malas.append((esc, clave, texto, val))
# la suma del ejemplo da el NODF total
assert abs(100 * (JU["aporte_medios"] + JU["aporte_victimas"]) / 27 - v("jugNodfObs")) < 1e-6
assert (_g1, _g2) == (3, 2)


def densidad(g):
    toks = [x for e in g["escenas"] for fr in e["frases"] for x in re.findall(r"\d+(?:[ ,]\d+)*", fr["texto"])]
    distintos = {x for x in toks if x not in ("2024", "2025")}
    d = sum(e["dur"] for e in g["escenas"])
    return len(toks), d, 60 * len(toks) / d, len(distintos), 60 * len(distintos) / d


n6, d6, r6, u6, ru6 = densidad(G)
L = ["# Comprobación de cifras del video v6", "",
     "Registro: `cifras/cifras.csv` y `resultados/cifras_generadas/cifras_sensibilidad.csv`; para la "
     "Figura 4 y la Figura 6b, sus `_datos.csv` (mismas claves). «dicha»: en la voz y el subtítulo; «escrita»: en pantalla.", "",
     f"Números en los subtítulos de la v6: {n6} apariciones en {d6:.1f} s ({r6:.1f} por minuto, contando cada término de las "
     f"cuentas que se enseñan, como 0,05/25); valores distintos sin contar los años: {u6} ({ru6:.1f} por minuto)."]
if os.path.exists(V51):
    n5, d5, r5, u5, ru5 = densidad(json.load(open(V51, encoding="utf-8")))
    L[-1] += f" En la 5.1: {n5} apariciones en {d5:.1f} s ({r5:.1f} por minuto); {u5} valores distintos ({ru5:.1f} por minuto)."
L += ["", f"Filas: {len(filas)}; no cuadran: {len(malas)}.", "", "| Escena | Dónde | Clave o cuenta | Texto | Valor del registro | Cuadra |", "|---|---|---|---|---|---|"]
L += [f"| {a} | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in filas]
open(os.path.join(A, "..", "comprobacion_cifras_v6.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print(f"{len(filas)} cifras comprobadas; no cuadran {len(malas)}: {malas}")
print(L[4])
sys.exit(1 if malas else 0)
