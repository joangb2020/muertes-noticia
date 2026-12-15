# m02_candidatas.py: candidatas nota por masacre, 2022 a 2025, once medios. Sin red.
# Igual que f4_02 (instrumento v10 sin cambios; anclas P1, P2, D y S; ventana [t-3, t+21] con márgenes del instrumento;
# saturación de P2 con más de 5 candidatas en la celda), con tres añadidos:
#   W  El Heraldo de 2024 antes del 6 de septiembre por el listado del archivo de Internet que armó la base
#      (02_datos\intermedios\wayback_heraldo_v12\listado_LOCAL.csv): el texto emparejable es el slug; márgenes de fecha de la
#      base (ruta 0; reloj del identificador 1 y 1; primera captura 0 y 7). Las reglas son las mismas (P1, P2, D, S) con
#      fuente «wayback».
#   N  Nombre: la nota es candidata de una masacre si la base la emparejó (por nombre) con una víctima de la lista de líderes
#      y firmantes que murió en esa masacre (mismo municipio y departamento, fecha a un día o menos). Va con cualquier
#      ancla de lugar y aunque el titular no diga «masacre».
#   Observabilidad: la de la base por medio y día (cobertura_<año>) y, para 2022 y 2023, además la regla de catálogo de F8
#      (mes con menos del 20 % del volumen mediano del medio; La Silla antes de octubre de 2023): esas celdas quedan sin
#      archivo. El Heraldo antes de septiembre de 2024 sigue sin archivo en la máscara simétrica; sus unos del archivo de
#      Internet se cuentan en la máscara «actual» (la de la base).
# Escribe datos_LOCAL/candidatas_LOCAL.csv, datos_LOCAL/cobertura_celdas_LOCAL.csv (id interno, medio, obs) y
# datos_LOCAL/victimas_en_masacre_LOCAL.csv (cruce de las dos listas).
import sys, pathlib, re, hashlib, time
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios_2>/masacres_parte3/anio2026"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10"))
import instrumento as I, datos as D, correr as C

ONCE = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
ANIOS = [2026]   # tercera parte: solo 2026
TOPE_P2 = 5
MIGRACION = pd.Timestamp("2024-09-06")
RX_COLECTIVO = re.compile(r"\b(masacre\w*|triple\w* homicidio\w*|triple\w* asesinato\w*|triple crimen|multiple\w* homicidio\w*|"
                          r"cuadruple\w*|quintuple\w*)\b")
EXT = MN / "02_datos/intermedios/corpus_v10/extraccion_LOCAL"


def colectivo(tx):
    return bool(RX_COLECTIVO.search(tx)) or I.numero_victimas(tx) >= 3


def id_nota(url):
    return hashlib.sha1(I.url_canonica(url).encode("utf-8")).hexdigest()


def en_cache(url):
    i = id_nota(url)
    if (EXT / i[:2] / f"{i}.json.gz").exists(): return "extraccion"
    k = hashlib.sha1(url.encode("utf-8")).hexdigest()
    if (MN / "02_datos/cache_web" / k[:2] / f"{k}.json.gz").exists(): return "cache_web"
    return ""


t0 = time.time()
P = pd.read_csv(AQUI / "datos_LOCAL/masacres_LOCAL.csv", parse_dates=["fecha"])
# ---- cruce de las dos listas (víctimas de líderes y firmantes que murieron en una masacre)
V = pd.read_csv(MN / "02_datos/base_v12_ampliada/victimas_v10.csv", dtype=str)
V = V[V.anio.isin([str(a) for a in ANIOS])].copy()
V["fecha"] = pd.to_datetime(V.fecha); V["dep_n"] = V.departamento.map(I.canon_dep); V["mun_n"] = V.municipio.map(I.norm_v10)
vm = []
for v in V.itertuples():
    k = P[(P.mun_n == v.mun_n) & (P.dep_n == v.dep_n) & ((P.fecha - v.fecha).dt.days.abs() <= 1)]
    if len(k): vm.append({"id_victima": v.id_victima, "id_hecho": v.id_hecho, "anio": v.anio, "id_masacre": k.id_masacre.iloc[0], "n_coinc": len(k)})
VM = pd.DataFrame(vm)
VM.to_csv(AQUI / "datos_LOCAL/victimas_en_masacre_LOCAL.csv", index=False)
print("víctimas de la lista en una masacre:", len(VM), "| masacres:", VM.id_masacre.nunique(), "| por año:", VM.groupby("anio").id_masacre.nunique().to_dict())
PA = pd.read_csv(MN / "02_datos/base_v12_ampliada/pares_v10.csv", dtype=str, keep_default_na=False,
                 usecols=["id_nota", "id_victima", "medio", "capa", "codigo_final", "fuera_ventana"])
# solo los pares en que la base leyó que la nota nombra a la víctima (código final 1, M o X)
PA = PA[(PA.capa == "nacional") & PA.id_victima.isin(VM.id_victima) & PA.codigo_final.isin(["1", "M", "X"])].merge(
    VM[["id_victima", "id_masacre"]], on="id_victima")
ORD = {"1": 3, "X": 2, "M": 1}
PA["o"] = PA.codigo_final.map(ORD)
PA = PA.sort_values("o", ascending=False).drop_duplicates(["id_nota", "id_masacre", "medio"])
PA[["id_nota", "id_masacre", "id_victima", "medio", "codigo_final", "fuera_ventana"]].to_csv(AQUI / "datos_LOCAL/pares_nombre_base_LOCAL.csv", index=False)
NOMBRE = {(a, b, c) for a, b, c in zip(PA.id_nota, PA.id_masacre, PA.medio)}
print("pares de la base (por nombre) de esas víctimas:", len(PA), "| notas:", PA.id_nota.nunique())

# ---- regla de catálogo de F8 (solo 2022 y 2023)
RC = pd.read_csv(MN / "<carpeta_de_estudios>/serie_de_tiempo/tablas/g02_regla_catalogo.csv")
SINCAT = {(m, x) for m, x, s in zip(RC.medio, RC.mes, RC.sin_catalogo) if s}


def sin_catalogo(medio, t):
    ms = pd.period_range((t - pd.Timedelta(days=3)).to_period("M"), (t + pd.Timedelta(days=21)).to_period("M"), freq="M").astype(str)
    return any((medio, x) in SINCAT for x in ms)


def candidatas_de(notas, Pa, prep, anio, medio, fuente, ma, md, cand):
    fc = prep.fechas_c
    for r in notas.itertuples():
        pg = r.fuente_fecha == "pagina_datePublished"
        if fuente == "wayback":
            a_, d_ = int(r.margen_antes), int(r.margen)
        else:
            a_, d_ = (0, 0) if pg else (ma, md)
        d = np.datetime64(r.fecha.date(), "D")
        ks = np.flatnonzero((fc >= d - np.timedelta64(I.VENT[1] + d_, "D")) & (fc <= d - np.timedelta64(I.VENT[0] - a_, "D")))
        if len(ks) == 0: continue
        tx = r.tx
        col = colectivo(tx)
        deps = I.deps_en(tx); muns = I.municipios_en(tx)
        masa = bool(I.RX_MASACRE.search(tx))
        idn = id_nota(r.url)
        for k in ks:
            c = prep.CL[k]
            idm = Pa.id_masacre[k]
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
            por_nombre = (idn, idm, medio) in NOMBRE
            if por_nombre and not regla:
                regla, mot = "N", "nombre_de_victima_de_la_lista"
            if regla:
                cand.append({"id_masacre": idm, "anio": anio, "medio": medio, "url": r.url, "url_c": r.url_c, "id_nota": idn,
                             "titulo": r.titulo if isinstance(r.titulo, str) else "", "fecha_nota": str(r.fecha.date()),
                             "fuente_fecha": r.fuente_fecha, "demora": dem, "fecha_por_confirmar": int(fuera), "regla": regla,
                             "cierta": int(regla in ("P1", "P2") and mot == ""), "motivo": mot, "colectivo": int(col),
                             "por_nombre": int(por_nombre), "fuente": fuente,
                             "wb_timestamp": getattr(r, "timestamp", "") if fuente == "wayback" else ""})


pag = D.paginas_leidas()
print("páginas leídas con fecha:", len(pag), f"({time.time() - t0:.0f} s)", flush=True)
cand, cobc = [], []
# notas fuera del catálogo que la base emparejó por nombre: se agregan desde el corpus de la base (id_nota)
for anio in ANIOS:
    Pa = P[P.anio == anio].reset_index(drop=True)
    casos = pd.DataFrame({"id_caso": Pa.id_masacre, "nombre": "", "municipio": Pa.mun_n, "departamento": Pa.dep_n, "fecha": Pa.fecha})
    prep = I.preparar_casos(casos, "v10")
    fiab = pd.read_csv(MN / f"02_datos/intermedios/instrumento_v10/fecha_confiable_{anio}.csv").set_index("medio")
    cob = pd.read_csv(MN / f"02_datos/intermedios/instrumento_v10/cobertura_{anio}.csv", parse_dates=["dia"])
    ini, fin = D.PERIODO[anio]
    for medio in ONCE:
        okd = cob[cob.medio == medio].set_index("dia").cubierto.astype(bool)
        for i, c in enumerate(prep.CL):
            od = int(I.ventana_cubierta(okd, c.fecha))
            sc = int(anio in (2022, 2023, 2026) and sin_catalogo(medio, pd.Timestamp(c.fecha)))
            cobc.append({"id_masacre": Pa.id_masacre[i], "anio": anio, "medio": medio, "obs_diario": od, "sin_catalogo_F8": sc,
                         "obs": int(od and not sc)})
        m = C.notas_resueltas(anio, medio, pag)
        if m is None:
            print(anio, medio, "sin mapa"); continue
        m["fecha_dt"] = pd.to_datetime(m.fecha, errors="coerce")
        m = m[(m.fecha_dt >= ini) & (m.fecha_dt <= fin)]
        notas = I.preparar_notas(m[["url", "fecha", "titulo", "fuente_fecha"]], "v10", filtro_violencia=True)
        if medio in fiab.index:
            ma, md = int(fiab.loc[medio, "margen_antes"]), int(fiab.loc[medio, "margen_despues"])
        else:
            ma, md = 1, 1
        n0 = len(cand)
        candidatas_de(notas, Pa, prep, anio, medio, "mapa", ma, md, cand)
        print(anio, medio, len(notas), "notas con violencia;", len(cand) - n0, "pares", f"({time.time() - t0:.0f} s)", flush=True)
    if anio == 2024:
        L = pd.read_csv(MN / "02_datos/intermedios/wayback_heraldo_v12/listado_LOCAL.csv", dtype=str, keep_default_na=False)
        L = L[L.duplicada_de_otra_forma == "0"].copy()
        L["fecha_est"] = pd.to_datetime(L.fecha_est, errors="coerce")
        L = L[L.fecha_est < MIGRACION]
        MARGEN = {"ruta": (0, 0), "reloj_id": (1, 1), "captura": (0, 7)}
        wb = pd.DataFrame({"url": L.original, "fecha": L.fecha_est, "titulo": "", "fuente_fecha": "wayback_" + L.fuente_fecha_est,
                           "timestamp": L.timestamp, "fe": L.fuente_fecha_est})
        wb = I.preparar_notas(wb, "v10", filtro_violencia=True)
        wb["margen_antes"] = [MARGEN.get(f, (0, 7))[0] for f in wb.fe]
        wb["margen"] = [MARGEN.get(f, (0, 7))[1] for f in wb.fe]
        n0 = len(cand)
        candidatas_de(wb, Pa, prep, anio, "heraldo", "wayback", 0, 0, cand)
        print(anio, "heraldo (archivo de Internet)", len(wb), "direcciones con violencia en el slug;", len(cand) - n0, "pares", flush=True)

E = pd.DataFrame(cand)
# pares por nombre que no salieron del catálogo (la nota no estaba en el mapa del periodo): se registran desde la base
ya = set(zip(E.id_nota, E.id_masacre))
falt = PA[[(a, b) not in ya for a, b in zip(PA.id_nota, PA.id_masacre)]].drop_duplicates(["id_nota", "id_masacre"])
print("pares por nombre de la base que el catálogo del periodo no trae:", len(falt))
n2 = E[E.regla == "P2"].groupby(["id_masacre", "medio"]).size()
sat = set(n2[n2 > TOPE_P2].index)
E["saturada"] = [int(r == "P2" and (k, m) in sat and not pn) for r, k, m, pn in zip(E.regla, E.id_masacre, E.medio, E.por_nombre)]
E["cache"] = [en_cache(u) if f == "mapa" else "" for u, f in zip(E.url, E.fuente)]
E.to_csv(AQUI / "datos_LOCAL/candidatas_LOCAL.csv", index=False)
CO = pd.DataFrame(cobc)
CO.to_csv(AQUI / "datos_LOCAL/cobertura_celdas_LOCAL.csv", index=False)
print("\npares:", len(E), "| URL distintas:", E.url_c.nunique(), "| celdas P2 saturadas:", len(sat))
print(E.groupby(["anio", "regla"]).agg(pares=("url", "size"), urls=("url_c", "nunique")).unstack(0).to_string())
print("por nombre (cualquier regla):", int(E.por_nombre.sum()), "pares")
print("celdas observadas por año:", CO.groupby("anio").obs.agg(["sum", "size"]).to_dict("index"))
print("quitadas por la regla de catálogo de F8:", int(((CO.obs_diario == 1) & (CO.sin_catalogo_F8 == 1)).sum()))
U = E[E.saturada == 0].drop_duplicates("url_c")
print("URL a leer por fuente, año y caché:\n", U.groupby(["fuente", "anio", "cache"]).size().unstack(fill_value=0).to_string())
