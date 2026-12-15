# f10_comun.py: rutas y cargadores del estudio de lectura humana. Solo lectura de la base y de las cachés; sin red.
# Los nombres de las víctimas y el texto de las notas solo viven en memoria y en archivos con LOCAL en el nombre.
import sys, re, json, gzip, hashlib, pathlib, unicodedata, urllib.parse

import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = pathlib.Path(r"<raiz_de_trabajo>")
DATOS = RAIZ / "02_datos"
BASE = DATOS / "base_v12_ampliada"
INTER = DATOS / "intermedios"
TEXTO_V10 = INTER / "corpus_v10" / "texto_LOCAL"
TEXTO_WB = INTER / "wayback_heraldo_v12" / "texto_LOCAL"
CACHE_WEB = DATOS / "cache_web"
ESTUDIOS = RAIZ / "<carpeta_de_estudios>"
DIR_CEROS = ESTUDIOS / "revision_de_ceros"
DIR_MARCO = ESTUDIOS / "marco_ampliado"
ANIOS = ("2024", "2025")
PAPEL_LEIDO = ("cuerpo", "pie")
PAPEL_FUERA = ("plantilla", "relacionado", "insercion", "redes", "autor", "legal", "muro", "ia")
PARTICULAS = {"de", "del", "la", "las", "los", "y", "da", "do", "dos", "e", "van", "von", "san"}
MEDIOS_NOMBRE = {"espectador": "El Espectador", "caracol": "Caracol Radio", "infobae": "Infobae", "blu": "Blu Radio",
                 "cambio": "Cambio", "pulzo": "Pulzo", "heraldo": "El Heraldo", "vanguardia": "Vanguardia",
                 "lasilla": "La Silla Vacía", "las2orillas": "Las2orillas", "colombiainforma": "Colombia Informa",
                 "verdadabierta": "Verdad Abierta"}


def leer_csv(p, **kw):
    return pd.read_csv(p, dtype=str, keep_default_na=False, **kw)


def limpio(s):
    s = "" if s is None else str(s)
    return "" if s.lower() in ("nan", "none") else re.sub(r"\s+", " ", s).strip()


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()


def url_canonica(url):
    p = urllib.parse.urlsplit(str(url).strip())
    host = p.netloc.lower()
    host = host[4:] if host.startswith("www.") else host
    path = urllib.parse.unquote(p.path)
    path = re.sub(r"/amp/?$", "/", path).rstrip("/")
    return host + path


def id_nota(url):
    return hashlib.sha1(url_canonica(url).encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ núcleo
def nucleo():
    """Celdas y pares del núcleo (once medios, 2024 y 2025) de la base v12 ampliada."""
    C = leer_csv(BASE / "celdas_v10.csv")
    C = C[C.anio.isin(ANIOS) & (C.marco == "once medios")].copy()
    P = leer_csv(BASE / "pares_v10.csv")
    medios = set(C.medio)
    P = P[P.anio.isin(ANIOS) & P.medio.isin(medios) & (P.capa == "nacional")].copy()
    return C, P


# ------------------------------------------------------------------ víctimas
def victimas():
    V = leer_csv(INTER / "victimas_2016_2026.csv")
    N = leer_csv(INTER / "victimas_nombres_LOCAL.csv")
    V = V.merge(N, on="id", how="left").fillna("")
    V["f"] = pd.to_datetime(V.fecha, errors="coerce")
    return V.set_index("id", drop=False)


def tokens(nombre, quitar=()):
    out = []
    for t in re.split(r"[\s,;()\"'“”]+", limpio(nombre)):
        t = t.strip(".-")
        if len(t) >= 3 and norm(t) not in PARTICULAS and norm(t) not in quitar and t not in out:
            out.append(t)
    return out


def oracion(s):
    s = limpio(s)
    return s[:1].upper() + s[1:].lower() if s.isupper() else s


def rol_texto(r):
    rol = limpio(r.rol)
    sec = oracion(r.sector_indepaz) or oracion(r.sector).replace("_amb", " o ambiental").replace("_", " ")
    if rol.lower().startswith("firmante"):
        return "Firmante del Acuerdo de Paz"
    return f"{rol}, sector {sec.lower()}" if sec and sec.lower() not in ("otros", "") else (rol or "Sin rol en la lista")


def ficha(V, vid):
    """Ficha de la víctima para la app: nombre, alias, rol, lugar, fecha y víctimas cercanas (mismo hecho o mismo
    departamento con 30 días o menos), como en el paquete del 27 de noviembre. No muestra responsable ni organización."""
    r = V.loc[vid]
    f = r.f
    fi = {"ini": limpio(r.iniciales), "nombre": limpio(r.nombre), "alias": limpio(r.seudonimo), "rol": rol_texto(r),
          "mpio": limpio(r.municipio), "dpto": limpio(r.departamento),
          "fecha": f.strftime("%Y-%m-%d") if pd.notna(f) else limpio(r.fecha),
          "tok": tokens(r.nombre) + tokens(r.seudonimo), "cercanas": []}
    if pd.notna(f):
        c = V[(V.departamento_norm == r.departamento_norm) & (V.id != vid) & ((V.f - f).abs() <= pd.Timedelta(days=30))].copy()
        c["mismo"] = (c.id_hecho == r.id_hecho) & (c.id_hecho != "")
        c["d"] = (c.f - f).dt.days.abs()
        c = c.sort_values(["mismo", "d"], ascending=[False, True])
        propios = {norm(t) for t in fi["tok"]}
        for x in c.head(12).itertuples():
            fi["cercanas"].append({"nombre": limpio(x.nombre), "mpio": limpio(x.municipio), "fecha": x.f.strftime("%Y-%m-%d"),
                                   "mismo": bool(x.mismo),
                                   "tok": [t for t in tokens(x.nombre) if norm(t) not in propios]})
    return fi


# ------------------------------------------------------------------ texto de las notas (solo caché local)
def _gz(f):
    with gzip.open(f, "rt", encoding="utf-8") as g:
        return json.load(g)


def _de_texto(d, fuente):
    pars = [[p.get("papel", "cuerpo"), limpio(p.get("t", ""))] for p in d.get("parrafos", []) if limpio(p.get("t", ""))]
    pars = [p for p in pars if p[0] in PAPEL_LEIDO + PAPEL_FUERA]
    return {"url": d.get("url", ""), "titulo": limpio(d.get("titulo")), "entradilla": limpio(d.get("descripcion")),
            "fecha": limpio(d.get("fecha_publicacion"))[:10], "parrafos": pars, "fuente": fuente,
            "solo_titular": int(bool(d.get("solo_titular")) or str(d.get("fuente_texto", "")) == "solo_titular")}


def texto_nota(idn, url=""):
    """Texto de una nota: corpus v10, El Heraldo archivado o la caché web con extraer(). None si no hay."""
    for base, fuente in ((TEXTO_V10, "texto_v10"), (TEXTO_WB, "texto_wayback")):
        f = base / idn[:2] / f"{idn}.json.gz"
        if f.exists():
            try:
                return _de_texto(_gz(f), fuente)
            except Exception:
                pass
    if url:
        clave = hashlib.sha1(url.encode("utf-8")).hexdigest()
        f = CACHE_WEB / clave[:2] / f"{clave}.json.gz"
        if f.exists():
            d = _gz(f)
            if int(d.get("http", 0) or 0) == 200 and d.get("html"):
                sys.path.insert(0, str(RAIZ / "herramientas"))
                import prensa_web
                x = prensa_web.extraer(d["html"], url)
                pars = [["cuerpo", limpio(t)] for t in str(x.get("texto", "")).split("\n") if limpio(t)]
                if x.get("img_pie"):
                    pars.append(["pie", limpio(x["img_pie"])])
                try:
                    fecha, _ = prensa_web.fecha_publicacion(x)
                except Exception:
                    fecha = ""
                return {"url": url, "titulo": limpio(x.get("ld_titulo") or x.get("titulo") or x.get("h1")),
                        "entradilla": limpio(x.get("descripcion")), "fecha": fecha or "", "parrafos": pars,
                        "fuente": "cache_web_extraer", "solo_titular": 0}
    return None


def palabras(t):
    if t is None:
        return 0
    n = len(t["titulo"].split()) + len(t["entradilla"].split())
    return n + sum(len(p[1].split()) for p in t["parrafos"] if p[0] in PAPEL_LEIDO)
