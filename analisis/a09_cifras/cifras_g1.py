# cifras_g1.py: macros y filas de tabla de los modelos con las dos máscaras (analisis/a03_modelos/modelos_dos_mascaras/
# tablas/04_comparacion_mascaras.csv). Escribe resultados/cifras_generadas/cifras_g1.tex y resultados/tablas_tex/
# tab_mascaras.tex. Uso: python -I -X utf8 cifras_g1.py
import csv
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import sys  # noqa: E401
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "comun"))
from rutas import ANALISIS, CIFRAS_GENERADAS, TABLAS_TEX  # noqa: E402
T = ANALISIS / "a03_modelos" / "modelos_dos_mascaras" / "tablas" / "04_comparacion_mascaras.csv"
F = CIFRAS_GENERADAS
with open(T, encoding="utf-8-sig") as f:
    R = {(r["seccion"], r["medida"]): r for r in csv.DictReader(f)}


def tex(s):
    """Texto de la tabla a LaTeX: espacio de miles como espacio fino, signo menos tipográfico."""
    s = re.sub(r"(\d) (\d{3})", r"\1\\,\2", s)
    return s.replace("−", "$-$").replace("*", "$^{*}$")


def entero(s):
    return str(Decimal(s.split()[0].replace(",", ".").replace("−", "-")).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def partes(s):
    """«185,5 (129,1 a 249,0); mejor en 221» -> (185,5, 129,1, 249,0)."""
    m = re.match(r"([−\d, ]+) \(([−\d,]+) a ([−\d,]+)\)", s)
    return m.group(1).strip(), m.group(2), m.group(3)


M = {}
v = lambda sec, med, col="simetrica": R[(sec, med)][col]
miles = lambda s: f"{int(entero(s.replace(' ', ''))):,}".replace(",", "\\,")
M["gAicMunoSim"] = miles(v("Ajuste (AIC)", "M1"))
M["gAicMdosSim"] = miles(v("Ajuste (AIC)", "M2"))
for col, suf in [("simetrica", "Sim"), ("actual", "Act")]:
    a, lo, hi = partes(v("Log-verosimilitud predictiva, fila", "M2 - M1", col))
    M[f"gGanFila{suf}"], M[f"gGanFila{suf}Lo"], M[f"gGanFila{suf}Hi"] = entero(a), entero(lo), entero(hi)
a, lo, hi = partes(v("Cercanía regional", "M2c: razón de odds (Wald 95 %)"))
M["gCercOR"], M["gCercORLo"], M["gCercORHi"] = a, lo, hi
a, lo, hi = partes(v("Log-verosimilitud predictiva, fila", "M2c - M2"))
M["gCercFila"], M["gCercFilaLo"], M["gCercFilaHi"] = a, lo, hi
M["gCercObs"] = v("Bondad de ajuste", "Observado: Cercanía (aristas)")
M["gCercMdos"] = v("Bondad de ajuste", "Cercanía (aristas): M2").rstrip("*")
M["gCercMdosc"] = v("Bondad de ajuste", "Cercanía (aristas): M2c").rstrip("*")
a, lo, hi = partes(v("Log-verosimilitud predictiva, fila", "M4s - M2"))
M["gHechoFila"] = a.replace("−", "$-$")
a, lo, hi = partes(v("Log-verosimilitud predictiva, bloque del hecho", "M4s - M2"))
M["gHechoBloque"], M["gHechoBloqueLo"], M["gHechoBloqueHi"] = a, lo, hi
M["gCoincMdosch"] = v("Bondad de ajuste", "Coincidencia en el hecho: M2ch").rstrip("*")
M["gCoincObs"] = v("Bondad de ajuste", "Observado: Coincidencia en el hecho")
M["gAucSim"] = v("AUC media de pliegues", "M2")
a, lo, hi = partes(v("AUC agrupado, diferencia pareada", "M2 - M1"))
M["gAucDifSim"] = a
M["gSeisSim"] = v("Bondad de ajuste", "Observado: Seis medios o más")
M["gSeisAct"] = v("Bondad de ajuste", "Observado: Seis medios o más", "actual")
with open(F / "cifras_g1.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por analisis/a09_cifras/cifras_g1.py desde modelos_dos_mascaras/tablas/04_comparacion_mascaras.csv.\n")
    for k, x in M.items():
        f.write(f"\\newcommand{{\\{k}}}{{{x.replace(',', '{,}') if k.startswith(('gAuc',)) else x}}}\n")

FILAS = [("Ajuste (AIC)", m, f"AIC, {m}") for m in ("M1", "M2", "M3", "M2c", "M2ch")]
FILAS += [("Bondad de ajuste", f"{e}: {m}", f"{e}, {m}") for e in ("Seis medios o más", "Coincidencia en el hecho", "Asociación entre pares", "Cercanía (aristas)") for m in ("M2", "M2c", "M2ch")]
FILAS = [("Bondad de ajuste", f"Observado: {e}", f"{e}, observado") for e in ("Seis medios o más", "Coincidencia en el hecho", "Asociación entre pares", "Cercanía (aristas)")] + FILAS
FILAS += [("Cercanía regional", "M2c: razón de odds (Wald 95 %)", "Cercanía en M2c, razón de odds"),
          ("AUC media de pliegues", "M2", "AUC medio de pliegues, M2"), ("AUC media de pliegues", "M2c", "AUC medio de pliegues, M2c"),
          ("Log-verosimilitud predictiva, fila", "M2 - M1", "Fila, M2 frente a M1"),
          ("Log-verosimilitud predictiva, fila", "M2c - M2", "Fila, M2c frente a M2"),
          ("Log-verosimilitud predictiva, fila", "M4s - M2", "Fila, efecto de hecho"),
          ("Log-verosimilitud predictiva, bloque del hecho", "M4s - M2", "Bloque del hecho, efecto de hecho")]
corta = lambda s: tex(re.sub(r"; mejor en \d+", "", s))
with open(TABLAS_TEX / "tab_mascaras.tex", "w", encoding="utf-8") as f:
    f.write("% Generado por cifras_g1.py desde modelos_dos_mascaras/tablas/04_comparacion_mascaras.csv. No editar a mano.\n")
    for sec, med, rot in FILAS:
        r = R[(sec, med)]
        f.write(f"{rot} & {corta(r['actual'])} & {corta(r['simetrica'])} \\\\\n")
print(len(M), "macros;", len(FILAS), "filas")
