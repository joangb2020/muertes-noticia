# n01b_cobertura.py <anio> [<anio> ...]: cobertura del archivo de cada medio por dia, solo con los mapas (no necesita victimas).
# Usa las mismas reglas que los tres estados (instrumento.cobertura_medio, de a03_estados_2024.py) y, en 2026, corta en la
# fecha del ultimo mapa (dia de la descarga, mapa parcial). Salidas en intermedios/medios_nacionales/:
#   cobertura_<anio>.csv: medio, dia, url_mapa (URL con esa fecha en el mapa), http_mapa_diario y url_mapa_diario (medios
#     diarios: respuesta y URL del mapa pedido para ese dia), hueco_volumen, cubierto, fecha_mapa (publicacion o ultima modificacion);
#   cobertura_medios_<anio>.csv: resumen por medio (formato de cobertura_medios_2024.csv sin las columnas de celdas).
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_nac import MAPAS, INTER, PERIODOS, HOY
from n02_emparejar import leer_mapas, cobertura

for anio in [int(a) for a in sys.argv[1:]]:
    ini, fin = PERIODOS[anio]
    mapas, dias = leer_mapas(MAPAS / str(anio))
    DIAS = pd.date_range(str(ini), str(fin))
    cubre, tm, largo = cobertura(mapas, dias, DIAS, HOY if fin >= HOY else None)
    largo.to_csv(INTER / f"cobertura_{anio}.csv", index=False)
    tm.to_csv(INTER / f"cobertura_medios_{anio}.csv", index=False)
    print(anio); print(tm.to_string())
