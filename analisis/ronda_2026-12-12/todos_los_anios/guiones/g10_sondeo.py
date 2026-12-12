# G2, paso g10 (parte 2): sondeo de archivo antes de 2022 en los cinco medios del panel largo.
# Una pieza por medio y año (junio; en los mapas diarios, el 15 de junio) para 2018 a 2021, con los mismos patrones de
# dirección del proyecto (n01_mapas.py). Verdad Abierta no tiene mapa fechado: su canal general se pagina hacia atrás en
# g11 (aquí solo se mira cuántas páginas guarda el canal: la página 60).
# Red solo por herramientas/prensa_web.py, tarea g2_sondeo_anteriores, tope 40. Imprime conteos; no guarda direcciones.
import sys, re, pathlib
MN = pathlib.Path(r"<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "herramientas"))
sys.path.insert(0, str(MN / "repositorio_pipeline/insumos/02_mapas_del_sitio/medios_nacionales"))
from prensa_web import Raspador
import comun_nac as CN
import n01_mapas as N1

r = Raspador(raiz=str(MN / "02_datos"), tarea="g2_sondeo_anteriores", tope=40)
filas = []
for anio in (2021, 2020, 2019, 2018):
    pz = [("blu", f"https://www.bluradio.com/sitemap-{anio}06.xml", CN.parse_urlset),
          ("vanguardia", f"https://www.vanguardia.com/arc/outboundfeeds/sitemap/{anio}-06-15/?outputType=xml", CN.parse_urlset),
          ("las2orillas", f"https://www.las2orillas.co/{anio}/06/feed/", N1.parse_feed),
          ("colombiainforma", f"https://www.colombiainforma.info/{anio}/06/feed/", N1.parse_feed)]
    for medio, u, lector in pz:
        d = r.bajar(u)
        f = lector(N1.texto(d)) if d["http"] == 200 else []
        fechas = sorted(x["fecha"] for x in f if x["fecha"])
        filas.append((anio, medio, d["http"], len(f), fechas[0] if fechas else "", fechas[-1] if fechas else ""))
        print(anio, medio, d["http"], len(f), fechas[0] if fechas else "", fechas[-1] if fechas else "", flush=True)
d = r.bajar("https://verdadabierta.com/feed/?paged=60")
f = N1.parse_feed(N1.texto(d)) if d["http"] == 200 else []
fe = sorted(x["fecha"] for x in f if x["fecha"])
print("verdadabierta feed/60", d["http"], len(f), fe[0] if fe else "", fe[-1] if fe else "")
print("peticiones de la tarea:", r.n)
