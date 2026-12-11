# dv_comun.py: rutas y funciones comunes de la lectura dirigida de la v12 (3 de diciembre de 2026).
# La lectura dirigida baja y codifica, con el mismo instrumento del cierre de la v10, las candidatas que ya estaban identificadas
# y nunca se descargaron de dos bloques de celdas de 2024 y 2025 (once medios):
#   bloque B  celdas "0_corte" de las víctimas sin ninguna nota en los once medios (sus ampliadas sin leer);
#   bloque D  celdas "NA_pendiente" de esas mismas víctimas (candidatas del instrumento, extra y ampliadas sin leer).
# Las celdas se eligen por su resultado (víctimas sin ninguna nota): sirven para la cota, y sus tasas por medio no se comparan
# con las del resto. Por eso quedan marcadas (columna lectura_dirigida de la base nueva; ver d9_base_v12.py).
# Nada de esta carpeta escribe en 02_datos\base_v10_cerrada\.
import csv, json, hashlib, pathlib, datetime as dt

RAIZ = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia")
DATOS = RAIZ / "02_datos"
CERRADA = DATOS / "base_v10_cerrada"
INT = DATOS / "intermedios"
COD = INT / "codificacion_v10"
CORPUS = INT / "corpus_v10"
DIRIGIDA = INT / "dirigida_v12"                      # listas, registros y salidas de trabajo de esta tanda
RESPALDO = INT / "respaldo_antes_dirigida_2026-12-03"
BITACORA = DATOS / "bitacoras" / "dirigida_v12_2026-12-03.md"
CV = DATOS / "scripts" / "codificacion_v10"
CIERRE = DATOS / "scripts" / "cierre_v10"
PY = __import__("sys").executable
ANIOS = ("2024", "2025")
TOPE_TOTAL = 999                                     # peticiones a sitios de medios, todas las tareas dirigida_v12_* juntas
DIRIGIDA.mkdir(exist_ok=True)


def sha256(f):
    h = hashlib.sha256()
    with open(f, "rb") as g:
        for b in iter(lambda: g.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def verificar_cerrada():
    """Compara cada archivo de base_v10_cerrada con su MANIFIESTO.json (bytes y SHA-256). Devuelve dict con el resultado."""
    m = json.loads((CERRADA / "MANIFIESTO.json").read_text(encoding="utf-8"))
    malos, vistos = [], set()
    for a in m["archivos"]:
        f = CERRADA / a["archivo"]; vistos.add(a["archivo"])
        if not f.exists() or f.stat().st_size != a["bytes"] or sha256(f) != a["sha256"]:
            malos.append(a["archivo"])
    extra = sorted(x.name for x in CERRADA.iterdir() if x.name not in vistos and x.name != "MANIFIESTO.json")
    return {"hora": dt.datetime.now().isoformat(timespec="seconds"), "archivos_en_manifiesto": len(m["archivos"]),
            "distintos_del_manifiesto": malos, "archivos_fuera_del_manifiesto": extra,
            "sha256_manifiesto": sha256(CERRADA / "MANIFIESTO.json"),
            "identica": not malos and not extra}


def leer_csv(f):
    with open(f, encoding="utf-8-sig", newline="") as g:
        return list(csv.DictReader(g))


def anotar(texto):
    """Agrega un bloque a la bitácora de la tanda, con la hora."""
    nuevo = not BITACORA.exists()
    with open(BITACORA, "a", encoding="utf-8") as g:
        if nuevo:
            g.write("# Bitácora de la lectura dirigida de la v12, 3 de diciembre de 2026\n\n"
                    "Proceso de datos de la v12. Autorización del 3 de diciembre de 2026: bajar de los sitios de los medios, con "
                    "pausa y con un tope total de 999 peticiones, las candidatas ya identificadas que nunca se descargaron; codificarlas "
                    "con el mismo instrumento del cierre (reglas, modelo de lenguaje local y adjudicador) y dejar lista una base nueva en "
                    "carpeta propia. La base cerrada (`02_datos\\base_v10_cerrada\\`) no se toca. En esta bitácora solo hay conteos e "
                    "identificadores internos.\n")
        g.write(f"\n## {dt.datetime.now():%H:%M} {texto.strip()}\n")
