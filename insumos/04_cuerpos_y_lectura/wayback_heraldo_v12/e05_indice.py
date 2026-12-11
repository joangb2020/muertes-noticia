# e05_indice.py: consultas al índice del archivo de Internet (CDX) por sección de El Heraldo y rango de primera captura.
# Solo web.archive.org, por la librería (Raspador, tarea wayback_heraldo_v12, tope 210 en total). La consulta lleva solo sitio,
# sección y fechas. Primero recorre lo que ya está en la caché (incluidas las páginas del piloto) y sigue desde la clave de
# continuación. Por página: como mucho un reintento de la librería (no se insiste por fuera); ante 504 una vez con la mitad de
# filas; tras una página nueva, 10 s de cortesía. Si una página falla, la consulta queda incompleta y se registra.
# Registro: intermedios/wayback_heraldo_v12/consultas_e2.csv. Imprime solo conteos.
# Uso: python -I e05_indice.py <etiqueta> <prefijo> <desde> <hasta> [max_paginas_nuevas] [cupo_total]
import sys, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from e2_comun import *
from prensa_web import TopeAlcanzado

REG = SAL / "consultas_e2.csv"


def consulta(r, etiqueta, prefijo, desde, hasta, max_nuevas=20, cupo=TOPE, limite=1000):
    filas, clave, pags, nuevas, n0, http, completa = [], None, 0, 0, r.n, None, False
    while True:
        d, lim = None, limite
        for l in (limite, limite // 2):                           # página ya en la caché (con limite o con la mitad)
            d = leer_cache(url_cdx(prefijo, desde, hasta, l, clave))
            if d is not None: lim = l; break
        if d is None:
            if nuevas >= max_nuevas: http = "max_paginas"; break
            if r.n >= cupo - 1: http = "cupo"; break
            try:
                r.tope = min(cupo, r.n + 2)                       # como mucho un reintento
                d = r.bajar(url_cdx(prefijo, desde, hasta, lim, clave))
                if d["http"] in (504, 0) and r.n < cupo - 1:
                    lim = limite // 2; r.tope = min(cupo, r.n + 2)
                    d = r.bajar(url_cdx(prefijo, desde, hasta, lim, clave))
            except TopeAlcanzado:
                http = "503 sin insistir" if r.n < cupo else "tope"; break
            finally:
                r.tope = TOPE
            nuevas += 1
            if d["http"] != 200: http = d["http"]; break
            time.sleep(10)
        http = 200
        pags += 1
        f, clave = filas_cdx(d.get("html"))
        filas += f
        if not clave: completa = True; break
    nuevo = not REG.exists()
    with open(REG, "a", encoding="utf-8", newline="") as fh:
        if nuevo: fh.write("etiqueta,prefijo,desde,hasta,filas,paginas,paginas_nuevas,peticiones,http_ultimo,completa,usadas_tras,hora\n")
        fh.write(f"{etiqueta},{prefijo},{desde},{hasta},{len(filas)},{pags},{nuevas},{r.n - n0},{http},{int(completa)},{r.n},{time.strftime('%H:%M:%S')}\n")
    print(f"[{etiqueta}] filas {len(filas)} páginas {pags} (nuevas {nuevas}) peticiones {r.n - n0} http {http} completa {int(completa)} | usadas {r.n}/{TOPE}", flush=True)
    return completa


if __name__ == "__main__":
    a = sys.argv[1:]
    r = raspador()
    print("usadas al empezar:", r.n, flush=True)
    consulta(r, a[0], a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 20, int(a[5]) if len(a) > 5 else TOPE)
