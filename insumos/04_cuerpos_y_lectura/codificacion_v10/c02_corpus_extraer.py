# c02_corpus_extraer.py: extrae texto y metadatos del HTML guardado por la libreria (sin red) y construye el corpus v10.
#   1. Para cada id de nota de urls_corpus.csv: HTML de la cache de la libreria -> extraer() y fecha_publicacion() de
#      herramientas\prensa_web.py; parrafos de trafilatura; muro de pago (JSON-LD isAccessibleForFree, marcas de texto,
#      clases "paywall"); errores (http, 404 blando, redireccion a portada, sin texto); formato por la URL.
#      Si no hay HTML (no se pudo bajar), se usa el texto de la cache de la v9 y se marca fuente_texto = cache_v9.
#   2. Plantillas por medio: parrafo con la misma huella en 5 o mas notas del medio y en al menos el 1 % de ellas.
#   3. Papel de cada parrafo (limpieza.py) y texto limpio en texto_LOCAL\ (no se redistribuye).
#   4. Fecha original frente a la fecha del mapa del sitio (evidencia de la v9 y del instrumento v10) y frente a la de la v9.
# Salidas: corpus_v10\notas.csv (sin texto), plantillas_por_medio.csv (huellas), comparacion_fechas.csv, resumen_corpus.json.
import sys, re, json, gzip, hashlib, collections, multiprocessing as mp
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import numpy as np, pandas as pd
from cv_comun import (DATOS, CORPUS, INST, NAC, V9, EXT, PIL, TEXTO, url_canonica, id_nota, medio_de, norm, huella,
                      v9_cache, cargar_victimas, guardar_texto, leer_texto)

CRUDO = CORPUS / "extraccion_LOCAL"          # extraccion cruda por nota (texto: no redistribuir)
CRUDO.mkdir(exist_ok=True)
RE_ERR = re.compile(r"p[aá]gina no encontrada|not found|error 404|no existe|ha sido eliminad|contenido no disponible", re.I)
RE_PAYWALL_CLASE = re.compile(r'class="[^"]*(paywall|premium-content|content-locked|muro-de-pago)[^"]*"', re.I)
RE_LIBRE = re.compile(r'"isAccessibleForFree"\s*:\s*"?(false|False|FALSE)"?')
# RE_PAYWALL_CLASE (primera version) contaba tambien "no-paywall"; se conserva solo como columna informativa.
# regla del protocolo (27-nov, 04:45): una nota declarada de pago no usa su cuerpo aunque el HTML llegue completo; solo titular,
# descripcion, fecha y seccion (solo_titular = 1). Marca: JSON-LD isAccessibleForFree falso o la clase exacta "paywall".
RE_PAGO_CLASE = re.compile(r'class="(?:[^"]*\s)?paywall(?:\s[^"]*)?"', re.I)
_DE_PAGO = None


def de_pago(idn, url):
    """[jsonld, clase]: marcas de pago de la pagina. Resultado guardado en corpus_v10\\de_pago.json."""
    global _DE_PAGO
    f = CORPUS / "de_pago.json"
    if _DE_PAGO is None:
        _DE_PAGO = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if idn not in _DE_PAGO:
        d = html_cache(url)
        h = (d or {}).get("html") or ""
        _DE_PAGO[idn] = [int(bool(RE_LIBRE.search(h))), int(bool(RE_PAGO_CLASE.search(h)))] if h else [0, 0]
    return _DE_PAGO[idn]


def guardar_de_pago():
    if _DE_PAGO is not None:
        (CORPUS / "de_pago.json").write_text(json.dumps(_DE_PAGO), encoding="utf-8")


def formato_url(u):
    p = u.lower()
    if re.search(r"en-vivo|envivo|minuto-a-minuto|/live/|en-directo|ultima-hora-en-vivo", p): return "en_vivo"
    if re.search(r"/opinion/|/columnistas?/|/columna/|/blogs?/|/editorial", p): return "opinion"
    if re.search(r"/videos?/|/video-", p): return "video"
    if re.search(r"/galerias?/|/fotos/|/fotogaleria", p): return "galeria"
    if re.search(r"/podcasts?/|/audios?/", p): return "audio"
    if re.search(r"/(tag|tags|temas|tema|etiqueta|noticias-de|autor|autores|seccion)/", p): return "etiqueta_portada"
    return "nota"


def html_cache(url):
    c = hashlib.sha1(url.encode("utf-8")).hexdigest()
    f = DATOS / "cache_web" / c[:2] / f"{c}.json.gz"
    if not f.exists():
        return None
    with gzip.open(f, "rt", encoding="utf-8") as g:
        return json.load(g)


def extraer_una(args):
    """Trabajo por nota (proceso hijo): devuelve dict de metadatos; guarda la extraccion cruda en CRUDO."""
    idn, url, medio = args
    from prensa_web import extraer, fecha_publicacion
    out = {"id_nota": idn, "url": url, "medio": medio}
    f = CRUDO / idn[:2] / f"{idn}.json.gz"
    if f.exists():
        with gzip.open(f, "rt", encoding="utf-8") as g:
            return json.load(g)["meta"]
    d = html_cache(url)
    if d is None:
        out.update(http="", fuente_texto="")
        return out
    html, uf = d.get("html") or "", d.get("url_final") or url
    m = extraer(html, uf)
    fp, fuente = fecha_publicacion(m)
    pars = [p.strip() for p in (m.get("texto") or "").split("\n") if p.strip()]
    meta = {k: m.get(k, "") for k in ("titulo", "autor", "fecha_traf", "sitio", "categorias", "etiquetas", "imagen", "descripcion", "fecha_original",
                                       "fecha_actualizada", "ld_tipo", "ld_publicado", "ld_modificado", "ld_seccion", "ld_autor", "ld_palabras_clave",
                                       "ld_titulo", "ld_imagen", "og_publicado", "og_modificado", "og_seccion", "img_alt", "img_pie", "h1")}
    out.update(meta)
    out.update(http=int(d.get("http") or 200), url_final=uf, fecha_publicacion=fp, fuente_fecha=fuente, fuente_texto="html_v10",
               muro_ld=int(bool(RE_LIBRE.search(html))), muro_clase=int(bool(RE_PAYWALL_CLASE.search(html))), bytes_html=len(html),
               n_parrafos_crudos=len(pars))
    f.parent.mkdir(exist_ok=True)
    with gzip.open(f, "wt", encoding="utf-8") as g:
        json.dump({"meta": out, "parrafos": pars}, g, ensure_ascii=False)
    return out


def fechas_mapa():
    """url canonica -> fecha del mapa (dia). v9: fecha del hecho + demora_dias de la evidencia; v10: columna fecha si existe."""
    V = cargar_victimas(); fh = V.fecha.to_dict()
    out = {}
    fuentes = [PIL / "resultados" / "evidencia_urls_2025_v2.csv", EXT / "resultados" / "evidencia_urls_2024.csv",
               EXT / "resultados" / "laultima_evidencia_2024.csv", EXT / "resultados" / "laultima_evidencia_2025.csv"]
    fuentes += sorted(INST.glob("evidencia_*.csv")) + sorted(NAC.glob("evidencia_urls_*.csv"))
    for f in fuentes:
        if not f.exists():
            continue
        E = pd.read_csv(f, dtype=str)
        col_f = next((c for c in ("fecha_mapa", "fecha", "fecha_dia") if c in E.columns), None)
        idc = "id_caso" if "id_caso" in E.columns else ("id" if "id" in E.columns else None)
        for r in E.itertuples():
            uc = url_canonica(r.url)
            if uc in out:
                continue
            if col_f:
                out[uc] = str(getattr(r, col_f))[:10]
            elif idc and "demora_dias" in E.columns and getattr(r, idc) in fh and str(r.demora_dias) not in ("", "nan"):
                out[uc] = str((fh[getattr(r, idc)] + pd.Timedelta(days=int(float(r.demora_dias)))).date())
    return out


def http_bitacora():
    """URL -> ultimo http registrado por las tareas corpus_* (para las que no quedaron en cache)."""
    h = {}
    for f in sorted((DATOS / "bitacoras").glob("corpus_*.csv")):
        b = pd.read_csv(f, dtype=str)
        for u, c in zip(b.url, b.http):
            h[u] = c
    return h


def construir(recalcular_plantillas=False, n=None, procesos=3):
    """Extrae lo que falte, etiqueta parrafos (plantillas congeladas en plantillas_por_medio.csv salvo recalcular_plantillas)
    y escribe texto_LOCAL, notas.csv y los resumenes. Devuelve notas.csv como DataFrame."""
    U = pd.read_csv(CORPUS / "urls_corpus.csv", dtype=str)
    origen = U.groupby("id_nota").origen.apply(lambda s: ";".join(sorted(set(s))))
    U1 = U.sort_values("prioridad").drop_duplicates("id_nota")
    if n:                                        # prueba con pocas notas
        U1 = U1.head(n)
    tareas = [(r.id_nota, r.url, r.medio) for r in U1.itertuples()]
    with mp.Pool(procesos) as pool:
        metas = pool.map(extraer_una, tareas, chunksize=8)
    M = pd.DataFrame(metas)
    # texto de la v9 como respaldo y para comparar
    v9 = {}
    for anio, arch, x in v9_cache():
        v9[id_nota(x["url"])] = x
    # plantillas por medio
    cnt = collections.defaultdict(collections.Counter); nmed = collections.Counter()
    pars_de = {}
    for r in M.itertuples():
        f = CRUDO / r.id_nota[:2] / f"{r.id_nota}.json.gz"
        if f.exists():
            with gzip.open(f, "rt", encoding="utf-8") as g:
                pars = json.load(g)["parrafos"]
        elif r.id_nota in v9:
            pars = v9[r.id_nota].get("parrafos", [])
        else:
            pars = []
        pars_de[r.id_nota] = pars
        nmed[r.medio] += 1
        cnt[r.medio].update({huella(p) for p in pars if len(norm(p).split()) >= 3})
    fpl = CORPUS / "plantillas_por_medio.csv"
    if fpl.exists() and not recalcular_plantillas:      # congeladas: el texto de una nota no cambia al crecer el corpus
        Pl = pd.read_csv(fpl, dtype=str)
        plant = {m: set(g.huella) for m, g in Pl.groupby("medio")}
    else:
        plant = {m: {h for h, k in c.items() if k >= 5 and k >= 0.01 * nmed[m]} for m, c in cnt.items()}
        pd.DataFrame([{"medio": m, "huella": h, "n_notas": cnt[m][h], "notas_medio": nmed[m]} for m in plant for h in plant[m]],
                     columns=["medio", "huella", "n_notas", "notas_medio"]).sort_values(["medio", "n_notas"], ascending=[True, False]).to_csv(fpl, index=False)
    from limpieza import etiquetar
    hb = http_bitacora(); fm = fechas_mapa()
    filas = []
    for r in M.itertuples():
        x9 = v9.get(r.id_nota)
        tiene_html = getattr(r, "fuente_texto", "") == "html_v10"
        pars = pars_de[r.id_nota]
        autor = (getattr(r, "ld_autor", "") or getattr(r, "autor", "") or "") if tiene_html else (x9 or {}).get("autor", "")
        pie_img = (getattr(r, "img_pie", "") or "") if tiene_html else (x9 or {}).get("img_pie", "")
        et = etiquetar(pars, str(autor) if isinstance(autor, str) else "", str(pie_img) if isinstance(pie_img, str) else "", plant.get(r.medio, set()))
        fuente_texto = "html_v10" if tiene_html and any(p["papel"] == "cuerpo" for p in et) else ("cache_v9" if x9 else "")
        if fuente_texto == "cache_v9":
            et = etiquetar(x9.get("parrafos", []), x9.get("autor", ""), x9.get("img_pie", ""), plant.get(r.medio, set()))
        tit = (getattr(r, "titulo", "") or getattr(r, "h1", "") or "") if tiene_html else ((x9 or {}).get("titulo") or (x9 or {}).get("h1") or "")
        tit = tit if isinstance(tit, str) else ""
        desc = (getattr(r, "descripcion", "") if tiene_html else (x9 or {}).get("descripcion", "")) or ""
        desc = desc if isinstance(desc, str) else ""
        cuerpo = [p for p in et if p["papel"] == "cuerpo"]
        pal = sum(len(p["t"].split()) for p in cuerpo)
        uc = url_canonica(r.url)
        http = getattr(r, "http", "")
        http = int(http) if str(http) not in ("", "nan") else (int(float(hb[r.url])) if r.url in hb and str(hb[r.url]) not in ("", "nan") else "")
        err = []
        if http not in (200, ""):
            err.append(f"http_{http}")
        if http == "":
            err.append("no_bajada")
        if tiene_html:
            uf = str(getattr(r, "url_final", "") or "")
            if uf and url_canonica(uf).rstrip("/").count("/") <= 2 and uc.count("/") > 3:
                err.append("redirige_portada")
            if RE_ERR.search(tit) and pal < 150:
                err.append("error_404_blando")
            if pal == 0:
                err.append("sin_texto")
        dp_ld, dp_cl = de_pago(r.id_nota, r.url) if tiene_html else (0, 0)
        pago = int(bool(dp_ld or dp_cl))
        muro = pago
        muro_fuente = "+".join(k for k, v in (("jsonld", dp_ld), ("clase", dp_cl), ("texto", any(p["papel"] == "muro" for p in et))) if v)
        if pago and fuente_texto:                  # regla de pago: sin cuerpo; solo titular, descripcion, fecha y seccion
            et = []; fuente_texto = "solo_titular"
        fp = getattr(r, "fecha_publicacion", "") if tiene_html else ""
        fp = fp if isinstance(fp, str) else ""
        f9 = ((x9 or {}).get("publicado") or "")[:10]
        fmapa = fm.get(uc, "")
        def dif(a, b):
            try: return (pd.Timestamp(a) - pd.Timestamp(b)).days
            except Exception: return ""
        texto = {"id_nota": r.id_nota, "url": r.url, "medio": r.medio, "titulo": tit, "descripcion": desc, "fecha_publicacion": fp or f9,
                 "parrafos": et, "fuente_texto": fuente_texto, "de_pago": pago, "solo_titular": int(fuente_texto == "solo_titular"),
                 "seccion": (getattr(r, "ld_seccion", "") or getattr(r, "og_seccion", "") or "") if tiene_html else ""}
        if fuente_texto:
            guardar_texto(r.id_nota, texto)
        g = lambda k: (getattr(r, k, "") if tiene_html else "") or ""
        filas.append({"id_nota": r.id_nota, "medio": r.medio, "url": r.url, "url_canonica": uc, "url_final": g("url_final"),
                      "origen": origen.get(r.id_nota, ""), "http": http, "error": ";".join(err), "fuente_texto": fuente_texto,
                      "fecha_publicacion": fp, "fuente_fecha": g("fuente_fecha"), "fecha_modificada": str(g("ld_modificado") or g("og_modificado"))[:19],
                      "fecha_htmldate": g("fecha_original"), "fecha_v9": f9, "fecha_mapa": fmapa, "dif_pub_mapa": dif(fp, fmapa) if fp and fmapa else "",
                      "dif_pub_v9": dif(fp, f9) if fp and f9 else "", "titulo": tit,
                      "seccion": g("ld_seccion") or g("og_seccion") or g("categorias"), "autor": g("ld_autor") or g("autor"),
                      "palabras": pal, "palabras_v9": sum(len(p.split()) for p in (x9 or {}).get("parrafos", [])) if x9 else "",
                      "parrafos_cuerpo": len(cuerpo), **{f"parrafos_{k}": sum(1 for p in et if p["papel"] == k) for k in
                                                         ("plantilla", "relacionado", "redes", "insercion", "pie", "autor", "muro", "legal", "ia")},
                      "imagen": g("imagen") or g("ld_imagen"), "pie": g("img_pie"), "imagen_alt": g("img_alt"), "ld_tipo": g("ld_tipo"),
                      "muro_pago": muro, "muro_fuente": muro_fuente, "de_pago": pago, "solo_titular": int(fuente_texto == "solo_titular"),
                      "formato_url": formato_url(r.url)})
    guardar_de_pago()
    N = pd.DataFrame(filas)
    N.to_csv(CORPUS / "notas.csv", index=False)
    # resumen
    res = {"notas": len(N), "por_fuente_texto": N.fuente_texto.value_counts().to_dict(), "http": N.http.astype(str).value_counts().to_dict(),
           "errores": N.error.str.split(";").explode().value_counts().drop("", errors="ignore").to_dict(),
           "muro_pago": int(N.muro_pago.sum()), "muro_por_medio": N.groupby("medio").muro_pago.sum().to_dict(),
           "de_pago_por_medio": N.groupby("medio").de_pago.sum().to_dict(), "solo_titular": int(N.solo_titular.sum()),
           "plantillas_por_medio": {m: len(s) for m, s in plant.items()},
           "notas_con_plantilla": int((N.parrafos_plantilla > 0).sum()),
           "fuente_fecha": N.fuente_fecha.value_counts().to_dict(),
           "con_fecha_publicacion": int((N.fecha_publicacion != "").sum()),
           "formato_url": N.formato_url.value_counts().to_dict()}
    con = N[(N.dif_pub_mapa != "")].copy(); con["d"] = con.dif_pub_mapa.astype(int)
    res["fecha_vs_mapa"] = {"n": len(con), "igual": int((con.d == 0).sum()), "un_dia": int((con.d.abs() == 1).sum()), "mas_de_un_dia": int((con.d.abs() > 1).sum()),
                            "mas_de_7_dias": int((con.d.abs() > 7).sum()),
                            "por_medio_mas_de_un_dia": con[con.d.abs() > 1].groupby("medio").size().to_dict()}
    c9 = N[(N.dif_pub_v9 != "")].copy(); c9["d"] = c9.dif_pub_v9.astype(int)
    res["fecha_vs_v9"] = {"n": len(c9), "igual": int((c9.d == 0).sum()), "distinta": int((c9.d != 0).sum())}
    am = N[(N.fuente_texto == "html_v10") & (N.palabras_v9 != "")].copy()
    if len(am):
        am["p9"] = am.palabras_v9.astype(float)
        res["palabras_v10_vs_v9"] = {"n": len(am), "mediana_v10": float(am.palabras.median()), "mediana_v9": float(am.p9.median()),
                                     "v10_mas_corto_20pc": int((am.palabras < 0.8 * am.p9).sum()), "v10_mas_largo_20pc": int((am.palabras > 1.2 * am.p9).sum())}
    con[["id_nota", "medio", "fecha_publicacion", "fuente_fecha", "fecha_mapa", "d"]].rename(columns={"d": "dif_dias"}).to_csv(CORPUS / "comparacion_fechas.csv", index=False)
    json.dump(res, open(CORPUS / "resumen_corpus.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))
    return N


if __name__ == "__main__":
    construir(recalcular_plantillas="--recalcular-plantillas" in sys.argv,
              n=int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else None)
