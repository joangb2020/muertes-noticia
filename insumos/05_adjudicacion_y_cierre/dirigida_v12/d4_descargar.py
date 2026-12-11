# d4_descargar.py: descarga de las notas de la lectura dirigida de UN medio, con la librería canónica (herramientas\prensa_web.py).
# Todo pasa por Raspador: robots.txt por URL, agente de usuario genérico, pausa mínima de 3,5 s por sitio con candado, bitácora en
# 02_datos\bitacoras\dirigida_v12_<medio>.csv y caché en 02_datos\cache_web\. Solo URL de la lista (intermedios\dirigida_v12\
# lista_descarga.csv): candidatas ya identificadas. Sin buscadores, sin Wayback, sin saltar muros de pago.
# Topes: el del medio (TOPES, suman 999 con el robots.txt de cada sitio y cuatro reintentos de margen) y el total de la tanda
# (999 peticiones de red sumando todas las bitácoras dirigida_v12_*.csv). Al llegar a cualquiera de los dos, para y lo dice.
# Para también si el sitio responde ocho veces seguidas con un código que no es 200 ni 404 (bloqueo de hecho): no se insiste.
# Un proceso por medio; nunca dos sobre el mismo sitio. Reanudable: lo que ya está en la caché no se vuelve a pedir.
# Salida: intermedios\dirigida_v12\descargas_<medio>.csv (id_nota, http, bytes, desde_cache, hora, motivo; sin URL ni texto).
# Uso: python -I d4_descargar.py <medio>
import sys, csv, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import dv_comun as dv
sys.path.insert(0, str(dv.RAIZ / "herramientas"))
from prensa_web import Raspador, TopeAlcanzado

TOPES = {"blu": 113, "cambio": 10, "caracol": 217, "espectador": 157, "heraldo": 88, "infobae": 289, "las2orillas": 3, "lasilla": 8,
         "vanguardia": 114}
assert sum(TOPES.values()) == dv.TOPE_TOTAL


def host(u):
    import urllib.parse
    return urllib.parse.urlsplit(u).netloc.lower().removeprefix("www.")


def usadas_total():
    n = 0
    for f in (dv.DATOS / "bitacoras").glob("dirigida_v12_*.csv"):
        with open(f, encoding="utf-8") as g:
            n += sum(1 for fila in csv.DictReader(g) if fila.get("desde_cache") == "0")
    return n


if __name__ == "__main__":
    medio = sys.argv[1]
    L = pd.read_csv(dv.DIRIGIDA / "lista_descarga.csv", dtype=str).fillna("")
    L = L[L.medio == medio].copy()
    L["orden"] = (~L.bloques.str.contains("D")).astype(int)            # primero las celdas pendientes que deciden la cota
    L = L.sort_values(["orden", "id_nota"])
    r = Raspador(raiz=dv.DATOS, tarea=f"dirigida_v12_{medio}", tope=TOPES[medio])
    print(f"{medio}: {len(L)} notas en la lista; tope del medio {TOPES[medio]}; peticiones ya hechas por la tarea {r.n}; total de la tanda {usadas_total()}", flush=True)
    filas, seguidas, motivo_fin = [], 0, "lista completa"
    for k, x in enumerate(L.itertuples(), start=1):
        if usadas_total() >= dv.TOPE_TOTAL:
            motivo_fin = "tope total de la tanda"; break
        try:
            d = r.bajar(x.url)
        except TopeAlcanzado:
            motivo_fin = "tope del medio"; break
        filas.append({"id_nota": x.id_nota, "medio": medio, "bloques": x.bloques, "http": d["http"], "bytes": len(d.get("html") or ""),
                      "desde_cache": int(bool(d.get("desde_cache"))), "t": dt.datetime.now().isoformat(timespec="seconds"),
                      "redirige_a_otro_host": int(host(str(d.get("url_final") or x.url)) != host(x.url))})
        seguidas = seguidas + 1 if d["http"] not in (200, 404, 410, -1) else 0
        if seguidas >= 8:
            motivo_fin = f"ocho respuestas seguidas distintas de 200 y 404 (última: {d['http']})"; break
        if k % 25 == 0:
            print(dt.datetime.now().strftime("%H:%M:%S"), medio, "llevo", k, "de", len(L), "; peticiones de la tarea", r.n, flush=True)
    R = pd.DataFrame(filas)
    f = dv.DIRIGIDA / f"descargas_{medio}.csv"
    if f.exists() and len(R):
        R = pd.concat([pd.read_csv(f, dtype=str), R.astype(str)]).drop_duplicates("id_nota", keep="last")
    if len(R):
        R.to_csv(f, index=False)
    print(f"{dt.datetime.now():%H:%M:%S} {medio}: fin ({motivo_fin}); notas pedidas en esta corrida {len(filas)}; peticiones de la tarea {r.n} de {TOPES[medio]}; "
          f"http {pd.Series([x['http'] for x in filas]).value_counts().to_dict() if filas else {}}; total de la tanda {usadas_total()}", flush=True)
