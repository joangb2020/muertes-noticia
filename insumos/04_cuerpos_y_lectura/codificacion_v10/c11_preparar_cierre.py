# c11_preparar_cierre.py: cierre de un anio antes de la adjudicacion, cuando B ya codifico sus pares leidos.
#   1. c07 sin red (con ampliadas en 2024 y 2025): recalcula A con los textos vigentes (regla de pago: notas de pago solo titular).
#   2. c07d: confirmacion por el cuerpo (nombre_en_cuerpo) con los textos vigentes.
#   3. B (c04) sobre los pares prioritarios (c12); solo pide los que faltan o cuyo mensaje cambio (notas de pago). El resto se
#      codifica despues (pares_B_resto_<anio>.csv) y entra en c07b; sus desacuerdos se adjudican en otra tanda.
#   4. lotes de adjudicacion ciega de los desacuerdos A y B (c06 preparar, tanda t<anio>[_regional]).
# Uso: python -I c11_preparar_cierre.py <anio> [--fuente regional]
import sys, subprocess, pathlib
sys.path.insert(0, pathlib.Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import COD

PY = __import__("sys").executable
AQUI = pathlib.Path(__file__).resolve().parent
anio = sys.argv[1]
reg = "--fuente" in sys.argv and sys.argv[sys.argv.index("--fuente") + 1] == "regional"
SUF = "_regional" if reg else ""
fuente = ["--fuente", "regional"] if reg else []
corre = lambda *a: subprocess.run([PY, "-I", "-u", *map(str, a)], check=True)
amp = ["--ampliadas", "3"] if anio in ("2024", "2025") and not reg else []
corre(AQUI / "c07_ciclo.py", anio, "--sin-red", *amp, *fuente)
corre(AQUI / "c07d_confirmar.py", anio, *fuente)
fb = COD / f"pares_base_{anio}{SUF}_ampliadas3.csv"
P = pd.read_csv(fb if fb.exists() else COD / f"pares_base_{anio}{SUF}.csv", dtype=str).fillna("")
Cf = pd.read_csv(COD / f"confirmacion_{anio}{SUF}.csv", dtype=str)
P = P[P.leida.isin(["1", "1.0"])].merge(Cf[["id_nota", "id_victima", "nombre_en_cuerpo"]], on=["id_nota", "id_victima"], how="left")
corre(AQUI / "c12_prioridad.py", anio, *fuente)           # prioritarios: celdas sin 1 de A y pares con 1 de A (deciden la verdad)
L = pd.read_csv(COD / f"pares_prioritarios_{anio}{SUF}.csv", dtype=str)
corre(AQUI / "c04_codificador_B.py", COD / f"pares_prioritarios_{anio}{SUF}.csv", COD / f"pares_B_{anio}{SUF}.csv", "--version", "b_v3")
B = pd.read_csv(COD / f"pares_B_{anio}{SUF}.csv", dtype=str)
B.merge(P[["id_nota", "id_victima", "codigo_A"]], on=["id_nota", "id_victima"]).to_csv(COD / f"pares_AB_{anio}{SUF}.csv", index=False)
corre(AQUI / "c06_adjudicar.py", "preparar", COD / f"pares_AB_{anio}{SUF}.csv", f"t{anio}{SUF}", "--por-lote", "30")
print("listo", anio, SUF, "pares para B", len(L))
