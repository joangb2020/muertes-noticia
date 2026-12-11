"""Mando único de la etapa de cálculos.

Uso (desde cualquier carpeta):
    python correr_calculos.py                 todas las etapas, en orden
    python correr_calculos.py ancla red       solo las etapas nombradas
    python correr_calculos.py --listar        muestra las etapas y sus guiones

Etapas: ancla, red, modelos, sensibilidad, bloques. Con etapa:guion1,guion2 se corren solo esos guiones. Cada guion escribe su salida de texto en
resultados/<etapa>_<guion>.txt y su tiempo en resultados/tiempos.csv. Los guiones de un mismo grupo corren en
paralelo (a lo sumo PROCESOS a la vez); los grupos de una etapa corren uno tras otro.

Variables de entorno:
    MN_RSCRIPT   ruta de Rscript (por defecto, la de R 4.6.2 en Windows o "Rscript" en el PATH)
    MN_PROCESOS  procesos simultáneos (por defecto 6, que es también el tope)
"""
import csv
import datetime
import os
import pathlib
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

RAIZ = pathlib.Path(__file__).resolve().parent
RES = RAIZ / "resultados"
PY = sys.executable
RS = os.environ.get("MN_RSCRIPT") or (
    "C:/Program Files/R/R-4.6.2/bin/Rscript.exe"
    if pathlib.Path("C:/Program Files/R/R-4.6.2/bin/Rscript.exe").exists()
    else (shutil.which("Rscript") or "Rscript")
)
PROCESOS = min(6, int(os.environ.get("MN_PROCESOS", "6")))

# etapa -> lista de grupos; grupo -> lista de (nombre, orden, variables de entorno extra)
R = lambda g, *a: [RS, f"analisis/{g}"] + list(a)  # noqa: E731
P = lambda g, *a: [PY, "-X", "utf8", f"analisis/{g}"] + list(a)  # noqa: E731

ETAPAS = {
    "ancla": [
        [("cifras_ancla", P("cifras_ancla.py"), {})],
    ],
    "red": [
        [("base_red", R("red/01_base_red.R"), {})],
        [
            ("nulo_victima", R("red/02_nulo_margenes_fijos.R", "victima", "2000", "20261210"), {}),
            ("nulo_hecho", R("red/02_nulo_margenes_fijos.R", "hecho", "2000", "20261210"), {}),
            ("modularidad", R("red/03_modularidad.R"), {}),
            ("modelos_simples", R("red/04_modelos_simples.R"), {}),
        ],
    ],
    "modelos": [
        [
            ("glmm", R("modelos/01_glmm.R"), {}),
            ("hecho", R("modelos/01b_hecho.R"), {}),
            ("sbm", R("modelos/02_sbm.R"), {}),
            ("latente_propio", R("modelos/03b_latente_propio.R"), {}),
            ("ergm", R("modelos/04_ergm.R", "ajuste"), {}),
            ("bayes_hecho", R("modelos/05b_bayes_hecho.R", "ajuste"), {}),
            ("bayes_victima", R("modelos/05_bayes.R", "ajuste"), {}),
        ],
        [
            # validación cruzada: por celdas al azar y por hechos completos (MOD_CORTE=hecho)
            ("latente_propio_cv", R("modelos/03b_latente_propio.R", "cv"), {}),
            ("bayes_hecho_cv", R("modelos/05b_bayes_hecho.R", "cv"), {}),
            ("glmm_cv_hecho", R("modelos/01_glmm.R"), {"MOD_CORTE": "hecho"}),
            ("hecho_cv_hecho", R("modelos/01b_hecho.R"), {"MOD_CORTE": "hecho"}),
            ("sbm_cv_hecho", R("modelos/02_sbm.R"), {"MOD_CORTE": "hecho"}),
            ("latente_propio_cv_hecho", R("modelos/03b_latente_propio.R", "cv"), {"MOD_CORTE": "hecho"}),
            ("bayes_hecho_cv_hecho", R("modelos/05b_bayes_hecho.R", "cv"), {"MOD_CORTE": "hecho"}),
        ],
        [("cuadro", R("modelos/06_cuadro.R"), {})],
    ],
    "sensibilidad": [
        [
            ("sbm_K", R("sensibilidad/02_sbm_K.R"), {}),
            ("latente_d3", R("sensibilidad/03_latente_d3.R"), {}),
            ("ergm_decaimiento_1", R("sensibilidad/05_ergm_decaimiento.R", "1"), {}),
            ("ergm_decaimiento_2", R("sensibilidad/05_ergm_decaimiento.R", "2"), {}),
            ("cv_pliegues", R("sensibilidad/06_cv_pliegues.R"), {}),
        ],
    ],
    "bloques": [
        [
            ("m5_original", R("bloques/01_m5_original.R"), {}),
            ("bloques_grados_m2", R("bloques/04_bloques_grados.R", "m2"), {}),
            ("bloques_grados_grados", R("bloques/04_bloques_grados.R", "grados"), {}),
            ("pearson", R("bloques/06_pearson.R"), {}),
        ],
        [
            ("boot_m5_1", R("bloques/02_boot_m5.R", "1", "100"), {}),
            ("boot_m5_2", R("bloques/02_boot_m5.R", "101", "200"), {}),
            ("na_por_medio", R("bloques/09_na_por_medio.R"), {}),
            ("na_m5", R("bloques/10_na_m5.R"), {}),
        ],
        [("resumen_boot_m5", R("bloques/05_resumen_boot.R", "m5"), {})],
    ],
}
# Guiones de bloques que no corre el mando por su duración (unos 90 s por réplica): 07_boot_grados.R (estabilidad de la
# partición condicionada a los grados), 08_exploracion_amplia.R, 11_indicador_na.R y 12_figura.R. Se corren a mano con
# el uso que indica su cabecera.


def correr(etapa, nombre, orden, extra):
    env = dict(os.environ, MN_REPO=str(RAIZ), **extra)
    salida = RES / f"{etapa}_{nombre}.txt"
    t0 = time.time()
    with open(salida, "w", encoding="utf-8") as f:
        r = subprocess.run(orden, cwd=RAIZ, env=env, stdout=f, stderr=subprocess.STDOUT)
    seg = round(time.time() - t0, 1)
    return etapa, nombre, r.returncode, seg


def main(args):
    if "--listar" in args:
        for e, grupos in ETAPAS.items():
            print(e)
            for g in grupos:
                for n, o, _ in g:
                    print("   ", n, " ".join(o[1:]))
        return 0
    pedidas = [a for a in args if not a.startswith("-") and ":" not in a]
    # etapa:guion,guion corre solo esos guiones de la etapa (en un solo grupo)
    sueltos = [a for a in args if ":" in a]
    if not pedidas and not sueltos:
        pedidas = list(ETAPAS)
    RES.mkdir(exist_ok=True)
    nuevo = not (RES / "tiempos.csv").exists()
    fallas = 0
    with open(RES / "tiempos.csv", "a", encoding="utf-8", newline="") as ft:
        w = csv.writer(ft)
        if nuevo:
            w.writerow(["fecha", "etapa", "guion", "codigo_salida", "segundos"])
        plan = [(e, g) for e in pedidas for g in ETAPAS[e]]
        for s in sueltos:
            e, nombres = s.split(":", 1)
            nombres = nombres.split(",")
            plan.append((e, [x for g in ETAPAS[e] for x in g if x[0] in nombres]))
        for e, grupo in plan:
            if True:
                with ThreadPoolExecutor(max_workers=PROCESOS) as ex:
                    for et, n, rc, seg in ex.map(lambda x: correr(e, *x), grupo):
                        w.writerow([datetime.datetime.now().isoformat(timespec="seconds"), et, n, rc, seg])
                        ft.flush()
                        print(f"{et:13s} {n:18s} código {rc}  {seg:8.1f} s")
                        fallas += rc != 0
    if "ancla" in pedidas:
        rc = subprocess.run([PY, "-X", "utf8", "comprobar.py"], cwd=RAIZ).returncode
        fallas += rc != 0
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
