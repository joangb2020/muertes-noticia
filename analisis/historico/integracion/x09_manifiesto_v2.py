# x09: copia del manifiesto canónico de V1 con las filas de la red frente al nulo pasadas a la cadena de lazos (V2),
# que es la corrida que ahora usan la Tabla 5 del artículo y la Tabla S7. No toca el manifiesto anterior.
# Salida: integracion\MANIFIESTO_CANONICO_v2.csv. Uso: python -I -X utf8 x09_manifiesto_v2.py
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

AQUI = Path(__file__).resolve().parent
V1 = AQUI.parent / "contradicciones" / "MANIFIESTO_CANONICO.csv"
T = AQUI.parent / "nulo" / "tablas"
REF = "lz_emp"


def num(x, d):
    q = Decimal(str(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f"{q:.{d}f}".replace(".", ",").replace("-", "−")


def pv(p):
    p = float(p)
    return num(p, 4) if p < 0.01 else num(p, 3) if p < 0.1 else num(p, 2)


with open(T / "v2_03_contrastes.csv", encoding="utf-8-sig") as f:
    C = {(r["nulo"], r["id"]): r for r in csv.DictReader(f)}
with open(T / "v2_03_global.csv", encoding="utf-8-sig") as f:
    G = {(r["nulo"], r["familia"]): r for r in csv.DictReader(f)}
CIFRA = {"NODF todos los pares": ("nodf_v", 2), "NODF entre medios": ("nodf_fil_v", 2), "asortatividad": ("asort_v", 3),
         "modularidad (mejor de cinco)": ("modularidad", 3), "homofilia por hecho": ("hom_hecho", 4),
         "homofilia por región": ("hom_region", 3), "cercanía regional": ("cercania", 1),
         "homofilia por región sin los dos regionales": ("hom_region_sin_reg", 4), "homofilia por rol": ("hom_rol", 3),
         "homofilia por sector": ("hom_sector", 3), "solo alternativos": ("alt_v", 1),
         "S (suma de z² frente al nulo de grados)": ("pares_v", 1)}
GUION = "<carpeta_de_estudios>/verificaciones/nulo/v2_02_cadena.R + v2_03_tablas.R"
SALIDA = "<carpeta_de_estudios>/verificaciones/nulo/tablas/v2_03_contrastes.csv"
with open(V1, encoding="utf-8-sig") as f:
    filas = list(csv.DictReader(f))
cambiadas = 0
# El artículo ganó la Tabla 3 (estabilidad): las tablas 3, 4 y 5 del manifiesto de V1 pasan a 4, 5 y 6.
RENUM = {"Tabla 3": "Tabla 4", "Tabla 5": "Tabla 6"}
for r in filas:
    for a, b in RENUM.items():
        if r["lugar"] == a or r["lugar"].startswith(a + " "):
            r["lugar"] = r["lugar"].replace(a, b, 1)
for r in filas:
    if r["lugar"].startswith("Tabla 4") and r["cifra"] in CIFRA:
        i, d = CIFRA[r["cifra"]]
        c = C[(REF, i)]
        obs = c["observado"] if i not in ("cercania", "alt_v") else int(float(c["observado"]))
        val = f"{num(obs, 0 if i in ('cercania', 'alt_v') else d)} frente a {num(c['nulo_media'], 1 if i in ('cercania', 'alt_v', 'pares_v') else d)}; z {num(c['z'], 1)}; p {pv(c['p'])}"
        if i == "hom_region_sin_reg":
            ps = [float(C[(nu, i)]["p"]) for nu in ("F9", "cb_emp", REF)]
            val += f" (tres corridas: {num(min(ps), 4)} a {num(max(ps), 4)}; al borde)"
        r.update(valor=val, guion=GUION, salida=SALIDA, replicas="20 000 (4 x 5 000, cadena de lazos)",
                 estado_en_F11="vigente (V2)", nota="antes, bola curva de F9; iguales dentro del error de Monte Carlo")
        r["lugar"] = "Tabla 5"
        cambiadas += 1
    elif r["cifra"] == "prueba global":
        g = G[(REF, "F24, solo la matriz por víctima")]
        r.update(valor=f"{g['rechazos_05']} de {g['m']} de la red por víctima con p < 0,05; nulo: media {num(g['nulo_media'], 1)}, p99 {g['nulo_q99']}, máximo {g['nulo_max']}",
                 guion=GUION, salida=SALIDA.replace("contrastes", "global"), estado_en_F11="vigente (V2)",
                 nota="antes, 16 de 24 emparejando por índice de réplica (no es un nulo conjunto)")
        r["lugar"] = "Tabla 5 (texto)"
        cambiadas += 1
    elif r["lugar"] == "Tabla S1" and r["cifra"] == "contrastes de red":
        r.update(valor="ver Tabla 5 (cadena de lazos; bola curva como comprobación)", guion=GUION, salida=SALIDA,
                 estado_en_F11="vigente (V2)")
        cambiadas += 1
# Filas de masacres (F14) y de grupos armados (F15): valores leídos de las macros que usan los PDF.
import re
F11 = AQUI.parent.parent / "articulo"


def macros(nombre):
    t = (F11 / nombre).read_text(encoding="utf-8")
    return {m.group(1): m.group(2).replace("{,}", ",").replace("\\,", " ").replace("$-$", "−")
            for m in re.finditer(r"\\newcommand\{\\(\w+)\}\{(.*?)\}\s*(?:%|$)", t, re.M)}


MA, GA = macros("cifras_masacres.tex"), macros("cifras_grupos.tex")
GM = ("<carpeta_de_estudios>/masacres/guiones/m14_cifras.py", "<carpeta_de_estudios>/masacres/tablas/m14_cifras.csv")
GG = ("<carpeta_de_estudios>/grupos_armados/g12_cifras.py", "<carpeta_de_estudios>/grupos_armados/cifras_grupos.csv")
NUEVAS = [
    ("S11 masacres", "masacres de 2022 a 2025; núcleo 2024 y 2025", f"{MA['cifMasMasacresTotal']}; {MA['cifMasMasacresNucleo']}", GM),
    ("S11 masacres", "densidad sobre observadas, núcleo", MA["cifMasDensidadNucleo"], GM),
    ("S11 masacres", "masacres del núcleo sin nota localizada; cota inferior", f"{MA['cifMasSinNotaNucleo']}; {MA['cifMasCotaInfNucleo']}", GM),
    ("S11 masacres", "razón de odds masacre frente a hecho de la lista, núcleo", f"{MA['cifMasORNucleo']} ({MA['cifMasORNucleoLo']} a {MA['cifMasORNucleoHi']})", GM),
    ("S11 masacres", "ídem por tipo: comerciales; regionales; alternativos", f"{MA['cifMasORComNucleo']}; {MA['cifMasORRegNucleo']}; {MA['cifMasORAltNucleo']} ({MA['cifMasORAltNucleoLo']} a {MA['cifMasORAltNucleoHi']})", GM),
    ("S11 masacres", "mismo hecho: celdas con nota de la masacre frente a la víctima; OR del instrumento", f"{MA['cifMasDosListasParPctMasacre']} % frente a {MA['cifMasDosListasParPctVictima']} %; {MA['cifMasDosListasParOR']}", GM),
    ("S11 masacres", "kappa binario entre lectores", f"{MA['cifMasKappaBin']} ({MA['cifMasKappaBinLo']} a {MA['cifMasKappaBinHi']})", GM),
    ("S11 masacres", "Spearman del orden de los medios entre las dos redes", MA["cifMasSpearmanNucleo"], GM),
    ("S11 masacres", "nulo: z de cercanía, homofilia por departamento, por región (al borde), por región sin regionales", f"{MA['cifMasFamNucleoCercZ']}; {MA['cifMasFamNucleoHomDepZ']}; {MA['cifMasFamNucleoHomRegZ']}; {MA['cifMasFamNucleoHomRegSinZ']}", GM),
    ("S13 grupos", "sin nota en disputa frente al resto", f"{GA['gaPctSinDisputa']} % frente a {GA['gaPctSinNingunaUna']} %", GG),
    ("S13 grupos", "razón de odds de la disputa (controles completos)", f"{GA['gaOrDisputa']} ({GA['gaOrDisputaInf']} a {GA['gaOrDisputaSup']}); de {GA['gaCurvaMin']} a {GA['gaCurvaMax']} según controles", GG),
    ("S13 grupos", "pares que atribuyen; víctimas con atribución y con mención", f"{GA['gaFinAtribuye']} de {GA['gaUnidades']}; {GA['gaVicAtribucion']} y {GA['gaVicMencion']} de {GA['gaVicConCuerpo']}", GG),
    ("S13 grupos", "kappa entre lectores de atribución", f"{GA['gaKappaTres']} ({GA['gaKappaTresInf']} a {GA['gaKappaTresSup']})", GG),
    ("S13 grupos", "acuerdo departamental, Spearman con tasas", f"{GA['gaRhoTasaMin']} a {GA['gaRhoTasaMax']} (conteos, sensibilidad, en cifras_externos)", GG),
]
for lugar, cifra, valor, (g, s) in NUEVAS:
    fila = {k: "" for k in filas[0]}
    fila.update(lugar=lugar, cifra=cifra, valor=valor, guion=g, salida=s, estado_en_F11="vigente (12 dic.)")
    filas.append(fila)
with open(AQUI / "MANIFIESTO_CANONICO_v2.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
    w.writeheader()
    w.writerows(filas)
print("filas cambiadas:", cambiadas, "de", len(filas))
