# c10_produccion.py: produccion de un anio: ciclo de lectura (c07, con o sin red), codificador B sobre todos los pares leidos
# (c04, version congelada) y lotes de adjudicacion de los desacuerdos A y B (c06 preparar).
# Despues de la adjudicacion: c06_adjudicar.py unir <tanda> y c07b_pares.py <anio>.
# Uso: python -I c10_produccion.py <anio> --version b_v2 [--sin-red] [--vueltas 4] [--solo-B]
import sys, json, subprocess, pathlib
sys.path.insert(0, pathlib.Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import COD

PY = __import__("sys").executable
AQUI = pathlib.Path(__file__).resolve().parent
a = sys.argv; anio = a[1]
ver = a[a.index("--version") + 1] if "--version" in a else "b_v2"
vueltas = a[a.index("--vueltas") + 1] if "--vueltas" in a else "4"
SUF = "_regional" if "--fuente" in a and a[a.index("--fuente") + 1] == "regional" else ""
args = [PY, "-I", "-u", str(AQUI / "c07_ciclo.py"), anio, "--vueltas", vueltas] + (["--sin-red"] if "--sin-red" in a else [])
if "--solo-B" not in a:
    print("ciclo:", " ".join(args[3:]), flush=True)
    subprocess.run(args, check=True)
P = pd.read_csv(COD / f"pares_base_{anio}{SUF}.csv", dtype=str)
L = P[P.leida == "1"][["id_nota", "id_victima"]]
print("pares leidos para B:", len(L), flush=True)
L.to_csv(COD / f"pares_leidos_{anio}{SUF}.csv", index=False)
subprocess.run([PY, "-I", "-u", str(AQUI / "c04_codificador_B.py"), str(COD / f"pares_leidos_{anio}{SUF}.csv"), str(COD / f"pares_B_{anio}{SUF}.csv"),
                "--version", ver], check=True)
B = pd.read_csv(COD / f"pares_B_{anio}{SUF}.csv", dtype=str).merge(P[["id_nota", "id_victima", "codigo_A"]], on=["id_nota", "id_victima"])
B.to_csv(COD / f"pares_AB_{anio}{SUF}.csv", index=False)
subprocess.run([PY, "-I", str(AQUI / "c06_adjudicar.py"), "preparar", str(COD / f"pares_AB_{anio}{SUF}.csv"), f"t{anio}{SUF}"], check=True)
