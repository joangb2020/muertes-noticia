# e02_secciones_viejas.py: secciones del sitio viejo de El Heraldo, sin red. Lee de la caché las dos páginas del mapa viejo que bajó
# el piloto y cuenta URL por sección (todas y solo las de forma slug-identificador). Imprime solo conteos por sección.
import sys, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from e2_comun import *
from prensa_web import mapa_urls

URLS = ["https://web.archive.org/web/20240901123345id_/https://www.elheraldo.co/sitemap.xml?page=1",
        "https://web.archive.org/web/20240703053941id_/https://www.elheraldo.co/sitemap.xml?page=629"]
fr = []
for u in URLS:
    d = leer_cache(u)
    if d is None: print("no está en caché"); continue
    tipo, filas = mapa_urls(d["html"])
    fr.append(pd.DataFrame(filas, columns=["loc", "lastmod", "titulo"]))
m = pd.concat(fr)
m["uc"] = m["loc"].map(W.canon)
m["seccion"] = m.uc.str.split("/").str[1]
m["prof"] = m.uc.str.count("/")
m["con_id"] = m.uc.str.contains(RX_ID)
m["f"] = pd.to_datetime(m.lastmod.str[:10], errors="coerce")
print("URL:", len(m), "| profundidad:", m.prof.value_counts().to_dict(), "| con id:", int(m.con_id.sum()))
x = m[(m.prof == 2)]
print("secciones (profundidad 2):", x.seccion.value_counts().head(40).to_dict())
y = x[x.f >= "2023-06-01"]
print("secciones con modificación desde 2023-06:", y.seccion.value_counts().head(40).to_dict())
print("profundidad 3, secciones:", m[m.prof == 3].seccion.value_counts().head(20).to_dict())
