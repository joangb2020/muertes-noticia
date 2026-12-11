# cv_comun.py: rutas, id de nota estable, normalizacion y cargadores del frente "corpus y codificacion v10".
# Funciones puras (sin red). El texto de las notas solo se lee de la cache local; nunca se escribe en tablas compartidas.
import sys, re, json, gzip, hashlib, pathlib, unicodedata, urllib.parse

import pandas as pd

RAIZ = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia")
DATOS = RAIZ / "02_datos"
AQUI = pathlib.Path(__file__).resolve().parent                     # 02_datos\scripts\codificacion_v10
CORPUS = DATOS / "intermedios" / "corpus_v10"
COD = DATOS / "intermedios" / "codificacion_v10"
TEXTO = CORPUS / "texto_LOCAL"                                      # texto limpio por nota: NO redistribuir
INST = DATOS / "intermedios" / "instrumento_v10"
NAC = DATOS / "intermedios" / "medios_nacionales"
PROP = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\propuestas")
V9 = PROP / "pruebas_v9" / "A"; EXT = V9 / "ext2024"; PIL = PROP / "pruebas_v6" / "noticia" / "ronda2"
REV = RAIZ / "00_revision" / "construccion" / "lectura_codificacion" / "salidas"
for d in (CORPUS, COD, TEXTO):
    d.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(RAIZ / "herramientas"))

TOPE_TOTAL = 3000          # peticiones de red de toda la tarea (tareas corpus_*)
SEMILLA = 20261127

MEDIO_HOST = {"elespectador.com": "espectador", "caracol.com.co": "caracol", "infobae.com": "infobae", "bluradio.com": "blu",
              "cambiocolombia.com": "cambio", "pulzo.com": "pulzo", "elheraldo.co": "heraldo", "vanguardia.com": "vanguardia",
              "lasillavacia.com": "lasilla", "las2orillas.co": "las2orillas", "colombiainforma.info": "colombiainforma",
              "verdadabierta.com": "verdadabierta", "periodicolaultima.com": "laultima"}

_SEGUIMIENTO = re.compile(r"^(utm_|fbclid|gclid|mc_|outputtype|output|ref|cmpid|__twitter|amp$)", re.I)


def url_canonica(url):
    """URL canonica del proyecto, identica a la del instrumento v10 (02_datos\\scripts\\instrumento_v10\\instrumento.py,
    url_canonica): host en minusculas sin 'www.' y ruta decodificada, sin esquema, parametros, fragmento, sufijo /amp ni
    barra final. Determinista: solo depende de la URL, no de la pagina. prueba_cv.py comprueba que coincide con la del instrumento."""
    p = urllib.parse.urlsplit(str(url).strip())
    host = p.netloc.lower()
    host = host[4:] if host.startswith("www.") else host
    path = urllib.parse.unquote(p.path)
    path = re.sub(r"/amp/?$", "/", path).rstrip("/")
    return host + path


def url_canonica_v0(u):
    """Primera version de este frente (27-nov, 03:00), reemplazada para coincidir con el instrumento. Solo para migrar ids."""
    u = str(u).strip()
    p = urllib.parse.urlsplit(u)
    host = p.netloc.lower().split("@")[-1].split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    ruta = urllib.parse.unquote(p.path or "/")
    ruta = re.sub(r"/{2,}", "/", ruta)
    ruta = re.sub(r"/(amp|amp\.html)$", "", ruta)
    ruta = ruta.rstrip("/") or "/"
    q = sorted((k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True) if not _SEGUIMIENTO.match(k))
    return urllib.parse.urlunsplit(("https", host, ruta, urllib.parse.urlencode(q), ""))


def id_nota(u):
    """id de nota estable: sha1 (hex, 40) de la URL canonica."""
    return hashlib.sha1(url_canonica(u).encode("utf-8")).hexdigest()


def id_nota_v0(u):
    return hashlib.sha1(url_canonica_v0(u).encode("utf-8")).hexdigest()


def medio_de(u):
    h = urllib.parse.urlsplit(str(u)).netloc.lower()
    h = h[4:] if h.startswith("www.") else h
    for k, v in MEDIO_HOST.items():
        if h == k or h.endswith("." + k):
            return v
    return ""


def norm(s):
    """Minusculas sin tildes ni signos (para emparejar nombres y lugares)."""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()


def huella(s):
    """Huella corta de un texto normalizado (para plantillas: se guarda la huella, no el texto)."""
    return hashlib.sha1(norm(s).encode()).hexdigest()[:16]


def cargar_victimas():
    """Victimas 2016 a 2026 con nombre y seudonimo (los nombres solo viven en memoria). Indice: id."""
    V = pd.read_csv(DATOS / "intermedios" / "victimas_2016_2026.csv", dtype={"divipola_mpio": str, "divipola_dpto": str})
    N = pd.read_csv(DATOS / "intermedios" / "victimas_nombres_LOCAL.csv")
    V = V.merge(N, on="id", how="left")
    V["fecha"] = pd.to_datetime(V.fecha, errors="coerce")
    return V.set_index("id", drop=False)


def v9_cache():
    """Todas las notas de las dos caches de la v9: lista de (anio_cache, archivo, json)."""
    out = []
    for anio, d in ((2025, V9 / "cache_notas"), (2024, EXT / "cache_notas")):
        for f in sorted(d.iterdir()):
            if re.fullmatch(r"[0-9a-f]{32}\.json", f.name):
                out.append((anio, f.name, json.loads(f.read_text(encoding="utf-8"))))
    return out


def leer_texto(idn):
    """Texto limpio de una nota (dict con titulo, parrafos, papeles, ...) o None."""
    f = TEXTO / idn[:2] / f"{idn}.json.gz"
    if not f.exists():
        return None
    with gzip.open(f, "rt", encoding="utf-8") as g:
        return json.load(g)


def guardar_texto(idn, d):
    """Escribe el texto limpio solo si no existe o cambio (otros procesos pueden estar leyendolo), via archivo temporal."""
    f = TEXTO / idn[:2] / f"{idn}.json.gz"
    f.parent.mkdir(exist_ok=True)
    if f.exists():
        try:
            if leer_texto(idn) == json.loads(json.dumps(d, ensure_ascii=False)):
                return
        except Exception:
            pass
    tmp = f.with_suffix(".tmp")
    with gzip.open(tmp, "wt", encoding="utf-8") as g:
        json.dump(d, g, ensure_ascii=False)
    import os, time
    for k in range(10):                     # en Windows falla si otro proceso tiene el archivo abierto en ese instante
        try:
            os.replace(tmp, f); return
        except PermissionError:
            time.sleep(0.3)
    os.replace(tmp, f)


def iniciales(n):
    return "".join(t[0].upper() for t in str(n).split() if t and t[0].isalpha() and t.lower() not in ("de", "del", "la", "los"))


def peticiones_usadas():
    """Peticiones de red ya hechas por las tareas corpus_* (filas con desde_cache = 0 de sus bitacoras)."""
    n = 0
    for f in (DATOS / "bitacoras").glob("corpus_*.csv"):
        b = pd.read_csv(f, dtype=str)
        n += int((b.desde_cache == "0").sum())
    return n
