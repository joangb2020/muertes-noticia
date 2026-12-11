# c01_corpus_bajar.py: baja con la libreria del proyecto el HTML de las notas del corpus v10.
#   lote "v9":          las URL leidas en la v9 (caches pruebas_v9\A\cache_notas y ext2024\cache_notas).
#   lote "cand<anio>":  las candidatas a leer del instrumento v10 (intermedios\instrumento_v10\candidatas_a_leer_<anio>.csv).
# Un hilo por sitio (la libreria coordina 3,5 s por sitio entre procesos); una tarea de bitacora por lote y medio
# (corpus_<lote>_<medio>). Tope comun de la tarea: 3 000 peticiones de red (cv_comun.TOPE_TOTAL); si no alcanza, se
# reparte el saldo y se reporta lo que quedo sin bajar.
# Salidas: intermedios\corpus_v10\urls_corpus.csv (lista unificada) y descargas_<lote>.csv (resultado por URL, sin texto).
# Uso: python -I c01_corpus_bajar.py v9 | cand2024 | cand2025 [--simular]
import sys, threading, datetime as dt, hashlib, gzip, json
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import DATOS, CORPUS, INST, TOPE_TOTAL, url_canonica, id_nota, medio_de, v9_cache, peticiones_usadas
from prensa_web import Raspador, TopeAlcanzado

# Nota: una primera version usaba una subclase que sondeaba el candado mas seguido; acaparaba turnos frente a otros procesos.
# Se quito (regla del protocolo, 27-nov 03:13): se usa la libreria tal cual (version 2, turnos en orden de llegada).


def lista_v9():
    filas = []
    for anio, arch, x in v9_cache():
        u = x.get("url")
        filas.append({"url": u, "medio": x.get("medio") or medio_de(u), "origen": f"v9_{anio}", "prioridad": 0})
    return filas


def en_cache(url):
    c = hashlib.sha1(url.encode("utf-8")).hexdigest()
    return (DATOS / "cache_web" / c[:2] / f"{c}.json.gz").exists()


def registrar_urls(L):
    """Agrega las URL a urls_corpus.csv (una fila por id de nota y origen)."""
    L = L.copy(); L["url_canonica"] = L.url.map(url_canonica); L["id_nota"] = L.url.map(id_nota)
    fu = CORPUS / "urls_corpus.csv"
    U = pd.concat([pd.read_csv(fu, dtype=str), L.astype(str)]) if fu.exists() else L.astype(str)
    U = U.drop_duplicates(["id_nota", "origen"]); U.to_csv(fu, index=False)
    return L


def r_tope(lote, medio, tope):
    # el tope de la tarea cuenta tambien lo ya hecho en esa bitacora (reanudacion)
    f = DATOS / "bitacoras" / f"corpus_{lote}_{medio}.csv"
    ya = 0
    if f.exists():
        b = pd.read_csv(f, dtype=str); ya = int((b.desde_cache == "0").sum())
    return ya + tope


def bajar_lista(L, lote, simular=False):
    """L: DataFrame con url, medio, prioridad (y origen). Baja las que no estan en la cache de la libreria, un hilo por sitio,
    sin pasar del saldo de la tarea. Devuelve DataFrame de resultados por URL."""
    L = registrar_urls(L)
    B = L.sort_values(["prioridad"]).drop_duplicates("id_nota")
    B["en_cache"] = B.url.map(en_cache)
    pend = B[~B.en_cache]
    usadas = peticiones_usadas(); saldo = TOPE_TOTAL - usadas
    necesidad = {m: n + 2 for m, n in pend.groupby("medio").size().to_dict().items()}   # + robots.txt y algun reintento
    total = sum(necesidad.values())
    print(f"lote {lote}: {len(B)} URL unicas, {int(B.en_cache.sum())} ya en cache, {len(pend)} por bajar; usadas {usadas}, saldo {saldo}", flush=True)
    if total > saldo:
        f = max(saldo, 0) / total
        necesidad = {m: max(0, int(n * f)) for m, n in necesidad.items()}
        print("AVISO: el saldo no alcanza; se reparte proporcionalmente", necesidad, flush=True)
    if simular or pend.empty:
        return pd.DataFrame()
    res, candado = [], threading.Lock()

    def trabajar(medio, urls, tope):
        r = Raspador(raiz=DATOS, tarea=f"corpus_{lote}_{medio}", tope=r_tope(lote, medio, tope))
        for u in urls:
            try:
                d = r.bajar(u)
                fila = {"url": u, "medio": medio, "http": d["http"], "url_final": d.get("url_final", u), "desde_cache": int(bool(d.get("desde_cache"))),
                        "bytes": len(d.get("html") or ""), "t": dt.datetime.now().isoformat(timespec="seconds"), "motivo": ""}
            except TopeAlcanzado:
                fila = {"url": u, "medio": medio, "http": "", "url_final": "", "desde_cache": 0, "bytes": 0,
                        "t": dt.datetime.now().isoformat(timespec="seconds"), "motivo": "tope"}
            with candado:
                res.append(fila)
                if len(res) % 100 == 0:
                    print(dt.datetime.now().strftime("%H:%M:%S"), "llevo", len(res), flush=True)

    hilos = []
    for m, g in pend.groupby("medio"):
        h = threading.Thread(target=trabajar, args=(m, g.url.tolist(), necesidad.get(m, 0)), daemon=True)
        h.start(); hilos.append(h)
    for h in hilos:
        h.join()
    R = pd.DataFrame(res)
    fd = CORPUS / f"descargas_{lote}.csv"
    if fd.exists():
        R = pd.concat([pd.read_csv(fd, dtype=str), R.astype(str)]).drop_duplicates("url", keep="last")
    R.to_csv(fd, index=False)
    print("peticiones usadas ahora", peticiones_usadas(), flush=True)
    return R


if __name__ == "__main__":
    lote = sys.argv[1] if len(sys.argv) > 1 else "v9"
    if lote == "v9":
        R = bajar_lista(pd.DataFrame(lista_v9()), "v9", simular="--simular" in sys.argv)
        if len(R):
            print(R.groupby(["medio", "http"]).size().unstack(fill_value=0))
