# f4_03_lectura.py: lee las candidatas nota por masacre con el lector de reglas (f4_lector.py). Sin red.
# Texto de cada nota, en este orden: extracción ya hecha del corpus de la base (corpus_v10\extraccion_LOCAL, solo lectura);
# HTML en la caché de la librería (02_datos\cache_web), extraído al vuelo con prensa_web.extraer (el texto no se guarda);
# si no hay ninguno, solo el titular del mapa. Notas de pago (JSON-LD isAccessibleForFree falso o clase «paywall»): solo
# titular y descripción, como en la base. Párrafos: papel de limpieza.py de la base con sus plantillas congeladas; se leen
# cuerpo y pies.
# Escribe lectura_LOCAL.csv (un código por par nota y masacre; con URL: no sale de esta carpeta).
import sys, pathlib, gzip, json, hashlib, re, collections, time
import numpy as np, pandas as pd
from types import SimpleNamespace as NS
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10"))
sys.path.insert(0, str(MN / "02_datos/scripts/codificacion_v10"))
sys.path.insert(0, str(MN / "herramientas"))
sys.path.insert(0, str(AQUI))
import instrumento as I
import f4_lector as L
from limpieza import etiquetar
from cv_comun import huella

EXT = MN / "02_datos/intermedios/corpus_v10/extraccion_LOCAL"
CW = MN / "02_datos/cache_web"
RE_LIBRE = re.compile(r'"isAccessibleForFree"\s*:\s*"?(false|False|FALSE)"?')
RE_PAGO_CLASE = re.compile(r'class="(?:[^"]*\s)?paywall(?:\s[^"]*)?"', re.I)
PL = pd.read_csv(MN / "02_datos/intermedios/corpus_v10/plantillas_por_medio.csv", dtype=str)
PLANT = PL.groupby("medio").huella.apply(frozenset).to_dict()
NOTAS = pd.read_csv(MN / "02_datos/intermedios/corpus_v10/notas.csv", dtype=str, keep_default_na=False,
                    usecols=["id_nota", "de_pago", "solo_titular"]).set_index("id_nota")


def texto(url, idn, medio):
    """(fuente, titulo, parrafos, fecha_pagina, de_pago) o None."""
    f = EXT / idn[:2] / f"{idn}.json.gz"
    if f.exists():
        d = json.load(gzip.open(f, "rt", encoding="utf-8"))
        m = d["meta"]
        pago = idn in NOTAS.index and (NOTAS.loc[idn, "de_pago"] == "1" or NOTAS.loc[idn, "solo_titular"] == "1")
        fp = I.a_bogota(m.get("ld_publicado") or m.get("og_publicado") or "") or m.get("fecha_publicacion", "")
        return "extraccion_base", m.get("titulo") or m.get("h1") or "", d["parrafos"], fp, pago, m.get("autor", ""), m.get("img_pie", ""), m.get("descripcion", "")
    k = hashlib.sha1(url.encode("utf-8")).hexdigest()
    g = CW / k[:2] / f"{k}.json.gz"
    if g.exists():
        from prensa_web import extraer
        d = json.load(gzip.open(g, "rt", encoding="utf-8"))
        if int(d.get("http") or 0) != 200: return None
        h = d.get("html") or ""
        m = extraer(h, d.get("url_final") or url)
        pars = [p.strip() for p in (m.get("texto") or "").split("\n") if p.strip()]
        pago = bool(RE_LIBRE.search(h) or RE_PAGO_CLASE.search(h))
        fp = I.a_bogota(m.get("ld_publicado") or m.get("og_publicado") or "") or (m.get("fecha_original") or "")[:10]
        return "cache_web", m.get("titulo") or m.get("h1") or "", pars, fp, pago, m.get("autor", ""), m.get("img_pie", ""), m.get("descripcion", "")
    return None


def main():
    t0 = time.time()
    P = pd.read_csv(AQUI / "masacres_piloto_LOCAL.csv", parse_dates=["fecha"])
    E = pd.read_csv(AQUI / "candidatas_LOCAL.csv", keep_default_na=False)
    E = E[E.saturada == 0].copy()
    # masacres preparadas
    casos = pd.DataFrame({"id_caso": P.id_masacre, "nombre": "", "municipio": P.mun_n, "departamento": P.dep_n, "fecha": P.fecha})
    prep = I.preparar_casos(casos, "v10")
    MS = {}
    for i, c in enumerate(prep.CL):
        c.n = int(P.n_victimas[i]) if pd.notna(P.n_victimas[i]) else -1
        c.id = P.id_masacre[i]; MS[c.id] = c
    OTRAS = {k: [o for o in MS.values() if o.id != k and o.mun_n == c.mun_n and o.dep_n == c.dep_n and abs((o.fecha - c.fecha).days) <= 30]
             for k, c in MS.items()}
    M = pd.read_csv(MN / "articulo_2026-12/datos_nuevos/<carpeta_masacres_indepaz>/masacres_2020_2026.csv")
    muns = sorted({I.norm_v10(x) for x in M.mun if len(I.norm_v10(x)) >= 4} - I._MUN_COMUNES)
    fiab = {a: pd.read_csv(MN / f"02_datos/intermedios/instrumento_v10/fecha_confiable_{a}.csv").set_index("medio") for a in (2024, 2025)}
    cache_txt = {}
    out = []
    for r in E.itertuples():
        c = MS[r.id_masacre]
        if r.url_c not in cache_txt:
            cache_txt[r.url_c] = texto(r.url, r.id_nota, r.medio)
        t = cache_txt[r.url_c]
        fz = fiab[r.anio].loc[r.medio]
        if t is not None:
            fuente, tit, pars, fp, pago, autor, pie, desc = t
            et = etiquetar(pars, autor, pie, PLANT.get(r.medio, frozenset()))
            cuerpo = [x["t"] for x in et if x["papel"] in ("cuerpo", "pie")]
            if pago:
                cuerpo = [desc] if desc else []; fuente += "_solo_titular_de_pago"
            fecha = pd.Timestamp(fp) if fp else pd.Timestamp(r.fecha_nota)
            fiable = bool(fp)
            cod, mot = L.leer(c, tit or r.titulo, cuerpo, fecha, fiable, OTRAS[c.id], muns, solo_titular=not cuerpo)
            # para validar la regla del titular: lo que habría dicho el titular del mapa solo, con la fecha del mapa
            f0 = pd.Timestamp(r.fecha_nota); d0 = (f0 - c.fecha).days
            fi0 = (r.fuente_fecha.startswith("mapa_lastmod") or bool(fz.fecha_confiable) or (bool(fz.fecha_a_un_dia) and -2 <= d0 <= 20))
            ct, _ = L.leer(c, r.titulo or I.slug(r.url).replace("-", " "), [], f0, fi0, OTRAS[c.id], muns, solo_titular=True)
        else:
            fuente = "titular_del_mapa"
            fecha = pd.Timestamp(r.fecha_nota)
            dem = (fecha - c.fecha).days
            fiable = (r.fuente_fecha == "pagina_datePublished" or r.fuente_fecha.startswith("mapa_lastmod") or
                      bool(fz.fecha_confiable) or (bool(fz.fecha_a_un_dia) and -2 <= dem <= 20))
            cod, mot = L.leer(c, r.titulo or I.slug(r.url).replace("-", " "), [], fecha, fiable, OTRAS[c.id], muns, solo_titular=True)
            ct = cod
        out.append({"codigo_solo_titular": ct,"id_masacre": r.id_masacre, "anio": r.anio, "medio": r.medio, "id_nota": r.id_nota, "url_c": r.url_c, "regla": r.regla,
                    "cierta": r.cierta, "fuente_texto": fuente, "fecha_lectura": str(fecha.date()), "codigo": cod, "motivo": mot})
    O = pd.DataFrame(out)
    O.to_csv(AQUI / "lectura_LOCAL.csv", index=False)
    print("pares leídos:", len(O), f"({time.time() - t0:.0f} s)")
    print(pd.crosstab([O.regla, O.fuente_texto.str.replace("_solo_titular_de_pago", "+pago")], O.codigo).to_string())
    print("\nmotivos:\n", O.groupby(["codigo", "motivo"]).size().to_string())


if __name__ == "__main__":
    main()
