# f3_codificador_B.py: codificador B (qwen3:8b local, instrucción b_v3, huella 297fab8f1f) sobre los pares nuevos del cierre de la
# v10, en UNA sola cola (la GPU la comparte la recodificación de video de otro proceso, que no se toca).
# Orden: lo que decide celdas primero (prioritarios de c12 y ampliadas con el nombre en el cuerpo), el encuadre después (resto).
# Reanudable: c04 guarda cada par crudo en b_crudo_LOCAL\b_v3_<huella>_qwen3:8b\ y no lo vuelve a pedir; si esto se corta, se
# vuelve a lanzar igual y solo pide lo que falta. Antes de cada lista deja en la bitácora el estado de la GPU.
# Bitácoras: codificacion_v10\logs\cierre_B_<lista>.log y cierre_B_tiempos.csv.
# Uso: python -I f3_codificador_B.py [lista ...]   (sin argumentos: todas, en el orden de abajo)
import sys, subprocess, pathlib, time, csv, datetime as dt

PY = __import__("sys").executable
CV = pathlib.Path(__file__).resolve().parent.parent / "codificacion_v10"
COD = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia\02_datos\intermedios\codificacion_v10")
LOGS = COD / "logs"
LISTAS = [  # (nombre, entrada, salida)
    ("pri2026", "pares_prioritarios_2026.csv", "pares_B_2026.csv"),
    ("ampl2026", "pares_leidos_ampl_2026.csv", "pares_B_ampl_2026.csv"),
    ("pri2022", "pares_prioritarios_2022.csv", "pares_B_2022.csv"),
    ("ampl2022", "pares_leidos_ampl_2022.csv", "pares_B_ampl_2022.csv"),
    ("pri2023", "pares_prioritarios_2023.csv", "pares_B_2023.csv"),
    ("ampl2023", "pares_leidos_ampl_2023.csv", "pares_B_ampl_2023.csv"),
    ("resto2026", "pares_resto_2026.csv", "pares_B_resto_2026.csv"),
    ("resto2022", "pares_resto_2022.csv", "pares_B_resto_2022.csv"),
    ("resto2023", "pares_resto_2023.csv", "pares_B_resto_2023.csv"),
]
pedidas = set(sys.argv[1:])
ft = LOGS / "cierre_B_tiempos.csv"
for nombre, ent, sal in LISTAS:
    if pedidas and nombre not in pedidas:
        continue
    gpu = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total,utilization.gpu", "--format=csv,noheader"],
                         capture_output=True, text=True).stdout.strip()
    t0 = time.time(); ini = dt.datetime.now().isoformat(timespec="seconds")
    with open(LOGS / f"cierre_B_{nombre}.log", "a", encoding="utf-8") as log:
        log.write(f"== {ini} {ent} -> {sal}; GPU antes: {gpu}\n"); log.flush()
        r = subprocess.run([PY, "-I", "-u", str(CV / "c04_codificador_B.py"), str(COD / ent), str(COD / sal), "--version", "b_v3"],
                           stdout=log, stderr=subprocess.STDOUT, cwd=str(CV))
    seg = round(time.time() - t0, 1)
    nuevo = not ft.exists()
    with open(ft, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuevo: w.writerow(["lista", "inicio", "segundos", "codigo_salida", "gpu_antes"])
        w.writerow([nombre, ini, seg, r.returncode, gpu])
    print(f"{dt.datetime.now():%H:%M:%S} {nombre}: {seg} s, salida {r.returncode}", flush=True)
    if r.returncode != 0:
        print("FALLO en", nombre, "; ver", LOGS / f"cierre_B_{nombre}.log", flush=True)
        sys.exit(1)
print("B completo", flush=True)
