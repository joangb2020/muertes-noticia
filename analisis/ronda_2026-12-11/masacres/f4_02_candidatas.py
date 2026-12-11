# f4_02_candidatas.py: candidatas nota por masacre en los once medios del marco, 2024 y 2025. Sin red.
# Reusa el instrumento v10 (normalización, formas y trampas de municipio, control de departamento, léxico de muerte, fecha
# resuelta en hora de Bogotá, márgenes por fiabilidad de la fecha, cobertura del archivo por medio y día) con anclas de masacre:
#   P1  municipio de la masacre + marca de hecho colectivo (masacre, triple homicidio, número de víctimas de 3 o más)
#   P2  municipio de la masacre + palabra de muerte o violencia, sin marca colectiva
#   D   marca de hecho colectivo + departamento (o subregión) de la masacre, sin ningún municipio nombrado
#   S   «masacre» sin ningún lugar nombrado (titulares genéricos)
# Ventana [t-3, t+21] sobre la fecha resuelta; con fecha no fiable se agregan los márgenes del instrumento (fecha_confiable_<año>).
# Cierta/ambigua: como la regla P de la base (otro departamento nombrado u homónimo sin departamento = ambigua).
# P2 en una celda con más de 5 candidatas (ciudades grandes) se marca saturada y no va a lectura (como TOPE_SIN_ROL).
# Escribe: candidatas_LOCAL.csv (pares nota por masacre, con URL y titular: no sale de esta carpeta),
#          cobertura_celdas.csv (masacre, medio, ventana observada), notas_a_leer_LOCAL.csv (una fila por URL).
import sys, pathlib, re, hashlib, collections, time
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10"))
import instrumento as I, datos as D, correr as C

ONCE = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
TOPE_P2 = 5
RX_COLECTIVO = re.compile(r"\b(masacre\w*|triple\w* homicidio\w*|triple\w* asesinato\w*|triple crimen|multiple\w* homicidio\w*|"
                          r"cuadruple\w*|quintuple\w*)\b")


def colectivo(tx):
    return bool(RX_COLECTIVO.search(tx)) or I.numero_victimas(tx) >= 3


EXT = MN / "02_datos/intermedios/corpus_v10/extraccion_LOCAL"


def id_nota(url):
    return hashlib.sha1(I.url_canonica(url).encode("utf-8")).hexdigest()


def en_cache(url):
    i = id_nota(url)
    if (EXT / i[:2] / f"{i}.json.gz").exists(): return "extraccion"
    k = hashlib.sha1(url.encode("utf-8")).hexdigest()
    if (MN / "02_datos/cache_web" / k[:2] / f"{k}.json.gz").exists(): return "cache_web"
    return ""


t0 = time.time()
P = pd.read_csv(AQUI / "masacres_piloto_LOCAL.csv", parse_dates=["fecha"])
pag = D.paginas_leidas()
print("páginas leídas con fecha:", len(pag), f"({time.time() - t0:.0f} s)", flush=True)
cand, cobc = [], []
for anio in (2024, 2025):
    Pa = P[P.anio == anio].reset_index(drop=True)
    casos = pd.DataFrame({"id_caso": Pa.id_masacre, "nombre": "", "municipio": Pa.mun_n, "departamento": Pa.dep_n, "fecha": Pa.fecha})
    prep = I.preparar_casos(casos, "v10")
    fc = prep.fechas_c
    fiab = pd.read_csv(MN / f"02_datos/intermedios/instrumento_v10/fecha_confiable_{anio}.csv").set_index("medio")
    cob = pd.read_csv(MN / f"02_datos/intermedios/instrumento_v10/cobertura_{anio}.csv", parse_dates=["dia"])
    ini, fin = D.PERIODO[anio]
    for medio in ONCE:
        okd = cob[cob.medio == medio].set_index("dia").cubierto.astype(bool)
        for i, c in enumerate(prep.CL):
            cobc.append({"id_masacre": Pa.id_masacre[i], "anio": anio, "medio": medio, "obs": int(I.ventana_cubierta(okd, c.fecha))})
        m = C.notas_resueltas(anio, medio, pag)
        if m is None:
            print(anio, medio, "sin mapa"); continue
        m["fecha_dt"] = pd.to_datetime(m.fecha, errors="coerce")
        m = m[(m.fecha_dt >= ini) & (m.fecha_dt <= fin)]
        notas = I.preparar_notas(m[["url", "fecha", "titulo", "fuente_fecha"]], "v10", filtro_violencia=True)
        ma, md = int(fiab.loc[medio, "margen_antes"]), int(fiab.loc[medio, "margen_despues"])
        n0 = len(cand)
        for r in notas.itertuples():
            pg = r.fuente_fecha == "pagina_datePublished"
            a_, d_ = (0, 0) if pg else (ma, md)
            d = np.datetime64(r.fecha.date(), "D")
            # masacre k es candidata si t-3-a_ <= d <= t+21+d_  <=>  d-21-d_ <= t <= d+3+a_
            ks = np.flatnonzero((fc >= d - I.VENT[1] - d_) & (fc <= d - I.VENT[0] + a_))
            if len(ks) == 0: continue
            tx = r.tx
            col = colectivo(tx)
            deps = I.deps_en(tx); muns = I.municipios_en(tx)
            masa = bool(I.RX_MASACRE.search(tx))
            for k in ks:
                c = prep.CL[k]
                dem = int((r.fecha - c.fecha).days)
                fuera = not (I.VENT[0] <= dem <= I.VENT[1])
                regla, mot = "", ""
                if I.municipio_en(tx, c):
                    g, mot = I.lugar_v10(tx, c, deps)
                    regla = "P1" if col else "P2"
                elif col and (c.dep_n in deps or any(f" {s} " in tx for s in c.subreg)):
                    otros = {x for x in muns if x not in c.formas and x not in deps}
                    if not otros: regla, mot = "D", "sin_municipio"
                elif masa and not deps and not muns:
                    regla, mot = "S", "sin_lugar"
                if regla:
                    cand.append({"id_masacre": Pa.id_masacre[k], "anio": anio, "medio": medio, "url": r.url, "url_c": r.url_c,
                                 "id_nota": id_nota(r.url), "titulo": r.titulo if isinstance(r.titulo, str) else "",
                                 "fecha_nota": str(r.fecha.date()), "fuente_fecha": r.fuente_fecha, "demora": dem,
                                 "fecha_por_confirmar": int(fuera), "regla": regla, "cierta": int(regla in ("P1", "P2") and mot == ""),
                                 "motivo": mot, "colectivo": int(col)})
        print(anio, medio, len(notas), "notas con violencia;", len(cand) - n0, "pares", f"({time.time() - t0:.0f} s)", flush=True)

E = pd.DataFrame(cand)
# saturación de P2 por celda
n2 = E[E.regla == "P2"].groupby(["id_masacre", "medio"]).size()
sat = set(n2[n2 > TOPE_P2].index)
E["saturada"] = [int(r == "P2" and (k, m) in sat) for r, k, m in zip(E.regla, E.id_masacre, E.medio)]
E["cache"] = [en_cache(u) for u in E.url]
E.to_csv(AQUI / "candidatas_LOCAL.csv", index=False)
CO = pd.DataFrame(cobc)
CO.to_csv(AQUI / "cobertura_celdas.csv", index=False)
print("\npares:", len(E), "| URL distintas:", E.url_c.nunique(), "| celdas P2 saturadas:", len(sat))
print(E.groupby(["regla", "cierta"]).agg(pares=("url", "size"), urls=("url_c", "nunique")).to_string())
print("celdas observadas:", int(CO.obs.sum()), "de", len(CO))
print("caché por URL (pares no saturados):")
U = E[E.saturada == 0].sort_values("regla").drop_duplicates("url_c")
print(U.groupby(["regla", "cache"]).size().unstack(fill_value=0).to_string())
# prioridad por URL: P1 cierta 1, P1 ambigua 2, P2 cierta 3, D 4, P2 ambigua 5, S 6
PR = {("P1", 1): 1, ("P1", 0): 2, ("P2", 1): 3, ("D", 0): 4, ("P2", 0): 5, ("S", 0): 6}
E_LIBRES = E[E.saturada == 0].copy()
E_LIBRES["prioridad"] = [PR[(r, c)] for r, c in zip(E_LIBRES.regla, E_LIBRES.cierta)]
L = E_LIBRES.sort_values("prioridad").groupby("url_c").agg(url=("url", "first"), medio=("medio", "first"), id_nota=("id_nota", "first"),
                                                     prioridad=("prioridad", "min"), cache=("cache", "first"), n_masacres=("id_masacre", "nunique"),
                                                     fecha_nota=("fecha_nota", "first")).reset_index()
L.to_csv(AQUI / "notas_a_leer_LOCAL.csv", index=False)
print("\nURL a leer por prioridad y caché:\n", L.groupby(["prioridad", "cache"]).size().unstack(fill_value=0).to_string())
# celdas con alguna candidata por prioridad mínima
cel = E_LIBRES.groupby(["id_masacre", "medio"]).prioridad.min()
print("\nceldas con candidatas:", len(cel), "| por prioridad mínima:", cel.value_counts().sort_index().to_dict())
