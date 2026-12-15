# Cifras y tablas de la red frente al nulo con la cadena de lazos como referencia. Escribe
# resultados/cifras_generadas/cifras_v2.tex y las filas de dos tablas en resultados/tablas_tex/
# (tab_familia.tex del suplemento, tab_red_a5.tex del artículo). Fuente: analisis/a02_red/nulo_lazos/tablas/v2_03_*.csv.
# Nulo de referencia: «lz_emp» (cadena de lazos, 4 x 5 000 redes); comprobación: «cb_emp» (bola curva de V2) y «F9».
# Uso: python -I -X utf8 x07_cifras_v2.py
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import sys  # noqa: E401
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from rutas import ANALISIS, CIFRAS_GENERADAS, TABLAS_TEX  # noqa: E402

T = ANALISIS / "a02_red" / "nulo_lazos" / "tablas"
REF = "lz_emp"


def num(x, d=0):
    q = Decimal(str(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    s = f"{abs(q):,.{d}f}".replace(",", "\u0001").replace(".", "{,}").replace("\u0001", "\\,")
    return ("$-$" if q < 0 else "") + s


def pval(p):
    p = float(p)
    if p < 0.001:
        return num(p, 4)
    if p < 0.01:
        return num(p, 4)
    if p < 0.1:
        return num(p, 3)
    return num(p, 2)


def lee(n):
    with open(T / n, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


C = {(r["nulo"], r["id"]): r for r in lee("v2_03_contrastes.csv")}
K = {(r["nulo"], r["familia"], r["id"]): r for r in lee("v2_03_correcciones.csv")}
G = {(r["nulo"], r["familia"]): r for r in lee("v2_03_global.csv")}
M = {}


def pon(k, v, src):
    assert k not in M, k
    M[k] = (v, src)


# Firmes, al borde y prueba global
for i, n in [("hom_hecho", "Hecho"), ("hom_region", "Region"), ("cercania", "Cercania")]:
    pon(f"vdZ{n}", num(C[(REF, i)]["z"], 1), f"v2_03_contrastes.csv {REF} {i} z")
    assert all(int(C[(nu, i)]["n_mayor_igual"]) == 0 for nu in ("F9", "cb_emp", REF)), i
pon("vdRedesTres", "60\\,000", "3 corridas x 20 000 redes (F9, cb_emp, lz_emp), ninguna llega en los tres firmes")
pon("vdCercaniaNulo", num(C[(REF, "cercania")]["nulo_media"], 1), "cercania nulo_media")
for i, n in [("hom_region_sin_reg", "SinReg"), ("g2_v", "Gdos"), ("pares_v", "S")]:
    ps = [float(C[(nu, i)]["p"]) for nu in ("F9", "cb_emp", REF)]
    pon(f"vdP{n}Min", num(min(ps), 4), f"{i}: p mínimo de las tres corridas")
    pon(f"vdP{n}Max", num(max(ps), 4), f"{i}: p máximo de las tres corridas")
    pon(f"vdP{n}", pval(C[(REF, i)]["p"]), f"{i}: p con la cadena de lazos")
pon("vdSObs", num(C[(REF, "pares_v")]["observado"], 1), "pares_v observado (lazos)")
pon("vdSNulo", num(C[(REF, "pares_v")]["nulo_media"], 1), "pares_v nulo (lazos)")
pon("vdPZveinticinco", pval(C[(REF, "z25_v")]["p"]), "z25_v p (lazos)")
pon("vdNodfMedNulo", num(C[(REF, "nodf_fil_v")]["nulo_media"], 2), "nodf_fil_v nulo (lazos)")
pon("vdNacNulo", num(C[(REF, "nac_dist")]["nulo_media"], 1), "nac_dist nulo (lazos)")
pon("vdNacZ", num(C[(REF, "nac_dist")]["z"], 2), "nac_dist z (lazos)")
g = G[(REF, "F24, solo la matriz por víctima")]
pon("vdGlobObs", g["rechazos_05"], "v2_03_global.csv, red por víctima, lazos")
pon("vdGlobM", g["m"], "ídem")
pon("vdGlobMedia", num(g["nulo_media"], 1), "ídem")
pon("vdGlobMax", g["nulo_max"], "ídem")
pon("vdGlobPcN", g["nulo_q99"], "ídem, percentil 99")
ge = G[(REF, "F24")]
pon("vdGlobEmpMax", ge["nulo_max"], "F24 emparejado por índice, máximo nulo")

# Tabla de la familia (S): filas ordenadas por p con la cadena de lazos; correcciones en la familia de 25
ROT = {"hom_hecho": ("Homofilia por hecho", 5), "hom_region": ("Homofilia por región", 4),
       "cercania": ("Cercanía regional (aristas)", 1), "hom_region_sin_reg": ("Homofilia por región, sin los dos regionales", 4),
       "pares_v": ("$S$, víctima", 1), "pares_anio_v2": ("$S$ 2025, víctima", 1), "nodf_fil_v": ("NODF entre medios", 2),
       "pares_anio_v1": ("$S$ 2024, víctima", 1), "pares_anio_h1": ("$S$ 2024, hecho", 1),
       "hom_region_una": ("Homofilia por región, hechos de una víctima", 4), "nodf_col_v": ("NODF entre víctimas", 2),
       "nodf_v": ("NODF, todos los pares (víctima)", 2), "alt_v": ("Solo alternativos (víctima)", 1),
       "pares_h": ("$S$, hecho", 1), "nodf_h": ("NODF, todos los pares (hecho)", 2),
       "modularidad": ("Modularidad (mejor de cinco)", 4), "alt_h": ("Solo alternativos (hecho)", 1),
       "c4_v": ("Ciclos de cuatro (víctima)", 0), "asort_v": ("Asortatividad (víctima)", 3),
       "c4_h": ("Ciclos de cuatro (hecho)", 0), "asort_h": ("Asortatividad (hecho)", 3),
       "pares_anio_h2": ("$S$ 2025, hecho", 1), "hom_sector": ("Homofilia por sector", 4),
       "hom_rol": ("Homofilia por rol", 4), "jac_v": ("Jaccard de capas comercial y alternativa", 3)}
BORDE = {"hom_region_sin_reg"}
filas = sorted(ROT, key=lambda i: (float(C[(REF, i)]["p"]), -abs(float(C[(REF, i)]["z"]))))
sino = lambda b: "sí" if b == "TRUE" else "no"
with open(TABLAS_TEX / "tab_familia.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por x07_cifras_v2.py desde nulo\\tablas (cadena de lazos). No editar a mano.\n")
    for i in filas:
        r, k = C[(REF, i)], K[(REF, "F25", i)]
        rot, d = ROT[i]
        entero = d == 0 or i in ("cercania", "alt_v", "alt_h")
        obs = int(float(r["observado"])) if entero else float(r["observado"])
        p = float(r["p"])
        ptxt = pval(p)
        if i in BORDE:
            ps = [float(C[(nu, i)]["p"]) for nu in ("F9", "cb_emp", REF)]
            ptxt += f" ({num(min(ps), 4)} a {num(max(ps), 4)})"
        elif p > 0.0002 and pval(r["p_min_cadenas"]) != pval(r["p_max_cadenas"]):
            ptxt += f" ({pval(r['p_min_cadenas'])} a {pval(r['p_max_cadenas'])})"
        b, h, w = sino(k["pasa_bonferroni"]), sino(k["pasa_holm"]), sino(k["pasa_wy_bloques"])
        if i in BORDE:
            b = h = w = "borde"
        f.write(f"{rot} & {num(obs, 0 if entero else d)} & {num(r['nulo_media'], d if d else 0)} & {num(r['nulo_de'], max(d, 1) if d else 0)} & "
                f"{num(r['z'], 2)} & {ptxt} & {b} & {h} & {w} \\\\\n")

# Tabla del artículo (a5): un estadístico por pregunta
A5 = [("Forma global", None), ("nodf_v", "NODF, todos los pares"), ("nodf_fil_v", "NODF entre medios"),
      ("asort_v", "Asortatividad de grado"), ("modularidad", "Modularidad bipartita"), ("Dependencias", None),
      ("hom_hecho", "Homofilia por hecho"), ("hom_region", "Homofilia por región"),
      ("cercania", "Cercanía regional (aristas en su región)"),
      ("hom_region_sin_reg", "Homofilia por región, sin los dos diarios regionales"), ("hom_rol", "Homofilia por rol"),
      ("hom_sector", "Homofilia por sector"), ("alt_v", "Víctimas con nota solo en medios alternativos"),
      ("pares_v", "Co-cobertura entre pares de medios, $S$")]
DEC = {"nodf_v": 2, "nodf_fil_v": 2, "asort_v": 3, "modularidad": 3, "hom_hecho": 4, "hom_region": 3, "cercania": 1,
       "hom_region_sin_reg": 4, "hom_rol": 3, "hom_sector": 3, "alt_v": 1, "pares_v": 1}
with open(TABLAS_TEX / "tab_red_a5.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por x07_cifras_v2.py desde nulo\\tablas (cadena de lazos). No editar a mano.\n")
    for i, rot in A5:
        if rot is None:
            f.write(f"\\multicolumn{{6}}{{l}}{{\\emph{{{i}}}}} \\\\\n")
            continue
        r, k = C[(REF, i)], K[(REF, "F25", i)]
        d = DEC[i]
        obs = r["observado"] if i not in ("cercania", "alt_v") else int(float(r["observado"]))
        pas = sino(k["pasa_holm"])
        ptxt = pval(r["p"])
        if i in BORDE:
            ps = [float(C[(nu, i)]["p"]) for nu in ("F9", "cb_emp", REF)]
            ptxt, pas = f"{num(min(ps), 4)} a {num(max(ps), 4)}", "al borde"
        f.write(f"{rot} & {num(obs, 0 if i in ('cercania', 'alt_v') else d)} & {num(r['nulo_media'], 1 if i in ('cercania', 'alt_v', 'pares_v') else d)} & "
                f"{num(r['z'], 1)} & {ptxt} & {pas} \\\\\n")

with open(CIFRAS_GENERADAS / "cifras_v2.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por analisis/a09_cifras/x07_cifras_v2.py: no editar a mano.\n")
    for k, (v, s) in M.items():
        f.write(f"\\newcommand{{\\{k}}}{{{v}}} % {s}\n")
print(len(M), "macros; tablas tab_familia.tex y tab_red_a5.tex")
