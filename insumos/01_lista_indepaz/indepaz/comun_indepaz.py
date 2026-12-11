# comun_indepaz.py: rutas, raspador y utilidades compartidas por los scripts de la fuente de casos (Indepaz), fase 1.
# Toda peticion de red pasa por herramientas/prensa_web.py (robots.txt por URL, agente de usuario genérico, 3,5 s por sitio, tope y bitacora).
import sys, pathlib, hashlib, csv, datetime as dt, re, unicodedata

RAIZ = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia")
DATOS = RAIZ / "02_datos"
CRUDOS = DATOS / "crudos" / "indepaz"
INTER = DATOS / "intermedios"
SCRIPTS = DATOS / "scripts" / "indepaz"
TRABAJO = CRUDOS / "_trabajo"          # tablas parseadas por anio (con nombres; locales, no se redistribuyen)
PROP = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\propuestas")   # solo lectura
V6 = PROP / "pruebas_v6" / "noticia"
V9 = PROP / "pruebas_v9" / "A"
GEONAMES = V6 / "datos" / "geonames"
TAREA, TOPE = "indepaz_fase1", 200
sys.path.insert(0, str(RAIZ / "herramientas"))


def raspador():
    from prensa_web import Raspador
    return Raspador(raiz=str(DATOS), tarea=TAREA, tope=TOPE)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def guardar_crudo(r, url, nombre, descripcion, manifiesto_filas, binario=True):
    """Baja url (o la toma de la cache), la guarda byte a byte en CRUDOS/nombre y anota una fila en el manifiesto."""
    d = r.bajar(url, binario=binario)
    destino = CRUDOS / nombre
    destino.parent.mkdir(parents=True, exist_ok=True)
    if d["http"] == 200:
        contenido = d["html"] if isinstance(d["html"], (bytes, bytearray)) else d["html"].encode("utf-8")
        if not destino.exists() or destino.read_bytes() != contenido:
            destino.write_bytes(contenido)
    fila = {"archivo": nombre, "url": url, "url_final": d.get("url_final", url), "http": d["http"],
            "fecha_consulta": d.get("bajado", dt.datetime.now().isoformat(timespec="seconds")),
            "bytes": destino.stat().st_size if destino.exists() and d["http"] == 200 else 0,
            "sha256": sha256(destino) if destino.exists() and d["http"] == 200 else "",
            "desde_cache": int(bool(d.get("desde_cache"))), "descripcion": descripcion}
    manifiesto_filas.append(fila)
    return d, destino


def escribir_manifiesto(filas, archivo=CRUDOS / "MANIFIESTO.csv"):
    """Actualiza el manifiesto: una fila por archivo (la ultima gana)."""
    previas = {}
    if archivo.exists():
        with open(archivo, encoding="utf-8") as f:
            for x in csv.DictReader(f):
                previas[x["archivo"]] = x
    for x in filas:
        previas[x["archivo"]] = {k: str(v) for k, v in x.items()}
    campos = ["archivo", "url", "url_final", "http", "fecha_consulta", "bytes", "sha256", "desde_cache", "descripcion"]
    with open(archivo, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        for k in sorted(previas):
            w.writerow({c: previas[k].get(c, "") for c in campos})
