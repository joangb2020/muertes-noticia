# m12b_otra_fuente.py: ¿hay una serie de masacres de otra fuente pública en HTML? Mira solo la portada de la Oficina de
# la ONU para los Derechos Humanos en Colombia (hchr.org.co) con la librería del proyecto (tarea masacres_canon_2026-12-11)
# y lista los enlaces cuyo texto o dirección dice «masacre». No sigue enlaces a archivos (PDF) ni usa buscadores.
# Imprime solo conteos y los enlaces de la misma institución (no son datos de víctimas).
import sys, pathlib, re
MN = pathlib.Path("<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "herramientas"))
from prensa_web import Raspador
from bs4 import BeautifulSoup
r = Raspador(raiz=str(MN / "02_datos"), tarea="masacres_canon_2026-12-11", tope=900)
for url in ["https://www.hchr.org.co/"]:
    d = r.bajar(url)
    print(url, "http", d["http"])
    if d["http"] != 200: continue
    s = BeautifulSoup(d["html"], "lxml")
    ls = [(a.get_text(" ", strip=True)[:90], a.get("href", "")) for a in s.find_all("a")]
    m = [x for x in ls if re.search(r"masacr", (x[0] + x[1]).lower())]
    print("enlaces:", len(ls), "| con «masacre»:", len(m))
    for x in m[:20]: print("  ", x)
print("peticiones de la tarea:", r.n)
