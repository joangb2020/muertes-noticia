# a4_descargar_nucleo.py: descarga de las candidatas del núcleo completo (tarea 3) de UN medio, con la librería canónica
# (herramientas\prensa_web.py). Copia de dirigida_v12\d4_descargar.py con la lista y los topes de esta ampliación.
# Todo pasa por Raspador: robots.txt por URL, agente de usuario genérico, pausa mínima de 3,5 s por sitio con candado, bitácora en
# 02_datos\bitacoras\nucleo_v12_<medio>.csv y caché en 02_datos\cache_web\. Solo URL de la lista (intermedios\ampliada_v12\
# nucleo_lista_descarga.csv, columna seleccion = 1): candidatas ya identificadas. Sin buscadores, sin Wayback, sin saltar muros de pago.
# Topes: el del medio (nucleo_topes.json, suman 1 000 con robots.txt y margen de reintentos) y el total de la tarea (1 000
# peticiones de red sumando todas las bitácoras nucleo_v12_*.csv). Al llegar a cualquiera de los dos, para y lo dice.
# Para también si el sitio responde ocho veces seguidas con un código que no es 200 ni 404 (bloqueo de hecho): no se insiste.
# Un proceso por medio; nunca dos sobre el mismo sitio. Reanudable: lo que ya está en la caché no se vuelve a pedir.
# Salida: intermedios\ampliada_v12\descargas_nucleo_<medio>.csv (id_nota, http, bytes, desde_cache, hora; sin URL ni texto).
# Uso: python -I a4_descargar_nucleo.py topes          (fija la selección y los topes; sin red)
#      python -I a4_descargar_nucleo.py <medio>
import sys, csv, json, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import av_comun as av

TOPE_NUCLEO = 1000
FL = av.AMPLIADA / "nucleo_lista_descarga.csv"
FT = av.AMPLIADA / "nucleo_topes.json"


def host(u):
    import urllib.parse
    return urllib.parse.urlsplit(u).netloc.lower().removeprefix("www.")


def usadas_total():
    n = 0
    for f in (av.DATOS / "bitacoras").glob("nucleo_v12_*.csv"):
        with open(f, encoding="utf-8") as g:
            n += sum(1 for fila in csv.DictReader(g) if fila.get("desde_cache") == "0")
    return n


def topes():
    """Selección en el orden de la lista (grupo, prioridad, pares) hasta llenar el tope con robots.txt y un margen de reintentos."""
    L = pd.read_csv(FL, dtype=str, keep_default_na=False)
    hoy = dt.date.today().isoformat()
    def robots_hoy(h):
        f = av.DATOS / "robots" / f"{h}.txt"
        return f.exists() and f.read_text(encoding="utf-8").startswith(f"# bajado {hoy}")
    L["host"] = [pathlib.PurePosixPath(u.split("/")[2]).name for u in L.url]
    margen = 12
    k = len(L)
    while True:
        S = L.iloc[:k]
        robots = sum(1 for h in S.host.unique() if not robots_hoy(h))
        if k + robots + margen <= TOPE_NUCLEO:
            break
        k -= 1
    L["seleccion"] = (L.index < k).astype(int)
    L.drop(columns=["host"]).to_csv(FL, index=False)
    S = L[L.seleccion == 1]
    n = S.medio.value_counts().to_dict()
    rob = {m: int(not robots_hoy(S[S.medio == m].host.iloc[0])) for m in n}
    extra = {m: 0 for m in n}
    orden = sorted(n, key=lambda m: -n[m])
    for i in range(margen):
        extra[orden[i % len(orden)]] += 1
    T = {m: int(n[m] + rob[m] + extra[m]) for m in n}
    assert sum(T.values()) <= TOPE_NUCLEO
    out = {"tope_total": TOPE_NUCLEO, "notas_en_la_lista": len(L), "seleccionadas": int(k), "quedan_fuera": int(len(L) - k),
           "quedan_fuera_por_medio": L[L.seleccion == 0].medio.value_counts().to_dict(),
           "quedan_fuera_por_grupo": L[L.seleccion == 0].grupo.value_counts().to_dict(),
           "robots_por_pedir": rob, "margen_reintentos": extra, "topes_por_medio": T, "suma_topes": sum(T.values())}
    FT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))


def bajar(medio):
    sys.path.insert(0, str(av.RAIZ / "herramientas"))
    from prensa_web import Raspador, TopeAlcanzado
    T = json.loads(FT.read_text(encoding="utf-8"))["topes_por_medio"]
    L = pd.read_csv(FL, dtype=str, keep_default_na=False)
    L = L[(L.medio == medio) & (L.seleccion == "1")].copy()
    L["o"] = L.orden.astype(int); L = L.sort_values("o")
    r = Raspador(raiz=av.DATOS, tarea=f"nucleo_v12_{medio}", tope=T[medio])
    print(f"{medio}: {len(L)} notas en la lista; tope del medio {T[medio]}; peticiones ya hechas por la tarea {r.n}; total {usadas_total()}", flush=True)
    filas, seguidas, motivo_fin = [], 0, "lista completa"
    for k, x in enumerate(L.itertuples(), start=1):
        if usadas_total() >= TOPE_NUCLEO:
            motivo_fin = "tope total de la tarea"; break
        try:
            d = r.bajar(x.url)
        except TopeAlcanzado:
            motivo_fin = "tope del medio"; break
        filas.append({"id_nota": x.id_nota, "medio": medio, "grupo": x.grupo, "http": d["http"], "bytes": len(d.get("html") or ""),
                      "desde_cache": int(bool(d.get("desde_cache"))), "t": dt.datetime.now().isoformat(timespec="seconds"),
                      "redirige_a_otro_host": int(host(str(d.get("url_final") or x.url)) != host(x.url))})
        seguidas = seguidas + 1 if d["http"] not in (200, 404, 410, -1) else 0
        if seguidas >= 8:
            motivo_fin = f"ocho respuestas seguidas distintas de 200 y 404 (última: {d['http']})"; break
        if k % 25 == 0:
            print(dt.datetime.now().strftime("%H:%M:%S"), medio, "llevo", k, "de", len(L), "; peticiones de la tarea", r.n, flush=True)
    R = pd.DataFrame(filas)
    f = av.AMPLIADA / f"descargas_nucleo_{medio}.csv"
    if f.exists() and len(R):
        R = pd.concat([pd.read_csv(f, dtype=str), R.astype(str)]).drop_duplicates("id_nota", keep="last")
    if len(R):
        R.to_csv(f, index=False)
    print(f"{dt.datetime.now():%H:%M:%S} {medio}: fin ({motivo_fin}); notas pedidas en esta corrida {len(filas)}; peticiones de la tarea {r.n} de {T[medio]}; "
          f"http {pd.Series([x['http'] for x in filas]).value_counts().to_dict() if filas else {}}; total {usadas_total()}", flush=True)


if __name__ == "__main__":
    topes() if sys.argv[1] == "topes" else bajar(sys.argv[1])
