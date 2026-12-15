# cifras_masacres_p3.py: macros de la lectura más profunda de las masacres (F14_masacres_canon\parte3\tablas) para el
# informe del 15. Escribe fuente\cifras_masacres_p3.tex. Uso: python -I -X utf8 cifras_masacres_p3.py
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import sys  # noqa: E401
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from rutas import ANALISIS, CIFRAS_GENERADAS, TABLAS_TEX  # noqa: E402
T = ANALISIS / "a05_masacres" / "masacres_parte3" / "tablas"
OUT = CIFRAS_GENERADAS / "cifras_masacres_p3.tex"


def num(x, d=0):
    q = Decimal(str(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f"{q:,.{d}f}".replace(",", "\u0001").replace(".", "{,}").replace("\u0001", "\\,")


def lee(n):
    with open(T / n, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


M = {}
lg = {(r["modelo"], r["termino"]): r for r in lee("p01_logit_sin_nota.csv")}
r = lg[("sin ajuste por celdas observadas", "cuatro víctimas o más")]
M["pmTamOR"], M["pmTamLo"], M["pmTamHi"] = num(r["odds_ratio"], 2), num(r["ic_lo"], 2), num(r["ic_hi"], 2)
r = lg[("sin ajuste por celdas observadas", "municipio PDET")]
M["pmPdetOR"], M["pmPdetLo"], M["pmPdetHi"] = num(r["odds_ratio"], 2), num(r["ic_lo"], 2), num(r["ic_hi"], 2)
M["pmCuatroSinNota"], M["pmCuatroMasacres"] = r["sin_nota"], r["masacres"]
at = {(r["periodo"], r["atributo"], r["valor"]): r for r in lee("p01_sin_nota_por_atributo.csv")}
for v, n in [("3", "Tres"), ("4 o más", "CuatroMas")]:
    a = at[("2022-2025", "tamano", v)]
    M[f"pmTam{n}Pct"] = num(a["pct_sin_nota"], 1)
for v, n in [("sí", "Pdet"), ("no", "NoPdet")]:
    a = at[("2022-2025", "pdet", v)]
    M[f"pm{n}Pct"] = num(a["pct_sin_nota"], 1)
    M[f"pm{n}Sin"], M[f"pm{n}N"] = num(a["sin_nota"]), num(a["masacres"])   # 2022 a 2025; en el núcleo son casillas menores que cinco
u ={r["periodo"]: r for r in lee("p01_un_solo_medio.csv")}["2024-2025"]
M["pmConNota"], M["pmUnSolo"], M["pmUnSoloPct"] = u["con_nota"], u["un_solo_medio"], num(u["pct_un_solo_medio"], 1)
M["pmEnRegional"], M["pmEnAlternativo"], M["pmSoloComercial"] = u["con_nota_en_regional con sede"], u["con_nota_en_alternativo"], u["solo_comercial"]
g = {r["periodo"]: r for r in lee("p02_regional.csv")}["2024-2025"]
M["pmRegCeldasObs"], M["pmRegCeldasNota"], M["pmRegMasacres"] = num(g["celdas_regionales_observadas"]), g["celdas_regionales_con_nota"], g["masacres_con_nota_regional"]
M["pmRegSinNotaNac"], M["pmRegSinNotaNacConReg"] = g["sin_nota_nacional"], g["sin_nota_nacional_con_nota_regional"]
ic = {r["medios"]: r for r in lee("p03_instrumento_cobertura.csv")}
for k, n in [("todos los medios", "Todos"), ("comercial", "Com"), ("regional con sede", "Reg"), ("alternativo", "Alt")]:
    M[f"pmInst{n}"] = num(ic[k]["or_instrumento"], 2)
    M[f"pmInst{n}Lo"], M[f"pmInst{n}Hi"] = num(ic[k]["ic_lo"], 2), num(ic[k]["ic_hi"], 2)
    M[f"pmCob{n}"] = num(ic[k]["or_cobertura_aprox"], 2)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("% Generado por G5_informe_15\\herramientas_g5\\cifras_masacres_p3.py desde F14_masacres_canon\\parte3\\tablas.\n")
    for k, v in M.items():
        f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
print(len(M), "macros ->", OUT)
