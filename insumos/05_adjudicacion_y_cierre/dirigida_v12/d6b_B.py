# d6b_B.py: codificador B (qwen3:8b local, instrucción b_v3) sobre los pares de la lectura dirigida, en UNA cola.
# Igual que f3_codificador_B.py del cierre: llama a c04_codificador_B.py (sin editar) con --version b_v3, una lista tras otra.
# Antes comprueba que la huella de la instrucción y el resumen del modelo son los del cierre (297fab8f1f y 500a1f067a9f); si no,
# no corre. Reanudable: c04 guarda cada par crudo en b_crudo_LOCAL y no lo vuelve a pedir; vuelve a pedir los que guardaron un
# error del servidor. Por eso, si una lista termina con errores, se vuelve a lanzar (hasta dos veces), como en el cierre.
# Listas (intermedios\dirigida_v12\): lista_B_2024, lista_B_2025 (bloques B y D) y lista_B_laopinion_<anio> (titular de La Opinión;
# su mensaje cambió, así que c04 los vuelve a pedir y reemplaza su salida cruda, que está en el respaldo).
# Salidas: dirigida_v12\pares_B_<lista>.csv, logs\B_<lista>.log y B_tiempos.csv. NO toca los pares_B_* del cierre: eso lo hace
# d6c_unir_B.py después de revisar. Uso: python -I d6b_B.py [lista ...]
import sys, csv, json, time, subprocess, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dv_comun as dv
sys.path.insert(0, str(dv.CV))
import pandas as pd
import b_modelo as B

LISTAS = ["2024", "2025", "laopinion_2025", "laopinion_2026", "laopinion_2024", "laopinion_2022", "laopinion_2023"]
ver = B.cargar_version("b_v3"); dig = B.digest_modelo("qwen3:8b")
if ver["huella"] != "297fab8f1f" or dig != "500a1f067a9f":
    sys.exit(f"huella {ver['huella']} o modelo {dig} distintos de los del cierre: B no corre")
pedidas = set(sys.argv[1:])
ft = dv.DIRIGIDA / "B_tiempos.csv"
for nombre in LISTAS:
    if pedidas and nombre not in pedidas:
        continue
    ent = dv.DIRIGIDA / f"lista_B_{nombre}.csv"; sal = dv.DIRIGIDA / f"pares_B_{nombre}.csv"
    n = len(pd.read_csv(ent, dtype=str))
    if n == 0:
        print(nombre, "lista vacía", flush=True); continue
    for intento in range(3):
        gpu = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total,utilization.gpu", "--format=csv,noheader"],
                             capture_output=True, text=True).stdout.strip()
        t0 = time.time(); ini = dt.datetime.now().isoformat(timespec="seconds")
        with open(dv.DIRIGIDA / "logs" / f"B_{nombre}.log", "a", encoding="utf-8") as log:
            log.write(f"== {ini} {ent.name} -> {sal.name}; intento {intento}; GPU antes: {gpu}\n"); log.flush()
            r = subprocess.run([dv.PY, "-I", "-u", str(dv.CV / "c04_codificador_B.py"), str(ent), str(sal), "--version", "b_v3"],
                               stdout=log, stderr=subprocess.STDOUT, cwd=str(dv.CV))
        seg = round(time.time() - t0, 1)
        out = pd.read_csv(sal, dtype=str).fillna("") if sal.exists() else pd.DataFrame(columns=["codigo_B", "B_problemas"])
        malos = int(((out.codigo_B == "") | (out.B_problemas != "")).sum())
        nuevo = not ft.exists()
        with open(ft, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if nuevo: w.writerow(["lista", "intento", "inicio", "segundos", "codigo_salida", "pares", "con_problemas", "gpu_antes"])
            w.writerow([nombre, intento, ini, seg, r.returncode, n, malos, gpu])
        print(f"{dt.datetime.now():%H:%M:%S} {nombre}: intento {intento}, {seg} s, {n} pares, con problemas {malos}, salida {r.returncode}", flush=True)
        if r.returncode != 0:
            sys.exit(f"FALLO en {nombre}")
        if malos == 0:
            break
print("B completo", flush=True)
