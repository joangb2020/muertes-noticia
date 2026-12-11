# f1_fase_cpu.py: fase de CPU del cierre de la v10 (1 de diciembre de 2026), sin red.
# Corre en serie (c02 reescribe corpus_v10\notas.csv en cada vuelta de c07) lo que pide el dictamen de datos del comité de la v11
# (04_analisis\v11\comite\datos.md, sección 5.2, fase A):
#   c07_ciclo.py 2022 --sin-red ; c07_ciclo.py 2022 --sin-red --ampliadas 3 --muestra-p45
#   c07_ciclo.py 2023 --sin-red ; c07_ciclo.py 2023 --sin-red --ampliadas 3 --muestra-p45
#   c07_ciclo.py 2026 --sin-red --ampliadas 3 --muestra-p45      (la primera pasada de 2026 ya existe: pares_base_2026.csv)
#   c07d_confirmar.py <anio> y c12_prioridad.py <anio> para los tres años.
# c11_preparar_cierre.py NO sirve para estos años: solo agrega --ampliadas 3 en 2024 y 2025.
# Bitácora por paso en codificacion_v10\logs\cierre_<paso>.log; tiempos en logs\cierre_faseA_tiempos.csv.
# Uso: python -I f1_fase_cpu.py [--desde N]
import sys, subprocess, pathlib, time, csv, datetime as dt

PY = __import__("sys").executable
CV = pathlib.Path(__file__).resolve().parent.parent / "codificacion_v10"
LOGS = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia\02_datos\intermedios\codificacion_v10\logs")
PASOS = [
    ("c07_2022", ["c07_ciclo.py", "2022", "--sin-red"]),
    ("c07_2022_ampl", ["c07_ciclo.py", "2022", "--sin-red", "--ampliadas", "3", "--muestra-p45"]),
    ("c07_2023", ["c07_ciclo.py", "2023", "--sin-red"]),
    ("c07_2023_ampl", ["c07_ciclo.py", "2023", "--sin-red", "--ampliadas", "3", "--muestra-p45"]),
    ("c07_2026_ampl", ["c07_ciclo.py", "2026", "--sin-red", "--ampliadas", "3", "--muestra-p45"]),
    ("c07d_2022", ["c07d_confirmar.py", "2022"]), ("c07d_2023", ["c07d_confirmar.py", "2023"]), ("c07d_2026", ["c07d_confirmar.py", "2026"]),
    ("c12_2022", ["c12_prioridad.py", "2022"]), ("c12_2023", ["c12_prioridad.py", "2023"]), ("c12_2026", ["c12_prioridad.py", "2026"]),
]
desde = int(sys.argv[sys.argv.index("--desde") + 1]) if "--desde" in sys.argv else 0
ft = LOGS / "cierre_faseA_tiempos.csv"
for k, (nombre, args) in enumerate(PASOS):
    if k < desde:
        continue
    t0 = time.time(); ini = dt.datetime.now().isoformat(timespec="seconds")
    with open(LOGS / f"cierre_{nombre}.log", "w", encoding="utf-8") as log:
        r = subprocess.run([PY, "-I", "-u", str(CV / args[0]), *args[1:]], stdout=log, stderr=subprocess.STDOUT, cwd=str(CV))
    seg = round(time.time() - t0, 1)
    nuevo = not ft.exists()
    with open(ft, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuevo: w.writerow(["paso", "orden", "inicio", "segundos", "codigo_salida"])
        w.writerow([nombre, k, ini, seg, r.returncode])
    print(f"{nombre}: {seg} s, salida {r.returncode}", flush=True)
    if r.returncode != 0:
        print("FALLO en", nombre, "; ver", LOGS / f"cierre_{nombre}.log", flush=True)
        sys.exit(1)
print("fase A completa", flush=True)
