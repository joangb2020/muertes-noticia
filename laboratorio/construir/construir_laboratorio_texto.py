# construir_laboratorio_texto.py: arma ../Laboratorio_Texto_Red_v2.html (autocontenido, sin red ni bibliotecas).
#
# Lee:
#   - datos_texto/*.json (agregados del análisis de texto de las 1 142 notas: red de términos, mapa de notas sin el
#     medio de cada nota, palabras distintivas y «quién mata»);
#   - del repositorio, por ruta relativa (../.. desde esta carpeta, o --repo RUTA):
#     analisis/a07_texto_y_grupos/texto_tiempo/tablas/red_palabras_v4.json (nulo de la matriz nota por término) y
#     vocabulario_A_v4.json, vocabulario_B_v4.json (brecha de vocabulario con tres definiciones).
#   - plantilla_texto.html y estilos_texto.css de esta carpeta.
# Comprueba con asserts las cifras de control y filtra el texto visible.
# Uso: python -I -X utf8 construir_laboratorio_texto.py [--repo RUTA_DEL_REPOSITORIO]
import json, os, re, sys, itertools
from statistics import NormalDist

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(AQUI, "..", ".."))
if "--repo" in sys.argv:
    REPO = sys.argv[sys.argv.index("--repo") + 1]
TABLAS = os.path.join(REPO, "analisis", "a07_texto_y_grupos", "texto_tiempo", "tablas")
SALIDA = os.path.join(os.path.dirname(AQUI), "Laboratorio_Texto_Red_v2.html")


def leer(*partes):
    with open(os.path.join(*partes), encoding="utf-8") as h:
        return json.load(h)


RED = leer(AQUI, "datos_texto", "red_terminos.json")
MAPA = leer(AQUI, "datos_texto", "mapa_notas.json")
PAL = leer(AQUI, "datos_texto", "palabras_distintivas.json")
QM = leer(AQUI, "datos_texto", "quien_mata.json")
RV4 = leer(TABLAS, "red_palabras_v4.json")
VA = leer(TABLAS, "vocabulario_A_v4.json")["vocabulario_A"]
VB = leer(TABLAS, "vocabulario_B_v4.json")["comunidad_mayor_brecha"]

# ---------------- red de términos
nodos = RED["nodos"]
ids = {n["id"]: i for i, n in enumerate(nodos)}
N = [[n["termino"], n["notas"], n["comunidad"], n["x"], n["y"]] for n in nodos]
A = [[ids[a["a"]], ids[a["b"]], a["peso"], a["notas_juntas"], a["esperadas"]] for a in RED["aristas"]]
assert RED["n_notas"] == 1142 and len(N) == 148 and len(A) == 828, (len(N), len(A))

vec = [set() for _ in N]
for a, b, *_ in A:
    vec[a].add(b); vec[b].add(a)
tri = sum(1 for i in range(len(N)) for j, k in itertools.combinations(sorted(vec[i]), 2) if k in vec[j])
pares = sum(len(v) * (len(v) - 1) / 2 for v in vec)
TRANS = tri / pares
DENS = 2 * len(A) / (len(N) * (len(N) - 1))
ENTRE = sum(N[a][2] != N[b][2] for a, b, *_ in A) / len(A)
print("transitividad %.4f triangulos %d densidad %.3f entre comunidades %.3f" % (TRANS, tri // 3, DENS, ENTRE))
assert round(TRANS, 3) == 0.499 and round(DENS, 3) == 0.076 and round(ENTRE, 3) == 0.326
assert round(RED["modularidad"], 3) == 0.482 and round(RED["modularidad_nula_max"], 3) == 0.271
assert RED["pares_probados"] == 12720 and RED["redes_nulas"] == 500

# contra el repositorio: la misma red
ob = RV4["observada"]
assert ob["aristas"] == len(A) and ob["terminos_con_arista"] == len(N) and ob["comunidades"] == len(RED["comunidades"])
assert abs(ob["modularidad"] - RED["modularidad"]) < 1e-9 and abs(ob["transitividad"] - TRANS) < 1e-9
assert ob["triangulos"] == tri // 3
ni, nc = RV4["nulo_igual_densidad"], RV4["nulo_completo"]
assert ni["modularidad"]["p_superior"] < 0.0021 and ni["transitividad"]["p_superior"] < 0.0021  # 1 / 501: ninguna
assert (round(ni["modularidad"]["nulo_media"], 3), round(ni["modularidad"]["nulo_max"], 3)) == (0.314, 0.335)
assert (round(ni["transitividad"]["nulo_media"], 3), round(ni["transitividad"]["nulo_max"], 3)) == (0.124, 0.153)
# p de una cola: (0 + 1) / (B + 1), la resolución de B matrices
assert RV4["B"] == 500 and abs(ni["modularidad"]["p_superior"] - 1 / 501) < 1e-12
assert abs(ni["transitividad"]["p_superior"] - 1 / 501) < 1e-12
MATRIZ = dict(B=RV4["B"], p=ni["modularidad"]["p_superior"],aristasMedia=round(nc["aristas"]["nulo_media"]), aristasMax=nc["aristas"]["nulo_max"],
              mod=dict(m=ni["modularidad"]["nulo_media"], lo=ni["modularidad"]["nulo_p2_5"],
                       hi=ni["modularidad"]["nulo_p97_5"], max=ni["modularidad"]["nulo_max"]),
              tr=dict(m=ni["transitividad"]["nulo_media"], lo=ni["transitividad"]["nulo_p2_5"],
                      hi=ni["transitividad"]["nulo_p97_5"], max=ni["transitividad"]["nulo_max"]))

# brecha de vocabulario con tres definiciones (repositorio)
VOC = dict(a=[100 * VA["publicada"]["firmante"]["uso"], 100 * VA["publicada"]["lider"]["uso"]],
           t=[100 * VA["sin_rol_ni_trayectoria"]["firmante"]["uso"], 100 * VA["sin_rol_ni_trayectoria"]["lider"]["uso"]],
           b=[100 * VB["firmante"]["uso"], 100 * VB["lider"]["uso"]])
difs = [VOC[k][0] - VOC[k][1] for k in "atb"]
VOC["min"], VOC["max"] = min(difs), max(difs)
assert [round(x, 1) for x in VOC["a"] + VOC["t"] + VOC["b"]] == [34.0, 16.0, 27.1, 16.8, 30.2, 21.0], VOC
assert round(VOC["min"]) == 9 and round(VOC["max"]) == 18
# intervalo del 95 % de la diferencia con la primera definición, remuestreando los 308 grupos de hechos
DA = VA["publicada"]["diferencia"]
VOC["dif"], VOC["difLo"], VOC["difHi"] = 100 * DA["valor"], 100 * DA["ic95"][0], 100 * DA["ic95"][1]
assert VA["publicada"]["grupos_de_hechos"] == 308
assert (round(VOC["dif"]), round(VOC["difLo"]), round(VOC["difHi"])) == (18, 13, 23), VOC
cconf = [c for c in RED["comunidades"] if "onflicto" in c["nombre"]][0]
assert round(100 * cconf["uso_medio"]["firmante"], 1) == 34.0 and round(100 * cconf["uso_medio"]["lider"], 1) == 16.0

# colores más separados para proyectar: «El ataque» pasa de menta a violeta y «Hallazgo» a otro gris
# (la plantilla da la variante del tema oscuro)
COLOR_COM = {"#7fbfb5": "#7b3fb0", "#8b929b": "#a3a9b0"}
COM = [dict(id=c["id"], nombre=c["nombre"], color=COLOR_COM.get(c["color"], c["color"]), n=c["n_terminos"],
            uso=c["uso_medio"]) for c in RED["comunidades"]]
DRED = dict(N=N, A=A, com=COM, mod=RED["modularidad"], modNula=RED["modularidad_nula_media"],
            modMax=RED["modularidad_nula_max"], modDe=RED["modularidad_nula_de"], z=RED["z_modularidad"],
            nulas=RED["redes_nulas"], nmi=RED["estabilidad_nmi_semillas"], unaNota=RED["una_nota_por_hecho"],
            pares=RED["pares_probados"], alfa=RED["alfa"], nTerm=RED["n_terminos"],
            sinArista=len(RED["terminos_sin_arista"]), trans=TRANS, dens=DENS, entre=ENTRE, notas=RED["n_notas"],
            matriz=MATRIZ, voc=VOC)

# ---------------- mapa de las notas (sin medio por nota)
assert all(set(p) == {"x", "y", "bloque", "rol", "familia", "anio"} for p in MAPA["puntos"])
CAT = {k: list(MAPA["colores"][k].keys()) for k in ("bloque", "rol", "familia", "anio")}
P = [[p["x"], p["y"], CAT["bloque"].index(p["bloque"]), CAT["rol"].index(p["rol"]),
      CAT["familia"].index(p["familia"]), CAT["anio"].index(str(p["anio"]))] for p in MAPA["puntos"]]
assert len(P) == 1142
assert round(MAPA["vecinos"]["hecho"]["todos"]["obs"], 3) == 0.409 and round(MAPA["vecinos"]["hecho"]["todos"]["azar"], 3) == 0.008
DMAPA = dict(P=P, cat=CAT, col=MAPA["colores"], conteos=MAPA["conteos"], vecinos=MAPA["vecinos"],
             k=MAPA["k_vecinos"], perm=MAPA["permutaciones"], rolv=MAPA["rol_por_vecinos"],
             rolsin=MAPA["rol_por_vecinos_sin_palabras_de_rol"])

# ---------------- palabras distintivas: umbral de Bonferroni = z que deja 0,05 / m en las dos colas
DPAL = dict(remuestras=PAL["remuestras"], c=[])
for c in PAL["contrastes"]:
    zb = NormalDist().inv_cdf(1 - 0.05 / (2 * c["terminos_probados"]))
    assert abs(zb - c["umbral_bonferroni"]) < 1e-6, (zb, c["umbral_bonferroni"])
    for t in c["lado_a"] + c["lado_b"]:
        assert t["pasa_bonferroni"] == (abs(t["z_robusto"]) >= c["umbral_bonferroni"]), t["termino"]
    d = {k: c[k] for k in ("nombre_a", "nombre_b", "n_a", "n_b", "terminos_probados", "umbral_bonferroni",
                           "pasan_bonferroni_z_metodo", "pasan_bonferroni_z_robusto", "subtitulo")}
    d["a"], d["b"] = c["lado_a"], c["lado_b"]
    DPAL["c"].append(d)
assert [c["pasan_bonferroni_z_robusto"] for c in PAL["contrastes"]] == [22, 35, 5]

# ---------------- quién mata
DQM = {k: QM[k] for k in ("n_notas", "grupos_de_hechos", "remuestras", "titular", "cuerpo", "embudo", "variables",
                          "por_grupo", "contrastes")}
assert round(QM["titular"]["Con agente"]["p"], 3) == 0.045 and round(QM["embudo"][0]["p"], 3) == 0.456
assert round(QM["embudo"][1]["p"], 3) == 0.251 and round(QM["embudo"][2]["p"], 3) == 0.068
assert round(QM["por_grupo"]["rol"]["Firmante"]["nombra"]["p"], 3) == 0.714
assert round(QM["por_grupo"]["rol"]["Líder"]["nombra"]["p"], 3) == 0.418
assert round(QM["por_grupo"]["familia"]["Independiente"]["nombra"]["p"], 3) == 0.697
assert round(QM["por_grupo"]["familia"]["Comercial"]["nombra"]["p"], 3) == 0.455
# capas de medios con los nombres del artículo; la comercial suma los cinco de alcance nacional
assert set(QM["por_grupo"]["familia"]) == {"Comercial", "Regional", "Independiente"}
assert MAPA["conteos"]["familia"] == {"Comercial": 849, "Regional": 217, "Independiente": 76}
med = QM["por_grupo"]["medio"]
assert sum(med[m]["nombra"]["n"] for m in ("Caracol Radio", "Blu Radio", "Infobae", "El Espectador")) == 844  # más Cambio (5, omitido por menos de 30)
assert sum(med[m]["nombra"]["n"] for m in ("Vanguardia", "El Heraldo")) == 217
for g in QM["por_grupo"].values():  # casillas de 1 a 4: sin proporción
    for cas in g.values():
        for v in cas.values():
            if isinstance(v.get("k"), int):
                assert not (1 <= v["k"] <= 4), v

NB = " "  # espacio duro antes de «%»
hv = MAPA["vecinos"]["hecho"]["todos"]
assert (round(100 * hv["obs"], 1), round(100 * hv["azar"], 1)) == (40.9, 0.8)
GUION = [
    "Se unen los términos que aparecen juntos más de lo esperado: salen seis comunidades de vocabulario.",
    "La red de palabras no sale del azar con los mismos márgenes: ninguna de las 500 redes del nulo llega a 0,48 de modularidad. Lo que el nulo no descarta es que varias notas cuenten el mismo hecho.",
    "Lo que más acerca a dos notas es el hecho que cuentan: el 40,9" + NB + "% de sus vecinos cuenta el mismo hecho, frente al 0,8" + NB + "% al azar; el medio y el año acercan mucho menos.",
    "Son diferencias de vocabulario entre grupos de notas, descriptivas; en tono pleno solo las que pasan Bonferroni dentro de cada contraste.",
    "El cuerpo nombra un grupo armado en cerca de la mitad de las notas; el titular lleva agente en menos del 5" + NB + "%. Nombrar no es atribuir.",
]
PIE = "1 142 notas de 2024 y 2025 · agregados y un punto por nota, sin identificador ni medio; sin nombres, titulares ni municipios · Material para proyectar; no distribuir"
DATOS = dict(red=DRED, mapa=DMAPA, pal=DPAL, qm=DQM, guion=GUION, pie=PIE)
txt = json.dumps(DATOS, ensure_ascii=False, separators=(",", ":"))

with open(os.path.join(AQUI, "estilos_texto.css"), encoding="utf-8") as h:
    css = h.read()
with open(os.path.join(AQUI, "plantilla_texto.html"), encoding="utf-8") as h:
    html = h.read()
assert "/*CSS_BASE*/" in html and "/*DATOS*/null" in html
html = html.replace("/*CSS_BASE*/", css).replace("/*DATOS*/null", txt)
with open(SALIDA, "w", encoding="utf-8") as h:
    h.write(html)

# texto visible (marcado más cadenas del guion y del pie): reglas de estilo
vis = re.sub(r"<script>.*?</script>", "", html, flags=re.S)
vis = re.sub(r"<style>.*?</style>", "", vis, flags=re.S)
vis = re.sub(r"<[^>]+>", " ", vis) + " ".join(GUION) + PIE
for malo in ("—", "momios", "LLM", "Claude", "GPT", "Kimi", "versión", "piloto", "ronda", "encargo", "agente ",
             "comité", "iteración", "curso", "clase", "profesor", "pendiente", "_", "no cubrió", "no publicó",
             "hemos", "vemos", "nuestro", "nuestra"):
    if malo == "agente ":
        continue  # «agente» es término del análisis (titular con agente)
    assert malo not in vis, malo
print("escrito", SALIDA, len(html), "bytes")
