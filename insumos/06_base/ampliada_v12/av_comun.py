# av_comun.py: rutas y funciones comunes de la ampliación de la v12 (3 de diciembre de 2026), que sigue a la lectura dirigida.
# Dos ampliaciones, con el mismo instrumento del cierre de la v10 (reglas A, qwen3:8b local con b_v3 y adjudicador):
#   colateral        (sin red) las 986 notas que bajó la lectura dirigida son también candidatas sin leer de pares de otras celdas
#                    de 2024 y 2025 (fuera de los bloques B y D). Se leen con A, confirmación por el cuerpo, B y c07b.
#   mapa_recuperado  (con red, tope total de 80 peticiones) se vuelven a pedir a Caracol y El Heraldo los mapas diarios que
#                    respondieron 500 o 504; si responden, el instrumento pasa sobre esos días para todas las víctimas cuya
#                    ventana los incluye y se bajan y leen las candidatas nuevas (criterio de lectura del cierre).
# Nada de esta carpeta escribe en 02_datos\base_v10_cerrada\ ni en 02_datos\base_v12_dirigida\. Los guiones del cierre, de
# codificacion_v10, de instrumento_v10 y de dirigida_v12 no se editan: aquí hay envoltorios y copias parametrizadas.
import sys, csv, json, hashlib, pathlib, datetime as dt

RAIZ = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia")
DATOS = RAIZ / "02_datos"
CERRADA = DATOS / "base_v10_cerrada"
BASE_DIRIGIDA = DATOS / "base_v12_dirigida"
INT = DATOS / "intermedios"
COD = INT / "codificacion_v10"
CORPUS = INT / "corpus_v10"
INST = INT / "instrumento_v10"
DIRIGIDA = INT / "dirigida_v12"                       # salidas de la lectura dirigida (solo lectura aquí)
AMPLIADA = INT / "ampliada_v12"                       # listas, registros y salidas de trabajo de esta ampliación
RESPALDO = INT / "respaldo_antes_ampliada_2026-12-03"
RESPALDO_DIRIGIDA = INT / "respaldo_antes_dirigida_2026-12-03"
BITACORA = DATOS / "bitacoras" / "ampliada_v12_2026-12-03.md"
SCRIPTS = DATOS / "scripts"
CV = SCRIPTS / "codificacion_v10"
CIERRE = SCRIPTS / "cierre_v10"
DV = SCRIPTS / "dirigida_v12"
IV = SCRIPTS / "instrumento_v10"
PY = __import__("sys").executable
ANIOS = ("2024", "2025")
MEDIOS_MAPA = ("caracol", "heraldo")
TOPE_TOTAL = 80                                       # peticiones a sitios de medios, todas las tareas ampliada_v12_* juntas
HUELLA_B, DIGEST_B = "297fab8f1f", "500a1f067a9f"
AMPLIADA.mkdir(exist_ok=True); (AMPLIADA / "logs").mkdir(exist_ok=True)

# carpetas de intermedios que esta ampliación puede tocar (las mismas del respaldo de la dirigida, más el instrumento de 2024 y 2025)
INST_ARCHIVOS = [f"{n}_{a}.csv" for a in ANIOS for n in ("celdas", "evidencia", "candidatas_a_leer", "candidatas_ampliadas", "cobertura",
                                                         "candidatas_ampliadas_corte3", "muestra_ampliadas_p45", "fecha_confiable")]


def archivos_vigilados():
    """Archivos de intermedios que el respaldo cubre: sueltos de codificacion_v10 y corpus_v10, adjudicacion_clave,
    adjudicacion_LOCAL, salidas crudas de B (b_v3), texto y extracción de las notas, y el instrumento de 2024 y 2025."""
    out = [f for f in sorted(COD.iterdir()) if f.is_file()]
    for d in (COD / "adjudicacion_clave", COD / "adjudicacion_LOCAL", COD / "b_crudo_LOCAL" / "b_v3_297fab8f1f_qwen3-8b",
              CORPUS / "texto_LOCAL", CORPUS / "extraccion_LOCAL"):
        out += sorted(x for x in d.rglob("*") if x.is_file())
    out += [f for f in sorted(CORPUS.iterdir()) if f.is_file()]
    out += [INST / n for n in INST_ARCHIVOS if (INST / n).exists()]
    return out


def sha256(f):
    h = hashlib.sha256()
    with open(f, "rb") as g:
        for b in iter(lambda: g.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def verificar_base(carpeta):
    """Compara cada archivo de una base con su MANIFIESTO.json (bytes y SHA-256) y mira que no haya archivos de más."""
    carpeta = pathlib.Path(carpeta)
    m = json.loads((carpeta / "MANIFIESTO.json").read_text(encoding="utf-8"))
    malos, vistos = [], set()
    for a in m["archivos"]:
        f = carpeta / a["archivo"]; vistos.add(a["archivo"])
        if not f.exists() or f.stat().st_size != a["bytes"] or sha256(f) != a["sha256"]:
            malos.append(a["archivo"])
    extra = sorted(x.name for x in carpeta.iterdir() if x.name not in vistos and x.name != "MANIFIESTO.json")
    return {"hora": dt.datetime.now().isoformat(timespec="seconds"), "archivos_en_manifiesto": len(m["archivos"]),
            "distintos_del_manifiesto": malos, "archivos_fuera_del_manifiesto": extra,
            "sha256_manifiesto": sha256(carpeta / "MANIFIESTO.json"), "identica": not malos and not extra}


def leer_csv(f):
    with open(f, encoding="utf-8-sig", newline="") as g:
        return list(csv.DictReader(g))


def usadas_total():
    """Peticiones de red ya hechas por las tareas ampliada_v12_* (filas con desde_cache = 0 de sus bitácoras)."""
    n = 0
    for f in (DATOS / "bitacoras").glob("ampliada_v12_*.csv"):
        with open(f, encoding="utf-8") as g:
            n += sum(1 for fila in csv.DictReader(g) if fila.get("desde_cache") == "0")
    return n


def anotar(texto):
    """Agrega un bloque a la bitácora de la ampliación, con la hora."""
    nuevo = not BITACORA.exists()
    with open(BITACORA, "a", encoding="utf-8") as g:
        if nuevo:
            g.write("# Bitácora de la ampliación de la v12, 3 de diciembre de 2026\n\n"
                    "Proceso de datos. Objetivo: seguir mejorando la base después de la lectura dirigida con dos ampliaciones que no "
                    "dependen de ninguna decisión pendiente: (1) leer los pares colaterales de las 986 notas que bajó la lectura dirigida "
                    "(sin red) y (2) volver a pedir a Caracol y El Heraldo los mapas diarios que respondieron 500 o 504 y leer las "
                    "candidatas nuevas (tope total de 80 peticiones). No se construye la base final: queda todo listo para adjudicar. "
                    "`02_datos\\base_v10_cerrada\\` y `02_datos\\base_v12_dirigida\\` no se tocan. Aquí solo hay conteos e "
                    "identificadores internos: ningún nombre, titular ni URL de nota.\n\n"
                    "Guiones: `02_datos\\scripts\\ampliada_v12\\`. Salidas de trabajo: `02_datos\\intermedios\\ampliada_v12\\`. "
                    "Respaldo: `02_datos\\intermedios\\respaldo_antes_ampliada_2026-12-03\\`.\n")
        g.write(f"\n## {dt.datetime.now():%H:%M} {texto.strip()}\n")
