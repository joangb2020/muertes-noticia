# cifras_anios.py: macros y filas de tablas de «Todos los años» para el informe del 15, desde G2_todos_los_anios\tablas
# (lista de líderes, 2022 a 2026) y F14_masacres_canon\parte3\tablas\p12_por_anio.csv (masacres por año).
# Escribe resultados/cifras_generadas/cifras_anios.tex y resultados/tablas_tex/tab_anios_*.tex. Uso: python -I -X utf8 cifras_anios.py
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import sys  # noqa: E401
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from rutas import ANALISIS, CIFRAS_GENERADAS, TABLAS_TEX  # noqa: E402
G2 = ANALISIS / "a06_anios" / "todos_los_anios" / "tablas"
P12 = ANALISIS / "a05_masacres" / "masacres_parte3" / "tablas" / "p12_por_anio.csv"
FU = CIFRAS_GENERADAS
TX = TABLAS_TEX


def lee(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def num(x, d=1):
    if x in ("", "NA", None):
        return "no medible"
    if str(x).startswith("<"):
        return "$<$5"
    q = Decimal(str(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    s = f"{abs(q):,.{d}f}".replace(",", "\u0001").replace(".", "{,}").replace("\u0001", "\\,")
    return ("$-$" if q < 0 else "") + s


def ent(x):
    return "$<$5" if str(x).startswith("<") else num(x, 0)


ANIOS = ["2022", "2023", "2024", "2025", "2026"]
ROT = {"2026": "2026 (a sept.)", "todo": "2022 a 2026"}
M = {}
g1 = {(r["marco"], r["periodo"]): r for r in lee(G2 / "g01_por_anio.csv")}

# Tabla 1: sin nota, cota, densidad y concentración por año (P5 y P8)
with open(TX / "tab_anios_lideres.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por cifras_anios.py desde G2_todos_los_anios\\tablas\\g01_por_anio.csv. No editar a mano.\n")
    for a in ANIOS + ["todo"]:
        p5 = g1[("P5", a)]
        p8 = g1.get(("P8", a)) if a != "2023" else None
        celdas = [ROT.get(a, a), ent(p5["victimas"]), f"{num(p5['pct_sin_nota'])} ({num(p5['pct_cota_inferior'])})",
                  num(p5["densidad"], 3), num(p5["pct_un_solo_medio"])]
        if p8:
            celdas += [ent(p8["victimas"]), f"{num(p8['pct_sin_nota'])} ({num(p8['pct_cota_inferior'])})", num(p8["densidad"], 3), num(p8["pct_un_solo_medio"])]
        else:
            celdas += ["", "", "", ""]
        f.write(" & ".join(celdas) + " \\\\\n")
pcts = [float(g1[("P5", a)]["pct_sin_nota"]) for a in ANIOS]
M["anPcincoMin"], M["anPcincoMax"] = num(min(pcts)), num(max(pcts))
M["anPcincoTodo"] = num(g1[("P5", "todo")]["pct_sin_nota"])
uno = [float(g1[("P5", a)]["pct_un_solo_medio"]) for a in ANIOS]
M["anUnoMin"], M["anUnoMax"] = num(min(uno), 0), num(max(uno), 0)

# Tabla 2: brechas PDET y de capitales
with open(TX / "tab_anios_brechas.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por cifras_anios.py desde G2_todos_los_anios\\tablas\\g01_por_anio.csv. No editar a mano.\n")
    for a in ANIOS:
        c = [ROT.get(a, a)]
        for m in ("P5", "P8"):
            r = g1.get((m, a))
            if r and r["brecha_pdet"] and a != "2023" or (m == "P5" and r):
                c.append(f"{num(r['brecha_pdet'])} ({num(r['brecha_pdet_inf'])} a {num(r['brecha_pdet_sup'])})")
            else:
                c.append("")
        r = g1[("P5", a)]
        c.append(f"{num(r['brecha_capital'])} ({num(r['brecha_capital_inf'])} a {num(r['brecha_capital_sup'])})")
        f.write(" & ".join(c) + " \\\\\n")
    for m, rot in (("P5", "Estratificada por año, cinco medios"), ("P8", "Estratificada por año, ocho medios"),
                   ("M11obs", "Estratificada por año, once observados"), ("NUCLEO", "Núcleo (2024 y 2025), estratificada")):
        r = g1[(m, "todo")]
        pd = f"{num(r['brecha_pdet_estrat'])} ({num(r['brecha_pdet_estrat_inf'])} a {num(r['brecha_pdet_estrat_sup'])})"
        ca = f"{num(r['brecha_capital_estrat'])} ({num(r['brecha_capital_estrat_inf'])} a {num(r['brecha_capital_estrat_sup'])})"
        f.write(f"{rot} & \\multicolumn{{2}}{{c}}{{{pd}}} & {ca} \\\\\n")
for m, n in (("P5", "Pcinco"), ("M11obs", "Once"), ("NUCLEO", "Nucleo")):
    r = g1[(m, "todo")]
    M[f"anPdet{n}"], M[f"anPdet{n}Lo"], M[f"anPdet{n}Hi"] = num(r["brecha_pdet_estrat"]), num(r["brecha_pdet_estrat_inf"]), num(r["brecha_pdet_estrat_sup"])
r = g1[("P5", "2025")]
M["anCapDosCinco"], M["anCapDosCincoLo"], M["anCapDosCincoHi"] = num(r["brecha_capital"]), num(r["brecha_capital_inf"]), num(r["brecha_capital_sup"])

# Tabla 3: red frente al nulo por año y panel (z, con p)
NU = {}
for m in ("P5", "P8", "M11obs"):
    for r in lee(G2 / f"g02_nulo_{m}.csv"):
        if m == "P8" and r["periodo"] == "2023":
            continue  # en ocho medios, 2023 solo tiene el cuarto trimestre: fuera, como en la tabla de G2
        NU[(m, r["periodo"], r["estadistico"])] = r
EST = [("hom_hecho", "Dentro del hecho"), ("hom_region", "Homofilia por región"), ("cercania", "Cercanía regional")]
PAN = [("P5", "cinco"), ("P8", "ocho"), ("M11obs", "once obs.")]
zt = []
with open(TX / "tab_anios_nulo.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por cifras_anios.py desde G2_todos_los_anios\\tablas\\g02_nulo_*.csv. No editar a mano.\n")
    for e, rot in EST:
        for m, pr in PAN:
            c = [rot if m == "P5" else "", pr]
            for a in ANIOS + ["todo"]:
                r = NU.get((m, a, e))
                if r is None:
                    c.append("")
                    continue
                z = r["z"]
                c.append("no medible" if z in ("NA", "") else num(z))
                if a == "todo" and z not in ("NA", ""):
                    zt.append(float(z))
            f.write(" & ".join(c) + " \\\\\n")
M["anZTodoMin"], M["anZTodoMax"] = num(min(zt)), num(max(zt))
pos = sum(1 for (m, a, e), r in NU.items() if e == "cercania" and a != "todo" and r["z"] not in ("NA", "") and float(r["z"]) > 0)
tot = sum(1 for (m, a, e), r in NU.items() if e == "cercania" and a != "todo" and r["z"] not in ("NA", ""))
M["anCercPos"], M["anCercTot"] = str(pos), str(tot)

# Tabla 4: medios con sede regional o local por año
lo = {r["anio"]: r for r in lee(G2 / "g05_locales_anio.csv")}
es = {r["anio"]: r for r in lee(G2 / "g05_escalera_anio.csv")}
red, redp = [], []
with open(TX / "tab_anios_regionales.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por cifras_anios.py desde G2_todos_los_anios\\tablas\\g05_*.csv. No editar a mano.\n")
    for a in ANIOS:
        l, e = lo[a], es[a]
        d = int(e["once_medios_M11obs"]) - int(e["mas_capa_regional"])
        red.append(d); redp.append(100 * d / int(e["once_medios_M11obs"]))
        f.write(f"{ROT.get(a, a)} & {ent(l['victimas'])} & {ent(l['en_alcance_sede_local'])} & {num(l['pct_con_nota_sede_local_de_observadas'])} & "
                f"{ent(e['once_medios_M11obs'])} & {ent(e['mas_capa_regional'])} & {ent(e['mas_archivo_internet_F2'])} ({num(e['pct_final'])}) \\\\\n")
M["anLocRedMin"], M["anLocRedMax"] = str(min(red)), str(max(red))
M["anLocRedPctMin"], M["anLocRedPctMax"] = num(min(redp), 0), num(max(redp), 0)
pl = [float(lo[a]["pct_con_nota_sede_local_de_observadas"]) for a in ANIOS]
M["anLocPctMin"], M["anLocPctMax"] = num(min(pl)), num(max(pl))

# Tabla 5: masacres por año (2026 hasta el 2 de octubre)
ma = lee(P12)
ors = []
with open(TX / "tab_anios_masacres.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por cifras_anios.py desde F14_masacres_canon\\parte3\\tablas\\p12_por_anio.csv. No editar a mano.\n")
    for r in ma:
        a = r["anio"]
        rot = "2026 (al 2 de oct.)" if a == "2026" else a
        f.write(f"{rot} & {ent(r['masacres'])} & {ent(r['medios_panel'])} & {num(r['densidad'], 3)} & {ent(r['sin_nota'])} ({num(r['pct_sin_nota'])}) & "
                f"{ent(r['cota_inferior'])} & {num(r['hechos_lista_sin_nota_pct'])} & {num(r['odds_ratio'], 2)} ({num(r['ic_lo'], 2)} a {num(r['ic_hi'], 2)}) \\\\\n")
        if a != "2026":
            ors.append(float(r["odds_ratio"]))
        else:
            M["anMasORProv"] = num(r["odds_ratio"], 1)
M["anMasORMin"], M["anMasORMax"] = num(min(ors), 1), num(max(ors), 1)

# Tabla 6: panel aparte de 2019 a 2021 (solo primera pasada) y el puente: 2022 a 2026 leído solo con la primera pasada
pu = lee(G2 / "g14_puente.csv")
ant = [r for r in pu if r["fuente"].startswith("primera pasada (")]
pp = [r for r in pu if r["fuente"] == "base, solo primera pasada"]
PN = {"P5": "cinco", "P4": "cuatro"}
orden = sorted(ant, key=lambda r: (r["periodo"], r["panel"] != "P5"))
with open(TX / "tab_anios_anteriores.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por cifras_anios.py desde G2_todos_los_anios\\tablas\\g14_puente.csv. No editar a mano.\n")
    for r in orden:
        f.write(f"{r['periodo']} & {PN[r['panel']]} & {ent(r['victimas'])} & {num(r['pct_sin_nota'])} ({num(r['ic_inf'])} a {num(r['ic_sup'])}) & "
                f"{num(r['pct_cota_inferior'])} & {num(r['densidad'], 3)} & {num(r['pct_un_solo_medio'])} & {num(r['brecha_pdet'])} \\\\\n")
    f.write("\\midrule\n")
    for pan in ("P5", "P4"):
        rs = [r for r in pp if r["panel"] == pan]
        rg = lambda c, d=1: f"{num(min(float(r[c]) for r in rs), d)} a {num(max(float(r[c]) for r in rs), d)}"
        f.write(f"2022 a 2026, solo primera pasada & {PN[pan]} & {ent(min(int(r['victimas']) for r in rs))} a {ent(max(int(r['victimas']) for r in rs))} & "
                f"{rg('pct_sin_nota')} & {rg('pct_cota_inferior')} & {rg('densidad', 3)} & {rg('pct_un_solo_medio')} & {rg('brecha_pdet')} \\\\\n")
# Rango del panel principal de cada año (2019 con cuatro medios; 2020 y 2021 con cinco), como dice el texto
PRINC = {("2019", "P4"), ("2020", "P5"), ("2021", "P5")}
todos = [float(r["pct_sin_nota"]) for r in ant if (r["periodo"], r["panel"]) in PRINC]
M["anAntMin"], M["anAntMax"] = num(min(todos), 0), num(max(todos), 0)
p5pp = [float(r["pct_sin_nota"]) for r in pp if r["panel"] == "P5"]
M["anPuenteMin"], M["anPuenteMax"] = num(min(p5pp)), num(max(p5pp))
br = [float(r["brecha_pdet"]) for r in ant]
M["anAntPdetMin"], M["anAntPdetMax"] = num(min(br)), num(max(br))
un = [float(r["pct_un_solo_medio"]) for r in ant if r["panel"] == "P5"]
M["anAntUnoMin"], M["anAntUnoMax"] = num(min(un), 0), num(max(un), 0)
AN = {}
for m in ("ANT_P5", "ANT_P4"):
    for r in lee(G2 / f"g02_nulo_{m}.csv"):
        AN[(m, r["periodo"], r["estadistico"])] = r
M["anAntZHechoDosNueve"] = num(AN[("ANT_P4", "2019", "hom_hecho")]["z"])
M["anAntZHechoDosCero"] = num(AN[("ANT_P5", "2020", "hom_hecho")]["z"])
M["anAntZRegTodo"] = num(AN[("ANT_P5", "todo", "hom_region")]["z"])

with open(FU / "cifras_anios.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por G5_informe_15\\herramientas_g5\\cifras_anios.py desde G2_todos_los_anios y F14 parte 3. No editar a mano.\n")
    for k, v in M.items():
        f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
print(len(M), "macros; seis tablas")
