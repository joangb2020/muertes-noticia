# m_texto.py: texto limpio de una nota candidata (módulo; sin red ni escritura). Igual que texto() de f4_03, más las páginas
# del archivo de Internet (clave de caché = dirección de la captura con sufijo id_).
import sys, pathlib, gzip, json, hashlib, re
import pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10"))
sys.path.insert(0, str(MN / "02_datos/scripts/codificacion_v10"))
sys.path.insert(0, str(MN / "herramientas"))
import instrumento as I
from limpieza import etiquetar

EXT = MN / "02_datos/intermedios/corpus_v10/extraccion_LOCAL"
CW = MN / "02_datos/cache_web"
RE_LIBRE = re.compile(r'"isAccessibleForFree"\s*:\s*"?(false|False|FALSE)"?')
RE_PAGO_CLASE = re.compile(r'class="(?:[^"]*\s)?paywall(?:\s[^"]*)?"', re.I)
PL = pd.read_csv(MN / "02_datos/intermedios/corpus_v10/plantillas_por_medio.csv", dtype=str)
PLANT = PL.groupby("medio").huella.apply(frozenset).to_dict()
NOTAS = pd.read_csv(MN / "02_datos/intermedios/corpus_v10/notas.csv", dtype=str, keep_default_na=False,
                    usecols=["id_nota", "de_pago", "solo_titular"]).set_index("id_nota")


def url_pedida(url, fuente, ts):
    if fuente == "wayback":
        return f"https://web.archive.org/web/{ts}id_/{url}"
    return url


def tiene_texto(url, idn, fuente="mapa", ts=""):
    if fuente != "wayback" and (EXT / idn[:2] / f"{idn}.json.gz").exists(): return True
    k = hashlib.sha1(url_pedida(url, fuente, ts).encode("utf-8")).hexdigest()
    g = CW / k[:2] / f"{k}.json.gz"
    if not g.exists(): return False
    try:
        return int(json.load(gzip.open(g, "rt", encoding="utf-8")).get("http") or 0) == 200
    except Exception:
        return False


def texto(url, idn, medio, fuente="mapa", ts=""):
    """dict(fuente, titulo, parrafos limpios [{t, papel}], cuerpo [str], fecha_pagina, de_pago, descripcion) o None."""
    f = EXT / idn[:2] / f"{idn}.json.gz"
    if fuente != "wayback" and f.exists():
        d = json.load(gzip.open(f, "rt", encoding="utf-8"))
        m = d["meta"]
        pago = idn in NOTAS.index and (NOTAS.loc[idn, "de_pago"] == "1" or NOTAS.loc[idn, "solo_titular"] == "1")
        fp = I.a_bogota(m.get("ld_publicado") or m.get("og_publicado") or "") or m.get("fecha_publicacion", "")
        tit, pars, autor, pie, desc, src = m.get("titulo") or m.get("h1") or "", d["parrafos"], m.get("autor", ""), m.get("img_pie", ""), m.get("descripcion", ""), "extraccion_base"
    else:
        k = hashlib.sha1(url_pedida(url, fuente, ts).encode("utf-8")).hexdigest()
        g = CW / k[:2] / f"{k}.json.gz"
        if not g.exists(): return None
        from prensa_web import extraer
        d = json.load(gzip.open(g, "rt", encoding="utf-8"))
        if int(d.get("http") or 0) != 200: return None
        h = d.get("html") or ""
        m = extraer(h, url)
        pars = [p.strip() for p in (m.get("texto") or "").split("\n") if p.strip()]
        pago = bool(RE_LIBRE.search(h) or RE_PAGO_CLASE.search(h))
        fp = I.a_bogota(m.get("ld_publicado") or m.get("og_publicado") or "") or (m.get("fecha_original") or "")[:10]
        tit, autor, pie, desc = m.get("titulo") or m.get("h1") or "", m.get("autor", ""), m.get("img_pie", ""), m.get("descripcion", "")
        src = "archivo_internet" if fuente == "wayback" else "cache_web"
    et = etiquetar(pars, autor, pie, PLANT.get(medio, frozenset()))
    limpios = [{"t": x["t"], "papel": x["papel"]} for x in et if x["papel"] in ("cuerpo", "pie")]
    cuerpo = [x["t"] for x in limpios]
    if pago:
        cuerpo = [desc] if desc else []
        limpios = []
        src += "_solo_titular_de_pago"
    return {"fuente": src, "titulo": tit, "parrafos": limpios, "cuerpo": cuerpo, "fecha_pagina": fp, "de_pago": pago, "descripcion": desc}
