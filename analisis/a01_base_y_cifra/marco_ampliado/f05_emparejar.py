# f05_emparejar.py: pasos 2c y 3 del estudio del marco ampliado. Aplica el instrumento del proyecto (instrumento_v10, reglas N, P y R
# sobre título y dirección, ventana de 3 días antes a 21 después), como en c1, c9 y m7, a dos catálogos nuevos:
#   (a) corpus extendido de violencia de Media Cloud del núcleo: enero a mayo de 2024 de m9 (mediacloud\corpus_violencia_2024.csv,
#       solo lectura; m7 nunca lo emparejó: pares_mc_LOCAL.csv es anterior) y junio de 2024 a enero de 2026 de f03;
#       viene filtrado por el texto, así que, como en m7, no se exige la palabra de violencia en el título;
#   (b) mapas del sitio de medios locales (f04): sin filtro previo, así que se aplica el filtro de violencia del instrumento.
# Solo 2024 y 2025 (núcleo). Todo local. Salidas: f05_pares_LOCAL.csv y f05_celdas.csv. Imprime solo conteos.
import html
import pathlib
import sys
import time

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "02_datos" / "scripts" / "instrumento_v10"))
import instrumento as I   # noqa: E402
import datos as D         # noqa: E402

MC = MN / "articulo_2026-12" / "fuentes_externas" / "mediacloud"
DOMINIO_A_MEDIO = {"elheraldo.co": "heraldo", "pulzo.com": "pulzo", "elespectador.com": "espectador",
                   "vanguardia.com": "vanguardia", "las2orillas.co": "las2orillas", "lasillavacia.com": "lasilla",
                   "bluradio.com": "blu", "caracol.com.co": "caracol", "lanacion.com.co": "lanacion",
                   "laopinion.co": "laopinion", "laopinion.com.co": "laopinion", "minuto30.com": "minuto30",
                   "infobae.com": "infobae", "cambiocolombia.com": "cambio", "colombiainforma.info": "colombiainforma",
                   "verdadabierta.com": "verdadabierta", "choco7dias.com": "choco7dias",
                   "radionacional.co": "radionacional", "periodicolaultima.com": "laultima",
                   "periodicodelmeta.com": "periodicodelmeta", "proclamadelcauca.com": "proclama"}
t0 = time.time()
# ---- (a) Media Cloud, violencia
arch = [MC / "corpus_violencia_2024.csv"] + sorted(AQUI.glob("mcv_20*_LOCAL.csv"))
g = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in arch if f.exists()], ignore_index=True)
g = g.rename(columns={"media_name": "dominio", "title": "titulo", "publish_date": "fecha"})
g["medio"] = g.dominio.map(DOMINIO_A_MEDIO).fillna(g.dominio)
g["titulo"] = g.titulo.map(html.unescape)
g["fuente_fecha"] = "mediacloud"
g["catalogo"] = "Media Cloud violencia"
# ---- (b) mapas locales
if (AQUI / "f04_mapas_LOCAL.csv").exists():
    m = pd.read_csv(AQUI / "f04_mapas_LOCAL.csv", dtype=str, keep_default_na=False)
    m["medio"] = m.medio.str.replace(r"^www\.", "", regex=True)
    # un mapa (villavonoticias) envuelve el lastmod en CDATA: se toma la fecha de adentro
    cd = m.fecha.str.startswith("<![CDATA[")
    m.loc[cd, "fecha"] = m.loc[cd, "lastmod"].str.replace(r"^<!\[CDATA\[\s*", "", regex=True).str[:10]
    m["catalogo"] = "mapa del sitio local"
    g = pd.concat([g[["medio", "url", "fecha", "titulo", "fuente_fecha", "catalogo"]],
                   m[["medio", "url", "fecha", "titulo", "fuente_fecha", "catalogo"]]], ignore_index=True)
g["fecha"] = pd.to_datetime(g.fecha, errors="coerce", utc=True).dt.tz_convert(None)
g = g.dropna(subset=["fecha"]).sort_values("fecha", kind="stable").drop_duplicates(["medio", "url"]).reset_index(drop=True)
print(f"catálogos: {len(g)} notas de {g.medio.nunique()} medios ({time.time() - t0:.0f} s) |", g.catalogo.value_counts().to_dict())

pares, celdas = [], []
for anio in (2024, 2025):
    casos = D.casos_v10(anio)
    prep = I.preparar_casos(casos, "v10")
    ids = list(prep.casos.id_caso)
    ini, fin = D.PERIODO[anio]
    ga = g[(g.fecha >= ini) & (g.fecha <= fin)]
    for (medio, cat), notas in ga.groupby(["medio", "catalogo"]):
        filtro = cat != "Media Cloud violencia"
        mm = I.preparar_notas(notas[["url", "fecha", "titulo", "fuente_fecha"]], "v10", filtro_violencia=filtro)
        if len(mm) == 0:
            continue
        out = I.emparejar_medio(mm, prep, ya_preparadas=True)
        for i, hs in out["hits"].items():
            for h in hs:
                pares.append((ids[i], anio, medio, cat, h.url_c, h.url, h.regla, int(bool(h.cierta)), h.motivo, h.demora, h.rol))
            celdas.append((ids[i], anio, medio, cat, int(any(h.regla == "N" and h.cierta for h in hs)),
                           int(any(h.cierta for h in hs)), len({h.url_c for h in hs})))
    print(f"{anio}: {len(casos)} casos, {len(ga)} notas ({time.time() - t0:.0f} s)", flush=True)

P = pd.DataFrame(pares, columns=["id_caso", "anio", "medio", "catalogo", "url_canonica", "url", "regla", "cierta", "motivo",
                                 "demora", "rol"])
C = pd.DataFrame(celdas, columns=["id_victima", "anio", "medio", "catalogo", "f_N", "f_cierta", "f_urls"])
P.to_csv(AQUI / "f05_pares_LOCAL.csv", index=False, encoding="utf-8")
C.to_csv(AQUI / "f05_celdas.csv", index=False, encoding="utf-8")
print("pares:", len(P), "|", pd.crosstab(P.regla, P.cierta).to_dict() if len(P) else {})
V = pd.read_csv(AQUI / "f01_victimas_LOCAL.csv", dtype=str, keep_default_na=False)
q = set(V[V.escalon == "sigue sin nota"].id_victima)
s64 = set(V.id_victima)
for et, S in (("las 43 que siguen sin nota", q), ("las 64", s64)):
    x = C[C.id_victima.isin(S)]
    print(et, "| con nombre en titular:", x[x.f_N == 1].id_victima.nunique(), "| por cualquier regla cierta:",
          x[x.f_cierta == 1].id_victima.nunique(), "| por catálogo (cierta):",
          x[x.f_cierta == 1].groupby("catalogo").id_victima.nunique().to_dict())
nuc = C[C.f_N == 1]
print("núcleo entero, víctimas nombradas en titular por catálogo:", nuc.groupby("catalogo").id_victima.nunique().to_dict())
