# correr.py: corre el instrumento para un año. Uso: python -I correr.py <anio> [<anio> ...] [--modo v9|v10] [--medios a,b] [--no-escribir]
# modo v10 escribe en 02_datos\intermedios\instrumento_v10\: celdas_<anio>.csv, evidencia_<anio>.csv, candidatas_a_leer_<anio>.csv,
#   fecha_confiable_<anio>.csv, cobertura_<anio>.csv. modo v9 escribe en la subcarpeta v9\ (solo para la regresión y las diferencias).
# Sin red. Nunca escribe fuera de intermedios\instrumento_v10\.
import sys, pathlib, time, json, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import instrumento as I
import datos as D

FUENTE_V9 = {"blu": "lastmod", "cambio": "lastmod", "pulzo": "lastmod", "lasilla": "lastmod", "las2orillas": "publicacion (api, hora local)",
             "colombiainforma": "publicacion (api, hora local)", "verdadabierta": "publicacion (api, hora local)"}
MARGEN_LASTMOD = 30          # días después de t+21 en que una nota con solo lastmod pudo publicarse dentro de la ventana
UMBRAL_RARO = 0.0005         # apellido raro: en menos del 0,05 % de las URL del año (INS-15)
TOPE_SIN_ROL = 5             # una celda con más de 5 notas de violencia + municipio sin rol (ciudades grandes) no las lleva a lectura


# ----------------------------------------------------------------------------------------------- modo v9 (copia del flujo original)
def dias_ok_v9(dd_, anio):
    if dd_ is None: return None
    if anio == 2025:   # 03_emparejar_v2.py línea 89
        return set(pd.to_datetime(dd_[dd_.code == 200].dia))
    dd_ = dd_.drop_duplicates("dia", keep="last")   # a02_emparejar_2024.py línea 91
    return set(pd.to_datetime(dd_[dd_.code.astype(str) == "200"].dia))


def correr_v9(anio, casos=None, medios=None):
    casos = D.casos_v9(anio) if casos is None else casos
    prep = I.preparar_casos(casos, "v9")
    ini, fin = D.PERIODO[anio]; DIAS = pd.date_range(ini, fin)
    variante = "v8" if anio == 2025 else "a03"
    celdas, evid = [], []
    for medio in (medios or list(I.MEDIOS)):
        tipo = I.MEDIOS[medio]
        m0 = D.mapa(anio, medio)
        m = m0[["url", "fecha", "titulo"]].replace({"titulo": {"": np.nan}}).drop_duplicates("url")
        m["fecha"] = pd.to_datetime(m.fecha, errors="coerce"); m = m.dropna(subset=["fecha"])
        m = m[(m.fecha >= ini) & (m.fecha <= fin)].reset_index(drop=True)
        notas = I.preparar_notas(m, "v9")
        hits = I.emparejar_medio(notas, prep, ya_preparadas=True)
        dd_ = D.dias(anio, medio)
        dias_ok = dias_ok_v9(dd_, anio)
        ok, _, _ = I.cobertura(medio, m0.drop_duplicates("url").fecha, DIAS, dd_, "v9", variante)
        for i, c in enumerate(prep.CL):
            h = hits.get(i, [])
            r = I.resumir_celda(h, c.fecha, dias_ok, "v9", prep.casos.id_caso[i], medio, tipo)
            r["obs_estricta"] = I.ventana_cubierta(ok, c.fecha)
            r["estado"] = I.estado_celda(r["obs_estricta"], r["y"], r["incierta"])
            r["usable"] = int(r["estado"] in ("nota localizada", "ausencia en ventana cubierta"))
            celdas.append(r)
            for x in h:
                evid.append({"id_caso": prep.casos.id_caso[i], "medio": medio, "regla": x[0], "cierta": int(x[1]), "url": x[2],
                             "titulo": x[3] if isinstance(x[3], str) else "", "demora_dias": x[4]})
    return pd.DataFrame(celdas), pd.DataFrame(evid)


# ----------------------------------------------------------------------------------------------- modo v10
def notas_resueltas(anio, medio, pag, nuevos=True):
    """Mapa del medio con la fecha resuelta en hora de Bogotá y su fuente (también la fecha sin página, para medir fiabilidad)."""
    m = D.mapa(anio, medio, nuevos)
    if m is None or len(m) == 0: return None
    for col in ("publicacion", "fuente_fecha", "pieza", "lastmod"):
        if col not in m: m[col] = ""
    if D.es_mapa_v9(anio, medio, nuevos):   # mapas de la v9: sin fuente ni pieza guardadas
        m["fuente_fecha"] = FUENTE_V9.get(medio, "publicacion")
        dd_ = D.dias(anio, medio)
        if medio == "espectador" and dd_ is not None:   # día pedido del mapa diario (INS-18), como fecha_corregida de emparejador.py
            n = pd.to_numeric(dd_.n, errors="coerce").fillna(0).astype(int)
            if n.sum() == len(m): m["pieza"] = np.repeat(dd_.dia.astype(str).values, n.values)
    f_sin, fu_sin, f_con, fu_con = [], [], [], []
    for u, f, p, fu, pz in zip(m.url, m.fecha, m.publicacion, m.fuente_fecha, m.pieza):
        a, b = I.resolver_fecha(medio, u, f, p, fu, pz, "")
        f_sin.append(a); fu_sin.append(b)
        pp = pag.get(u, ("", ""))[0]
        if pp:
            c, d = I.resolver_fecha(medio, u, f, p, fu, pz, pp); f_con.append(c); fu_con.append(d)
        else:
            f_con.append(a); fu_con.append(b)
    m["fecha_sin_pagina"] = f_sin; m["fuente_sin_pagina"] = fu_sin
    m["fecha"] = f_con; m["fuente_fecha"] = fu_con
    return m


def fiabilidad_previa(anio):
    """Medición de otro año (la más reciente con 20 o más notas leídas) para los medios que en este año tienen menos de 20."""
    out = {}
    for a in sorted(D.PERIODO, reverse=True):
        f = D.SAL / f"fecha_confiable_{a}.csv"
        if a == anio or not f.exists(): continue
        t = pd.read_csv(f)
        for r in t[t.base == "medida"].itertuples():
            out.setdefault(r.medio, (int(r.fecha_confiable), int(r.fecha_a_un_dia), a))
    return out


def fiabilidad(medio, m, previa=None):
    """fecha_confiable medida (INS-18, INS-21): proporción de notas leídas cuya fecha sin página coincide con su datePublished."""
    s = m[m.fuente_fecha == "pagina_datePublished"]
    n = len(s); k = int((s.fecha_sin_pagina == s.fecha).sum())
    dom = m.fuente_sin_pagina.value_counts().index[0] if len(m) else ""
    d = (pd.to_datetime(s.fecha_sin_pagina, errors="coerce") - pd.to_datetime(s.fecha, errors="coerce")).dt.days
    k1 = int((d.abs() <= 1).sum())
    if n >= 20:
        conf, conf1, base = int(k / n >= 0.95), int(k1 / n >= 0.95), "medida"
    elif previa and medio in previa:
        conf, conf1, a = previa[medio]; base = f"tomada de {a} (menos de 20 notas leídas este año)"
    else:
        conf = conf1 = int(dom not in ("mapa_lastmod",)); base = "supuesta por la fuente (menos de 20 notas leídas)"
    # margen de búsqueda: lastmod (solo puede ir después de la publicación): 30 días después de t+21; fecha exacta no fiable pero a un
    # día: un día a cada lado; fiable: ninguno.
    if dom == "mapa_lastmod": ma, md = 0, MARGEN_LASTMOD
    elif not conf: ma, md = (1, 1) if conf1 else (1, MARGEN_LASTMOD)
    else: ma, md = 0, 0
    return {"medio": medio, "notas_con_fecha_de_pagina": n, "coinciden": k, "prop_coinciden": round(k / n, 4) if n else np.nan,
            "prop_a_un_dia": round(k1 / n, 4) if n else np.nan, "mapa_despues_de_pagina_mas_de_un_dia": int((d > 1).sum()),
            "fuente_dominante_sin_pagina": dom, "fecha_confiable": conf, "fecha_a_un_dia": conf1, "base": base,
            "margen_antes": ma, "margen_despues": md}


def frecuencias(notas_por_medio):
    cnt = collections.Counter(); N = 0
    for m in notas_por_medio.values():
        for u, t in zip(m.url, m.titulo):
            cnt.update({I.key(w) for w in I.texto_emparejable(u, t).split()}); N += 1
    return cnt, N


def correr_v10(anio, medios=None, casos=None):
    casos = D.casos_v10(anio) if casos is None else casos
    prep = I.preparar_casos(casos, "v10")
    ini, fin = D.PERIODO[anio]; DIAS = pd.date_range(ini, fin)
    medios = D.medios_disponibles(anio, medios or list(I.MEDIOS), nuevos=True)
    pag = D.paginas_leidas()
    crudos, fiab = {}, []
    previa = fiabilidad_previa(anio)
    for medio in medios:
        m = notas_resueltas(anio, medio, pag)
        if m is None: continue
        crudos[medio] = m; fiab.append(fiabilidad(medio, m, previa))
    fiab = pd.DataFrame(fiab).assign(anio=anio)
    conf = dict(zip(fiab.medio, fiab.fecha_confiable))
    marg = {r.medio: (r.margen_antes, r.margen_despues) for r in fiab.itertuples()}
    en_periodo = {}
    for medio, m in crudos.items():
        x = m.copy(); x["fecha_dt"] = pd.to_datetime(x.fecha, errors="coerce")
        en_periodo[medio] = x[(x.fecha_dt >= ini) & (x.fecha_dt <= fin)]
    frec, N = frecuencias(en_periodo)
    celdas, evid, cob = [], [], []
    cas = prep.casos
    for medio, m in crudos.items():
        tipo = I.MEDIOS[medio]
        x = en_periodo[medio][["url", "fecha", "titulo", "fuente_fecha"]].copy()
        pg = x.fuente_fecha == "pagina_datePublished"
        x["margen"] = np.where(pg, 0, marg[medio][1]); x["margen_antes"] = np.where(pg, 0, marg[medio][0])
        notas = I.preparar_notas(x, "v10")
        res = I.emparejar_medio(notas, prep, extras=True, frec=frec, umbral_raro=UMBRAL_RARO * N, ya_preparadas=True)
        todas = I.preparar_notas(m[["url", "fecha", "titulo", "fuente_fecha"]], "v10", filtro_violencia=False)
        ini_l, fall = D.listado_pedido(anio, medio) if medio in I.LISTADOS_COMPLETOS else (None, ())
        ok, hueco, cnt = I.cobertura(medio, todas.fecha, DIAS, D.dias(anio, medio, nuevos=True), "v10", inicio_listado=ini_l, dias_fallidos=fall)
        cob.append(pd.DataFrame({"medio": medio, "dia": DIAS.date, "url_mapa": cnt.values, "hueco_volumen": hueco.astype(int).values,
                                 "cubierto": ok.astype(int).values}))
        ext = collections.defaultdict(set); prv = collections.defaultdict(set)
        sinrol = collections.Counter(e["i"] for e in res["extras"] if e["motivo"] == "violencia_municipio_sin_rol")
        sat = {i for i, k in sinrol.items() if k > TOPE_SIN_ROL}
        for e in res["extras"]:
            if e["motivo"] == "violencia_municipio_sin_rol" and e["i"] in sat: e["motivo"] = "violencia_municipio_sin_rol_saturada"
            if not e["motivo"].endswith("_saturada"): ext[e["i"]].add(e["url_c"])
            evid.append({"id_caso": cas.id_caso[e["i"]], "medio": medio, "url": e["url"], "url_canonica": e["url_c"], "regla": "", "cierta": 0,
                         "motivo": e["motivo"], "rol": "", "tipo": "extra_saturada" if e["motivo"].endswith("_saturada") else "extra", "fecha": str(e["fecha"].date()), "fuente_fecha": e["fuente_fecha"],
                         "demora_dias": e["demora"], "titulo": e["titulo"] if isinstance(e["titulo"], str) else ""})
        for e in res["previas"]:
            prv[e["i"]].add(e["url_c"])
            evid.append({"id_caso": cas.id_caso[e["i"]], "medio": medio, "url": e["url"], "url_canonica": e["url_c"], "regla": "N", "cierta": 0,
                         "motivo": e["motivo"], "rol": "", "tipo": "previa", "fecha": str(e["fecha"].date()), "fuente_fecha": e["fuente_fecha"],
                         "demora_dias": e["demora"], "titulo": e["titulo"] if isinstance(e["titulo"], str) else ""})
        # búsqueda ampliada (VAL-02): candidatas por ancla sin rol, fuera de las de la primera pasada
        ya = {(i, x.url_c) for i, hs in res["hits"].items() for x in hs} | {(i, u) for i, us in ext.items() for u in us}
        sinf = I.preparar_notas(x[["url", "fecha", "titulo", "fuente_fecha"]], "v10", filtro_violencia=False)
        amp = I.buscar_ampliada(sinf, prep, ya=ya)
        nam = collections.defaultdict(set); n12 = collections.defaultdict(set)
        for e in amp:
            nam[e["i"]].add(e["url_c"])
            if e["prioridad"] <= 2: n12[e["i"]].add(e["url_c"])
            evid.append({"id_caso": cas.id_caso[e["i"]], "medio": medio, "url": e["url"], "url_canonica": e["url_c"], "regla": "", "cierta": 0,
                         "motivo": e["anclas"], "rol": "", "tipo": "ampliada", "fecha": str(e["fecha"].date()), "fuente_fecha": e["fuente_fecha"],
                         "demora_dias": e["demora"], "prioridad_ampliada": e["prioridad"], "ventana_corta": e["ventana_corta"],
                         "titulo": e["titulo"] if isinstance(e["titulo"], str) else ""})
        for i, c in enumerate(prep.CL):
            h = res["hits"].get(i, [])
            r = I.resumir_celda(h, c.fecha, None, "v10", cas.id_caso[i], medio, tipo)
            obs = I.ventana_cubierta(ok, c.fecha)
            uc = {x.url_c for x in h}
            r.update({"anio": anio, "n_candidatas_instrumento": len(uc), "n_candidatas_extra": len(ext[i] - uc), "n_candidatas": len(uc | ext[i]),
                      "n_ampliadas": len(nam[i]), "n_ampliadas_p12": len(n12[i]), "n_previas": len(prv[i]), "extra_sin_rol_saturada": int(i in sat), "obs_estricta": obs, "estado_instrumento": I.estado_celda(obs, r["y"], r["incierta"], r["solo_R"]),
                      "hecho": c.hecho, "crisis": cas.crisis[i], "grupo_et": cas.grupo_et[i], "tam_grupo_et": cas.tam_grupo_et[i],
                      "fecha_confiable_medio": conf.get(medio, np.nan), "modo": "v10"})
            r["usable_instrumento"] = int(r["estado_instrumento"] in ("nota localizada", "ausencia en ventana cubierta"))
            celdas.append(r)
            for x in h:
                evid.append({"id_caso": cas.id_caso[i], "medio": medio, "url": x.url, "url_canonica": x.url_c, "regla": x.regla, "cierta": int(x.cierta),
                             "motivo": x.motivo, "rol": x.rol, "tipo": "instrumento", "fecha": str((c.fecha + pd.Timedelta(days=x.demora)).date()),
                             "fuente_fecha": x.fuente_fecha, "demora_dias": x.demora, "titulo": x.titulo if isinstance(x.titulo, str) else ""})
        print(anio, medio, len(notas), "notas con violencia;", sum(1 for k in res["hits"] if any(z.cierta for z in res["hits"][k])), "celdas con y = 1", flush=True)
    cel = pd.DataFrame(celdas)[I.COLS_CELDAS]
    ev = pd.DataFrame(evid, columns=I.COLS_EVIDENCIA)
    return cel, ev, candidatas(ev, pag), fiab, pd.concat(cob), candidatas_ampliadas(ev, cel, pag)


def candidatas_ampliadas(ev, cel, pag):
    """Una fila por URL de la búsqueda ampliada, con su mejor prioridad (1 apellido, 2 municipio o lugar, 3 oficio, 4 departamento o
    subregión), si alguna víctima la tiene en [t-1, t+5] y cuántas de sus celdas no tenían ninguna candidata en la primera pasada."""
    e = ev[ev.tipo == "ampliada"].copy()
    if len(e) == 0: return pd.DataFrame()
    sin = set(map(tuple, cel[(cel.n_candidatas == 0)][["id_caso", "medio"]].values))
    e["objetivo"] = [int((i, m) in sin) for i, m in zip(e.id_caso, e.medio)]
    g = e.sort_values("prioridad_ampliada").groupby("url_canonica")
    out = g.agg(url=("url", "first"), medio=("medio", "first"), fecha=("fecha", "first"), fuente_fecha=("fuente_fecha", "first"),
                prioridad=("prioridad_ampliada", "min"), anclas=("motivo", lambda s: ";".join(sorted({a for x in s for a in str(x).split(";")}))),
                ventana_corta=("ventana_corta", "max"), n_victimas=("id_caso", "nunique"), celdas_sin_candidatas=("objetivo", "sum"),
                ids=("id_caso", lambda s: ";".join(sorted(set(s))))).reset_index()
    out["ya_leida_en_cache"] = out.url.map(lambda u: int(u in pag))
    return out.sort_values(["prioridad", "ventana_corta", "medio", "fecha"], ascending=[True, False, True, True])


PRIORIDAD = {("instrumento", "N", 1): 1, ("instrumento", "P", 1): 2, ("instrumento", "R", 1): 3, ("instrumento", "N", 0): 4,
             ("instrumento", "P", 0): 4, ("instrumento", "R", 0): 4}


def candidatas(ev, pag):
    """Una fila por URL distinta con su mayor prioridad de lectura: 1 N cierta, 2 P cierta, 3 R cierta, 4 P o R incierta,
    5 extra (municipio sin rol, apellido raro, fecha por confirmar), 6 cobertura previa al deceso."""
    if len(ev) == 0: return pd.DataFrame()
    e = ev.copy()
    e = e[e.tipo != "extra_saturada"]
    e["prioridad"] = [PRIORIDAD.get((t, r, c), 5 if t == "extra" else 6) for t, r, c in zip(e.tipo, e.regla, e.cierta)]
    e["mot"] = np.where(e.tipo == "instrumento", e.regla + np.where(e.cierta == 1, "_cierta", "_incierta"), e.motivo)
    g = e.sort_values("prioridad").groupby("url_canonica")
    out = g.agg(url=("url", "first"), medio=("medio", "first"), fecha=("fecha", "first"), fuente_fecha=("fuente_fecha", "first"),
                prioridad=("prioridad", "min"), motivos=("mot", lambda s: ";".join(sorted(set(s)))),
                n_victimas=("id_caso", "nunique"), ids=("id_caso", lambda s: ";".join(sorted(set(s))))).reset_index()
    out["requiere_fecha"] = (out.motivos.str.contains("fecha_por_confirmar") | out.fuente_fecha.eq("mapa_lastmod")).astype(int)
    out["ya_leida_en_cache"] = out.url.map(lambda u: int(u in pag))
    return out.sort_values(["prioridad", "medio", "fecha"])[["url", "url_canonica", "medio", "fecha", "fuente_fecha", "prioridad", "motivos",
                                                             "n_victimas", "ids", "requiere_fecha", "ya_leida_en_cache"]]


CORTE = 3              # regla del protocolo (27-nov): se leen las ampliadas hasta la prioridad 3 en todas las celdas
N_URLS_MUESTRA = 300   # y las prioridades 4 y 5 solo en una muestra aleatoria de 300 URL por año, estratificada por medio
SEMILLA = 20261127


def corte_y_muestra(anio, ev, cel, pag=None, corte=CORTE, n_urls=N_URLS_MUESTRA, semilla=SEMILLA):
    """Corte de lectura de la búsqueda ampliada y muestra para estimar lo que queda fuera.
    corte: URL distintas con algún par de prioridad <= corte (las víctimas de ese corte en `ids`).
    muestra: marco = URL distintas con algún par de prioridad > corte en una celda
    observada que no están en el corte; estratos = medios dentro del año; n_urls URL en total con asignación proporcional al número de
    URL del medio (restos mayores, al menos 1 por estrato); muestreo aleatorio simple sin reemplazo con semilla + año, URL ordenadas.
    Las URL del corte que también tienen pares de prioridad > corte se leen enteras: van con peso 1 (estrato "corte"). Se listan todos
    los pares de prioridad > corte de esas URL con N_h, n_h y el peso N_h / n_h para verdad.tasa_omitida."""
    pag = pag or {}
    e = ev[ev.tipo == "ampliada"].copy()
    c = e[e.prioridad_ampliada <= corte].sort_values("prioridad_ampliada")
    g = c.groupby("url_canonica")
    cor = g.agg(url=("url", "first"), medio=("medio", "first"), fecha=("fecha", "first"), fuente_fecha=("fuente_fecha", "first"),
                prioridad=("prioridad_ampliada", "min"), ventana_corta=("ventana_corta", "max"), n_victimas=("id_caso", "nunique"),
                ids=("id_caso", lambda s: ";".join(sorted(set(s))))).reset_index()
    cor["ya_leida_en_cache"] = cor.url.map(lambda u: int(u in pag))
    cor = cor.sort_values(["prioridad", "ventana_corta", "medio", "fecha"], ascending=[True, False, True, True])
    alto = e[e.prioridad_ampliada > corte]
    obs = cel[cel.obs_estricta.astype(bool)][["id_caso", "medio"]]
    alto = alto.merge(obs)                                   # solo celdas observadas
    en_corte = set(cor.url_canonica)
    marco = alto[~alto.url_canonica.isin(en_corte)].drop_duplicates("url_canonica")[["url_canonica", "medio"]].sort_values(["medio", "url_canonica"])
    N = marco.groupby("medio").size()
    n = pd.Series(dtype=int)
    if len(N):   # asignación proporcional al total de URL del medio, por restos mayores, al menos 1 por estrato
        q = n_urls * N / N.sum(); n = np.floor(q).astype(int).clip(lower=1)
        for m_ in (q - np.floor(q)).sort_values(ascending=False).index:
            if n.sum() >= min(n_urls, N.sum()): break
            if n[m_] < N[m_]: n[m_] += 1
        n = np.minimum(n, N)
    rng = np.random.default_rng(semilla + anio)
    elegidas = []
    for medio, s_ in marco.groupby("medio", sort=True):
        k = rng.choice(len(s_), size=int(n[medio]), replace=False)
        elegidas.append(s_.iloc[sorted(k)].assign(estrato=medio, N_h=int(N[medio]), n_h=int(n[medio])))
    certeza = alto[alto.url_canonica.isin(en_corte)].drop_duplicates("url_canonica")[["url_canonica", "medio"]]
    certeza = certeza.assign(estrato="corte (se lee entera)", N_h=1, n_h=1)
    mu = pd.concat(elegidas + [certeza]) if elegidas else certeza
    mu["peso"] = mu.N_h / mu.n_h
    pares = alto.merge(mu[["url_canonica", "estrato", "N_h", "n_h", "peso"]], on="url_canonica")
    pares = pares[["id_caso", "medio", "url", "url_canonica", "prioridad_ampliada", "motivo", "fecha", "fuente_fecha", "demora_dias",
                   "ventana_corta", "estrato", "N_h", "n_h", "peso"]].rename(columns={"motivo": "anclas"})
    pares = pares.assign(anio=anio, semilla=semilla + anio, corte=corte, n_urls=n_urls)
    pares["ya_leida_en_cache"] = pares.url.map(lambda u: int(u in pag))
    return cor, pares, mu


def escribir_corte_y_muestra(anio, corte=CORTE, n_urls=N_URLS_MUESTRA, semilla=SEMILLA, pag=None):
    ev = pd.read_csv(D.SAL / f"evidencia_{anio}.csv"); cel = pd.read_csv(D.SAL / f"celdas_{anio}.csv")
    cor, pares, mu = corte_y_muestra(anio, ev, cel, pag if pag is not None else D.paginas_leidas(), corte, n_urls, semilla)
    cor.to_csv(D.SAL / f"candidatas_ampliadas_corte{corte}_{anio}.csv", index=False)
    pares.to_csv(D.SAL / f"muestra_ampliadas_p45_{anio}.csv", index=False)
    m = mu[~mu.estrato.str.startswith("corte")]
    print(anio, "corte", corte, ":", len(cor), "URL; muestra:", len(m), "URL de", int(m.groupby("estrato").N_h.first().sum()) if len(m) else 0,
          "en", m.estrato.nunique(), "estratos;", int(len(mu) - len(m)), "URL del corte con pares > corte;", len(pares), "pares", flush=True)


def main(argv):
    modo = argv[argv.index("--modo") + 1] if "--modo" in argv else "v10"
    medios = argv[argv.index("--medios") + 1].split(",") if "--medios" in argv else None
    corte = int(argv[argv.index("--corte") + 1]) if "--corte" in argv else CORTE
    frac = int(argv[argv.index("--n-urls") + 1]) if "--n-urls" in argv else N_URLS_MUESTRA
    semilla = int(argv[argv.index("--semilla") + 1]) if "--semilla" in argv else SEMILLA
    anios = [int(a) for a in argv if a.isdigit() and len(a) == 4 and a != str(semilla)]
    escribir = "--no-escribir" not in argv
    D.SAL.mkdir(parents=True, exist_ok=True)
    if "--solo-corte" in argv:   # rehace corte y muestra con las salidas ya escritas, sin volver a emparejar
        pag = D.paginas_leidas()
        for anio in anios: escribir_corte_y_muestra(anio, corte, frac, semilla, pag)
        return
    for anio in anios:
        t = time.time()
        if modo == "v9":
            cel, ev = correr_v9(anio, medios=medios)
            if escribir:
                (D.SAL / "v9").mkdir(exist_ok=True)
                cel.to_csv(D.SAL / "v9" / f"celdas_{anio}.csv", index=False); ev.to_csv(D.SAL / "v9" / f"evidencia_{anio}.csv", index=False)
        else:
            cel, ev, cand, fiab, cob, amp = correr_v10(anio, medios)
            if escribir:
                cel.to_csv(D.SAL / f"celdas_{anio}.csv", index=False); ev.to_csv(D.SAL / f"evidencia_{anio}.csv", index=False)
                cand.to_csv(D.SAL / f"candidatas_a_leer_{anio}.csv", index=False); fiab.to_csv(D.SAL / f"fecha_confiable_{anio}.csv", index=False)
                cob.to_csv(D.SAL / f"cobertura_{anio}.csv", index=False)
                amp.to_csv(D.SAL / f"candidatas_ampliadas_{anio}.csv", index=False)
                escribir_corte_y_muestra(anio, corte, frac, semilla)
        print(anio, modo, len(cel), "celdas", f"{time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
