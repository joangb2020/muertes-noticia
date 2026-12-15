"""Mando único del repositorio: reproduce cifras, figuras y documentos desde la base congelada.

Uso:
    python reproducir.py                      modo rápido (por defecto)
    python reproducir.py verificar            huellas de la base y de las cachés, cifras ancla, identidad de cifras
    python reproducir.py rapido               verificar + cálculos que tardan poco (las tablas del nulo se recalculan
                                              desde la caché con huella) + cifras + figuras + documentos + pruebas
    python reproducir.py completo             rápido + lo que regenera cachés y modelos (horas)
    python reproducir.py rapido --solo red cifras    solo esas etapas del modo
    python reproducir.py --listar             etapas, guiones y modo de cada uno

Un modo mal escrito, una opción desconocida o una etapa inexistente terminan con código 2; si --solo solo
selecciona etapas sin guiones en el modo pedido (o de la etapa local), se avisa y el código es 3.

Cada guion escribe su salida de texto en resultados/registros/<etapa>_<nombre>.txt y su tiempo en
resultados/tiempos.csv. Los guiones corren uno tras otro (un solo proceso pesado a la vez). La raíz del repositorio
se pasa a cada guion en la variable de entorno MN_REPO.

Etapas: base, cifra, red, modelos, sensibilidad, captura, masacres, anios, texto, cifras, figuras, documentos, pruebas.
La etapa «local» no corre aquí: agrupa los guiones que necesitan archivos de trabajo que no se publican (archivos
LOCAL con nombres o territorio, o la caché de páginas de los medios); se listan con --listar y se describen en
docs/REPRODUCIR.md. Sus salidas agregadas están versionadas y las etapas siguientes las leen.

Sin la caché del nulo (resultados/cache/nulo), los modos verificar y rápido saltan con aviso las siete etapas que la
leen (NECESITAN_CACHE) y se usan sus salidas versionadas; el modo completo la regenera antes de esas etapas.

Variables de entorno: MN_RSCRIPT (ruta de Rscript; si no está, se busca en el PATH y en las instalaciones de R
de Windows).
"""

from __future__ import annotations

import csv
import datetime
import glob
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
RESULTADOS = RAIZ / "resultados"
REGISTROS = RESULTADOS / "registros"
PY = sys.executable
MODOS = ("verificar", "rapido", "completo")


def buscar_rscript() -> str:
    """Ruta de Rscript: MN_RSCRIPT, el PATH o la versión más nueva instalada en Archivos de programa."""
    if os.environ.get("MN_RSCRIPT"):
        return os.environ["MN_RSCRIPT"]
    en_path = shutil.which("Rscript")
    if en_path:
        return en_path
    programas = os.environ.get("ProgramFiles", "")
    candidatos = sorted(glob.glob(os.path.join(programas, "R", "R-*", "bin", "Rscript.exe"))) if programas else []
    return candidatos[-1] if candidatos else "Rscript"


RS = buscar_rscript()


def py(ruta: str, *args: str) -> list[str]:
    """Orden para un guion de Python."""
    return [PY, "-X", "utf8", ruta, *args]


def r(ruta: str, *args: str) -> list[str]:
    """Orden para un guion de R."""
    return [RS, ruta, *args]


A = "analisis"
# etapa -> lista de (nombre, orden, modo mínimo). Un guion corre si el modo pedido es igual o mayor que su modo.
ETAPAS: dict[str, list[tuple[str, list[str], str]]] = {
    "base": [
        ("cifras_ancla", py(f"{A}/a01_base_y_cifra/cifras_ancla.py"), "verificar"),
        ("comprobar_base", py("comprobar.py"), "verificar"),
    ],
    "cifra": [
        ("flujo_lectura", py(f"{A}/a01_base_y_cifra/06_flujo_lectura.py"), "rapido"),
        ("kappa", py(f"{A}/a01_base_y_cifra/06b_kappa.py"), "rapido"),
        ("direccion_error", py(f"{A}/a01_base_y_cifra/07_direccion_error.py"), "rapido"),
        ("c6_cota_mascara_red", py(f"{A}/a01_base_y_cifra/c6_cota_mascara_red.py"), "rapido"),
    ],
    "red": [
        # modo completo: primero lo que escribe la caché del nulo (la familia antes que las cadenas, que la leen)
        ("nulo_verifica", r(f"{A}/a02_red/nulo_lazos/v2_01_verifica.R"), "completo"),
        ("nulo_nucleo_exacto", r(f"{A}/a02_red/nulo_lazos/v2_01b_nucleo_exacto.R"), "completo"),
        ("nulo_familia_simetrica", r(f"{A}/a02_red/01_nulo_familia.R", "simetrica", "5000", "4"), "completo"),
        ("nulo_familia_actual", r(f"{A}/a02_red/01_nulo_familia.R", "actual", "5000", "4"), "completo"),
        ("nulo_cadena_lazos", r(f"{A}/a02_red/nulo_lazos/v2_02_cadena.R", "lazos", "5000", "1,2,3,4", "3000"), "completo"),
        ("nulo_cadena_curveball", r(f"{A}/a02_red/nulo_lazos/v2_02_cadena.R", "curveball", "5000", "1,2,3,4"), "completo"),
        # después, las tablas y los cálculos que leen la caché
        ("nulo_lazos_tablas", r(f"{A}/a02_red/nulo_lazos/v2_03_tablas.R"), "rapido"),
        ("familia_simetrica", r(f"{A}/a02_red/02_familia_tabla.R", "simetrica"), "rapido"),
        ("familia_actual", r(f"{A}/a02_red/02_familia_tabla.R", "actual"), "rapido"),
        ("cercania", r(f"{A}/a02_red/03_cercania.R"), "completo"),
        ("c1_juguete", py(f"{A}/a02_red/20_juguete.py"), "rapido"),
        ("c1_juguete_cadena", r(f"{A}/a02_red/20b_juguete_cadena.R"), "rapido"),
        ("c2_escalera", r(f"{A}/a02_red/21_escalera.R"), "rapido"),
        ("c3_tabla_por_anio", r(f"{A}/a02_red/22_tabla_por_anio.R"), "rapido"),
        ("c4_red_barajada", r(f"{A}/a02_red/23_red_barajada.R"), "rapido"),
        ("c5_exportar_nulo", r(f"{A}/a02_red/24_exportar_nulo.R"), "rapido"),
        ("mezcla_nulo", r(f"{A}/a02_red/04_mezcla_nulo.R"), "completo"),
        ("figura_nulos", r(f"{A}/a02_red/11_figura_nulos.R"), "completo"),
        ("margenes_fijos_base", r(f"{A}/a02_red/margenes_fijos/01_base_red.R"), "completo"),
        ("margenes_fijos_victima", r(f"{A}/a02_red/margenes_fijos/02_nulo_margenes_fijos.R", "victima", "2000", "20261210"), "completo"),
        ("margenes_fijos_hecho", r(f"{A}/a02_red/margenes_fijos/02_nulo_margenes_fijos.R", "hecho", "2000", "20261210"), "completo"),
        ("modularidad", r(f"{A}/a02_red/margenes_fijos/03_modularidad.R"), "completo"),
        ("modelos_simples", r(f"{A}/a02_red/margenes_fijos/04_modelos_simples.R"), "completo"),
    ],
    "modelos": [
        ("glmm", r(f"{A}/a03_modelos/modelos/01_glmm.R"), "completo"),
        ("hecho", r(f"{A}/a03_modelos/modelos/01b_hecho.R"), "completo"),
        ("sbm", r(f"{A}/a03_modelos/modelos/02_sbm.R"), "completo"),
        ("latente_propio", r(f"{A}/a03_modelos/modelos/03b_latente_propio.R"), "completo"),
        ("ergm", r(f"{A}/a03_modelos/modelos/04_ergm.R", "ajuste"), "completo"),
        ("bayes_hecho", r(f"{A}/a03_modelos/modelos/05b_bayes_hecho.R", "ajuste"), "completo"),
        ("bayes_victima", r(f"{A}/a03_modelos/modelos/05_bayes.R", "ajuste"), "completo"),
        ("cuadro", r(f"{A}/a03_modelos/modelos/06_cuadro.R"), "completo"),
    ],
    "sensibilidad": [
        ("validacion_hechos_penalizada", r(f"{A}/a10_sensibilidad/01_validacion_hechos_penalizada.R"), "completo"),
        ("captura_matriz", r(f"{A}/a10_sensibilidad/02_captura_matriz.R"), "completo"),
        ("cota_ceros_por_corte", py(f"{A}/a10_sensibilidad/03_cota_ceros_por_corte.py"), "completo"),
    ],
    "captura": [], "masacres": [], "anios": [], "texto": [],
    "cifras": [
        ("cifras_canonicas", py(f"{A}/a01_base_y_cifra/08_cifras_canonicas.py"), "rapido"),
        ("cifras_documento", py(f"{A}/a09_cifras/cifras_documento.py"), "rapido"),
        ("cifras_externos", py(f"{A}/a09_cifras/x02_cifras_externos.py"), "rapido"),
        ("cifras_v2", py(f"{A}/a09_cifras/x07_cifras_v2.py"), "rapido"),
        ("cifras_masacres_p3", py(f"{A}/a09_cifras/cifras_masacres_p3.py"), "rapido"),
        ("cifras_g1", py(f"{A}/a09_cifras/cifras_g1.py"), "rapido"),
        ("cifras_anios", py(f"{A}/a09_cifras/cifras_anios.py"), "rapido"),
        ("cifras_nuevas", py(f"{A}/a09_cifras/cifras_nuevas.py"), "rapido"),
        ("cifras_pedidas", py(f"{A}/a09_cifras/cifras_pedidas.py"), "rapido"),
        ("cifras_perfil", py(f"{A}/a09_cifras/cifras_perfil.py"), "rapido"),
        ("escribir_cifras", py("cifras/escribir_cifras.py"), "rapido"),
        ("comparar_cifras", py("cifras/comparar_cifras.py", "resultados/COMPARACION_CIFRAS.md"), "rapido"),
        ("para_figuras", py(f"{A}/comun/para_figuras.py"), "rapido"),
    ],
    "figuras": [("figuras", py("figuras/hacer_figuras.py"), "rapido")],
    "documentos": [
        ("articulo_corto", py("articulo/corto/compilar.py"), "rapido"),
        ("articulo_extendido", py("articulo/extendido/compilar.py"), "rapido"),
    ],
    "pruebas": [
        ("comprobar", py("comprobar.py"), "rapido"),
        ("pytest", [PY, "-X", "utf8", "-m", "pytest", "-q", "pruebas"], "rapido"),
    ],
}
# Guiones que necesitan archivos de trabajo que no se publican: sus salidas agregadas están versionadas.
LOCAL = {
    "cifra": ["analisis/a01_base_y_cifra/09_brechas_error_diferencial.py (territorio con municipio, archivo LOCAL)"],
    "red": ["analisis/a02_red/10_replica_lasilla.R (marco de ocho medios con identificadores, archivo LOCAL)"],
    "modelos": ["analisis/a03_modelos/05_modelos_validacion.R (cachés de los modelos con validación cruzada)",
                "analisis/a03_modelos/modelos_dos_mascaras/guiones/ (lee la carpeta de trabajo de los modelos)"],
    "captura": ["analisis/a04_captura/guiones/ (matrices de captura por víctima, archivos LOCAL)"],
    "masacres": ["analisis/a05_masacres/ (base de masacres con lugares y la caché de páginas)"],
    "anios": ["analisis/a06_anios/ (lista de 2019 a 2026 con lugares y fechas)"],
    "texto": ["analisis/a07_texto_y_grupos/ (texto de las notas en la caché de páginas)"],
    "cifras": ["analisis/a07_texto_y_grupos/grupos_armados/g12_cifras.py (se lee cifras_grupos.tex)",
               "analisis/a05_masacres/masacres/guiones/m14_cifras.py (se lee cifras_masacres.tex)"],
}


# Etapas del modo rápido que leen la caché del nulo (resultados/cache/nulo). Sin la caché, los modos verificar y rápido
# las saltan con aviso y se usan sus salidas versionadas; el modo completo regenera la caché antes de correrlas.
NECESITAN_CACHE = {"nulo_lazos_tablas", "familia_simetrica", "familia_actual", "c2_escalera", "c3_tabla_por_anio",
                   "c4_red_barajada", "c5_exportar_nulo"}
# Piezas que pueden faltar sin que el modo rápido falle (se avisa; en el modo completo su ausencia es falla).
OPCIONALES = {"articulo_extendido": "articulo/extendido/compilar.py"}


def cache_completa() -> bool:
    """True si están todos los archivos de la caché del nulo que lista cifras/HUELLAS_CACHE.json."""
    huellas = RAIZ / "cifras" / "HUELLAS_CACHE.json"
    if not huellas.exists():
        return False
    archivos = json.loads(huellas.read_text(encoding="utf-8"))["archivos"]
    return all((RESULTADOS / "cache" / "nulo" / e["archivo"]).exists() for e in archivos)


def ruta_del_guion(orden: list[str]) -> str | None:
    """Ruta relativa del guion que corre una orden (None si la orden no corre un archivo, como pytest)."""
    for x in orden[1:]:
        if x.endswith((".py", ".R")):
            return x
    return None


def correr(etapa: str, nombre: str, orden: list[str]) -> tuple[int, float]:
    """Corre un guion, guarda su salida y devuelve el código de salida y los segundos."""
    REGISTROS.mkdir(parents=True, exist_ok=True)
    entorno = dict(os.environ, MN_REPO=str(RAIZ), PYTHONIOENCODING="utf-8")
    t0 = time.time()
    with (REGISTROS / f"{etapa}_{nombre}.txt").open("w", encoding="utf-8") as salida:
        codigo = subprocess.run(orden, cwd=RAIZ, env=entorno, stdout=salida, stderr=subprocess.STDOUT).returncode
    return codigo, round(time.time() - t0, 1)


def listar() -> None:
    """Imprime las etapas, sus guiones y el modo de cada uno, y la etapa local."""
    for etapa, guiones in ETAPAS.items():
        print(etapa)
        for nombre, orden, modo in guiones:
            print(f"    {modo:9s} {nombre:26s} {' '.join(Path(x).name if i == 0 else x for i, x in enumerate(orden))}")
        for texto in LOCAL.get(etapa, []):
            print(f"    {'local':9s} {texto}")


def main(argumentos: list[str]) -> int:
    """Interpreta los argumentos y corre el modo pedido."""
    if "--listar" in argumentos:
        listar()
        return 0
    # Antes de --solo solo caben un modo y nada más; después, solo nombres de etapa. Lo mal escrito se rechaza.
    corte = argumentos.index("--solo") if "--solo" in argumentos else len(argumentos)
    previos = argumentos[:corte]
    malos = [a for a in previos if a not in MODOS]
    if malos or len(previos) > 1:
        print("argumentos no válidos:", " ".join(malos or previos),
              f"(modos: {', '.join(MODOS)}; opciones: --solo ETAPA ..., --listar)")
        return 2
    modo = previos[0] if previos else "rapido"
    solo = []
    if "--solo" in argumentos:
        solo = argumentos[corte + 1:]
        if not solo:
            print("--solo necesita al menos una etapa (ver python reproducir.py --listar)")
            return 2
        if "local" in solo:
            print("la etapa «local» no corre desde este mando: sus guiones necesitan archivos de trabajo que no se "
                  "publican (ver python reproducir.py --listar y docs/REPRODUCIR.md)")
            return 2
        desconocidas = [e for e in solo if e not in ETAPAS]
        if desconocidas:
            print("etapas desconocidas:", ", ".join(desconocidas), "(etapas:", ", ".join(ETAPAS) + ")")
            return 2
    nivel = MODOS.index(modo)
    if solo:
        vacias = [e for e in solo if not any(MODOS.index(m) <= nivel for _, _, m in ETAPAS[e])]
        for e in vacias:
            nota = (" Sus guiones piden un modo mayor." if ETAPAS[e] else
                    " Sus guiones son de la etapa local y no corren aquí." if LOCAL.get(e) else "")
            print(f"AVISO: la etapa {e} no tiene guiones que correr en el modo {modo}.{nota}")
        if len(vacias) == len(solo):
            print("resultado: no se corrió nada")
            return 3
    RESULTADOS.mkdir(exist_ok=True)
    tiempos = RESULTADOS / "tiempos.csv"
    cabecera = ["fecha", "modo", "etapa", "guion", "codigo_salida", "segundos"]
    if tiempos.exists() and tiempos.read_text(encoding="utf-8").split("\n", 1)[0].strip() != ",".join(cabecera):
        REGISTROS.mkdir(parents=True, exist_ok=True)
        tiempos.replace(REGISTROS / "tiempos_cabecera_anterior.csv")   # otra cabecera: se aparta y se empieza de nuevo
    nuevo = not tiempos.exists()
    cache_ok = cache_completa()
    if not cache_ok and modo != "completo":
        print("AVISO: falta la caché del nulo (resultados/cache/nulo, ver docs/REPRODUCIR.md); se saltan las etapas "
              "que la leen y se usan sus salidas versionadas")
    fallas, avisos = [], []
    with tiempos.open("a", encoding="utf-8", newline="") as ft:
        escritor = csv.writer(ft)
        if nuevo:
            escritor.writerow(cabecera)
        for etapa, guiones in ETAPAS.items():
            if solo and etapa not in solo:
                continue
            for nombre, orden, minimo in guiones:
                if MODOS.index(minimo) > nivel:
                    continue
                if nombre in NECESITAN_CACHE and not cache_ok and modo != "completo":
                    print(f"{etapa:11s} {nombre:26s} sin la caché del nulo: se salta y se usa la salida versionada")
                    avisos.append(f"{etapa}/{nombre} (sin caché)")
                    continue
                guion = ruta_del_guion(orden)
                if guion is not None and not (RAIZ / guion).exists():
                    if nombre in OPCIONALES and modo != "completo":
                        print(f"{etapa:11s} {nombre:26s} AVISO: falta {guion}")
                        avisos.append(f"{etapa}/{nombre} (falta {guion})")
                    else:
                        print(f"{etapa:11s} {nombre:26s} FALLA: falta {guion}")
                        fallas.append(f"{etapa}/{nombre} (falta {guion})")
                    continue
                codigo, segundos = correr(etapa, nombre, orden)
                escritor.writerow([datetime.datetime.now().isoformat(timespec="seconds"), modo, etapa, nombre, codigo,
                                   segundos])
                ft.flush()
                print(f"{etapa:11s} {nombre:26s} código {codigo}  {segundos:8.1f} s")
                if codigo:
                    fallas.append(f"{etapa}/{nombre}")
    if avisos:
        print("avisos:", ", ".join(avisos))
    print("resultado:", ("todo corrió" + (" con avisos" if avisos else "")) if not fallas
          else "fallaron: " + ", ".join(fallas) + " (ver resultados/registros/)")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
