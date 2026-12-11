"""Cliente de red mínimo de la revisión bibliográfica: solo metadatos académicos.

- Agente de usuario genérico, sin correo ni mailto.
- Una petición por segundo como máximo.
- Cada petición se anota en ../bitacora_red.csv (hora, servicio, dirección, estado, propósito).
- Solo acepta respuestas JSON, XML (Atom de arXiv) o HTML; nunca guarda archivos binarios.
"""
import csv
import json
import os
import time
import urllib.parse
import urllib.request
import urllib.error
from datetime import datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
BITACORA = os.path.join(os.path.dirname(AQUI), "bitacora_red.csv")
UA = "Mozilla/5.0 (compatible; verificador-bibliografico/1.0)"
PERMITIDOS = ("api.crossref.org", "api.openalex.org", "export.arxiv.org")
_ultimo = [0.0]


def _anota(servicio, url, estado, proposito):
    nuevo = not os.path.exists(BITACORA)
    with open(BITACORA, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(["hora", "servicio", "consulta_o_direccion", "estado", "proposito"])
        w.writerow([datetime.now().isoformat(timespec="seconds"), servicio, url, estado, proposito])


def get(url, servicio, proposito, aceptar_json=True, reintentos=2):
    for n in range(reintentos + 1):
        r = _get(url, servicio, proposito, aceptar_json)
        if r is not _REINTENTA:
            return r
        time.sleep(8 * (n + 1))
    return None


_REINTENTA = object()


def _get(url, servicio, proposito, aceptar_json=True):
    host = urllib.parse.urlparse(url).netloc
    if host not in PERMITIDOS:
        raise ValueError("servidor no permitido en este guion: " + host)
    espera = 1.05 - (time.time() - _ultimo[0])
    if espera > 0:
        time.sleep(espera)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    estado = "?"
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            estado = str(r.status)
            ctype = r.headers.get("Content-Type", "")
            if not any(t in ctype for t in ("json", "xml", "html", "text")):
                estado += " tipo-rechazado"
                return None
            datos = r.read()
    except urllib.error.HTTPError as e:
        estado = str(e.code)
        return _REINTENTA if e.code in (429, 503) else None
    except Exception as e:  # noqa
        estado = "error:" + type(e).__name__
        return _REINTENTA if "Timeout" in estado else None
    finally:
        _ultimo[0] = time.time()
        _anota(servicio, url, estado, proposito)
    texto = datos.decode("utf-8", errors="replace")
    return json.loads(texto) if aceptar_json else texto


def crossref_doi(doi, proposito="verificar referencia"):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/()")
    j = get(url, "crossref", proposito)
    return j["message"] if j else None


def crossref_busca(texto, filas=3, proposito="buscar referencia"):
    q = urllib.parse.urlencode({"query.bibliographic": texto, "rows": filas})
    j = get("https://api.crossref.org/works?" + q, "crossref", proposito)
    return j["message"]["items"] if j else []


def openalex_busca(texto, filas=10, filtro=None, proposito="buscar literatura"):
    p = {"search": texto, "per-page": filas}
    if filtro:
        p["filter"] = filtro
    j = get("https://api.openalex.org/works?" + urllib.parse.urlencode(p), "openalex", proposito)
    return j["results"] if j else []


def openalex_doi(doi, proposito="leer resumen"):
    j = get("https://api.openalex.org/works/doi:" + urllib.parse.quote(doi, safe="/()"), "openalex", proposito)
    return j


def arxiv_id(aid, proposito="verificar preimpresión"):
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"id_list": aid})
    return get(url, "arxiv", proposito, aceptar_json=False)


def resumen_openalex(w):
    inv = (w or {}).get("abstract_inverted_index")
    if not inv:
        return ""
    pos = {}
    for pal, ps in inv.items():
        for p in ps:
            pos[p] = pal
    return " ".join(pos[i] for i in sorted(pos))
