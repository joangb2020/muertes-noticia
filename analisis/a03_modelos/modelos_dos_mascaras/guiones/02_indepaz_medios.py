# G1, paso 02: cuántos medios nombran a Indepaz, desde el corpus de texto local.
# Réplica en Python de entrega_v14/calculo/c06 (corpus.R: leer_pares y extraer_corpus; calculo.R: T1), en solo lectura:
#   nota sustantiva = par con codigo_final 1 y fuera_ventana distinto de 1, sin Pulzo; una fila por id_nota (medio, capa y año
#   de su primer par); cuerpo = párrafos con papel «cuerpo» de 02_datos/intermedios/corpus_v10/texto_LOCAL; universo U = notas con
#   texto y 80 palabras de cuerpo o más; nombra a Indepaz = la expresión de c06 en el cuerpo o en el titular (minúsculas, sin tildes).
# Se corre con las dos bases (cerrada v10 y ampliada v12) para ver cuál reproduce las 2 935 notas y el 34,8 %.
# Salida: tablas/02_indepaz_por_medio.csv (agregados, casillas de 1 a 4 como «<5»), salidas/02_indepaz.txt (por consola).
# Uso: python -I -X utf8 02_indepaz_medios.py
import csv, gzip, json, os, re, sys, unicodedata
from collections import Counter, defaultdict

MN = "<raiz_de_trabajo>"
G1 = MN + "/<carpeta_de_estudios_2>/modelos_dos_mascaras"
CORPUS = MN + "/02_datos/intermedios/corpus_v10/texto_LOCAL"
BASES = {"cerrada_v10": MN + "/02_datos/base_v10_cerrada/pares_v10.csv",
         "ampliada_v12": MN + "/02_datos/base_v12_ampliada/pares_v10.csv"}
RX_IND = re.compile(r"indepaz|instituto de estudios para el desarrollo y la paz")
csv.field_size_limit(10**9)


def sin_tildes(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")


def leer_nota(i):
    f = os.path.join(CORPUS, i[:2], i + ".json.gz")
    if not os.path.exists(f):
        return None
    with gzip.open(f, "rt", encoding="utf-8") as h:
        return json.load(h)


def corre(nombre, arch):
    notas = {}
    with open(arch, encoding="utf-8", newline="") as h:
        for r in csv.DictReader(h):
            if r["codigo_final"] != "1" or r["fuera_ventana"] == "1" or r["medio"] == "pulzo":
                continue
            if r["id_nota"] not in notas:
                notas[r["id_nota"]] = (r["medio"], r["capa"], int(r["anio"]))
    U = {}
    medios_con_nota = set()
    for i, (medio, capa, anio) in notas.items():
        medios_con_nota.add(medio)
        d = leer_nota(i)
        if d is None:
            continue
        pa = d.get("parrafos") or []
        cu = "\n".join(p.get("t", "") for p in pa if p.get("papel") == "cuerpo") if isinstance(pa, list) else ""
        palabras = len(re.findall(r"\S+", cu))
        if palabras < 80:
            continue
        cs = sin_tildes(cu.lower()); tt = sin_tildes((d.get("titulo") or "").lower())
        U[i] = (medio, capa, anio, bool(RX_IND.search(cs) or RX_IND.search(tt)))
    n = len(U); p = sum(v[3] for v in U.values()) / max(n, 1)
    por = defaultdict(lambda: [0, 0])
    for medio, capa, anio, ind in U.values():
        por[(medio, capa)][0] += 1; por[(medio, capa)][1] += ind
    anios = sorted({v[2] for v in U.values()})
    medios_U = {k[0] for k in por}
    nombran = {k[0] for k, v in por.items() if v[1] > 0}
    umbral = {k[0] for k, v in por.items() if v[0] >= 20}
    umbral_y_5 = {k[0] for k, v in por.items() if v[0] >= 20 and v[1] >= 5}
    print(f"== {nombre}: notas sustantivas {len(notas)}; medios con nota sustantiva {len(medios_con_nota)}")
    print(f"   universo (80 palabras o más): {n} notas, años {anios[0]} a {anios[-1]}, {len(medios_U)} medios; nombran a Indepaz {100 * p:.1f} %")
    print(f"   medios que nombran a Indepaz al menos una vez: {len(nombran)}")
    print(f"   medios con 20 notas o más (umbral de la figura): {len(umbral)}; de ellos, con 5 o más notas que lo nombran: {len(umbral_y_5)}")
    print(f"   medios del universo que nunca lo nombran: {len(medios_U - nombran)}")
    print(f"   medios con nota sustantiva y ninguna de 80 palabras o más: {sorted(medios_con_nota - medios_U)}")
    filas = []
    for (medio, capa), (nt, ni) in sorted(por.items(), key=lambda kv: -kv[1][0]):
        filas.append({"base": nombre, "medio": medio, "capa": capa, "notas_80_o_mas": nt if nt >= 5 else "<5",
                      "nombran_indepaz": ni if (ni == 0 or ni >= 5) else "<5",
                      "pct": f"{100 * ni / nt:.1f}".replace(".", ",") if (nt >= 20 and (ni == 0 or ni >= 5)) else "",
                      "pasa_umbral_20": nt >= 20, "se_mostraria": nt >= 20 and (ni == 0 or ni >= 5)})
    return filas


todas = []
for nombre, arch in BASES.items():
    if os.path.exists(arch):
        todas += corre(nombre, arch)
with open(G1 + "/tablas/02_indepaz_por_medio.csv", "w", encoding="utf-8", newline="") as h:
    w = csv.DictWriter(h, fieldnames=list(todas[0].keys())); w.writeheader(); w.writerows(todas)
for f in todas:
    print(" ", f)
