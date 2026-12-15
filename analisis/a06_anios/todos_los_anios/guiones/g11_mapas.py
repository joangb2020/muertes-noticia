# G2, paso g11 (parte 2): mapas del sitio de los cinco medios del panel largo para un año anterior a 2022.
# Uso: python -I -X utf8 g11_mapas.py <anio> [medio ...]
# Mismos patrones de dirección y mismo lector que la base (repositorio_pipeline/.../medios_nacionales/n01_mapas.py, funciones
# simple y diario, sin cambios), con el periodo del protocolo: del 29 de diciembre del año anterior al 21 de enero del
# siguiente. Solo cambian la carpeta de salida (mapas_LOCAL/<anio>/ de G2, no 02_datos/crudos) y el raspador (tarea
# g2_mapas<anio>_<medio>, con tope propio; la suma de los topes de G2 no pasa de 2 500).
# Red solo por herramientas/prensa_web.py (robots.txt, 3,5 s por sitio, caché y bitácora).
import sys, pathlib, datetime as dt
MN = pathlib.Path(r"<raiz_de_trabajo>")
G2 = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MN / "herramientas"))
sys.path.insert(0, str(MN / "repositorio_pipeline/insumos/02_mapas_del_sitio/medios_nacionales"))
from prensa_web import Raspador, TopeAlcanzado
import n01_mapas as N1

TOPES = {"vanguardia": 400, "blu": 20, "las2orillas": 140, "colombiainforma": 150, "verdadabierta": 40}
anio = int(sys.argv[1]); medios = sys.argv[2:] or list(TOPES)
N1.PERIODOS[anio] = (dt.date(anio - 1, 12, 29), dt.date(anio + 1, 1, 21))
N1.MAPAS = G2 / "mapas_LOCAL"
for medio in medios:
    r = Raspador(raiz=str(MN / "02_datos"), tarea=f"g2_mapas{anio}_{medio}", tope=TOPES[medio])
    try:
        n, k = N1.diario(r, anio, medio) if medio in N1.DIARIOS else N1.simple(r, anio, medio)
        print(medio, anio, "filas", n, "piezas", k, "peticiones de red de la tarea", r.n, flush=True)
    except TopeAlcanzado as e:
        print(medio, anio, "TOPE", e, "peticiones", r.n, flush=True)
