# a1_conjuntos.py: conjuntos de la ampliación de la v12, recalculados desde la base con lectura dirigida (solo lectura) y los
# intermedios del instrumento y de c07. Sin red. Escribe en intermedios\ampliada_v12\:
#   colateral_pares.csv      tarea 1: pares de 2024 y 2025 sin leer cuya nota YA tiene texto en el corpus (las bajó la dirigida)
#   festivo_celdas.csv       tarea 4: celdas NA_sin_archivo del núcleo de La Silla Vacía, Vanguardia y Blu cuyos días sin cubrir en la
#                            ventana [t-3, t+21] son TODOS huecos de la regla de volumen con el mapa bien bajado (y Cambio aparte, que
#                            sigue sin archivo); con los días y si son festivos oficiales
#   nucleo_celdas.csv        tarea 3: celdas 0_corte y NA_pendiente del núcleo (y las que la regla de festivos vuelve observadas)
#   nucleo_pares.csv         sus candidatas sin leer: pares registrados sin leer y ampliadas (prioridad <= 3) que c07 no registró
#   nucleo_lista_descarga.csv una fila por nota que no está en cache_web, con grupo de orden y prioridad  [LOCAL: trae URL]
#   conjuntos.json           conteos por medio
# Orden de descarga (si no cabe en el tope): grupo 1 = celdas de víctimas sin nota y celdas NA_pendiente; después, juntos, grupo 2
# (las demás celdas 0_corte) y grupo 3 (celdas que la regla de festivos, en su variante amplia, vuelve observadas), por prioridad
# (1 a 5 instrumento y extra; 11 a 13 ampliadas) y por número de pares.
# Uso: python -I a1_conjuntos.py
import sys, json, hashlib, collections, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import av_comun as av
sys.path.insert(0, str(av.IV)); sys.path.insert(0, str(av.CV))
import datos as D
from cv_comun import id_nota, cargar_victimas

lee = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
C = lee(av.BASE_DIRIGIDA / "celdas_v10.csv"); P = lee(av.BASE_DIRIGIDA / "pares_v10.csv")
nuc = C[C.anio.isin(av.ANIOS) & (C.marco == "once medios") & (C.capa == "nacional")].copy()
con1 = set(nuc[nuc.codigo_celda == "1"].id_victima)
sin_nota = set(nuc.id_victima) - con1
N = lee(av.CORPUS / "notas.csv")
texto = set(N[N.fuente_texto != ""].id_nota)
cnt = lambda s: {k: int(v) for k, v in sorted(collections.Counter(s).items())}
sal = {"nucleo": {"celdas": len(nuc), "victimas": int(nuc.id_victima.nunique()), "victimas_sin_nota": len(sin_nota),
                  "codigo_celda": cnt(nuc.codigo_celda)}}

# ------------------------------------------------------------------------------------------------ tarea 1: colaterales
B = pd.concat([lee(av.COD / f"pares_base_{a}_ampliadas3.csv").assign(anio_b=a) for a in av.ANIOS], ignore_index=True)
B["leida1"] = B.leida.isin(["1", "1.0"])
col = B[~B.leida1 & B.id_nota.isin(texto)].copy()
dl = set(lee(av.DIRIGIDA / "lista_descarga.csv").id_nota)
col["de_la_dirigida"] = col.id_nota.isin(dl).astype(int)
cc = nuc.set_index(["id_victima", "medio", "anio"]).codigo_celda
col["codigo_celda_dirigida"] = [cc.get((v, m, a), "fuera del marco") for v, m, a in zip(col.id_victima, col.medio, col.anio_b)]
col[["id_nota", "id_victima", "medio", "anio_b", "tipo", "prioridad_ampliada", "de_la_dirigida", "codigo_celda_dirigida"]].rename(
    columns={"anio_b": "anio"}).to_csv(av.AMPLIADA / "colateral_pares.csv", index=False)
sal["tarea1_colateral"] = {"pares": len(col), "por_anio": cnt(col.anio_b), "notas": int(col.id_nota.nunique()),
                           "notas_de_la_lista_de_la_dirigida": int(col[col.de_la_dirigida == 1].id_nota.nunique()),
                           "celdas": int(col.groupby(["id_victima", "medio"]).ngroups), "por_tipo": cnt(col.tipo),
                           "por_codigo_celda": cnt(col.codigo_celda_dirigida), "por_medio": cnt(col.medio)}

# ------------------------------------------------------------------------------------------------ tarea 4: festivos
FESTIVOS = set(pd.to_datetime([
    "2023-12-25", "2024-01-01", "2024-01-08", "2024-03-25", "2024-03-28", "2024-03-29", "2024-05-01", "2024-05-13", "2024-06-03",
    "2024-06-10", "2024-07-01", "2024-07-20", "2024-08-07", "2024-08-19", "2024-10-14", "2024-11-04", "2024-11-11", "2024-12-08",
    "2024-12-25", "2025-01-01", "2025-01-06", "2025-03-24", "2025-04-17", "2025-04-18", "2025-05-01", "2025-06-02", "2025-06-23",
    "2025-06-30", "2025-07-20", "2025-08-07", "2025-08-18", "2025-10-13", "2025-11-03", "2025-11-17", "2025-12-08", "2025-12-25",
    "2026-01-01", "2026-01-12"]))
V = cargar_victimas()
fest, dias_regla = [], []
for anio in (2024, 2025):
    cob = pd.read_csv(av.INST / f"cobertura_{anio}.csv", dtype=str)
    cob["dia"] = pd.to_datetime(cob.dia)
    for medio in ("lasilla", "vanguardia", "blu", "cambio"):
        c = cob[cob.medio == medio].set_index("dia")
        bien = pd.Series(True, index=c.index)
        if medio in ("vanguardia",):                                   # mapa diario: el día respondió 200 con filas
            dd = D.dias(anio, medio, nuevos=True).drop_duplicates("dia", keep="last")
            s = dd.set_index(pd.to_datetime(dd.dia))
            bien = pd.Series([(x in s.index) and str(s.loc[x, "code"]) == "200" and int(s.loc[x, "n"]) > 0 for x in c.index], index=c.index)
        regla = (c.hueco_volumen == "1") & bien                       # hueco de la regla de volumen con el mapa bien bajado
        for d in c.index[regla]:
            dias_regla.append({"anio": anio, "medio": medio, "dia": d.date().isoformat(), "festivo_oficial": int(d in FESTIVOS),
                               "dia_semana": int(d.day_of_week), "url_mapa": int(c.url_mapa[d])})
        sa = nuc[(nuc.anio == str(anio)) & (nuc.medio == medio) & (nuc.codigo_celda == "NA_sin_archivo")]
        for r in sa.itertuples():
            t = V.loc[r.id_victima, "fecha"]
            vent = pd.date_range(t + pd.Timedelta(days=-3), t + pd.Timedelta(days=21))
            no_cub = [d for d in vent if not (d in c.index and c.cubierto[d] == "1")]
            fuera_periodo = [d for d in no_cub if d not in c.index]
            de_regla = [d for d in no_cub if d in c.index and regla[d]]
            fest.append({"id_victima": r.id_victima, "medio": medio, "anio": str(anio), "dias_sin_cubrir": len(no_cub),
                         "dias_regla_volumen": len(de_regla), "dias_fuera_del_periodo": len(fuera_periodo),
                         "dias_festivo_oficial": sum(d in FESTIVOS for d in de_regla),
                         "cumple": int(len(no_cub) > 0 and len(de_regla) == len(no_cub)),
                         "aplica": int(len(no_cub) > 0 and len(de_regla) == len(no_cub) and medio != "cambio"),
                         "victima_sin_nota": int(r.id_victima in sin_nota)})
F = pd.DataFrame(fest)
F.to_csv(av.AMPLIADA / "festivo_celdas.csv", index=False)
DR = pd.DataFrame(dias_regla)
DR.to_csv(av.AMPLIADA / "festivo_dias.csv", index=False)
sal["tarea4_festivos"] = {
    "celdas_NA_sin_archivo_de_los_cuatro_medios": len(F), "cumplen_la_regla": int(F.cumple.sum()),
    "aplican (sin Cambio)": int(F.aplica.sum()), "aplican_por_medio_y_anio": cnt(F[F.aplica == 1].medio + " " + F[F.aplica == 1].anio),
    "aplican_de_victimas_sin_nota": int(F[(F.aplica == 1) & (F.victima_sin_nota == 1)].shape[0]),
    "cambio_cumple_pero_sigue_sin_archivo": int(F[(F.cumple == 1) & (F.medio == "cambio")].shape[0]),
    "celdas_que_aplican_con_algun_dia_no_festivo_oficial": int(((F.aplica == 1) & (F.dias_festivo_oficial < F.dias_regla_volumen)).sum()),
    "dias_regla_volumen_por_medio": cnt(DR.medio), "de_ellos_festivo_oficial": cnt(DR[DR.festivo_oficial == 1].medio),
    "dias_no_festivos_por_dia_de_semana": cnt(DR[DR.festivo_oficial == 0].dia_semana.astype(str)),
}
fe = F[F.aplica == 1]
cel_fest = set(zip(fe.id_victima, fe.medio, fe.anio))

# ------------------------------------------------------------------------------------------------ tarea 3: núcleo completo
obj = nuc[nuc.codigo_celda.isin(["0_corte", "NA_pendiente"])][["id_victima", "medio", "anio", "codigo_celda", "n_amp_no_registradas"]].copy()
obj["grupo"] = [1 if (v in sin_nota or c == "NA_pendiente") else 2 for v, c in zip(obj.id_victima, obj.codigo_celda)]
fx = nuc[[(v, m, a) in cel_fest for v, m, a in zip(nuc.id_victima, nuc.medio, nuc.anio)]][["id_victima", "medio", "anio", "codigo_celda", "n_amp_no_registradas"]]
obj = pd.concat([obj, fx.assign(grupo=3)], ignore_index=True)
obj.to_csv(av.AMPLIADA / "nucleo_celdas.csv", index=False)
k = set(zip(obj.id_victima, obj.medio, obj.anio))
gr = {(v, m, a): g for v, m, a, g in zip(obj.id_victima, obj.medio, obj.anio, obj.grupo)}
url = B.drop_duplicates("id_nota").set_index("id_nota").url
Bk = B[pd.Series([(v, m, a) in k for v, m, a in zip(B.id_victima, B.medio, B.anio_b)], index=B.index) & ~B.leida1].copy()
Bk["origen"] = "registrado"
Bk["pri"] = pd.to_numeric(Bk.prioridad, errors="coerce")
# ampliadas hasta la 3 que c07 no registró (celdas con un 1 provisional que la adjudicación quitó)
NR = []
for a in av.ANIOS:
    A = pd.read_csv(av.INST / f"candidatas_ampliadas_{a}.csv", dtype=str)
    A = A[pd.to_numeric(A.prioridad, errors="coerce") <= 3].assign(id_victima=lambda d: d.ids.str.split(";")).explode("id_victima")
    regs = set(zip(B[B.anio_b == a].id_victima, B[B.anio_b == a].url_canonica))
    A = A[[(i, u) not in regs for i, u in zip(A.id_victima, A.url_canonica)]]
    A = A[pd.Series([(v, m, a) in k for v, m in zip(A.id_victima, A.medio)], index=A.index)]
    NR.append(A.assign(anio_b=a, tipo="ampliada", prioridad_ampliada=A.prioridad.astype(float).astype(int).astype(str),
                       origen="no_registrada", id_nota=A.url.map(id_nota)))
NR = pd.concat(NR, ignore_index=True)
NR["pri"] = 10 + NR.prioridad_ampliada.astype(int)
cols = ["id_nota", "id_victima", "medio", "anio_b", "tipo", "prioridad_ampliada", "origen", "pri", "url"]
Pq = pd.concat([Bk[cols], NR[cols]], ignore_index=True).rename(columns={"anio_b": "anio"})
Pq["grupo"] = [gr[(v, m, a)] for v, m, a in zip(Pq.id_victima, Pq.medio, Pq.anio)]


def en_cache(u):
    c = hashlib.sha1(u.encode("utf-8")).hexdigest()
    return (av.DATOS / "cache_web" / c[:2] / f"{c}.json.gz").exists()


Pq["en_cache"] = Pq.url.map(en_cache).astype(int)
Pq["con_texto"] = Pq.id_nota.isin(texto).astype(int)
Pq.drop(columns=["url"]).to_csv(av.AMPLIADA / "nucleo_pares.csv", index=False)
# intentos previos en cualquier bitácora de red (http de cada intento)
urls = set(Pq[Pq.en_cache == 0].url); previo = {}
for f in sorted((av.DATOS / "bitacoras").glob("*.csv")):
    try:
        b = pd.read_csv(f, dtype=str, usecols=["url", "http", "desde_cache"])
    except Exception:
        continue
    b = b[b.url.isin(urls)]
    for u, h in zip(b.url, b.http):
        previo.setdefault(u, []).append(h)
L = Pq[Pq.en_cache == 0].copy()
L = L.groupby("id_nota").agg(medio=("medio", "first"), url=("url", "first"), grupo=("grupo", "min"), pri=("pri", "min"),
                             pares=("id_victima", "size"), celdas=("id_victima", "nunique"),
                             origenes=("origen", lambda s: ";".join(sorted(set(s))))).reset_index()
L["intentos_previos"] = L.url.map(lambda u: ";".join(previo.get(u, [])))
L["previo_definitivo"] = L.intentos_previos.map(lambda s: int(any(h in ("404", "410", "-1") for h in s.split(";") if h)))
L["g1"] = (L.grupo != 1).astype(int)          # el grupo 1 primero; los grupos 2 y 3 juntos, por prioridad (paso 3)
L = L.sort_values(["g1", "pri", "pares", "id_nota"], ascending=[True, True, False, True]).drop(columns="g1").reset_index(drop=True)
L["orden"] = range(1, len(L) + 1)
L.to_csv(av.AMPLIADA / "nucleo_lista_descarga.csv", index=False)
sal["tarea3_nucleo"] = {
    "celdas_objetivo": len(obj), "celdas_por_grupo": cnt(obj.grupo.astype(str)), "celdas_por_codigo": cnt(obj.codigo_celda),
    "celdas_con_ampliadas_no_registradas": int((obj.n_amp_no_registradas.astype(int) > 0).sum()),
    "pares_sin_leer": len(Pq), "pares_por_origen": cnt(Pq.origen), "pares_por_grupo": cnt(Pq.grupo.astype(str)),
    "pares_con_nota_en_cache": int(Pq.en_cache.sum()), "pares_con_nota_con_texto": int(Pq.con_texto.sum()),
    "notas_distintas": int(Pq.id_nota.nunique()), "notas_en_cache": int(Pq[Pq.en_cache == 1].id_nota.nunique()),
    "notas_por_bajar": len(L), "notas_por_bajar_por_medio": cnt(L.medio), "notas_por_bajar_por_grupo": cnt(L.grupo.astype(str)),
    "notas_por_bajar_por_medio_y_grupo": cnt(L.medio + " g" + L.grupo.astype(str)),
    "por_bajar_con_intento_previo": int((L.intentos_previos != "").sum()), "por_bajar_con_intento_previo_definitivo_404_410_veto": int(L.previo_definitivo.sum()),
    "hosts": cnt(L.url.str.split("/").str[2]),
    "piloto_antes_de_la_dirigida": {"ceros_por_corte_notas": 1736, "ceros_por_corte_celdas": 1319, "NA_pendiente_notas": 257, "NA_pendiente_celdas": 108},
}
(av.AMPLIADA / "conjuntos.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(sal, indent=1, ensure_ascii=False))
