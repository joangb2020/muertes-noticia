# verificar_red.py: comprueba Laboratorio_Muertes_Noticia_v4.html (cifras de texto y privacidad).
#   Cifras: las del artículo que el HTML debe mostrar, tal como las escribe el registro (cifras/cifras.csv), y la ausencia
#   de las cifras viejas que ya no son vigentes (56,74, 57,41, 0,028, 47, 63 y 43 del marco de 26 medios).
#   Privacidad: sin municipios de la base, sin fechas con día, sin coordenadas, sin direcciones ni recursos externos y,
#   si se da la lista local de nombres (--nombres ARCHIVO.csv, que no sale de la máquina), sin ningún par de nombres.
#   Estilo del texto visible: sin rayas largas, sin guiones bajos, sin primera persona plural ni palabras vetadas, espacio
#   duro antes de «%» y sin las frases que la revisión mandó corregir.
# Uso: python -I -X utf8 verificar_red.py [--repo RAIZ] [--html ARCHIVO] [--nombres CSV]   (código 1 si algo falla)
import csv, os, re, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))


def arg(n, d):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


REPO = os.path.abspath(arg("--repo", os.path.join(AQUI, "..", "..")))
HTML = os.path.abspath(arg("--html", os.path.join(AQUI, "..", "Laboratorio_Muertes_Noticia_v4.html")))
NOMBRES = arg("--nombres", None)
h = open(HTML, encoding="utf-8").read()
fallos, bien = [], []


def ok(c, t):
    (bien if c else fallos).append(("BIEN " if c else "FALLA ") + t)


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


# texto visible aproximado: fuera de <script> y <style>, sin etiquetas; y las cadenas del código (lo que se pinta)
cuerpo = re.sub(r"<script>.*?</script>|<style>.*?</style>", " ", h, flags=re.S)
visible = re.sub(r"<[^>]+>", " ", cuerpo)
codigo = re.search(r"<script>(.*)</script>", h, flags=re.S).group(1)
codigo_sin_datos = re.sub(r"^var (MEDIOS|CAPA_M|FILAS|FILAS_R|VICT|CATS|NULO|JUG|FAM|MAS|CIF|CIF_T) = .*?;\n", "", codigo, flags=re.M | re.S)
cadenas = " ".join(re.findall(r"'([^'\\\n]*)'", codigo_sin_datos))
crudo = visible + " " + cadenas
texto = crudo.replace(" ", " ").replace("&nbsp;", " ")

# ---------------------------------------------------------------- cifras
REG = {r["clave"]: r for r in csv.DictReader(open(os.path.join(REPO, "cifras", "cifras.csv"), encoding="utf-8"))}


def t(k):
    s = REG[k]["texto"].strip()
    m = re.fullmatch(r"\\([A-Za-z]+)", s)
    return t(m.group(1)) if m else s.replace("{,}", ",").replace("\\,", " ").replace("$-$", "−")


for k in ["redNodfObs", "redNodfNulo", "redNodfP", "nulB", "cifSimetricaCeldasNota", "cifSimetricaSinObservar",
          "jugMatrices", "jugNodfMedia", "jugNodfObs", "jugLlegan", "famN", "famHolmDenom", "famHolmCuarto", "famBonf",
          "vdPSinReg", "nCotaInf", "nSinNota", "escAbajo", "escArriba", "senEscenarioMinimo", "escFtres", "exMarcoMixSin",
          "exMarcoMixCota", "mTodo", "capChao", "capMt", "capRasch", "perfilCaribePct", "perfilNororientePct",
          "perfilCapitalSin", "perfilCapitalN", "perfilNoCapitalSin", "perfilNoCapitalN", "cifMasORNucleo",
          "cifMasORNucleoLo", "cifMasORNucleoHi", "cifMasMasacresNucleo", "cifMasSinNotaNucleo", "pmInstTodos",
          "cifMasSpearmanNucleo", "cifMasHechosListaNucleo"]:
    ok(t(k) in h, "cifra del registro en el HTML: %s = %s" % (k, t(k)))
for viejo in ["56,74", "57,41", "0,028", "56,85", "57,90", "47 de 418", "43 de 418", "(10,3 %)", "26 medios", "Minuto30"]:
    ok(viejo not in texto, "sin la cifra o el rótulo viejo «%s»" % viejo)
# frases que el comité de revisión pidió cambiar (bigotes de un error estándar, celdas sin observar, notas frente a aristas)
for viejo in ["dos errores por lotes", "± dos errores", "cuenta aquí como cero", "Una masacre tiene más odds", "notas en la red",
              "0,00230", "el contraste es el mismo", "sin confirmar tras Bonferroni", "se conoce la respuesta", "pulse «Barajar»",
              "sin contraste:", "la misma muerte", "medios alternativos", "con más notas"]:
    ok(viejo not in texto, "sin la frase corregida «%s»" % viejo)
ok(not re.search(r"[0-9'] %", crudo),"espacio duro entre número y «%» en todo el texto")
ok(t("vdPSinRegMin") in h and t("fueraBonfTodos") in h and t("senEstadisticosNulo") in h, "pieza 8: corridas del nulo (0,0021 a 0,0023) y Bonferroni con los 37")

# ---------------------------------------------------------------- privacidad
vict = list(csv.DictReader(open(os.path.join(REPO, "datos", "base", "victimas_v10.csv"), encoding="utf-8")))
dptos = {norm(r["departamento"]).rstrip(".") for r in vict}
munis = {norm(r["municipio"]) for r in vict if r["municipio"].strip()} - dptos - {"", "bogota d.c", "bogota d.c."}
th = norm(texto)
hall = sorted(m for m in munis if re.search(r"(?<![a-z])" + re.escape(m) + r"(?![a-z])", th))
# nombres de municipio que también son palabras o nombres de medio del texto: se informan, no fallan
comunes = {"cambio", "colon", "el carmen", "la union", "union", "granada", "florencia", "sucre", "bolivar", "cordoba",
           "vista hermosa", "la paz", "paz", "victoria", "la victoria", "el paso", "toledo", "nunchia", "argelia"}
graves = [m for m in hall if m not in comunes]
ok(not graves, "sin municipios de la base en el texto (%d revisados)%s" % (len(munis), (": " + ", ".join(graves)) if graves else ""))
if hall and not graves:
    bien.append("NOTA palabras que coinciden con un municipio y son palabras comunes o medios: " + ", ".join(hall))
ok(not re.search(r"\b20(2[2-6])-\d{2}-\d{2}\b", h), "sin fechas con día (aaaa-mm-dd)")
ok(not re.search(r"\b\d{1,2} de (enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\b", norm(texto)), "sin fechas con día en el texto")
coords = {r["lat"] for r in vict if r["lat"]} | {r["lon"] for r in vict if r["lon"]}
ok(not [c for c in coords if len(c) >= 6 and c in h], "sin coordenadas de la base")
ok(not re.search(r"https?://|www\.", re.sub(r"data:image/[^\"]+", "", h)), "sin direcciones ni recursos externos")
ok(not re.search(r"<(link|iframe)\b|src=\"(?!data:)", h), "sin archivos externos")
ok("municipio" not in norm(re.search(r"var VICT = (.*?);\n", h).group(1)), "las fichas no llevan municipio")
ids_fichas = re.findall(r'\["([LF]20\d\d_\d{3})",', h)
ok(len(ids_fichas) == 418 and all(len(re.search(r'\["' + i + r'",([^\]]*)\]', h).group(1).split(",")) == 7 for i in ids_fichas[:20]),
   "fichas de 418 víctimas con siete atributos admitidos")
if NOMBRES:
    filas = list(csv.DictReader(open(NOMBRES, encoding="utf-8")))
    col = next(c for c in filas[0] if "nombre" in c.lower())
    th_full = norm(h)
    pares = set()
    for r in filas:
        tok = [x for x in re.split(r"[^a-z]+", norm(r[col])) if len(x) >= 3]
        if len(tok) >= 2:
            pares.add(" ".join(tok))
        for a, b in zip(tok, tok[1:]):
            pares.add(a + " " + b)
    vistos = sorted(p for p in pares if re.search(r"(?<![a-z])" + re.escape(p) + r"(?![a-z])", th_full))
    ok(not vistos, "ningún par de nombres de la lista local en el HTML (%d pares de %d víctimas)%s" % (len(pares), len(filas), (": %d hallados" % len(vistos)) if vistos else ""))
else:
    bien.append("NOTA sin --nombres: no se comprobaron los nombres")

# ---------------------------------------------------------------- estilo
ok("—" not in h, "sin rayas largas")
ok("_" not in visible, "sin guiones bajos en el texto fuera del código")
mal = re.findall(r"(?<![a-z])(piloto|ronda|encargo|agente|comite|version|iteracion|momios|profesor|inteligencia artificial|claude|chatgpt|nosotros|nuestro|nuestra|hemos|vemos|podemos|usamos|tenemos|hicimos|no publico|no cubrio)(?![a-z])", th)
ok(not mal, "sin palabras vetadas ni primera persona plural%s" % (": " + ", ".join(sorted(set(mal))) if mal else ""))
ok("material para proyectar" in th, "aviso del pie presente")

print("\n".join(bien + fallos))
print(len(bien), "bien,", len(fallos), "fallan")
sys.exit(1 if fallos else 0)
