# f02a_archivo.py: paso 2a del estudio del marco ampliado. Recupera las notas que en las lecturas previas no se pudieron leer:
#   (1) los 32 pares (31 direcciones) que en lectura_mediacloud_2026-12-11 no bajaron (404, 521, 503, sin respuesta);
#   (2) las notas que bajaron SIN cuerpo y no por la regla de pago (RCN Radio redirige a su portada; Teleantioquia);
#   (3) el par de marco_ampliado_2026-12-11 cuya captura del archivo traía 8 palabras.
# Las de pago (El Tiempo, El País, El Pilón, Semana) NO se tocan: regla del proyecto, solo titular y entradilla.
# Red solo con herramientas/prensa_web.py, tarea marco_ampliado_2026-12-11b (tope de la tarea: 600; aquí hasta 260).
# Orden por dirección: si falló por el servidor (521, 503, 0) se reintenta una vez en vivo; si no, o si sigue fallando,
# se busca en el archivo de Internet (CDX exacto, con y sin barra final) y se prueban hasta tres capturas, de la más
# antigua a la más reciente, hasta que una traiga cuerpo (50 palabras o más).
# Salida: f02a_recuperadas_LOCAL.csv (direcciones: no compartir). Imprime solo conteos.
import pathlib
import sys
from urllib.parse import urlsplit

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
CR = MN / "articulo_2026-12" / "fuentes_externas" / "cruce"
sys.path.insert(0, str(CR / "marco_ampliado_2026-12-11"))
import ma_comun as M                                   # noqa: E402
from prensa_web import Raspador, TopeAlcanzado         # noqa: E402

TAREA, TOPE = "marco_ampliado_2026-12-11b", 260
LM = CR / "lectura_mediacloud_2026-12-11"
MA = CR / "marco_ampliado_2026-12-11"

BAJ_PREV = pd.read_csv(LM / "e2_bajadas_LOCAL.csv", dtype=str, keep_default_na=False)
BAJ_PREV = BAJ_PREV[(BAJ_PREV.ya_codificado == "0")]
nb = BAJ_PREV[BAJ_PREV.http != "200"].rename(columns={"id_caso": "id_victima"})
nb = nb.assign(origen="no_bajada_" + nb.http)
COD_PREV = pd.read_csv(LM / "e5_codigos_finales.csv", dtype=str, keep_default_na=False)
mapa = pd.read_csv(LM / "e4_mapa_LOCAL.csv", dtype=str, keep_default_na=False)[["id_nota", "url"]].drop_duplicates("id_nota")
sc = COD_PREV[(COD_PREV.palabras_cuerpo.astype(int) == 0) & (COD_PREV.texto_fuente != "solo_titular")].merge(mapa, on="id_nota")
sc = sc.assign(origen="sin_cuerpo")
D6 = pd.read_csv(MA / "propuesta_pares_LOCAL.csv", dtype=str, keep_default_na=False)
av = D6[(D6.via_archivo == "1") & (pd.to_numeric(D6.palabras_cuerpo, errors="coerce") < 50)].copy()
av = av.assign(origen="archivo_casi_vacio", periodo=["nucleo" if a in ("2024", "2025") else "2022_2023" for a in av.anio],
               fuente="gdelt", codigo_celda="")
cols = ["id_victima", "medio", "regla", "grupo", "periodo", "fuente", "codigo_celda", "url", "origen"]
T = pd.concat([nb[cols], sc[cols], av[cols]], ignore_index=True)
# la dirección original de una captura del archivo
T["url"] = T.url.str.replace(r"^https?://web\.archive\.org/web/\d+(id_)?/", "", regex=True)
print("pares por recuperar:", len(T), "| direcciones:", T.url.nunique(), "|", T.origen.value_counts().to_dict())
print("núcleo:", int((T.periodo == "nucleo").sum()), "pares de", T[T.periodo == "nucleo"].id_victima.nunique(), "víctimas")

r = Raspador(raiz=str(M.MN / "02_datos"), tarea=TAREA, tope=TOPE)
res = {}


def palabras(html, url, medio):
    n = M.nota_de_html(url, medio, html=html, url_final=url)
    return (n["palabras_cuerpo"], n["solo_titular"]) if n else (0, 0)


for u, g in T.groupby("url", sort=False):
    medio, origen = g.medio.iloc[0], g.origen.iloc[0]
    out = {"via": "", "url_leida": "", "http": "", "palabras_cuerpo": 0, "solo_titular": 0, "capturas": 0}
    try:
        if origen in ("no_bajada_521", "no_bajada_503", "no_bajada_0"):
            d = r.bajar(u)
            if d["http"] == 200:
                pc, st = palabras(d["html"], d.get("url_final") or u, medio)
                out.update(via="vivo", url_leida=u, http="200", palabras_cuerpo=pc, solo_titular=st)
            else:
                out["http"] = str(d["http"])
        if out["via"] == "" or (out["palabras_cuerpo"] < 50 and not out["solo_titular"]):
            sp = urlsplit(u)
            base = sp.netloc + sp.path
            caps = r.wayback_cdx(base, tipo="exact", filtros=("statuscode:200",))
            if not caps:
                caps = r.wayback_cdx(base[:-1] if base.endswith("/") else base + "/", tipo="exact", filtros=("statuscode:200",))
            out["capturas"] = len(caps)
            for c in sorted(caps, key=lambda z: z["timestamp"])[:3]:
                d = r.wayback_pagina(c["timestamp"], c["original"])
                if d["http"] != 200:
                    continue
                pc, st = palabras(d["html"], c["original"], medio)
                if pc > out["palabras_cuerpo"] or out["via"] == "":
                    out.update(via="archivo", url_leida=f"https://web.archive.org/web/{c['timestamp']}id_/{c['original']}",
                               http="200", palabras_cuerpo=pc, solo_titular=st)
                if pc >= 50 or st:
                    break
    except TopeAlcanzado:
        out["via"] = "tope"
    res[u] = out
    print(f"   {len(res)} direcciones | peticiones de red de la tarea: {r.n}", flush=True)

for k in ("via", "url_leida", "http", "palabras_cuerpo", "solo_titular", "capturas"):
    T[k] = [res[u][k] for u in T.url]
T.to_csv(AQUI / "f02a_recuperadas_LOCAL.csv", index=False)
U = T.drop_duplicates("url")
print("peticiones de red de la tarea:", r.n)
print("por origen y vía:", pd.crosstab(U.origen, U.via).to_dict())
print("con cuerpo (50 o más palabras):", int((U.palabras_cuerpo.astype(int) >= 50).sum()), "de", len(U), "direcciones")
print("núcleo con cuerpo:", int(((T.periodo == "nucleo") & (T.palabras_cuerpo.astype(int) >= 50)).sum()), "pares")
