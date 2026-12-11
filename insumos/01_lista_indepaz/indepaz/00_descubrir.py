# 00_descubrir.py: baja el indice de mapas del sitio de Indepaz y sus mapas de entradas y paginas, y lista las URL
# candidatas a ser listados anuales de lideres o firmantes asesinados (2016 a 2026).
# Salidas: crudos/indepaz/descubrimiento/*.xml (byte a byte), crudos/indepaz/descubrimiento/candidatas.csv, MANIFIESTO.csv
import re, csv, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_indepaz import raspador, guardar_crudo, escribir_manifiesto, CRUDOS
from prensa_web import mapa_urls

r = raspador()
man = []
d, _ = guardar_crudo(r, "https://indepaz.org.co/sitemap_index.xml", "descubrimiento/sitemap_index.xml", "indice de mapas del sitio", man)
tipo, mapas = mapa_urls(d["html"].decode("utf-8", "replace"))
print("mapas en el indice:", len(mapas))
for loc, lastmod, _ in mapas:
    print("  ", loc, lastmod)
urls = []
for loc, lastmod, _ in mapas:
    nombre = loc.rstrip("/").split("/")[-1]
    if not re.match(r"(post|page)-sitemap\d*\.xml$", nombre):
        continue
    d, _ = guardar_crudo(r, loc, f"descubrimiento/{nombre}", f"mapa del sitio {nombre}", man)
    if d["http"] != 200:
        print("fallo", loc, d["http"]); continue
    _, filas = mapa_urls(d["html"].decode("utf-8", "replace"))
    urls += [(u, lm, nombre) for u, lm, _ in filas]
print("URL en mapas:", len(urls))
PAT = re.compile(r"lider|firmante|excombatient|asesinad|listado|defensor|paz-?para-?liderar|todos-los-nombres|masacre|informe-especial", re.I)
cand = [x for x in urls if PAT.search(x[0])]
with open(CRUDOS / "descubrimiento" / "candidatas.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["url", "lastmod", "mapa"]); w.writerows(sorted(cand))
with open(CRUDOS / "descubrimiento" / "todas_urls.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["url", "lastmod", "mapa"]); w.writerows(sorted(urls))
escribir_manifiesto(man)
print("candidatas:", len(cand), "peticiones de red en la tarea:", r.n)
