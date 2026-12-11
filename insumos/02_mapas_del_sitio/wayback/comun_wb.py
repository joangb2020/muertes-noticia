# comun_wb.py: rutas, parámetros y utilidades comunes del frente Wayback (fase 1, "¿Qué muertes son noticia?").
# El frente mide con el archivo de Internet (Wayback Machine) cuántas notas sobre víctimas no traen los mapas del sitio.
# Escribe solo en 02_datos\intermedios\wayback\ (salidas) y 02_datos\scripts\wayback\ (código). Toda petición de red pasa por
# herramientas\prensa_web.py (Raspador) con tareas wb_<medio>_<anio> y un tope global de 2 500 peticiones para todo el frente.
import sys, re, csv, json, glob, pathlib, urllib.parse
import pandas as pd, numpy as np

RAIZ = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia")
DATOS = RAIZ / "02_datos"
SAL = DATOS / "intermedios" / "wayback"
CDX = SAL / "cdx"                      # listados del índice CDX (solo URL y marca de captura), uno por consulta
INS = DATOS / "intermedios" / "instrumento_v10"
PROP = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\propuestas")
sys.path.insert(0, str(RAIZ / "herramientas"))
sys.path.insert(0, str(DATOS / "scripts" / "instrumento_v10"))

TOPE_GLOBAL = 2500                      # tope de la tarea para todas las tareas wb_*
SEMILLA = 20261127
ANIOS = (2024, 2025, 2026)
VENT = (-3, 21)
PY = __import__("sys").executable

# Mapas del sitio por año (los de 2025 que reproducen la v9 son los de ronda2; ver informe del instrumento v10, sección 3)
MAPAS = {2024: PROP / "pruebas_v9" / "A" / "ext2024" / "datos" / "sitemaps",
         2025: PROP / "pruebas_v6" / "noticia" / "ronda2" / "datos" / "sitemaps",
         2026: DATOS / "crudos" / "mapas" / "2026", 2023: DATOS / "crudos" / "mapas" / "2023", 2022: DATOS / "crudos" / "mapas" / "2022"}
# Otras descargas de mapas que también cuentan como "el mapa" (primera descarga de 2025 y relleno del hueco de Infobae, si existe)
MAPAS_EXTRA = [PROP / "pruebas_v6" / "noticia" / "datos" / "sitemaps", DATOS / "crudos" / "mapas" / "2025"]

# Medios de esta etapa, en orden de prioridad (1: los cinco grandes; 2: si alcanza)
MEDIOS = {"infobae": 1, "caracol": 1, "espectador": 1, "blu": 1, "vanguardia": 1, "heraldo": 2, "cambio": 2, "lasilla": 2}
CON_FECHA_EN_URL = {"infobae", "caracol", "vanguardia", "heraldo", "cambio"}
# Prefijos de sección para el índice CDX. {Y} año, {MM} mes. Escogidos con las secciones donde caen las notas localizadas (N o P
# cierta) del instrumento v10 en 2024 a 2026 (scripts\wayback\w00_diseno.py imprime la distribución).
PREFIJOS = {
    "infobae": ["infobae.com/colombia/{Y}/{MM}/"],
    "caracol": ["caracol.com.co/{Y}/{MM}/"],
    "vanguardia": ["vanguardia.com/colombia/{Y}/", "vanguardia.com/judicial/{Y}/", "vanguardia.com/politica/{Y}/", "vanguardia.com/santander/{Y}/"],
    "heraldo": ["elheraldo.co/colombia/{Y}/", "elheraldo.co/judicial/{Y}/", "elheraldo.co/politica/{Y}/", "elheraldo.co/cesar/{Y}/",
                "elheraldo.co/la-guajira/{Y}/", "elheraldo.co/bolivar/{Y}/", "elheraldo.co/cordoba/{Y}/", "elheraldo.co/sucre/{Y}/",
                "elheraldo.co/magdalena/{Y}/", "elheraldo.co/atlantico/{Y}/", "elheraldo.co/region-caribe/{Y}/"],
    "cambio": ["cambiocolombia.com/pais/articulo/{Y}/", "cambiocolombia.com/poder/articulo/{Y}/",
               "cambiocolombia.com/conflicto-armado-en-colombia/articulo/{Y}/"],
    # sin fecha en la URL: prefijo de sección con rango de captura
    "espectador": ["elespectador.com/colombia", "elespectador.com/judicial/", "elespectador.com/politica/"],
    "blu": ["bluradio.com/regiones/", "bluradio.com/nacion/", "bluradio.com/judicial/", "bluradio.com/politica/"],
    "lasilla": ["lasillavacia.com/en-vivo/", "lasillavacia.com/silla-nacional/"],
}
DIAS_DESPUES_CAPTURA = 30   # medios sin fecha en la URL: capturas hasta 30 días después del fin de la última ventana

# Patrones de URL de nota (después de url_canonica y en minúsculas). Lo que no los cumple (portadas, etiquetas, autores) no cuenta.
NOTA = {
    "infobae": r"^infobae\.com/colombia/20\d\d/\d\d/\d\d/[^/]+$",
    "caracol": r"^caracol\.com\.co/20\d\d/\d\d/\d\d/[^/]+$",
    "vanguardia": r"^vanguardia\.com/[a-z-]+(/[a-z-]+)?/20\d\d/\d\d/\d\d/[^/]+$",
    "heraldo": r"^elheraldo\.co/[a-z-]+/20\d\d/\d\d/\d\d/[^/]+$",
    "cambio": r"^cambiocolombia\.com/[a-z-]+/articulo/20\d\d/\d\d?/[^/]+$",
    "espectador": r"^elespectador\.com/(colombia|colombia-20|judicial|politica)(/[a-z0-9-]+)?/[a-z0-9-]+-[a-z0-9-]+-[a-z0-9-]+-[a-z0-9-]+[^/]*$",
    "blu": r"^bluradio\.com/(regiones|nacion|judicial|politica)(/[a-z0-9-]+)?/[a-z0-9-]+-[a-z]{2}\d{1,3}$",
    "lasilla": r"^lasillavacia\.com/(en-vivo|silla-nacional)/[a-z0-9-]+-[a-z0-9-]+-[a-z0-9-]+[^/]*$",
}
RX_NOTA = {k: re.compile(v) for k, v in NOTA.items()}
RX_FECHA_URL = re.compile(r"/(20\d\d)/(\d\d)/(\d\d)/")
RX_FECHA_CAMBIO = re.compile(r"/articulo/(20\d\d)/(\d\d?)/")


def canon(u):
    """URL canónica en minúsculas: sin esquema, www, puerto, parámetros, fragmento, /amp ni barra final; %XX decodificado."""
    p = urllib.parse.urlsplit(str(u).strip())
    host = p.netloc.lower().split(":")[0]
    host = host[4:] if host.startswith("www.") else host
    path = urllib.parse.unquote(p.path)
    path = re.sub(r"/amp/?$", "/", path).rstrip("/")
    return (host + path).lower()


def es_nota(medio, uc):
    return bool(RX_NOTA[medio].match(uc))


def fecha_url(medio, uc):
    """Fecha de publicación según la URL (AAAA-MM-DD), o mes (AAAA-MM) en Cambio; vacío si la URL no trae fecha."""
    m = RX_FECHA_URL.search("/" + uc + "/")
    if m: return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    m = RX_FECHA_CAMBIO.search("/" + uc + "/")
    if m: return f"{m.group(1)}-{int(m.group(2)):02d}"
    return ""


def mapa_union(medio):
    """URL canónicas de todos los mapas del medio (2022 a 2026 y descargas extra), con su fecha más antigua."""
    out = {}
    archivos = [d / f"{medio}.csv" for d in MAPAS.values()] + [f for d in MAPAS_EXTRA for f in sorted(d.glob(f"{medio}*.csv"))
                                                              if not re.search(r"_(dias|log)\.csv$", f.name)]
    for f in archivos:
        if not f.exists(): continue
        try:
            m = pd.read_csv(f, dtype=str, keep_default_na=False, usecols=lambda c: c in ("url", "loc", "fecha"))
        except Exception:
            continue
        col = "url" if "url" in m else ("loc" if "loc" in m else None)
        if col is None: continue
        fe = m["fecha"] if "fecha" in m else pd.Series([""] * len(m))
        for u, f_ in zip(m[col], fe):
            c = canon(u)
            if c not in out or (f_ and f_ < out[c]): out[c] = f_
    return out


def usadas_global():
    """Peticiones de red (desde_cache = 0) en todas las bitácoras wb_*."""
    n = 0
    for f in glob.glob(str(DATOS / "bitacoras" / "wb_*.csv")):
        with open(f, encoding="utf-8") as fh:
            n += sum(1 for x in csv.DictReader(fh) if x.get("desde_cache") == "0")
    return n


def raspador(medio, anio, cupo=None, timeout=180):
    """Raspador de la tarea wb_<medio>_<anio> con tope = lo que ya usó la tarea + lo que queda del tope global (o el cupo dado)."""
    from prensa_web import Raspador
    r = Raspador(raiz=DATOS, tarea=f"wb_{medio}_{anio}", tope=10 ** 9, timeout=timeout)
    queda = TOPE_GLOBAL - usadas_global()
    r.tope = r.n + max(0, min(queda, cupo if cupo is not None else queda))
    return r
