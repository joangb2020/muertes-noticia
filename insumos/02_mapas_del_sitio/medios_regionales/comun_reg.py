# comun_reg.py: rutas, periodos, medios y utilidades del frente de medios regionales (fase 1).
# Toda peticion de red pasa por herramientas/prensa_web.py (robots.txt por URL, agente de usuario genérico, pausa por sitio coordinada entre
# procesos, tope por tarea, vetos y bitacora en 02_datos/bitacoras/<tarea>.csv). Tareas: reg_<etapa>_<medio>.
# Ademas de la pausa de 3,5 s de la libreria se respeta el Crawl-delay que declare el robots.txt del sitio (Choco 7 Dias pide 20 s,
# La Ultima 10 s): raspador() sube la pausa de la tarea a ese valor.
import sys, re, html, pathlib, datetime as dt

RAIZ = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia")
DATOS = RAIZ / "02_datos"
MAPAS = DATOS / "crudos" / "mapas_regionales"           # mapas_regionales/<medio>/<anio>.csv
INTER = DATOS / "intermedios" / "medios_regionales"
SCRIPTS = DATOS / "scripts" / "medios_regionales"
INSTR = DATOS / "scripts" / "instrumento_v10"
PROP = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\propuestas")   # solo lectura
V9DATA = PROP / "pruebas_v9" / "A" / "entrega" / "data"
sys.path.insert(0, str(RAIZ / "herramientas"))

HOY = dt.date(2026, 11, 27)
LIMITE_ANTIGUO = dt.date(2021, 12, 29)   # inicio del periodo de 2022
# Periodo de cada anio: ventanas [t-3, t+21] de las victimas del anio (los mismos de comun_nac.py del frente nacional).
PERIODOS = {2024: (dt.date(2023, 12, 29), dt.date(2025, 1, 21)),
            2025: (dt.date(2024, 12, 29), dt.date(2026, 1, 21)),
            2026: (dt.date(2025, 12, 29), HOY),
            2023: (dt.date(2022, 12, 29), dt.date(2024, 1, 21)),
            2022: (dt.date(2021, 12, 29), dt.date(2023, 1, 21))}
ANIOS = [2024, 2025, 2026, 2023, 2022]

# cms: yoast (post-sitemapN.xml), drupal (sitemap.xml?page=N), wpcore (wp-sitemap-posts-post-N.xml).
# orden: sentido en que crece el numero de hoja ("asc": la hoja mas alta es la mas reciente; "desc": la hoja 1 es la mas reciente).
MEDIOS = {
    "choco7dias": {"nombre": "Chocó 7 Días", "host": "choco7dias.com", "indice": "https://choco7dias.com/sitemap_index.xml",
                   "cms": "yoast", "orden": "asc", "tope_mapas": 25},
    "proclama": {"nombre": "Proclama del Cauca (hoy proclamadelpacifico.com)", "host": "proclamadelpacifico.com",
                 "indice": "https://proclamadelpacifico.com/sitemap_index.xml", "cms": "yoast", "orden": "asc", "tope_mapas": 30},
    "radionacional": {"nombre": "Radio Nacional", "host": "www.radionacional.co", "indice": "https://www.radionacional.co/sitemap.xml",
                      "cms": "drupal", "orden": "asc", "tope_mapas": 45},
    "minuto30": {"nombre": "Minuto30", "host": "www.minuto30.com", "indice": "https://www.minuto30.com/sitemap_index.xml",
                 "cms": "yoast", "orden": "desc", "tope_mapas": 130, "slug_en_titulo": True},
    "laopinion": {"nombre": "La Opinión", "host": "laopinion.com.co", "indice": "https://www.laopinion.co/sitemap.xml",
                  "cms": "drupal", "orden": "asc", "tope_mapas": 80},
    "periodicodelmeta": {"nombre": "Periódico del Meta", "host": "periodicodelmeta.com",
                         "indice": "https://periodicodelmeta.com/sitemap_index.xml", "cms": "yoast", "orden": "desc", "tope_mapas": 80},
    "lanacion": {"nombre": "La Nación", "host": "www.lanacion.com.co", "indice": "https://www.lanacion.com.co/sitemap_index.xml",
                 "cms": "yoast", "orden": "desc", "tope_mapas": 330},
    "laultima": {"nombre": "La Última", "host": "periodicolaultima.com", "indice": "https://www.periodicolaultima.com/sitemap.xml",
                 "cms": "wpcore", "orden": "asc", "tope_mapas": 25},
}
RX_HOJA = {"yoast": re.compile(r"/post-sitemap(\d*)\.xml$"), "drupal": re.compile(r"sitemap\.xml\?page=(\d+)$"),
           "wpcore": re.compile(r"wp-sitemap-posts-post-(\d+)\.xml$")}
RX_RUTA = re.compile(r"/(20\d\d)/(\d\d)/(\d\d)/")


def crawl_delay(host):
    """Mayor Crawl-delay declarado para el agente de usuario * (o para todos) en el robots.txt guardado por la libreria."""
    f = DATOS / "robots" / f"{host}.txt"
    if not f.exists():
        return 0.0
    vals = [float(x) for x in re.findall(r"(?im)^\s*crawl-delay\s*:\s*([\d.]+)", f.read_text(encoding="utf-8"))]
    return max(vals) if vals else 0.0


def raspador(tarea, tope, host=None):
    from prensa_web import Raspador
    r = Raspador(raiz=str(DATOS), tarea=tarea, tope=tope)
    if host:
        r.robots(f"https://{host}/")          # baja (o lee) robots.txt antes de fijar la pausa
        r.pausa = max(r.pausa, crawl_delay(host))
    return r


def texto(d):
    """Contenido de una respuesta de la libreria como texto (una entrada de cache guardada en binario trae b64)."""
    if "html" in d:
        return d["html"] if isinstance(d["html"], str) else d["html"].decode("utf-8", "replace")
    if "b64" in d:
        import base64
        return base64.b64decode(d["b64"]).decode("utf-8", "replace")
    return ""


def a_bogota(marca):
    """Dia en hora de Colombia de una marca ISO (misma regla que instrumento_v10.a_bogota)."""
    import pandas as pd
    s = str(marca or "").strip()
    if not s or s.lower() == "nan":
        return ""
    if len(s) <= 10:
        return s[:10]
    try:
        t = pd.Timestamp(s)
    except Exception:
        return s[:10]
    if t.tzinfo is not None:
        t = t.tz_convert("America/Bogota")
    return str(t.date())


def fecha_ruta(url):
    m = RX_RUTA.search(str(url))
    if not m:
        return ""
    try:
        return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat()
    except ValueError:
        return ""


RX_DMY = re.compile(r"(\d{1,2})/(\d{1,2})/(20\d\d)")
RX_TIME = re.compile(r'<time[^>]*datetime="([^"]+)"')
MURO = re.compile(r'"isAccessibleForFree"\s*:\s*"?(false|False)"?')
# Regla de pago: una nota que se declara de pago no se usa por su cuerpo aunque el HTML llegue completo
# (el muro existe aunque sea del lado del navegador). Declaraciones que cuentan: isAccessibleForFree falso en el JSON-LD (la marca de
# La Opinion, en todas sus notas) o la meta article:content_tier / content_tier con valor locked o metered.
TIER = re.compile(r'<meta[^>]+(?:property|name)="(?:article:)?content_tier"[^>]+content="(?:locked|metered)"', re.I)
# Lo que el sitio muestra sin pagar y se conserva en las tablas de una nota de pago: titular, descripcion, fechas y seccion.
SOLO_DE_PAGO = ("autor", "etiquetas", "palabras", "imagen", "pie", "imagen_alt")


def de_pago(html):
    return int(bool(MURO.search(html or "") or TIER.search(html or "")))


def fecha_pub(m, html):
    """Fecha de publicacion de una pagina (hora de Bogota) y su fuente. Primero prensa_web.fecha_publicacion si viene de JSON-LD o
    de article:published_time en formato ISO. Los dos sitios Drupal (La Opinion y Radio Nacional) escriben el datePublished del
    JSON-LD como 'Mar, 19/03/2024 - 12:20' (dia/mes/anio), que esa funcion no lee: se lee aqui. Despues, <time datetime> y, al
    final, la fecha original de htmldate."""
    from prensa_web import fecha_publicacion
    for k in ("ld_publicado", "og_publicado"):
        v = (m.get(k) or "").strip()
        if re.match(r"\d{4}-\d{2}-\d{2}", v):
            return a_bogota(v), k, v
        mm = RX_DMY.search(v)
        if mm:
            d, mo, y = int(mm.group(1)), int(mm.group(2)), int(mm.group(3))
            try:
                return dt.date(y, mo, d).isoformat(), k + "_dmy", v
            except ValueError:
                pass
    t = RX_TIME.search(html or "")
    if t and re.match(r"\d{4}-\d{2}-\d{2}", t.group(1)):
        return a_bogota(t.group(1)), "time_datetime", t.group(1)
    f, fu = fecha_publicacion(m)
    return (f, fu, (m.get(fu) or "")[:40]) if f else ("", "", "")


def parse_urlset(body):
    """Mismo lector que comun_nac.parse_urlset (url, publicacion y lastmod con hora y zona tal como vienen, titular). La columna
    fecha es la de publicacion si el mapa la trae; si no, la fecha /AAAA/MM/DD/ de la ruta (La Ultima) y, si no, el lastmod
    pasado a hora de Bogota (los mapas Yoast dan el lastmod en UTC; INS-16)."""
    filas = []
    for blk in re.findall(r"<url>(.*?)</url>", body or "", flags=re.S):
        loc = re.search(r"<loc>\s*(.*?)\s*</loc>", blk, re.S)
        lm = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", blk, re.S)
        pd_ = re.search(r"<news:publication_date>\s*(.*?)\s*</news:publication_date>", blk, re.S)
        ti = re.search(r"<news:title>\s*(.*?)\s*</news:title>", blk, re.S)
        if not loc:
            continue
        url = html.unescape(loc.group(1))
        t = ti.group(1) if ti else ""
        t = re.sub(r"^<!\[CDATA\[(.*)\]\]>$", r"\1", t, flags=re.S)
        fr = fecha_ruta(url)
        if pd_:
            fecha, fuente = a_bogota(pd_.group(1)), "publicacion"
        elif fr:
            fecha, fuente = fr, "publicacion (ruta)"
        elif lm:
            fecha, fuente = a_bogota(lm.group(1)), "lastmod"
        else:
            fecha, fuente = "", ""
        filas.append({"url": url, "fecha": fecha, "titulo": html.unescape(t), "fuente_fecha": fuente,
                      "publicacion": pd_.group(1) if pd_ else (fr if fr else ""), "lastmod": lm.group(1) if lm else ""})
    return filas
