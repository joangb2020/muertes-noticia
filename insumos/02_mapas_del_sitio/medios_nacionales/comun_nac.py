# comun_nac.py: rutas, periodos, medios y utilidades del frente de medios nacionales (fase 1).
# Toda peticion de red pasa por herramientas/prensa_web.py (robots.txt por URL, agente de usuario genérico, 3,5 s por sitio
# coordinados entre procesos, tope por tarea, vetos y bitacora en 02_datos/bitacoras/<tarea>.csv).
import sys, re, html, pathlib, datetime as dt

RAIZ = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia")
DATOS = RAIZ / "02_datos"
MAPAS = DATOS / "crudos" / "mapas"                      # mapas/<anio>/<medio>.csv
INTER = DATOS / "intermedios" / "medios_nacionales"     # cobertura, celdas, evidencia, cuerpos
SCRIPTS = DATOS / "scripts" / "medios_nacionales"
PROP = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\propuestas")   # solo lectura
V9 = PROP / "pruebas_v9" / "A"
EXT24 = V9 / "ext2024"
PIL = PROP / "pruebas_v6" / "noticia" / "ronda2"
sys.path.insert(0, str(RAIZ / "herramientas"))

HOY = dt.date(2026, 11, 27)
# Periodo de cada anio: ventanas [t-3, t+21] de las victimas del anio (con margen de 3 dias antes del 1 de enero).
PERIODOS = {2026: (dt.date(2025, 12, 29), HOY),
            2023: (dt.date(2022, 12, 29), dt.date(2024, 1, 21)),
            2022: (dt.date(2021, 12, 29), dt.date(2023, 1, 21)),
            2024: (dt.date(2023, 12, 29), dt.date(2025, 1, 21)),
            2025: (dt.date(2024, 12, 29), dt.date(2026, 1, 21))}

MEDIOS = ["espectador", "caracol", "infobae", "blu", "cambio", "pulzo", "heraldo", "vanguardia", "lasilla", "las2orillas",
          "colombiainforma", "verdadabierta"]
DIARIOS = {"espectador", "caracol", "infobae", "heraldo", "vanguardia"}
# Medios cuyo mapa da la ultima modificacion y no la publicacion (la fecha del mapa no es la de la nota).
FECHA_MODIFICACION = {"blu", "cambio", "lasilla"}
TOPE_DEFECTO = 1000


def raspador(tarea, tope=TOPE_DEFECTO):
    from prensa_web import Raspador
    return Raspador(raiz=str(DATOS), tarea=tarea, tope=tope)


def dias(ini, fin):
    d = ini
    while d <= fin:
        yield d
        d += dt.timedelta(days=1)


def meses(ini, fin):
    y, m = ini.year, ini.month
    while (y, m) <= (fin.year, fin.month):
        yield y, m
        m += 1
        if m == 13:
            y, m = y + 1, 1


def parse_urlset(body):
    """Mismo lector de la v9 (a01_bajar_mapas_2024.py): url, fecha (news:publication_date o lastmod, 10 caracteres) y titular.
    Agrega, por separado y con hora y zona tal como vienen, la fecha de publicacion (news:publication_date) y lastmod, para que
    el instrumento v10 pueda pasar a hora de Bogota (hallazgos INS-16 e INS-18 de la revision)."""
    filas = []
    for blk in re.findall(r"<url>(.*?)</url>", body or "", flags=re.S):
        loc = re.search(r"<loc>\s*(.*?)\s*</loc>", blk, re.S)
        lm = re.search(r"<lastmod>\s*(.*?)\s*</lastmod>", blk, re.S)
        pd_ = re.search(r"<news:publication_date>\s*(.*?)\s*</news:publication_date>", blk, re.S)
        ti = re.search(r"<news:title>\s*(.*?)\s*</news:title>", blk, re.S)
        if not loc:
            continue
        t = ti.group(1) if ti else ""
        t = re.sub(r"^<!\[CDATA\[(.*)\]\]>$", r"\1", t, flags=re.S)
        filas.append({"url": html.unescape(loc.group(1)), "fecha": (pd_ or lm).group(1)[:10] if (pd_ or lm) else "",
                      "titulo": html.unescape(t), "fuente_fecha": "publicacion" if pd_ else ("lastmod" if lm else ""),
                      "publicacion": pd_.group(1) if pd_ else "", "lastmod": lm.group(1) if lm else ""})
    return filas
