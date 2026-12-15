# verificar_texto_privacidad.py: comprueba que Laboratorio_Texto_Red_v2.html y datos_texto/*.json no llevan datos
# de personas ni de notas individuales.
#   1. Ningún nombre completo de la lista de nombres (archivo local, fuera del repositorio; se pasa con --nombres)
#      ni ningún par de palabras consecutivas de un nombre aparece en el HTML ni en los JSON.
#   2. Ningún término de la red ni de las barras coincide con un municipio de la tabla de víctimas del repositorio.
#      Los términos que coinciden con una palabra suelta de algún nombre se listan para revisión a mano.
#   3. Ni direcciones web, ni fechas completas, ni identificadores de víctima, ni el medio de cada nota del mapa.
# Uso: python -I -X utf8 verificar_texto_privacidad.py --nombres RUTA_LISTA_LOCAL [--repo RUTA_DEL_REPOSITORIO]
import csv, json, os, re, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(AQUI, "..", ".."))
if "--repo" in sys.argv:
    REPO = sys.argv[sys.argv.index("--repo") + 1]
NOMBRES = sys.argv[sys.argv.index("--nombres") + 1] if "--nombres" in sys.argv else None
HTML = os.path.join(os.path.dirname(AQUI), "Laboratorio_Texto_Red_v2.html")


def norm(s):
    s = unicodedata.normalize("NFD", str(s).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9ñ]+", " ", s).strip()


textos = {"html": open(HTML, encoding="utf-8").read()}
for n in sorted(os.listdir(os.path.join(AQUI, "datos_texto"))):
    textos[n] = open(os.path.join(AQUI, "datos_texto", n), encoding="utf-8").read()
planos = {k: " " + norm(v) + " " for k, v in textos.items()}
fallos = []

# 1. nombres
if NOMBRES:
    completos, pares, sueltas = set(), set(), set()
    with open(NOMBRES, encoding="utf-8-sig") as h:
        for f in csv.DictReader(h):
            t = norm(f.get("nombre", "")).split()
            if len(t) >= 2:
                completos.add(" ".join(t))
                pares.update(" ".join(t[i:i + 2]) for i in range(len(t) - 1) if len(t[i]) > 2 and len(t[i + 1]) > 2)
            sueltas.update(x for x in t if len(x) >= 4)
    for k, v in planos.items():
        c = [x for x in completos if " " + x + " " in v]
        p = [x for x in pares if " " + x + " " in v]
        if c or p:
            fallos.append("%s: %d nombres completos y %d pares de nombre" % (k, len(c), len(p)))
    print("nombres revisados: %d completos, %d pares" % (len(completos), len(pares)))
else:
    sueltas = set()
    print("AVISO: sin --nombres no se revisan los nombres de la lista")

# 2. términos frente a municipios y a palabras de nombres
red = json.loads(textos["red_terminos.json"])
pal = json.loads(textos["palabras_distintivas.json"])
terminos = {n["termino"] for n in red["nodos"]} | {t["termino"] for c in pal["contrastes"] for t in c["lado_a"] + c["lado_b"]}
munis, dptos = set(), set()
with open(os.path.join(REPO, "datos", "base", "victimas_v10.csv"), encoding="utf-8-sig") as h:
    for f in csv.DictReader(h):
        munis.add(norm(f["municipio"])); dptos.add(norm(f["departamento"]))
choca = sorted(t for t in terminos if norm(t) in munis)
if choca:
    fallos.append("términos que son municipios: %s" % choca)
revisar = sorted(t for t in terminos if norm(t) in sueltas)
print("términos revisados: %d; coinciden con una palabra suelta de algún nombre (revisar a mano): %s" % (len(terminos), revisar))
print("términos que son departamentos (se conservan): %s" % sorted(t for t in terminos if norm(t) in dptos))

# 3. otros identificadores
mapa = json.loads(textos["mapa_notas.json"])
if any("medio" in p for p in mapa["puntos"]):
    fallos.append("el mapa trae el medio de cada nota")
for k, v in textos.items():
    for nombre, rx in (("dirección web", r"https?://|www\."), ("fecha completa", r"\b20[12]\d-[01]\d-[0-3]\d\b"),
                       ("identificador de víctima", r"\b[LF]20[12]\d_\d{3}\b")):
        if re.search(rx, v):
            fallos.append("%s: %s" % (k, nombre))
print("\n".join("FALLA " + f for f in fallos) if fallos else "Privacidad: sin hallazgos.")
sys.exit(1 if fallos else 0)
