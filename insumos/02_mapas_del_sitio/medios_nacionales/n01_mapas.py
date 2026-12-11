# n01_mapas.py <medio> <anio> [<anio> ...] [--reintentar]: mapas del sitio y listados publicos de un medio para el periodo de cada anio
# (comun_nac.PERIODOS). Generaliza pruebas_v9/A/ext2024/scripts/a01_bajar_mapas_2024.py: mismos patrones de URL por medio,
# mismo lector de mapas (url, fecha = publicacion o lastmod, titular), mismo formato de salida, con estas diferencias:
#   - toda peticion pasa por herramientas/prensa_web.py (tarea nac_mapas<anio>_<medio>; cache, robots.txt, ritmo, tope);
#   - /wp-json/ esta vetada por la libreria: Las2orillas y Colombia Informa se listan con el feed mensual del archivo de
#     WordPress (/AAAA/MM/feed/?paged=N) y Verdad Abierta con su feed general paginado (/feed/?paged=N; su feed mensual
#     redirige a la portada). El feed trae titular y fecha de publicacion, como /wp-json/ (que daba la fecha local del sitio):
#     la hora del feed (GMT) se pasa a la de Bogota (UTC-5) antes de tomar el dia. La v9 no usaba feeds;
#   - El Heraldo antes del 6-sep-2024: el archivo diario devuelve mapas vacios (v9). En 2022 y 2023 solo se sondea un dia
#     por mes (el 15) para documentarlo, en vez de pedir los 389 dias.
# Salidas en 02_datos/crudos/mapas/<anio>/: <medio>.csv (url, fecha, titulo, fuente_fecha, publicacion y lastmod con hora y zona
# tal como vienen, pieza: dia, mes o pagina del mapa del que sale la fila) y, en los diarios,
# <medio>_dias.csv (dia, code, n: mismo formato sin encabezado de la v9); en los demas <medio>_log.csv (pieza, url, http, n).
import sys, re, csv, html, json, email.utils, datetime as dt, urllib.parse, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))   # python -I no agrega la carpeta del script
from comun_nac import MAPAS, PERIODOS, DIARIOS, raspador, parse_urlset, dias, meses
from prensa_web import TopeAlcanzado

TOPES = {"espectador": 420, "caracol": 420, "infobae": 420, "vanguardia": 420, "heraldo": 420,   # por anio
         "blu": 20, "pulzo": 20, "cambio": 60, "lasilla": 80, "las2orillas": 120, "colombiainforma": 90, "verdadabierta": 90}
CAMPOS = ["url", "fecha", "titulo", "fuente_fecha", "publicacion", "lastmod", "pieza"]
REINTENTAR = "--reintentar" in sys.argv   # vuelve a pedir (sin cache) los dias diarios con error o mapa vacio
BOGOTA = dt.timedelta(hours=-5)


def texto(d):
    """Contenido de la respuesta como texto (una entrada de cache guardada en binario trae b64)."""
    if "html" in d:
        return d["html"] if isinstance(d["html"], str) else d["html"].decode("utf-8", "replace")
    if "b64" in d:
        import base64
        return base64.b64decode(d["b64"]).decode("utf-8", "replace")
    return ""


def parse_feed(body):
    filas = []
    for it in re.findall(r"<item>(.*?)</item>", body or "", flags=re.S):
        li = re.search(r"<link>\s*(.*?)\s*</link>", it, re.S)
        ti = re.search(r"<title>\s*(.*?)\s*</title>", it, re.S)
        pdx = re.search(r"<pubDate>\s*(.*?)\s*</pubDate>", it, re.S)
        if not li:
            continue
        url = html.unescape(re.sub(r"^<!\[CDATA\[(.*)\]\]>$", r"\1", li.group(1), flags=re.S))
        p = urllib.parse.urlsplit(url)
        if "utm_" in p.query:   # Colombia Informa agrega ?utm_source=rss...: se deja la URL canonica
            url = urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, "", ""))
        t = re.sub(r"^<!\[CDATA\[(.*)\]\]>$", r"\1", ti.group(1) if ti else "", flags=re.S)
        fecha, crudo = "", ""
        if pdx:
            crudo = pdx.group(1)
            try:
                f = email.utils.parsedate_to_datetime(crudo)
                if f.tzinfo is not None:
                    f = f.astimezone(dt.timezone(BOGOTA))
                fecha = f.date().isoformat()
            except Exception:
                fecha = ""
        filas.append({"url": url, "fecha": fecha, "titulo": html.unescape(t), "fuente_fecha": "publicacion (feed, hora de Bogota)",
                      "publicacion": crudo, "lastmod": ""})
    return filas


def escribir(anio, medio, filas, log=None, dias_log=None):
    out = MAPAS / str(anio)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{medio}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS, extrasaction="ignore")
        w.writeheader()
        w.writerows(filas)
    if dias_log is not None:
        with open(out / f"{medio}_dias.csv", "w", newline="", encoding="utf-8") as fh:
            for x in dias_log:
                fh.write(f"{x[0]},{x[1]},{x[2]}\n")
    if log is not None:
        with open(out / f"{medio}_log.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["pieza", "url", "http", "n"])
            w.writerows(log)


def url_diaria(medio, d):
    if medio == "espectador":
        return f"https://www.elespectador.com/sitemap.xml?yyyy={d.year}&mm={d.month:02d}&dd={d.day:02d}"
    if medio == "caracol":
        return f"https://caracol.com.co/arc/outboundfeeds/news-sitemap/{d}/?outputType=xml"
    host = {"heraldo": "www.elheraldo.co", "vanguardia": "www.vanguardia.com", "infobae": "www.infobae.com"}[medio]
    return f"https://{host}/arc/outboundfeeds/sitemap/{d}/?outputType=xml"


# Infobae: el mapa diario responde 504 en las 22 fechas pedidas anteriores al 29-dic-2022 (15 dias seguidos del 29-dic-2021 al
# 12-ene-2022 y sondeos del 15-mar, 15-jul, 14-oct, 20-dic, 22-dic, 26-dic y 28-dic de 2022; bitacoras nac_mapas2022_infobae y
# nac_sondeo_infobae2022), mientras que desde el 29-dic-2022 responde 200 en la misma conexion. Esos dias no se piden.
SIN_ARCHIVO_ANTES = {"infobae": dt.date(2022, 12, 29)}
# Caracol: su mapa diario de noticias devuelve 200 vacio casi todos los dias anteriores al 7-sep-2022 (primer dia con volumen
# normal, 161 URL; antes, dias sueltos con 1 a 25). Esos vacios no se reintentan; los 504 si.
VACIOS_SIN_REINTENTO_ANTES = {"caracol": dt.date(2022, 9, 7)}


def diario(r, anio, medio):
    ini, fin = PERIODOS[anio]
    filtro = "/colombia/" if medio == "infobae" else None
    lista = list(dias(ini, fin))
    sondeo = medio == "heraldo" and fin < dt.date(2024, 9, 6)
    if sondeo:   # sin archivo diario antes del 6-sep-2024: un dia por mes para documentarlo
        lista = [d for d in lista if d.day == 15]
    filas, dl, fallos = [], [], 0
    repetir = set()
    if REINTENTAR and not sondeo:   # dias con error o con mapa vacio en la corrida anterior: se piden de nuevo sin cache
        previo = MAPAS / str(anio) / f"{medio}_dias.csv"
        if previo.exists():
            for linea in open(previo, encoding="utf-8"):
                dia, code, n = linea.strip().split(",")
                if code != "200" or n == "0":
                    if code == "200" and medio in VACIOS_SIN_REINTENTO_ANTES and dia < str(VACIOS_SIN_REINTENTO_ANTES[medio]):
                        continue   # vacio en el periodo sin archivo diario: no se reintenta
                    repetir.add(dia)
        print(medio, anio, "dias a reintentar:", len(repetir), flush=True)
    for d in lista:
        if medio in SIN_ARCHIVO_ANTES and d < SIN_ARCHIVO_ANTES[medio]:
            dl.append((str(d), "sin_archivo", 0))   # no se pide: ver SIN_ARCHIVO_ANTES
            continue
        res = r.bajar(url_diaria(medio, d), usar_cache=str(d) not in repetir)
        f = parse_urlset(texto(res)) if res["http"] == 200 else []
        if filtro:
            f = [x for x in f if filtro in x["url"]]
        for x in f:
            x["pieza"] = str(d)
        filas += f
        dl.append((str(d), res["http"], len(f)))
        fallos = fallos + 1 if res["http"] != 200 else 0
        if fallos >= 15:
            print(medio, anio, "15 fallos seguidos: se detiene", flush=True)
            break
    escribir(anio, medio, filas, dias_log=dl)
    return len(filas), len(dl)


def simple(r, anio, medio):
    ini, fin = PERIODOS[anio]
    filas, log = [], []
    if medio == "blu":
        for y, m in meses(ini, fin):
            u = f"https://www.bluradio.com/sitemap-{y}{m:02d}.xml"
            res = r.bajar(u); f = parse_urlset(texto(res)) if res["http"] == 200 else []
            for x in f: x["pieza"] = f"{y}-{m:02d}"
            filas += f; log.append((f"{y}-{m:02d}", u, res["http"], len(f)))
    elif medio == "pulzo":
        for y, m in meses(ini, fin):
            u = f"https://www.pulzo.com/sitemap/sitemap-pt-post-{y}-{m:02d}.xml"
            res = r.bajar(u); f = parse_urlset(texto(res)) if res["http"] == 200 else []
            for x in f: x["pieza"] = f"{y}-{m:02d}"
            filas += f; log.append((f"{y}-{m:02d}", u, res["http"], len(f)))
    elif medio == "cambio":
        for y, m in meses(ini, fin):
            for p in range(0, 10):
                u = f"https://cambiocolombia.com/sitemap/articles/{y}-{m:02d}/{p}"
                res = r.bajar(u); f = parse_urlset(texto(res)) if res["http"] == 200 else []
                for x in f: x["pieza"] = f"{y}-{m:02d}/{p}"
                log.append((f"{y}-{m:02d}/{p}", u, res["http"], len(f)))
                if not f:
                    break
                filas += f
    elif medio == "lasilla":
        u0 = "https://www.lasillavacia.com/sitemap_index.xml"
        res = r.bajar(u0); b = texto(res); log.append(("indice", u0, res["http"], 0))
        locs = re.findall(r"<loc>(.*?post-sitemap\d*\.xml)</loc>", b)
        nums = sorted(locs, key=lambda s: int(re.search(r"post-sitemap(\d*)\.xml", s).group(1) or 1))
        for u in reversed(nums):
            res = r.bajar(u); f = parse_urlset(texto(res)) if res["http"] == 200 else []
            for x in f: x["pieza"] = u.rsplit("/", 1)[-1]
            log.append((u.rsplit("/", 1)[-1], u, res["http"], len(f)))
            fechas = [x["fecha"] for x in f if x["fecha"]]
            filas += f
            if fechas and max(fechas) < str(ini):
                break
    elif medio in ("las2orillas", "colombiainforma"):
        host = {"las2orillas": "www.las2orillas.co", "colombiainforma": "www.colombiainforma.info"}[medio]
        for y, m in meses(ini, fin):
            vistos = set()
            for p in range(1, 40):
                u = f"https://{host}/{y}/{m:02d}/feed/" + (f"?paged={p}" if p > 1 else "")
                res = r.bajar(u); f = parse_feed(texto(res)) if res["http"] == 200 else []
                nuevos = [x for x in f if x["url"] not in vistos]
                for x in nuevos: x["pieza"] = f"{y}-{m:02d}/{p}"
                log.append((f"{y}-{m:02d}/{p}", u, res["http"], len(nuevos)))
                if not nuevos:
                    break
                vistos.update(x["url"] for x in nuevos)
                filas += nuevos
                if p == 1:
                    k1 = len(f)          # items por pagina del feed (10 en Colombia Informa, 150 en Las2orillas)
                elif len(f) < k1:
                    break                # pagina incompleta: era la ultima del mes
                if p == 1 and len(f) < 10:
                    break
    elif medio == "verdadabierta":
        # feed general paginado, de lo mas reciente hacia atras, hasta pasar el inicio del periodo
        for p in range(1, 200):
            u = "https://verdadabierta.com/feed/" + (f"?paged={p}" if p > 1 else "")
            res = r.bajar(u); f = parse_feed(texto(res)) if res["http"] == 200 else []
            for x in f: x["pieza"] = f"feed/{p}"
            log.append((f"feed/{p}", u, res["http"], len(f)))
            if not f:
                break
            filas += f
            fechas = [x["fecha"] for x in f if x["fecha"]]
            if fechas and min(fechas) < str(ini):
                break
    escribir(anio, medio, filas, log=log)
    return len(filas), len(log)


def main(medio, anios):
    for anio in anios:
        tarea = f"nac_mapas{anio}_{medio}"
        r = raspador(tarea, tope=TOPES[medio])
        try:
            n, k = diario(r, anio, medio) if medio in DIARIOS else simple(r, anio, medio)
            print(medio, anio, "filas", n, "piezas", k, "peticiones de red acumuladas de la tarea", r.n, flush=True)
        except TopeAlcanzado as e:
            print(medio, anio, "TOPE", e, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], [int(a) for a in sys.argv[2:] if not a.startswith("--")])
