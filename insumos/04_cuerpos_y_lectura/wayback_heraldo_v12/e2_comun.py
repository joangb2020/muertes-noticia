# e2_comun.py: rutas y utilidades de la lectura de El Heraldo en el archivo de Internet (El Heraldo de 2024 antes de su migración, en el archivo de Internet).
# Solo lee las bases (base_v12_dirigida, solo lectura), los listados del índice ya en disco y la caché de la librería.
# Escribe únicamente en 02_datos/intermedios/wayback_heraldo_v12/. La red, solo por herramientas/prensa_web.py (Raspador),
# tarea wayback_heraldo_v12, tope de 210 peticiones a web.archive.org.
import sys, json, gzip, hashlib, pathlib, urllib.parse, time
import pandas as pd, numpy as np

RAIZ = pathlib.Path("D:/Maestria2024/Clases/Redes/Proyecto/MuertesNoticia")
DATOS = RAIZ / "02_datos"
BASE = DATOS / "base_v12_dirigida"
SAL = DATOS / "intermedios" / "wayback_heraldo_v12"
TEXTO = SAL / "texto_LOCAL"                     # texto limpio de las páginas archivadas: NO redistribuir
AVANCE = RAIZ / "04_analisis" / "v12" / "base_ampliada" / "avance" / "AVANCE_E2.md"
SAL.mkdir(parents=True, exist_ok=True); TEXTO.mkdir(exist_ok=True)
for p in (DATOS / "scripts" / "wayback", RAIZ / "herramientas", DATOS / "scripts" / "instrumento_v10"):
    sys.path.insert(0, str(p))
import comun_wb as W

TAREA, TOPE = "wayback_heraldo_v12", 210
VENT = (-3, 21)
MIGRACION = pd.Timestamp("2024-09-06")          # primer día del archivo diario del sitio nuevo
BASE_CDX = "https://web.archive.org/cdx/search/cdx"
FILTROS = ("statuscode:200", "mimetype:text/html", "!original:.*[?].*")
RX_ID = r"-(\d{6,8})$"


def raspador(tope=TOPE):
    from prensa_web import Raspador
    return Raspador(raiz=DATOS, tarea=TAREA, tope=tope, timeout=180)


def clave_cache(u):
    return hashlib.sha1(u.encode("utf-8")).hexdigest()


def en_cache(u):
    h = clave_cache(u)
    return (DATOS / "cache_web" / h[:2] / f"{h}.json.gz").exists()


def leer_cache(u):
    h = clave_cache(u)
    f = DATOS / "cache_web" / h[:2] / f"{h}.json.gz"
    if not f.exists(): return None
    with gzip.open(f, "rt", encoding="utf-8") as g:
        return json.load(g)


def url_cdx(prefijo, desde=None, hasta=None, limite=1000, clave=None, filtros=FILTROS, colapso="urlkey"):
    """Misma forma que wbp_red.url_cdx del piloto (para que su caché sirva)."""
    p = {"url": prefijo, "matchType": "prefix", "output": "json", "fl": "original,timestamp", "collapse": colapso,
         "limit": limite, "showResumeKey": "true"}
    if desde: p["from"] = desde
    if hasta: p["to"] = hasta
    if clave: p["resumeKey"] = clave
    return BASE_CDX + "?" + urllib.parse.urlencode(p) + "".join(f"&filter={urllib.parse.quote(x)}" for x in filtros)


def filas_cdx(txt):
    """(filas, clave de continuación) de una página JSON del índice."""
    txt = (txt or "").strip()
    if not txt: return [], None
    datos = json.loads(txt)
    cab, clave, filas = (datos[0] if datos else []), None, []
    for f in datos[1:]:
        if not f: continue
        if len(f) == 1: clave = f[0]; continue
        filas.append(dict(zip(cab, f)))
    return filas, clave


def cdx_desde_cache(prefijo, desde, hasta, limite=1000):
    """Recorre las páginas del índice que ya están en la caché (con limite o la mitad). Devuelve (tabla, completa, páginas, clave
    pendiente). No hace ninguna petición."""
    filas, clave, pags, completa = [], None, 0, False
    while True:
        d = None
        for lim in (limite, limite // 2):
            d = leer_cache(url_cdx(prefijo, desde, hasta, lim, clave))
            if d is not None: break
        if d is None or str(d.get("http")) != "200": break
        pags += 1
        f, clave = filas_cdx(d.get("html"))
        filas += f
        if not clave: completa = True; break
    return pd.DataFrame(filas, columns=["original", "timestamp"]), completa, pags, clave


def celdas_heraldo_2024():
    """Celdas de El Heraldo de víctimas de 2024 (once medios) con la ventana y los días sin mapa propio."""
    c = pd.read_csv(BASE / "celdas_v10.csv", dtype=str, keep_default_na=False)
    v = pd.read_csv(BASE / "victimas_v10.csv", dtype=str, keep_default_na=False)
    n = c[(c.marco == "once medios") & c.anio.isin(["2024", "2025"])]
    con1 = set(n[n.codigo_celda == "1"].id_victima)
    h = n[(n.medio == "heraldo") & (n.anio == "2024")].merge(v[["id_victima", "fecha"]], on="id_victima")
    h["t"] = pd.to_datetime(h.fecha)
    h["v0"] = h.t + pd.Timedelta(days=VENT[0]); h["v1"] = h.t + pd.Timedelta(days=VENT[1])
    h["dias_sin_mapa_propio"] = [max(0, min((MIGRACION - a).days, 25)) for a in h.v0]
    h["sin_nota"] = (~h.id_victima.isin(con1)).astype(int)
    return h


def anotar_avance(texto):
    with open(AVANCE, "a", encoding="utf-8") as g:
        g.write(f"- {time.strftime('%H:%M')}. {texto.strip()}\n")
