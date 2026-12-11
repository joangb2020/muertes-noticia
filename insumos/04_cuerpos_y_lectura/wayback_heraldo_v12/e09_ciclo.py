# e09_ciclo.py: corre e06_paginas.py y, si el archivo de Internet limita (429 o 503: e06 sale con código 3), espera ENFRIAR
# segundos sin hacer ninguna petición y vuelve a lanzarlo, como mucho MAX_CICLOS veces. Así no se insiste durante el bloqueo.
# Uso: python -I e09_ciclo.py [--esperar s] [--ciclos n] [--enfriar s] [argumentos de e06 ...]   (registro en intermedios/wayback_heraldo_v12/log_ciclo.txt)
import sys, subprocess, time, pathlib
AQUI = pathlib.Path(__file__).resolve().parent
PY = __import__("sys").executable
LOG = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia\02_datos\intermedios\wayback_heraldo_v12\log_ciclo.txt")
ENFRIAR, MAX_CICLOS = 600, 6
def opcion(n, d):
    global argv
    if n in argv:
        k = argv.index(n); v = int(argv[k + 1]); del argv[k:k + 2]; return v
    return d
argv = sys.argv[1:]
espera0 = opcion("--esperar", 0); MAX_CICLOS = opcion("--ciclos", MAX_CICLOS); ENFRIAR = opcion("--enfriar", ENFRIAR)
args = argv
with open(LOG, "a", encoding="utf-8") as log:
    if espera0:
        log.write(f"{time.strftime('%H:%M:%S')} espera inicial {espera0} s\n"); log.flush(); time.sleep(espera0)
    for k in range(MAX_CICLOS):
        log.write(f"{time.strftime('%H:%M:%S')} ciclo {k + 1}: e06 {' '.join(args)}\n"); log.flush()
        r = subprocess.run([PY, "-I", "-u", str(AQUI / "e06_paginas.py"), *args], stdout=log, stderr=subprocess.STDOUT, cwd=str(AQUI))
        if r.returncode != 3:
            log.write(f"{time.strftime('%H:%M:%S')} e06 terminó con código {r.returncode}\n"); break
        log.write(f"{time.strftime('%H:%M:%S')} limitado: {ENFRIAR} s sin peticiones\n"); log.flush()
        time.sleep(ENFRIAR)
    log.write(f"{time.strftime('%H:%M:%S')} FIN\n")
