# g01_web.py: inventario de fuentes de presencia armada en paginas HTML publicas (sin descargar archivos).
# Uso: python -I -X utf8 g01_web.py indice <url>        -> lista los mapas de un indice de mapas del sitio
#      python -I -X utf8 g01_web.py mapa <url> <regex>   -> URLs de un mapa que casan con la expresion
#      python -I -X utf8 g01_web.py pagina <url>         -> titulo, fecha, enlaces a archivos y tablas de una pagina HTML
# Toda peticion pasa por herramientas/prensa_web.py (robots.txt, ritmo, tope 80, bitacora). No sigue enlaces a archivos:
# solo los anota. Escribe una fila por consulta en web_inventario.csv (direcciones de fuentes institucionales, sin texto).
import os, sys, re, csv, datetime as dt
MN = r"<raiz_de_trabajo>"
sys.path.insert(0, os.path.join(MN, "herramientas"))
from prensa_web import Raspador, mapa_urls, extraer

AQUI = os.path.dirname(os.path.abspath(__file__))
R = Raspador(raiz=os.path.join(MN, "02_datos"), tarea="grupos_armados_piloto_2026-12-11", tope=80)
ARCH = re.compile(r"\.(pdf|xlsx?|csv|zip|rar|docx?|pptx?|ods|kmz|shp|geojson)(\?|$)", re.I)


def anotar(tipo, url, http, nota):
    f = os.path.join(AQUI, "web_inventario.csv")
    nuevo = not os.path.exists(f)
    with open(f, "a", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        if nuevo:
            w.writerow(["t", "tipo", "url", "http", "nota"])
        w.writerow([dt.datetime.now().isoformat(timespec="seconds"), tipo, url, http, nota])


def main():
    modo, url = sys.argv[1], sys.argv[2]
    if ARCH.search(url):
        print("es un archivo: no se descarga"); anotar("archivo_no_bajado", url, "", "anotado"); return
    d = R.bajar(url)
    print("http", d["http"], "cache" if d.get("desde_cache") else "red", "| peticiones de la tarea:", R.n)
    if d["http"] != 200:
        anotar(modo, url, d["http"], "sin acceso"); return
    if "html" not in d and "b64" in d:          # entrada de cache guardada por otro proceso en modo binario
        import base64
        d["html"] = base64.b64decode(d["b64"]).decode("utf-8", "ignore")
    if modo in ("indice", "mapa"):
        tipo, filas = mapa_urls(d["html"])
        rx = re.compile(sys.argv[3], re.I) if len(sys.argv) > 3 else None
        sel = [f for f in filas if (rx is None or rx.search(f[0] + " " + f[2]))]
        for f in sel:
            print(f[1][:10], f[0])
        print(tipo, len(filas), "entradas;", len(sel), "seleccionadas")
        anotar(modo, url, 200, f"{tipo}: {len(filas)} entradas, {len(sel)} casan")
    else:
        m = extraer(d["html"], d["url_final"])
        from bs4 import BeautifulSoup
        s = BeautifulSoup(d["html"], "lxml")
        enl = sorted({a["href"] for a in s.find_all("a", href=True) if ARCH.search(a["href"])})
        tablas = s.find_all("table")
        filas_t = sum(len(t.find_all("tr")) for t in tablas)
        ifr = [i.get("src", "") for i in s.find_all("iframe")]
        print("titulo:", m.get("titulo")); print("fecha:", m.get("fecha_original"), "| palabras:", m.get("palabras"))
        print("tablas HTML:", len(tablas), "filas:", filas_t); print("iframes:", ifr)
        print("enlaces a archivos:"); [print("  ", e) for e in enl]
        if len(sys.argv) > 3:   # buscar terminos en el texto
            t = m.get("texto", "")
            for term in sys.argv[3].split("|"):
                print("  '%s':" % term, len(re.findall(term, t, re.I)))
        anotar("pagina", url, 200, f"tablas {len(tablas)} filas {filas_t}; archivos enlazados {len(enl)}; iframes {len(ifr)}")
        for e in enl:
            anotar("archivo_no_bajado", e, "", "enlazado desde " + url)


if __name__ == "__main__":
    main()
