# datos.py: lectura de víctimas, mapas, días bajados, fecha de publicación de las páginas leídas y códigos de lectura de la v9.
# Solo lectura; sin red. Rutas de la v9 bajo propuestas\ (no se modifican).
import pathlib, json, hashlib, glob
import pandas as pd

RAIZ = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia")
DATOS = RAIZ / "02_datos"
SAL = DATOS / "intermedios" / "instrumento_v10"
PROP = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\propuestas")
PIL = PROP / "pruebas_v6" / "noticia" / "ronda2"
V9 = PROP / "pruebas_v9" / "A"
EXT = V9 / "ext2024"
NAC = DATOS / "intermedios" / "medios_nacionales"
# 2025: los mapas que lee 03_emparejar_v2.py son los de ronda2 (con las ventanas completadas); pruebas_v6\noticia\datos\sitemaps es
# la primera descarga, sin ellas, y no reproduce la v9.
SM = {2025: PIL / "datos" / "sitemaps", 2024: EXT / "datos" / "sitemaps"}
PERIODO = {2024: ("2023-12-29", "2025-01-21"), 2025: ("2024-12-29", "2026-01-21"), 2022: ("2021-12-29", "2023-01-21"),
           2023: ("2022-12-29", "2024-01-21"), 2026: ("2025-12-29", "2026-11-27")}
ORIG_V9 = {2025: {"celdas": PIL / "resultados" / "celdas_2025_v2.csv", "evidencia": PIL / "resultados" / "evidencia_urls_2025_v2.csv",
                  "estados": PROP / "pruebas_v8" / "A" / "resultados" / "celdas_tres_estados.csv"},
           2024: {"celdas": EXT / "resultados" / "celdas_2024.csv", "evidencia": EXT / "resultados" / "evidencia_urls_2024.csv",
                  "estados": EXT / "resultados" / "celdas_tres_estados_2024.csv"}}


# Mapas de la fase 1 que reemplazan a los de la v9 en el modo v10 (o con nuevos=True). El modo v9 sigue con los de la v9.
# Infobae 2025: 389 de 389 días (78 071 URL), del frente de medios nacionales; el de la v9 llegaba solo hasta el 14-ago-2025.
MAPAS_NUEVOS = {(2025, "infobae"): DATOS / "crudos" / "mapas" / "2025"}


def carpeta_mapas(anio, medio=None, nuevos=False):
    if nuevos and (anio, medio) in MAPAS_NUEVOS: return MAPAS_NUEVOS[(anio, medio)]
    return SM.get(anio, DATOS / "crudos" / "mapas" / str(anio))


def es_mapa_v9(anio, medio, nuevos=False):
    return carpeta_mapas(anio, medio, nuevos) == SM.get(anio)


def casos_v9(anio):
    c = pd.read_csv(PIL / "datos" / "casos_2024_2026.csv", parse_dates=["fecha"])
    return c[(c.anio_lista == anio) & c.fecha.notna() & (c.duplicado_de.fillna("") == "")].reset_index(drop=True)


def casos_v10(anio):
    v = pd.read_csv(DATOS / "intermedios" / "victimas_2016_2026.csv", dtype={"divipola_mpio": str, "id_hecho": str})
    n = pd.read_csv(DATOS / "intermedios" / "victimas_nombres_LOCAL.csv")
    n = n[n.duplicado_de.fillna("") == ""]
    c = v[v.anio == anio].merge(n[["id", "nombre"]], on="id", how="inner").rename(columns={"id": "id_caso"})
    c["fecha"] = pd.to_datetime(c.fecha, errors="coerce")
    return c[c.fecha.notna()].reset_index(drop=True)


def mapa(anio, medio, nuevos=False):
    f = carpeta_mapas(anio, medio, nuevos) / f"{medio}.csv"
    if not f.exists(): return None
    return pd.read_csv(f, dtype=str, keep_default_na=False)


def dias(anio, medio, nuevos=False):
    f = carpeta_mapas(anio, medio, nuevos) / f"{medio}_dias.csv"
    if not f.exists(): return None
    return pd.read_csv(f, names=["dia", "code", "n"])


def listado_pedido(anio, medio):
    """Listados WordPress: (inicio de lo pedido, días de meses cuya primera página no dio 200). 2025 de la v9: la API se pidió desde
    el 1-ene-2025 (V8 01_ventanas_observables.py); 2024 de la v9: todo el periodo. Fase 1: bitácora <medio>_log.csv por mes."""
    if anio == 2025 and anio in SM: return "2025-01-01", ()
    if anio in SM: return None, ()
    f = carpeta_mapas(anio) / f"{medio}_log.csv"
    if not f.exists(): return None, ()
    t = pd.read_csv(f, dtype=str, keep_default_na=False)
    malos = t[t.pieza.str.match(r"^\d{4}-\d\d/1$") & (t.http != "200")].pieza.str[:7]
    dias = [d for m in malos for d in pd.date_range(m + "-01", pd.Period(m).end_time.normalize())]
    return None, dias


def medios_disponibles(anio, medios, nuevos=False):
    return [m for m in medios if (carpeta_mapas(anio, m, nuevos) / f"{m}.csv").exists()]


def _caches():
    return [V9 / "cache_notas", EXT / "cache_notas"]


def paginas_leidas():
    """url -> (publicado, md5) de las notas en las cachés de lectura de la v9 (2024 y 2025) y de los cuerpos de la fase 1."""
    out = {}
    for d in _caches():
        for f in glob.glob(str(d / "*.json")):
            try:
                j = json.loads(open(f, encoding="utf-8").read())
            except Exception:
                continue
            if not isinstance(j, dict): continue
            u = j.get("url")
            if u: out[u] = (j.get("publicado") or "", pathlib.Path(f).stem)
    for f in glob.glob(str(NAC / "cuerpos_*.csv")):
        try:
            t = pd.read_csv(f, dtype=str, keep_default_na=False, usecols=["url", "publicado_crudo"])
        except Exception:
            continue
        for u, p in zip(t.url, t.publicado_crudo):
            if u and u not in out: out[u] = (p, hashlib.md5(u.encode()).hexdigest())
    return out


def codigos_v9(anio):
    """Códigos de lectura de la v9 por par nota y víctima, sin recodificar: 'doble' (adjudicado de los dos codificadores
    automáticos) y 'A' (codificador de reglas). Columnas: id_caso, url, codigo, fuente."""
    md5url = {}
    for d in _caches():
        for f in glob.glob(str(d / "*.json")):
            try:
                j = json.loads(open(f, encoding="utf-8").read())
                if isinstance(j, dict): md5url[pathlib.Path(f).stem] = j.get("url")
            except Exception:
                pass
    filas = []
    nv = pd.read_csv(V9 / "entrega" / "data" / "nota_victima.csv", dtype=str)
    mp = pd.read_csv(RAIZ / "00_revision" / "construccion" / "lectura_codificacion" / "salidas" / "lc01c_mapa_alineado.csv", dtype=str)
    mp["md5"] = mp.url_md5.str.replace(".json", "", regex=False)
    nv = nv[nv.anio == str(anio)].merge(mp[["nota", "md5"]], on="nota", how="left")
    for r in nv.itertuples():
        u = md5url.get(r.md5)
        if not u: continue
        if isinstance(r.codigo_reglas, str) and r.codigo_reglas: filas.append((r.id, u, r.codigo_reglas, "A"))
    # "doble" solo donde de verdad hubo dos codificadores (codigo_llm presente): en 2024 codigo_final mezcla códigos de un solo
    # codificador para las URL no ciertas (INS-05 c, M2 de la auditoría).
    if anio == 2025:
        rel = pd.read_csv(V9 / "resultados" / "relectura_adjudicada.csv", dtype=str, keep_default_na=False)
        rel = rel[rel.leida == "1"]
        filas += [(i, u, c, "doble") for i, u, c, b in zip(rel.id_caso, rel.url, rel.codigo_final, rel.codigo_llm) if c and b]
        filas += [(i, u, c, "A") for i, u, c in zip(rel.id_caso, rel.url, rel.codigo_reglas) if c]
        neg = V9 / "resultados" / "negativas_codigo_2025.csv"
    else:
        rel = pd.read_csv(EXT / "resultados" / "relectura_2024.csv", dtype=str, keep_default_na=False)
        filas += [(i, u, c, "doble") for i, u, c, b in zip(rel.id_caso, rel.url, rel.codigo_final, rel.codigo_llm) if c and b]
        filas += [(i, u, c, "A") for i, u, c in zip(rel.id_caso, rel.url, rel.codigo_reglas) if c]
        neg = EXT / "resultados" / "negativas_codigo_2024.csv"
    if neg.exists():
        t = pd.read_csv(neg, dtype=str, keep_default_na=False)
        if "leida" in t: t = t[t.leida.isin(["1", "1.0", "True", "true"])]
        filas += [(i, u, c, "A") for i, u, c in zip(t.id_caso, t.url, t.codigo_reglas) if c]
        # ausencias con doble codificación: código del modelo de lenguaje, o el adjudicado si lo hubo
        base = neg.parent
        llm, adj = base / f"negativas_llm_{anio}.csv", base / f"negativas_adjudicado_{anio}.csv"
        if llm.exists():
            def dos_columnas(f):   # uid, código; el motivo puede traer comas sin comillas
                return {p[0]: p[1].strip() for p in (x.split(",") for x in f.read_text(encoding="utf-8").splitlines()[1:]) if len(p) >= 2}
            l = dos_columnas(llm)
            a = dos_columnas(adj) if adj.exists() else {}
            t2 = pd.read_csv(neg, dtype=str, keep_default_na=False)
            filas += [(i, u, a.get(k) or l[k], "doble") for k, i, u in zip(t2.uid, t2.id_caso, t2.url) if k in l and (a.get(k) or l[k])]
    return pd.DataFrame(filas, columns=["id_caso", "url", "codigo", "fuente"]).drop_duplicates()
