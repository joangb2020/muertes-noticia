# construir_laboratorio_red.py: arma laboratorio/Laboratorio_Muertes_Noticia_v4.html (laboratorio de la red) desde
# construir/plantilla_red.html y los datos del repositorio. No usa red ni bibliotecas fuera de la estándar.
#
# Lee (rutas relativas a la raíz del repositorio):
#   datos/base/victimas_v10.csv, datos/base/celdas_v10.csv        matriz del núcleo (418 víctimas por 11 medios)
#   cifras/cifras.csv                                              registro de cifras (clave, valor, texto)
#   resultados/para_figuras/juguete_matriz.csv, juguete_enumeracion.csv, juguete_resumen.csv   (Figura 3a y 3b)
#   resultados/para_figuras/nulo_lazos_estadisticos.csv            NODF total de las 20 000 redes del nulo (Figura 3c)
#   figuras/salida/fig03_datos.csv                                  banda del 95 % del nulo (Figura 3c), para comprobarla
#   figuras/salida/fig05b_datos.csv                                 los 25 contrastes de la familia (Figura 5b)
#   figuras/salida/fig07_datos.csv                                  masacres y hechos de la lista por medio (Figura 7a)
#
# Escribe solo atributos ya admitidos por víctima: identificador interno, rol, sector, año y mes, región, departamento y
# número de víctimas del hecho. Ningún nombre, municipio, día, coordenada, titular, texto ni dirección de nota. La ficha
# que se ve al pasar el puntero omite por defecto el identificador, el mes y el departamento (tecla F para verlos).
#
# Uso, desde la raíz del repositorio o desde cualquier sitio:
#   python -I -X utf8 laboratorio/construir/construir_laboratorio_red.py [--repo RAIZ] [--salida ARCHIVO.html]
import csv, itertools, json, os, random, re, sys
from collections import Counter, defaultdict

AQUI = os.path.dirname(os.path.abspath(__file__))


def arg(nombre, defecto):
    return sys.argv[sys.argv.index(nombre) + 1] if nombre in sys.argv else defecto


REPO = os.path.abspath(arg("--repo", os.path.join(AQUI, "..", "..")))
SALIDA = os.path.abspath(arg("--salida", os.path.join(AQUI, "..", "Laboratorio_Muertes_Noticia_v4.html")))
PLANTILLA = os.path.join(AQUI, "plantilla_red.html")
BASE = os.path.join(REPO, "datos", "base")
PF = os.path.join(REPO, "resultados", "para_figuras")
FS = os.path.join(REPO, "figuras", "salida")


def leer(ruta):
    with open(ruta, encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


# ---------------------------------------------------------------- registro de cifras
REG = {r["clave"]: r for r in leer(os.path.join(REPO, "cifras", "cifras.csv"))}


def texto_reg(k, prof=0):
    t = REG[k]["texto"].strip()
    m = re.fullmatch(r"\\([A-Za-z]+)", t)
    if m and prof < 3:
        return texto_reg(m.group(1), prof + 1)
    t = t.replace("{,}", ",").replace("\\,", " ").replace("$-$", "−").replace("$", "")
    assert "\\" not in t and "{" not in t, (k, t)
    return t


def valor(k):
    return float(REG[k]["valor"])


# ---------------------------------------------------------------- matriz del núcleo
MEDIOS11 = {"caracol": "Caracol Radio", "infobae": "Infobae", "blu": "Blu Radio", "espectador": "El Espectador",
            "vanguardia": "Vanguardia", "heraldo": "El Heraldo", "colombiainforma": "Colombia Informa",
            "lasilla": "La Silla Vacía", "cambio": "Cambio", "las2orillas": "Las2orillas", "verdadabierta": "Verdad Abierta"}
CAPA = {"caracol": 0, "infobae": 0, "blu": 0, "espectador": 0, "cambio": 0, "heraldo": 1, "vanguardia": 1,
        "lasilla": 2, "las2orillas": 2, "colombiainforma": 2, "verdadabierta": 2}
SECTORES = ["comunal", "indigena", "politico", "campesino_amb", "sindical", "otros", "firmante"]
CAT_SECTOR = ["comunal", "indígena", "político", "campesino o ambiental", "sindical", "otros sectores", "firmante de paz"]
REGIONES = ["Suroccidente", "Centro, sur y oriente", "Antioquia y Chocó", "Nororiente", "Caribe"]
FECHA_HERALDO = "2024-09-06"   # máscara de la red (analisis/comun/red_comun.R, mascara_simetrica)

vict = [r for r in leer(os.path.join(BASE, "victimas_v10.csv")) if r["anio"] in ("2024", "2025")]
assert len(vict) == 418
dpto_nombre = {}
for r in vict:   # el departamento viene escrito de varias formas; se unifica por divipola_dpto
    dpto_nombre.setdefault(r["divipola_dpto"], r["departamento"].strip())
    if r["departamento"].strip().endswith("."):
        dpto_nombre[r["divipola_dpto"]] = r["departamento"].strip()
DPTOS = sorted(set(dpto_nombre.values()))
orden = sorted(vict, key=lambda r: r["id_victima"])
random.Random(20261215).shuffle(orden)   # columnas en orden barajado: el orden no dice nada
ids = [r["id_victima"] for r in orden]
VICT = [[r["id_victima"], 0 if r["rol"] == "Líder" else 1, SECTORES.index(r["sector"]), int(r["anio"]),
         int(r["fecha"][5:7]), REGIONES.index(r["region"]), DPTOS.index(dpto_nombre[r["divipola_dpto"]]),
         int(r["victimas_hecho"])] for r in orden]

celdas = {}
for r in leer(os.path.join(BASE, "celdas_v10.csv")):
    if r["anio"] in ("2024", "2025") and r["capa"] == "nacional" and r["marco"] == "once medios":
        celdas[(r["medio"], r["id_victima"])] = {"1.0": "1", "0.0": "0", "": "N"}[r["z_corte"]]
assert len(celdas) == 4598
claves = sorted(MEDIOS11, key=lambda m: (-sum(celdas[(m, v)] == "1" for v in ids), MEDIOS11[m]))
FILAS = ["".join(celdas[(m, v)] for v in ids) for m in claves]
fecha = {r["id_victima"]: r["fecha"] for r in vict}
FILAS_R = []   # máscara de la red: El Heraldo sin observar en todo el tramo sin mapa del sitio
for m, f in zip(claves, FILAS):
    FILAS_R.append("".join("N" if (m == "heraldo" and v.startswith(("L2024", "F2024")) and fecha[v] < FECHA_HERALDO) else c
                           for v, c in zip(ids, f)))
assert all(fecha[v][:4] == v[1:5] for v in ids)

# ---------------------------------------------------------------- cifras de control
V, M = len(ids), len(claves)
cuenta = Counter("".join(FILAS)); cuenta_r = Counter("".join(FILAS_R))
grado = [sum(f[j] == "1" for f in FILAS) for j in range(V)]
na_v = [sum(f[j] == "N" for f in FILAS) for j in range(V)]
sin = [j for j in range(V) if grado[j] == 0]
grado_r = [sum(f[j] == "1" for f in FILAS_R) for j in range(V)]
control = {
    "nUnos": cuenta["1"], "nCeros": cuenta["0"], "nNA": cuenta["N"], "nSinNota": len(sin),
    "nCotaInf": sum(na_v[j] == 0 for j in sin), "cifSinNotaConSinObservar": sum(na_v[j] > 0 for j in sin),
    "nConNota": V - len(sin), "cifSimetricaCeldasNota": cuenta_r["1"], "cifSimetricaSinObservar": cuenta_r["N"],
    "senSinObservarSinNota": sum(na_v[j] for j in sin), "cifGradoUno": sum(g == 1 for g in grado),
    "cifGradoDosACinco": sum(2 <= g <= 5 for g in grado), "cifGradoSeisOMas": sum(g >= 6 for g in grado),
    "gSeisSim": sum(g >= 6 for g in grado_r), "cifLideres": sum(v[1] == 0 for v in VICT),
    "cifFirmantes": sum(v[1] == 1 for v in VICT), "cifHechosVariasVictimas": len({r["id_hecho"] for r in vict if int(r["victimas_hecho"]) > 1}),
    "perfilHechoVariasN": sum(v[7] > 1 for v in VICT), "nHechos": len({r["id_hecho"] for r in vict}),
}
for j_reg, nom in ((4, "Caribe"), (3, "Nororiente"), (0, "Suroccidente")):
    n = sum(v[5] == j_reg for v in VICT); s = sum(VICT[j][5] == j_reg for j in sin)
    control["perfil" + nom + "N"] = n; control["perfil" + nom + "Sin"] = s
for k, x in control.items():
    assert x == valor(k), (k, x, valor(k))
assert sum(VICT[j][7] > 1 for j in sin) == 0   # las 64: todas en hechos de una sola víctima


def nodf(filas):
    """NODF total como c04_nodf (analisis/comun/red_comun.R): sin observar cuenta como cero, sin víctimas de grado 0."""
    X = [[1 if c == "1" else 0 for c in f] for f in filas]
    cols = [j for j in range(len(X[0])) if any(x[j] for x in X)]
    filas_s = [frozenset(j for j in cols if x[j]) for x in X]
    cols_s = [frozenset(i for i in range(len(X)) if X[i][j]) for j in cols]

    def par(S):
        s = 0.0
        for a in S:
            for b in S:
                if len(a) > len(b) > 0:
                    s += len(a & b) / len(b)
        return 100 * s, len(S) * (len(S) - 1) / 2

    sf, nf = par(filas_s); sc, nc = par(cols_s)
    return (sf + sc) / (nf + nc), sc / nc, sf / nf


nodf_r, nodf_rv, nodf_rm = nodf(FILAS_R)
assert abs(nodf_r - valor("redNodfObs")) < 1e-6, (nodf_r, valor("redNodfObs"))
assert abs(nodf_rv - valor("anioNucleoNodfVic")) < 1e-6 and abs(nodf_rm - valor("anioNucleoNodfMed")) < 1e-6
nodf_base = nodf(FILAS)[0]

# cercanía regional con la máscara de la red: aristas de los dos diarios regionales con víctimas de su región
SEDE = {"heraldo": 4, "vanguardia": 3}
ar = [(i, j) for i, m in enumerate(claves) if m in SEDE for j in range(V) if FILAS_R[i][j] == "1"]
assert len(ar) == valor("cifCercAristas") and sum(VICT[j][5] == SEDE[claves[i]] for i, j in ar) == valor("cifCercAristasSuRegion")

# ---------------------------------------------------------------- nulo del artículo (20 000 redes, Figura 3c)
vn = [float(r["v_nodf"]) for r in leer(os.path.join(PF, "nulo_lazos_estadisticos.csv"))]
assert len(vn) == valor("nulB")
media_nulo = sum(vn) / len(vn)
assert abs(media_nulo - valor("redNodfNulo")) < 1e-6, media_nulo
vs = sorted(vn)
H0, H1, PASO = 55.6, 58.6, 0.05
NULO = {"h0": H0, "paso": PASO, "n": len(vn), "media": media_nulo,
        "q025": vs[int(0.025 * (len(vs) - 1))], "q975": vs[int(0.975 * (len(vs) - 1))],
        "cuentas": [0] * round((H1 - H0) / PASO)}
for x in vn:
    NULO["cuentas"][max(0, min(len(NULO["cuentas"]) - 1, int((x - H0) // PASO)))] += 1
f3 = {r["clave"]: r["valor_dibujado"] for r in leer(os.path.join(FS, "fig03_datos.csv"))}
assert abs(float(f3["nulo_lazos_estadisticos:v_nodf:q025"]) - NULO["q025"]) < 0.01 and abs(float(f3["nulo_lazos_estadisticos:v_nodf:q975"]) - NULO["q975"]) < 0.01
NULO["q025"] = float(f3["nulo_lazos_estadisticos:v_nodf:q025"]); NULO["q975"] = float(f3["nulo_lazos_estadisticos:v_nodf:q975"])
p_obs = min(1, 2 * min((1 + sum(x >= nodf_r for x in vn)) / (len(vn) + 1), (1 + sum(x <= nodf_r for x in vn)) / (len(vn) + 1)))
assert abs(p_obs - valor("redNodfP")) < 1e-9, p_obs

# ---------------------------------------------------------------- ejemplo de juguete (Figura 3a y 3b)
jm = leer(os.path.join(PF, "juguete_matriz.csv"))
jmed = sorted({r["medio"] for r in jm}); jvic = sorted({int(r["victima"]) for r in jm})
JUG = [[0] * len(jvic) for _ in jmed]
for r in jm:
    JUG[jmed.index(r["medio"])][jvic.index(int(r["victima"]))] = int(r["valor"])
jres = {r["medida"]: float(r["valor"]) for r in leer(os.path.join(PF, "juguete_resumen.csv"))}
jen = [round(float(r["nodf"]), 4) for r in leer(os.path.join(PF, "juguete_enumeracion.csv"))]


def enumerar(A):
    """Todas las matrices binarias con los grados de fila y de columna de A (para comprobar el juguete)."""
    rf = [sum(f) for f in A]; cc = [sum(A[i][j] for i in range(len(A))) for j in range(len(A[0]))]
    out, n = [], len(cc)

    def rec(i, resto, acum):
        if i == len(A):
            if not any(resto):
                out.append(acum)
            return
        for S in itertools.combinations([q for q in range(n) if resto[q] > 0], rf[i]):
            nr = resto[:]
            for q in S:
                nr[q] -= 1
            if max(nr) <= len(A) - i - 1:
                rec(i + 1, nr, acum + [[1 if q in S else 0 for q in range(n)]])

    rec(0, cc, [])
    return out


todas = enumerar(JUG)
nj = [nodf(["".join(str(x) for x in f) for f in A])[0] for A in todas]
n0 = nodf(["".join(str(x) for x in f) for f in JUG])[0]
assert len(todas) == valor("jugMatrices") == len(jen), (len(todas), len(jen))
assert abs(n0 - valor("jugNodfObs")) < 1e-9 and abs(sum(nj) / len(nj) - valor("jugNodfMedia")) < 1e-9
assert sum(x >= n0 - 1e-9 for x in nj) == valor("jugLlegan") and abs(max(nj) - n0) < 1e-9
assert sorted(round(x, 4) for x in nj) == sorted(jen)

# ---------------------------------------------------------------- familia de 25 contrastes (Figura 5b)
f5 = {r["clave"]: r for r in leer(os.path.join(FS, "fig05b_datos.csv"))}
FAM = []
for k, r in f5.items():
    m = re.fullmatch(r"v2_03_correcciones:F25:lz_emp:(.+):p", k)
    if not m:
        continue
    s = m.group(1)
    rango, nombre = r["nota"].split("; ", 1)
    pref = "v2_03_contrastes:lz_emp:" + s
    FAM.append([int(rango.split()[1]), nombre, float(r["valor_dibujado"]),
                float(f5[pref + ":bigote_inf"]["valor_dibujado"]), float(f5[pref + ":bigote_sup"]["valor_dibujado"]),
                int(float(f5["v2_03_correcciones:F25:lz_emp:" + s + ":pasa_holm"]["valor_dibujado"])),
                "0 de" in f5[pref + ":bigote_inf"]["nota"]])
FAM.sort()
assert len(FAM) == valor("famN") == 25 and [f[0] for f in FAM] == list(range(1, 26))
N25 = len(FAM)
holm, sigue = [], True
for k, f in enumerate(FAM, 1):
    sigue = sigue and f[2] <= 0.05 / (N25 - k + 1)
    holm.append(int(sigue))
assert holm == [f[5] for f in FAM] and sum(holm) == 3
assert sum(f[2] <= valor("famBonf") for f in FAM) == 3
assert abs(FAM[3][2] - valor("vdPSinReg")) < 5e-5 and FAM[3][2] > 0.05 / valor("famHolmDenom")
assert abs(FAM[11][2] - valor("redNodfP")) < 1e-9 and FAM[11][1] == "NODF total"
FAM = [[f[1], f[2], f[3], f[4], f[6]] for f in FAM]

# ---------------------------------------------------------------- masacres (Figura 7a), solo agregados por medio
f7 = {r["clave"]: r["valor_dibujado"] for r in leer(os.path.join(FS, "fig07_datos.csv"))}
MAS = []
for m in claves:
    a = "m11_por_medio:2024-2025:%s:hecho de la lista:" % m; b = "base_celdas_masacres:2024-2025:%s:" % m
    suma = f7[a + "sum"]
    MAS.append([MEDIOS11[m], CAPA[m], int(f7[a + "size"]), None if suma == "<5" else int(suma),
                int(f7[b + "observadas"]), int(f7[b + "con_nota"])])
    for obs, con in ((MAS[-1][2], MAS[-1][3]), (MAS[-1][4], MAS[-1][5])):
        assert con is None or 0 <= con <= obs
assert sum(1 for x in MAS if x[3] is None) == 1

# ---------------------------------------------------------------- cifras que usa el código de la página
CLAVES_JS = ["redNodfObs", "redNodfNulo", "redNodfP", "famBonf", "famHolmDenom", "famHolmCuarto", "nulB",
             "cifMasORNucleo", "cifMasORNucleoLo", "cifMasORNucleoHi", "cifMasORComNucleo", "cifMasORComNucleoLo",
             "cifMasORComNucleoHi", "cifMasORRegNucleo", "cifMasORRegNucleoLo", "cifMasORRegNucleoHi",
             "cifMasORAltNucleo", "cifMasORAltNucleoLo", "cifMasORAltNucleoHi", "nSinNota", "nCotaInf", "capChao",
             "jugMatrices", "jugNodfMedia", "jugNodfObs", "jugLlegan"]
CIF = {k: valor(k) for k in CLAVES_JS}
CIF_T = {k: texto_reg(k) for k in CLAVES_JS}

datos = ("/* Datos del núcleo, generados por construir/construir_laboratorio_red.py desde datos/base del repositorio.\n"
         "   FILAS: régimen de observación de la base (recuento): 1 nota, 0 cero, N sin observar.\n"
         "   FILAS_R: máscara de la red (la usan las piezas 2 y 3, como los modelos del artículo).\n"
         "   VICT, una por columna en orden barajado: [identificador interno, rol, sector, año, mes, región, departamento,\n"
         "   víctimas del mismo hecho]. No lleva ningún otro dato de la víctima. */\n"
         "var MEDIOS = " + json.dumps([MEDIOS11[m] for m in claves], ensure_ascii=False) + ";\n"
         "var CAPA_M = " + json.dumps([CAPA[m] for m in claves]) + ";\n"
         "var FILAS = " + json.dumps(FILAS) + ";\n"
         "var FILAS_R = " + json.dumps(FILAS_R) + ";\n"
         "var M = MEDIOS.length, V = FILAS[0].length;\n"
         "var VICT = " + json.dumps(VICT, ensure_ascii=False, separators=(",", ":")) + ";\n"
         "var CATS = " + json.dumps({"sector": CAT_SECTOR, "region": REGIONES, "dpto": DPTOS}, ensure_ascii=False) + ";\n"
         "/* Figura 3c: NODF total de las redes del nulo del artículo, en clases de ancho PASO desde h0. */\n"
         "var NULO = " + json.dumps(NULO) + ";\n"
         "/* Figura 3a: matriz de juguete (medios A a D en filas, víctimas 1 a 8 en columnas). */\n"
         "var JUG = " + json.dumps(JUG) + ";\n"
         "/* Figura 5b: [contraste, p de dos colas, extremo inferior, extremo superior, ninguna red alcanza], por rango. */\n"
         "var FAM = " + json.dumps(FAM, ensure_ascii=False) + ";\n"
         "/* Figura 7a: [medio, capa (0 comercial, 1 regional, 2 independiente), hechos de la lista observados, con nota\n"
         "   (null: casilla de 1 a 4, no se publica), masacres observadas, con nota]. */\n"
         "var MAS = " + json.dumps(MAS, ensure_ascii=False) + ";\n"
         "/* Cifras del registro (cifras/cifras.csv) que usa el código: valor y texto. */\n"
         "var CIF = " + json.dumps(CIF) + ";\n"
         "var CIF_T = " + json.dumps(CIF_T, ensure_ascii=False) + ";\n")

with open(PLANTILLA, encoding="utf-8") as h:
    html = h.read()
assert html.count("/*@@DATOS@@*/") == 1
html = html.replace("/*@@DATOS@@*/\n", datos)
usadas = sorted(set(re.findall(r"\{\{c:([A-Za-z]+)\}\}", html)))
faltan = [k for k in usadas if k not in REG]
assert not faltan, faltan
html = re.sub(r"\{\{c:([A-Za-z]+)\}\}", lambda m: texto_reg(m.group(1)), html)
assert "{{" not in html, html[html.index("{{") - 80: html.index("{{") + 80]
assert "—" not in html and "momios" not in html.lower()
with open(SALIDA, "w", encoding="utf-8", newline="\n") as h:
    h.write(html)
print("escrito", SALIDA, len(html), "caracteres")
print("control:", json.dumps(control, ensure_ascii=False))
print("NODF total con la máscara de la red %.4f (registro %s); con el régimen de la base %.4f" % (nodf_r, texto_reg("redNodfObs"), nodf_base))
print("nulo: media %.4f, banda %.3f a %.3f, p %.4f" % (media_nulo, NULO["q025"], NULO["q975"], p_obs))
print("juguete: %d matrices, media %.2f, máximo %.2f, %d lo alcanzan" % (len(nj), sum(nj) / len(nj), max(nj), sum(x >= n0 - 1e-9 for x in nj)))
print("familia: pasan Holm %d, Bonferroni %d; cuarto p %.5f frente a 0,05/22 = %.5f" % (sum(holm), sum(f[1] <= 0.002 for f in FAM), FAM[3][1], 0.05 / 22))
print("cifras del registro en el texto:", len(usadas))
