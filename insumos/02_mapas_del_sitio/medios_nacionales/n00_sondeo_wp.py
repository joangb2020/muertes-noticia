# n00_sondeo_wp.py: sondeo de los mapas de los tres medios WordPress (Colombia Informa, Verdad Abierta, Las2orillas).
# La v9 los listo con /wp-json/wp/v2/posts, ruta que la libreria prensa_web veta. Aqui se busca el indice de mapas
# (Yoast o el nucleo de WordPress) y el archivo mensual por feed. Tarea nac_sondeo_wp, tope 40 peticiones.
import sys, re
from comun_nac import raspador
from prensa_web import mapa_urls

r = raspador("nac_sondeo_wp", tope=40)
for host in ["www.colombiainforma.info", "verdadabierta.com", "www.las2orillas.co"]:
    for ruta in ["/sitemap_index.xml", "/wp-sitemap.xml", "/sitemap.xml"]:
        d = r.bajar(f"https://{host}{ruta}")
        tipo, filas = mapa_urls(d["html"]) if d["http"] == 200 else ("", [])
        print(host, ruta, d["http"], d["url_final"], tipo, len(filas), flush=True)
        for f in filas[:60]:
            print("   ", f)
        if d["http"] == 200 and filas:
            break
