# n01c_infobae_2025.py [sondeo|completar]: el "hueco" de Infobae de agosto a diciembre de 2025.
# El piloto (pruebas_v6/noticia/ronda2/datos/sitemaps/infobae_dias.csv) termina el 14-ago-2025 con todos los dias en 200 y
# su LEEME dice que la descarga "se detuvo por tiempo": no esta probado que Infobae no tenga archivo esos meses.
#   sondeo: pide 5 dias repartidos entre el 15-ago y el 28-dic de 2025 (tarea nac_sondeo_infobae2025).
#   completar: pide los 136 dias del 15-ago al 28-dic de 2025 (tarea nac_mapas2025_infobae) y escribe
#     crudos/mapas/2025/infobae_hueco.csv y infobae_hueco_dias.csv (mismo formato que los demas mapas diarios).
#     Del 29-dic-2025 en adelante ya estan en el mapa de 2026 (misma URL, misma cache).
import sys, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_nac import MAPAS, raspador, parse_urlset, dias
from n01_mapas import url_diaria, texto, escribir

modo = sys.argv[1]
if modo == "sondeo":
    r = raspador("nac_sondeo_infobae2025", tope=10)
    for d in [dt.date(2025, 8, 20), dt.date(2025, 9, 15), dt.date(2025, 10, 15), dt.date(2025, 11, 15), dt.date(2025, 12, 15)]:
        res = r.bajar(url_diaria("infobae", d))
        f = [x for x in parse_urlset(texto(res)) if "/colombia/" in x["url"]] if res["http"] == 200 else []
        print(d, res["http"], "URL de /colombia/:", len(f), flush=True)
else:
    r = raspador("nac_mapas2025_infobae", tope=160)
    filas, dl = [], []
    for d in dias(dt.date(2025, 8, 15), dt.date(2025, 12, 28)):
        res = r.bajar(url_diaria("infobae", d))
        f = [x for x in parse_urlset(texto(res)) if "/colombia/" in x["url"]] if res["http"] == 200 else []
        for x in f: x["pieza"] = str(d)
        filas += f; dl.append((str(d), res["http"], len(f)))
    escribir(2025, "infobae_hueco", filas, dias_log=dl)
    print("infobae 2025 hueco filas", len(filas), "dias", len(dl), "con 200 y URL", sum(1 for x in dl if x[1] == 200 and x[2] > 0),
          "peticiones", r.n, flush=True)
