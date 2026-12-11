# a3_mapas.py: mapas diarios caídos de Caracol y El Heraldo (2024 y 2025). Dos pasos:
#   identificar (sin red)  días del periodo de cada año cuyo mapa diario NO quedó con respuesta 200 en la bitácora de días de los mapas
#                          que usa el instrumento (<medio>_dias.csv, última fila de cada día, la misma regla de instrumento.cobertura)
#                          y que cobertura_<anio>.csv tiene como no cubiertos. Escribe intermedios\ampliada_v12\mapas_dias.csv.
#   pedir (con red)        vuelve a pedir al sitio cada mapa, una vez (un reintento si el servidor responde 429 o 503, como hace la
#                          librería), con herramientas\prensa_web.py: robots.txt por URL, agente de usuario genérico, pausa de 3,5 s por sitio,
#                          bitácoras ampliada_v12_<medio>.csv, caché en cache_web. La URL es la misma de la descarga original
#                          (a01_bajar_mapas_2024.py y 02_bajar_medios.py). Las filas se leen con la misma función de la descarga
#                          original (copia en instrumento._parse_urlset_v9): URL, fecha y titular.
#                          Si un mapa vuelve a fallar queda como está. Sin Wayback ni otra fuente.
# Tope: 80 peticiones de red sumando todas las bitácoras ampliada_v12_*.csv; cada mapa reserva dos (la petición y un reintento).
# Salidas: mapas_dias.csv (medio, día, años cuyo periodo lo incluye, código anterior, http de hoy, URL del mapa en el día, hora) y
#          mapas_recuperados_LOCAL.csv (medio, dia_pedido, url, fecha, titulo) [LOCAL: trae URL y titulares; no se redistribuye].
# Uso: python -I a3_mapas.py identificar | pedir
import sys, csv, pathlib, functools, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import av_comun as av
sys.path.insert(0, str(av.IV))
import datos as D, instrumento as I

F_DIAS = av.AMPLIADA / "mapas_dias.csv"
F_FILAS = av.AMPLIADA / "mapas_recuperados_LOCAL.csv"


def url_mapa(medio, dia):
    if medio == "caracol":
        return f"https://caracol.com.co/arc/outboundfeeds/news-sitemap/{dia}/?outputType=xml"
    return f"https://www.elheraldo.co/arc/outboundfeeds/sitemap/{dia}/?outputType=xml"


def identificar():
    filas = {}
    for anio in (2024, 2025):
        ini, fin = D.PERIODO[anio]
        cob = pd.read_csv(D.SAL / f"cobertura_{anio}.csv", dtype=str)
        for medio in av.MEDIOS_MAPA:
            dd = D.dias(anio, medio, nuevos=True)
            u = dd.drop_duplicates("dia", keep="last")
            u = u[(u.dia >= ini) & (u.dia <= fin)]
            malos = u[u.code.astype(str) != "200"]
            c = cob[cob.medio == medio].set_index("dia")
            for r in malos.itertuples():
                assert c.cubierto[r.dia] == "0", "día fallido que la cobertura da por cubierto"
                f = filas.setdefault((medio, r.dia), {"medio": medio, "dia": r.dia, "anios": [], "codigo_anterior": [], "intentos_anteriores": 0,
                                                      "url_mapa_antes": [], "hueco_volumen_antes": []})
                f["anios"].append(str(anio)); f["codigo_anterior"].append(str(r.code))
                f["intentos_anteriores"] += int((dd.dia == r.dia).sum())
                f["url_mapa_antes"].append(c.url_mapa[r.dia]); f["hueco_volumen_antes"].append(c.hueco_volumen[r.dia])
            vac = u[(u.code.astype(str) == "200") & (u.n == 0)]
            print(anio, medio, "días del periodo", len(u), "| con respuesta distinta de 200:", len(malos), malos.code.astype(str).value_counts().to_dict(),
                  "| con 200 y sin filas (no se piden: el sitio respondió):", len(vac), flush=True)
    out = pd.DataFrame([{**f, **{k: ";".join(f[k]) for k in ("anios", "codigo_anterior", "url_mapa_antes", "hueco_volumen_antes")}} for f in filas.values()])
    out = out.sort_values(["medio", "dia"]).assign(http_hoy="", n_hoy="", desde_cache="", hora="")
    out.to_csv(F_DIAS, index=False)
    print("mapas por pedir:", len(out), out.medio.value_counts().to_dict(), "| días en los dos años:", int(out.anios.str.contains(";").sum()))


def pedir():
    sys.path.insert(0, str(av.RAIZ / "herramientas"))
    from prensa_web import Raspador, TopeAlcanzado
    T = pd.read_csv(F_DIAS, dtype=str, keep_default_na=False)
    viejas = pd.read_csv(F_FILAS, dtype=str, keep_default_na=False) if F_FILAS.exists() else pd.DataFrame(columns=["medio", "dia_pedido", "url", "fecha", "titulo"])
    nuevas = []
    for medio in av.MEDIOS_MAPA:
        r = Raspador(raiz=av.DATOS, tarea=f"ampliada_v12_{medio}", tope=av.TOPE_TOTAL)
        r._pedir = functools.partial(r._pedir, reintentos=1)          # un solo reintento ante 429 o 503 (cada intento cuenta)
        for i in T.index[(T.medio == medio) & (T.http_hoy != "200")]:
            if T.at[i, "http_hoy"] != "":
                continue                                                 # ya se pidió hoy y volvió a fallar: no se insiste
            if av.usadas_total() + 2 > av.TOPE_TOTAL:
                print("tope total: no se pide", medio, T.at[i, "dia"], flush=True); continue
            try:
                d = r.bajar(url_mapa(medio, T.at[i, "dia"]))
            except TopeAlcanzado:
                print("tope de la tarea", flush=True); break
            f = I._parse_urlset_v9(d.get("html") or "") if d["http"] == 200 else []
            T.at[i, "http_hoy"] = str(d["http"]); T.at[i, "n_hoy"] = str(len(f)); T.at[i, "desde_cache"] = str(int(bool(d.get("desde_cache"))))
            T.at[i, "hora"] = dt.datetime.now().isoformat(timespec="seconds")
            nuevas += [{"medio": medio, "dia_pedido": T.at[i, "dia"], **x} for x in f]
            T.to_csv(F_DIAS, index=False)
            print(dt.datetime.now().strftime("%H:%M:%S"), medio, T.at[i, "dia"], "http", d["http"], "filas", len(f), "peticiones de la ampliación", av.usadas_total(), flush=True)
    N = pd.concat([viejas, pd.DataFrame(nuevas)], ignore_index=True).drop_duplicates(["medio", "dia_pedido", "url"], keep="last")
    N.to_csv(F_FILAS, index=False)
    print("respondieron con filas:", int(((T.http_hoy == "200") & (T.n_hoy.replace("", "0").astype(int) > 0)).sum()), "de", len(T),
          "| http:", T.http_hoy.value_counts().to_dict(), "| filas nuevas:", len(N), "| peticiones de la ampliación:", av.usadas_total(), "de", av.TOPE_TOTAL)


if __name__ == "__main__":
    {"identificar": identificar, "pedir": pedir}[sys.argv[1]]()
