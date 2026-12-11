# a4b_lanzar_red.py: lanza las descargas de la ampliación, un proceso por sitio y nunca dos sobre el mismo sitio.
#   - Caracol y El Heraldo: primero los mapas diarios caídos (a3_mapas.py pedir, tarea 2) y DESPUÉS sus candidatas del núcleo
#     (a4_descargar_nucleo.py caracol / heraldo, tarea 3), en serie dentro del mismo hilo.
#   - Los demás medios: a4_descargar_nucleo.py <medio>, en paralelo (sitios distintos).
# Registros en intermedios\ampliada_v12\logs\red_<medio>.log. Uso: python -I a4b_lanzar_red.py
import sys, json, subprocess, threading, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import av_comun as av

AQUI = pathlib.Path(__file__).resolve().parent
T = json.loads((av.AMPLIADA / "nucleo_topes.json").read_text(encoding="utf-8"))["topes_por_medio"]


def correr(nombre, pasos):
    with open(av.AMPLIADA / "logs" / f"red_{nombre}.log", "a", encoding="utf-8") as log:
        for p in pasos:
            log.write(f"== {dt.datetime.now().isoformat(timespec='seconds')} {' '.join(p)}\n"); log.flush()
            r = subprocess.run([av.PY, "-I", "-u", str(AQUI / p[0])] + p[1:], stdout=log, stderr=subprocess.STDOUT, cwd=str(AQUI))
            log.write(f"== fin {dt.datetime.now().isoformat(timespec='seconds')} código {r.returncode}\n"); log.flush()


hilos = [threading.Thread(target=correr, args=("mapas_y_caracol_heraldo", [["a3_mapas.py", "pedir"], ["a4_descargar_nucleo.py", "caracol"],
                                                                         ["a4_descargar_nucleo.py", "heraldo"]]))]
for m in T:
    if m not in ("caracol", "heraldo"):
        hilos.append(threading.Thread(target=correr, args=(m, [["a4_descargar_nucleo.py", m]])))
for h in hilos:
    h.start()
for h in hilos:
    h.join()
print(dt.datetime.now().isoformat(timespec="seconds"), "descargas terminadas", flush=True)
