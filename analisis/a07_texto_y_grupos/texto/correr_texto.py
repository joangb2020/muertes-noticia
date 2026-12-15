# correr_texto.py: corre la primera pasada de texto (analisis 1, 2 y 4) con un comando.
# Uso:  python -I correr_texto.py --base D:\...\02_datos\base_v12_ampliada   (por omision, la base dirigida)
#       [--universos nucleo todo]
# Escribe en resultados/<nombre de la base>/<universo>/. Sin red, sin GPU, sin modelo de lenguaje.
import argparse, os, subprocess, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from t_comun import BASE_POR_OMISION

a = argparse.ArgumentParser()
a.add_argument("--base", default=BASE_POR_OMISION)
a.add_argument("--universos", nargs="+", default=["nucleo", "todo"])
# E17B (5 dic): --salida (carpeta raiz; dentro, una por universo) y --corte (solo t4; por omision, la regla del decil)
a.add_argument("--salida", default=None)
a.add_argument("--corte", type=int, default=None)
args = a.parse_args()
t0 = time.time()
for u in args.universos:
    for g in ("t0_limites.py", "t1_nombre.py", "t1b_diagnostico_barrido.py", "t2_compartido.py", "t4_cobertura.py"):
        extra = ["--salida", os.path.join(args.salida, u)] if args.salida else []
        if args.corte and g == "t4_cobertura.py":
            extra += ["--corte", str(args.corte)]
        r = subprocess.run([sys.executable, "-I", os.path.join(AQUI, g), "--base", args.base, "--universo", u] + extra)
        if r.returncode != 0:
            sys.exit("fallo " + g + " en " + u)
print("primera pasada completa en", round(time.time() - t0, 1), "s")
