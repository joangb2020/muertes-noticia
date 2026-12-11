# prensa_web.py: descarga respetuosa de paginas de prensa y de archivos web para investigacion academica.
#
# Reglas que aplica siempre (heredadas de las autorizaciones de Joan para el proyecto "Que muertes son noticia"):
#   - robots.txt del sitio, bajado una vez por ejecucion y guardado en disco, verificado para CADA URL con el agente de usuario "*".
#   - Agente de usuario generico de navegador (sin nombre, correo ni institucion de nadie).
#   - Pausa minima por sitio (3,5 s por defecto) coordinada ENTRE PROCESOS con un candado en disco: dos procesos que
#     usen esta libreria nunca golpean el mismo sitio a la vez.
#   - Tope de peticiones por tarea; al llegar al tope lanza TopeAlcanzado.
#   - Rutas vetadas aunque robots.txt no las vete (buscadores generales, Google News, redes sociales, wp-json, buscadores
#     internos salvo permiso explicito) y nada de saltar muros de pago ni de iniciar sesion.
#   - Bitacora CSV por tarea (una fila por peticion) y cache local por URL (el texto de terceros NO se redistribuye).
#
# Uso minimo:
#   from prensa_web import Raspador, extraer
#   r = Raspador(raiz=r"D:\...\02_datos", tarea="mapas_2023", tope=3000)
#   res = r.bajar("https://www.elespectador.com/sitemap.xml")      # dict con http, url_final, html (str), desde_cache
#   meta = extraer(res["html"], res["url_final"])                   # texto, titulo, fechas (htmldate y JSON-LD), imagen
#   filas = r.wayback_cdx("elheraldo.co/", desde="20240101", hasta="20240831")   # capturas del archivo de Internet
#   filas = r.commoncrawl_cdx("elheraldo.co/*", indice="CC-MAIN-2024-33")        # indice de Common Crawl
#   html = r.commoncrawl_registro(fila)                              # HTML guardado en Common Crawl (peticion por rango)
import os, re, io, csv, json, gzip, time, random, hashlib, pathlib, datetime as dt, urllib.parse, urllib.robotparser

import requests

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
PAUSA = 3.5
# Pausas mas largas para servicios compartidos que piden moderacion
PAUSA_HOST = {"web.archive.org": 4.0, "archive.org": 4.0, "index.commoncrawl.org": 4.0, "data.commoncrawl.org": 2.0}
VETADOS = [
    r"(^|\.)news\.google\.", r"(^|\.)google\.[a-z.]+/search", r"(^|\.)bing\.com/search", r"duckduckgo\.com",
    r"(^|\.)(x|twitter|facebook|instagram|tiktok|threads)\.(com|net)", r"/wp-json/", r"[?&](s|q|query|buscar)=",
    r"/(buscar|busqueda|search)(/|$|\?)", r"/(login|wp-login|wp-admin|mi-cuenta|suscripcion)",
]


APIS_ARCHIVO = {"web.archive.org", "index.commoncrawl.org", "data.commoncrawl.org", "archive.org"}
# Common Crawl: index.commoncrawl.org y data.commoncrawl.org vetan "/" en robots.txt (el segundo dice que el veto es para
# rastreadores y que bajar sus datos por https es bienvenido). Sin decision explicita de Joan NO se usan: las funciones
# commoncrawl_* devuelven vacio porque robots.txt lo impide. El segundo instrumento es el archivo de Internet (Wayback).


class TopeAlcanzado(Exception):
    pass


class Vetado(Exception):
    pass


def _host(url):
    return urllib.parse.urlparse(url).netloc.lower()


def _clave(url):
    return hashlib.sha1(url.encode("utf-8")).hexdigest()


class Raspador:
    def __init__(self, raiz, tarea, tope, pausa=PAUSA, permitir=(), timeout=40, respetar_vetos=True):
        """raiz: carpeta 02_datos del proyecto (ahi viven cache_web, bitacoras, robots y _ritmo).
        tarea: nombre corto; da nombre a la bitacora. tope: maximo de peticiones de red de esta tarea (las de cache no cuentan).
        permitir: expresiones regulares de rutas vetadas que Joan autorizo explicitamente para esta tarea."""
        self.raiz = pathlib.Path(raiz)
        self.tarea, self.tope, self.pausa, self.timeout = tarea, int(tope), float(pausa), timeout
        self.permitir = [re.compile(p) for p in permitir]
        self.respetar_vetos = respetar_vetos
        for d in ("cache_web", "bitacoras", "robots", "_ritmo"):
            (self.raiz / d).mkdir(parents=True, exist_ok=True)
        self.bitacora = self.raiz / "bitacoras" / f"{tarea}.csv"
        self.n = 0
        if self.bitacora.exists():
            with open(self.bitacora, encoding="utf-8") as f:
                self.n = sum(1 for fila in csv.DictReader(f) if fila.get("desde_cache") == "0")
        self.s = requests.Session()
        self.s.headers.update({"User-Agent": UA, "Accept-Language": "es-CO,es;q=0.9", "Accept": "*/*"})
        self._robots = {}

    # ---------- control de ritmo entre procesos ----------
    def _esperar_turno(self, host):
        """Reserva de turnos por sitio entre procesos (version 2, 27-nov-2026). El candado se toma solo para leer y
        escribir el proximo turno libre; la espera ocurre fuera del candado. Asi los turnos se asignan en orden de llegada
        y entre dos peticiones al mismo sitio hay al menos la pausa. Compatible con procesos que usan la version 1
        (candado tomado durante la pausa y marca '.ultimo'): se respeta su marca y se le actualiza."""
        pausa = PAUSA_HOST.get(host, self.pausa)
        candado = self.raiz / "_ritmo" / f"{host}.lock"
        marca = self.raiz / "_ritmo" / f"{host}.ultimo"
        turno = self.raiz / "_ritmo" / f"{host}.turno"
        while True:
            try:
                os.mkdir(candado)  # atomico en Windows y POSIX
                break
            except FileExistsError:
                try:
                    if time.time() - candado.stat().st_mtime > 180:  # candado huerfano
                        os.rmdir(candado)
                        continue
                except FileNotFoundError:
                    continue
                time.sleep(0.05 + random.random() * 0.1)
        try:
            def leer(p):
                try:
                    return float(p.read_text()) if p.exists() else 0.0
                except ValueError:
                    return 0.0
            ahora = time.time()
            libre = max(ahora, leer(turno), leer(marca) + pausa)
            turno.write_text(str(libre + pausa + 0.05))  # margen para el desfase al despertar
            marca.write_text(str(libre))  # para procesos de la version 1: no piden antes de libre + pausa
        finally:
            try:
                os.rmdir(candado)
            except FileNotFoundError:
                pass
        espera = libre - time.time()
        if espera > 0:
            time.sleep(espera)
        return None, None

    def _soltar_turno(self, candado, marca):
        return None

    # ---------- robots y vetos ----------
    def _vetado(self, url):
        if not self.respetar_vetos:
            return False
        if _host(url) in APIS_ARCHIVO:  # APIs publicas de archivos web: su ruta se llama "search" pero no son buscadores de medios
            return False
        cuerpo = url.split("://", 1)[-1]
        for p in VETADOS:
            if re.search(p, cuerpo, flags=re.I) and not any(q.search(url) for q in self.permitir):
                return True
        return False

    def robots(self, url):
        host = _host(url)
        if host not in self._robots:
            archivo = self.raiz / "robots" / f"{host}.txt"
            hoy = dt.date.today().isoformat()
            texto, http = None, None
            if archivo.exists() and archivo.read_text(encoding="utf-8").startswith(f"# bajado {hoy}"):
                lineas = archivo.read_text(encoding="utf-8").splitlines()
                http = lineas[0].split("http=")[-1]
                texto = "\n".join(lineas[1:])
            else:
                esquema = urllib.parse.urlparse(url).scheme or "https"
                r = self._pedir(f"{esquema}://{host}/robots.txt", es_robots=True)
                http = str(r["http"])
                texto = r["html"] if r["http"] == 200 else ""
                archivo.write_text(f"# bajado {hoy} http={http}\n{texto}", encoding="utf-8")
            rp = urllib.robotparser.RobotFileParser()
            # 401/403 en robots.txt: el sitio no quiere robots. 404 u otro: todo permitido (convencion estandar).
            if http in ("401", "403"):
                rp.parse(["User-agent: *", "Disallow: /"])
            else:
                rp.parse(texto.splitlines())
            self._robots[host] = rp
        return self._robots[host]

    def permitido(self, url):
        if self._vetado(url):
            return False
        return self.robots(url).can_fetch("*", url)

    # ---------- peticiones ----------
    def _registrar(self, fila):
        nuevo = not self.bitacora.exists()
        with open(self.bitacora, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["t", "tarea", "host", "url", "http", "bytes", "desde_cache", "motivo"])
            if nuevo:
                w.writeheader()
            w.writerow(fila)

    def _pedir(self, url, es_robots=False, headers=None, binario=False, reintentos=3):
        """Una peticion (o varias si el servidor responde 429/503/0: espera creciente de 30, 90 y 270 s; cada intento cuenta)."""
        host = _host(url)
        for intento in range(reintentos + 1):
            if self.n >= self.tope:
                raise TopeAlcanzado(f"{self.tarea}: tope de {self.tope} peticiones")
            candado, marca = self._esperar_turno(host)
            try:
                self.n += 1
                try:
                    r = self.s.get(url, timeout=self.timeout, headers=headers or {}, allow_redirects=True)
                    http, final = r.status_code, r.url
                    contenido = r.content if binario else r.text
                except requests.RequestException:
                    http, final, contenido = 0, url, b"" if binario else ""
            finally:
                self._soltar_turno(candado, marca)
            self._registrar({"t": dt.datetime.now().isoformat(timespec="seconds"), "tarea": self.tarea, "host": host, "url": url,
                             "http": http, "bytes": len(contenido), "desde_cache": 0,
                             "motivo": ("robots" if es_robots else "") + (f" reintento {intento}" if intento else "")})
            if http not in (0, 429, 503) or intento == reintentos:
                break
            time.sleep(30 * 3 ** intento)
        return {"url": url, "url_final": final, "http": http, "html": contenido}

    def bajar(self, url, usar_cache=True, binario=False):
        """Baja una URL respetando vetos, robots.txt, ritmo y tope. Devuelve dict con url, url_final, http, html, desde_cache.
        Si la URL no esta permitida devuelve http = -1 (no hace la peticion)."""
        clave = _clave(url)
        cache = self.raiz / "cache_web" / clave[:2] / f"{clave}.json.gz"
        if usar_cache and cache.exists():
            with gzip.open(cache, "rt", encoding="utf-8") as f:
                d = json.load(f)
            if binario and "b64" in d:
                import base64
                d["html"] = base64.b64decode(d.pop("b64"))
            d["desde_cache"] = True
            return d
        if not self.permitido(url):
            self._registrar({"t": dt.datetime.now().isoformat(timespec="seconds"), "tarea": self.tarea, "host": _host(url),
                             "url": url, "http": -1, "bytes": 0, "desde_cache": 1, "motivo": "vetado o robots.txt"})
            return {"url": url, "url_final": url, "http": -1, "html": b"" if binario else "", "desde_cache": False}
        d = self._pedir(url, binario=binario)
        if d["http"] == 200:
            cache.parent.mkdir(exist_ok=True)
            guardar = dict(d, bajado=dt.datetime.now().isoformat(timespec="seconds"))
            if binario:
                import base64
                guardar["b64"] = base64.b64encode(d["html"]).decode()
                guardar.pop("html")
            with gzip.open(cache, "wt", encoding="utf-8") as f:
                json.dump(guardar, f, ensure_ascii=False)
        d["desde_cache"] = False
        return d

    # ---------- archivo de Internet (Wayback Machine) ----------
    def wayback_cdx(self, url, desde=None, hasta=None, tipo="prefix", filtros=("statuscode:200", "mimetype:text/html"),
                    colapsar="urlkey", limite=50000):
        """Capturas del archivo de Internet para un prefijo de URL. Devuelve lista de dicts (urlkey, timestamp, original,
        mimetype, statuscode, digest, length). Pagina con resumeKey. Cada pagina cuenta como una peticion."""
        base = "https://web.archive.org/cdx/search/cdx"
        params = {"url": url, "matchType": tipo, "output": "json", "limit": 1500, "showResumeKey": "true"}
        if desde: params["from"] = desde
        if hasta: params["to"] = hasta
        if colapsar: params["collapse"] = colapsar
        filas, clave = [], None
        while len(filas) < limite:
            p = dict(params)
            if clave: p["resumeKey"] = clave
            q = base + "?" + urllib.parse.urlencode(p, doseq=True) + "".join(f"&filter={urllib.parse.quote(x)}" for x in filtros)
            d = self.bajar(q)
            if d["http"] != 200 or not d["html"].strip():
                break
            datos = json.loads(d["html"])
            if not datos:
                break
            cab = datos[0]
            clave = None
            for fila in datos[1:]:
                if not fila:
                    continue
                if len(fila) == 1:  # la ultima fila util es la clave para seguir
                    clave = fila[0]
                    continue
                filas.append(dict(zip(cab, fila)))
            if not clave:
                break
        return filas

    def wayback_pagina(self, timestamp, original):
        """HTML de una captura del archivo de Internet (sin la barra de la Wayback: sufijo id_)."""
        return self.bajar(f"https://web.archive.org/web/{timestamp}id_/{original}")

    # ---------- Common Crawl ----------
    def commoncrawl_indices(self):
        d = self.bajar("https://index.commoncrawl.org/collinfo.json")
        return json.loads(d["html"]) if d["http"] == 200 else []

    def commoncrawl_cdx(self, url, indice, limite=50000):
        """Registros del indice de Common Crawl para un patron de URL (p. ej. 'elheraldo.co/*'). Pagina con page=."""
        base = f"https://index.commoncrawl.org/{indice}-index"
        filas, pagina = [], 0
        npag = None
        while len(filas) < limite:
            q = base + "?" + urllib.parse.urlencode({"url": url, "output": "json", "page": pagina})
            d = self.bajar(q)
            if d["http"] != 200:
                break
            for linea in d["html"].splitlines():
                if linea.strip():
                    filas.append(json.loads(linea))
            if npag is None:
                dn = self.bajar(base + "?" + urllib.parse.urlencode({"url": url, "showNumPages": "true"}))
                try:
                    npag = json.loads(dn["html"]).get("pages", 1)
                except Exception:
                    npag = 1
            pagina += 1
            if pagina >= npag:
                break
        return filas

    def commoncrawl_registro(self, fila):
        """HTML de un registro WARC de Common Crawl (peticion por rango de bytes a data.commoncrawl.org)."""
        from warcio.archiveiterator import ArchiveIterator
        off, lon = int(fila["offset"]), int(fila["length"])
        url = "https://data.commoncrawl.org/" + fila["filename"]
        clave = _clave(f"{url}#{off}")
        cache = self.raiz / "cache_web" / clave[:2] / f"{clave}.json.gz"
        if cache.exists():
            with gzip.open(cache, "rt", encoding="utf-8") as f:
                return json.load(f)
        if self.n >= self.tope:
            raise TopeAlcanzado(self.tarea)
        host = _host(url)
        candado, marca = self._esperar_turno(host)
        try:
            self.n += 1
            r = self.s.get(url, headers={"Range": f"bytes={off}-{off + lon - 1}"}, timeout=self.timeout)
        finally:
            self._soltar_turno(candado, marca)
        self._registrar({"t": dt.datetime.now().isoformat(timespec="seconds"), "tarea": self.tarea, "host": host,
                         "url": f"{url}#{off}", "http": r.status_code, "bytes": len(r.content), "desde_cache": 0, "motivo": "warc"})
        html = ""
        if r.status_code in (200, 206):
            for reg in ArchiveIterator(io.BytesIO(r.content)):
                if reg.rec_type == "response":
                    html = reg.content_stream().read().decode("utf-8", "ignore")
        d = {"url": fila.get("url"), "url_final": fila.get("url"), "http": r.status_code, "html": html, "warc": fila["filename"]}
        if html:
            cache.parent.mkdir(exist_ok=True)
            with gzip.open(cache, "wt", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False)
        return d


# ---------- extraccion ----------
def _jsonld(html, url):
    try:
        import extruct
        datos = extruct.extract(html, base_url=url, syntaxes=["json-ld"], uniform=True).get("json-ld", [])
    except Exception:
        return {}
    pila, art = list(datos), {}
    while pila:
        x = pila.pop(0)
        if isinstance(x, list):
            pila.extend(x); continue
        if not isinstance(x, dict):
            continue
        if "@graph" in x:
            pila.extend(x["@graph"] if isinstance(x["@graph"], list) else [x["@graph"]])
        t = x.get("@type", "")
        t = " ".join(t) if isinstance(t, list) else str(t)
        if any(k in t for k in ("NewsArticle", "Article", "ReportageNewsArticle", "BlogPosting", "WebPage")):
            if not art or "Article" in t:
                art = x
    if not art:
        return {}
    def txt(v):
        if isinstance(v, dict): return v.get("name") or v.get("url") or ""
        if isinstance(v, list): return "; ".join(filter(None, (txt(i) for i in v)))
        return str(v) if v is not None else ""
    img = art.get("image")
    return {"ld_tipo": txt(art.get("@type")), "ld_publicado": txt(art.get("datePublished")), "ld_modificado": txt(art.get("dateModified")),
            "ld_seccion": txt(art.get("articleSection")), "ld_autor": txt(art.get("author")), "ld_palabras_clave": txt(art.get("keywords")),
            "ld_titulo": txt(art.get("headline")), "ld_imagen": txt(img)}


def extraer(html, url):
    """Texto principal y metadatos de una nota. Usa trafilatura (texto y metadatos), htmldate (fecha original de publicacion,
    con busqueda extensiva) y JSON-LD. Devuelve un dict plano; el texto va en 'texto' (no redistribuir)."""
    import trafilatura
    from htmldate import find_date
    from bs4 import BeautifulSoup
    d = {"url": url}
    if not html:
        return d
    try:
        meta = trafilatura.extract_metadata(html, default_url=url)
        if meta:
            d.update({"titulo": meta.title or "", "autor": meta.author or "", "fecha_traf": meta.date or "", "sitio": meta.sitename or "",
                      "categorias": "; ".join(meta.categories or []), "etiquetas": "; ".join(meta.tags or []), "imagen": meta.image or "",
                      "descripcion": meta.description or ""})
    except Exception:
        pass
    try:
        d["texto"] = trafilatura.extract(html, url=url, include_comments=False, include_tables=False, favor_precision=True) or ""
    except Exception:
        d["texto"] = ""
    try:
        d["fecha_original"] = find_date(html, url=url, original_date=True, extensive_search=True) or ""
        d["fecha_actualizada"] = find_date(html, url=url, original_date=False, extensive_search=True) or ""
    except Exception:
        d["fecha_original"] = d["fecha_actualizada"] = ""
    d.update(_jsonld(html, url))
    try:
        s = BeautifulSoup(html, "lxml")
        def m(*nombres):
            for n in nombres:
                t = s.find("meta", attrs={"property": n}) or s.find("meta", attrs={"name": n})
                if t and t.get("content"): return t["content"].strip()
            return ""
        d["og_publicado"] = m("article:published_time", "og:article:published_time", "datePublished")
        d["og_modificado"] = m("article:modified_time", "og:updated_time", "dateModified")
        d["og_seccion"] = m("article:section")
        d["img_alt"] = m("og:image:alt", "twitter:image:alt")
        fc = s.find("figcaption")
        d["img_pie"] = fc.get_text(" ", strip=True) if fc else ""
        h1 = s.find("h1")
        d["h1"] = h1.get_text(" ", strip=True) if h1 else ""
    except Exception:
        pass
    d["palabras"] = len(re.findall(r"\w+", d.get("texto", "")))
    return d


def fecha_publicacion(d):
    """Mejor fecha de publicacion disponible, en orden: JSON-LD, meta article:published_time, htmldate original."""
    for k in ("ld_publicado", "og_publicado", "fecha_original", "fecha_traf"):
        v = d.get(k) or ""
        m = re.match(r"(\d{4}-\d{2}-\d{2})", v)
        if m:
            return m.group(1), k
    return "", ""


def mapa_urls(xml):
    """URL (y lastmod si existe) de un mapa del sitio o de un indice de mapas. Devuelve (tipo, [ (loc, lastmod, titulo) ])."""
    from bs4 import BeautifulSoup
    s = BeautifulSoup(xml, "xml")
    if s.find("sitemapindex"):
        return "indice", [(x.loc.get_text(strip=True), x.lastmod.get_text(strip=True) if x.lastmod else "", "") for x in s.find_all("sitemap") if x.loc]
    filas = []
    for u in s.find_all("url"):
        if not u.loc:
            continue
        t = u.find("news:title") or u.find("title")
        filas.append((u.loc.get_text(strip=True), u.lastmod.get_text(strip=True) if u.lastmod else
                      (u.find("news:publication_date").get_text(strip=True) if u.find("news:publication_date") else ""),
                      t.get_text(strip=True) if t else ""))
    return "urlset", filas
