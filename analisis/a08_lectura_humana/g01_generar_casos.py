# g01_generar_casos.py: arma las tres tandas de lectura humana, la hoja de búsqueda manual (tanda D) y la aplicación.
# Sin red. Lee la base v12 ampliada (solo lectura), las cachés de texto y una copia congelada de las salidas de la revisión de ceros
# (<insumos_congelados_LOCAL>). NO volver a correr después de que el lector principal empiece a leer: el lote cambiaría y su avance quedaría en el viejo.
#
# Salidas (solo en esta carpeta):
#   lectura_LOCAL.html        la aplicación con los datos dentro (nombres y texto de prensa: NO sale de esta carpeta)
#   clave_casos_LOCAL.csv     id_caso con tanda, marco, estrato, peso, código del instrumento (lo que la app no muestra)
#   victimas_tanda_D_LOCAL.csv  las víctimas de la búsqueda manual
#   g01_informe.json          conteos, palabras y minutos estimados por tanda (sin nombres ni direcciones)
#
# Diseño (ver LEEME.md):
#   Tanda 1 (A, positivos frágiles): censo de los pares con código 1 de las 91 víctimas con nota en un solo medio y de las
#     víctimas cuya nota se sostiene solo con pares de solo titular o adjudicados; más ceros de la muestra C como señuelo.
#   Tanda 2 (B, ceros): primero el censo de lo descartado para las 64 víctimas sin nota (pares leídos con algún código no
#     cero de A o B, o con el nombre en el cuerpo; hallazgos de la búsqueda generosa de la revisión de ceros con texto; censo G0 de la revisión de ceros), luego
#     una muestra del mismo tipo de pares en las demás víctimas; más unos de la muestra C como señuelo.
#   Tanda 3 (C, acuerdo general): el resto de la muestra C, aleatoria y estratificada (código del instrumento por lector),
#     sistemática dentro de cada estrato tras ordenar por medio.
#   Repetidos: 5 por tanda, con otro id_caso, en el último tercio de la tanda. Segundo lector: 20 % de los casos, marca s2.
#   Tanda D: 15 víctimas al azar de las 64 sin nota, para búsqueda manual en los once medios (hoja de registro en la app).
# Uso: python -I -X utf8 g01_generar_casos.py [--ensayo]   (--ensayo escribe en pruebas\ con la franja de ensayo)
import sys, json, hashlib, pathlib, random, argparse, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import f10_comun as K

SEMILLA = 20261211
# copia congelada de las salidas de la revisión de ceros (11 dic, 13:05) para que el lote no cambie si la revisión de ceros sigue escribiendo
COPIA_CEROS = K.AQUI / "<insumos_congelados_LOCAL>"
N_C = {("1", "doble"): 40, ("1", "adjudicado"): 10, ("1", "wayback"): 10,
       ("0", "cuerpo"): 40, ("0", "doble"): 30, ("0", "adjudicado"): 10, ("0", "wayback"): 10}
SENUELO_T1, SENUELO_T2 = 30, 30        # ceros de C que van a la tanda 1; unos de C que van a la tanda 2
N_B_RESTO = {"B_alfa": 20, "B_beta": 10, "B_f3": 8, "B_g0": 8}
N_REP, FRAC_SEG, N_D = 5, 0.20, 15
SEG_BASE, SEG_PALABRA, SEG_TOPE = 20, 0.12, 240   # minutos estimados por caso: 20 s más 0,12 s por palabra, tope 4 min


def segundos(pal):
    return min(SEG_TOPE, SEG_BASE + SEG_PALABRA * pal)


def sistematica(df, n, rnd, orden=("medio", "id_nota")):
    """Muestra sistemática de n filas tras ordenar por medio (estratificación implícita por medio)."""
    df = df.sort_values(list(orden)).reset_index(drop=True)
    N = len(df)
    if n >= N:
        return df
    paso = N / n
    ini = rnd.random() * paso
    return df.iloc[[int(ini + k * paso) for k in range(n)]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ensayo", action="store_true")
    a = ap.parse_args()
    rnd = random.Random(SEMILLA)
    C, P = K.nucleo()
    V = K.victimas()
    uno = C[C.codigo_celda == "1"]
    n1 = uno.groupby("id_victima").size()
    solo1 = set(n1[n1 == 1].index)
    sin = set(C.id_victima) - set(uno.id_victima)
    celdas1 = set(zip(uno.id_victima, uno.medio))
    nz = lambda s: s.isin(["1", "M", "X"])
    filas = []          # una fila por (marco, par)

    # ---------------- A
    pos = P[(P.codigo_final == "1") & (P.fuera_ventana != "1")]
    pos = pos[pd.Series([(x, y) in celdas1 for x, y in zip(pos.id_victima, pos.medio)], index=pos.index)]
    fragil = (pos.fuente_texto == "solo_titular") | (pos.fuente_codigo == "adjudicado") | (pos.codigo_B == "") | (pos.codigo_A == "")
    g = fragil.groupby(pos.id_victima).all()
    frag_v = set(g[g].index)
    for x in pos[pos.id_victima.isin(solo1)].itertuples():
        filas.append(dict(marco="A", estrato="A_un_medio", N=None, id_nota=x.id_nota, id_victima=x.id_victima, medio=x.medio, url=""))
    for x in pos[pos.id_victima.isin(frag_v - solo1)].itertuples():
        filas.append(dict(marco="A", estrato="A_fragil_varios", N=None, id_nota=x.id_nota, id_victima=x.id_victima, medio=x.medio, url=""))

    # ---------------- B
    ceros = C[C.codigo_celda.isin(["0_leido", "0_corte"])]
    cz = set(zip(ceros.id_victima, ceros.medio))
    en0 = pd.Series([(x, y) in cz for x, y in zip(P.id_victima, P.medio)], index=P.index)
    lz = P[en0 & (P.leida == "1")]
    alfa = nz(lz.codigo_final) | (lz.codigo_A == "1") | (lz.codigo_B == "1")
    beta = ~alfa & (nz(lz.codigo_A) | nz(lz.codigo_B) | (lz.nombre_en_cuerpo == "1"))
    cand = [lz[alfa].assign(est="B_alfa"), lz[beta].assign(est="B_beta")]
    f3 = K.leer_csv(COPIA_CEROS / "f6_codigos_finales.csv")
    f3 = f3[(f3.origen_texto != "sin_texto") & (nz(f3.codigo_A) | nz(f3.codigo_B) | f3.reglas_g.str.contains("G0|G1"))]
    f3 = f3[pd.Series([(x, y) in cz for x, y in zip(f3.id_victima, f3.medio)], index=f3.index)]
    cand.append(f3.assign(est="B_f3"))
    f8 = K.leer_csv(COPIA_CEROS / "f8_candidatas_LOCAL.csv")
    cand.append(f8.assign(est="B_g0", url=f8.url))
    B = pd.concat([c[["id_nota", "id_victima", "medio", "est"] + (["url"] if "url" in c else [])] for c in cand], ignore_index=True)
    B["url"] = B["url"].fillna("") if "url" in B else ""
    B = B.drop_duplicates(["id_nota", "id_victima"])          # el primer estrato gana (alfa, beta, f3, g0)
    B["sin"] = B.id_victima.isin(sin)
    marcoB = {}
    for est, gdf in B.groupby(B.est):
        marcoB[est] = {"sin": int(gdf.sin.sum()), "resto": int((~gdf.sin).sum())}
    for x in B[B.sin].itertuples():
        filas.append(dict(marco="B", estrato="B64_" + x.est, N=None, id_nota=x.id_nota, id_victima=x.id_victima, medio=x.medio, url=x.url))
    for est, n in N_B_RESTO.items():
        gdf = B[~B.sin & (B.est == est)]
        s = sistematica(gdf, n, rnd)
        for x in s.itertuples():
            filas.append(dict(marco="B", estrato="Bresto_" + est, N=len(gdf), id_nota=x.id_nota, id_victima=x.id_victima,
                              medio=x.medio, url=x.url))

    # ---------------- C
    L = P[(P.leida == "1") & (P.codigo_final != "")].copy()
    L["ci"] = (L.codigo_final == "1").map({True: "1", False: "0"})
    L["lector"] = L.fuente_codigo
    marcoC = {}
    for (ci, lec), n in N_C.items():
        gdf = L[(L.ci == ci) & (L.lector == lec)]
        marcoC[f"C_{ci}_{lec}"] = len(gdf)
        s = sistematica(gdf, n, rnd)
        for x in s.itertuples():
            filas.append(dict(marco="C", estrato=f"C_{ci}_{lec}", N=len(gdf), id_nota=x.id_nota, id_victima=x.id_victima,
                              medio=x.medio, url=""))
    otros = sorted(set(L.lector) - {k[1] for k in N_C})
    F = pd.DataFrame(filas)

    # ---------------- texto y fichas
    textos, fichas, sin_texto = {}, {}, []
    for x in F.drop_duplicates(["id_nota"]).itertuples():
        t = K.texto_nota(x.id_nota, x.url)
        if t is None:
            sin_texto.append(x.id_nota)
            continue
        textos[x.id_nota] = t
    F = F[F.id_nota.isin(textos)].copy()
    for v in F.id_victima.unique():
        fichas[v] = K.ficha(V, v)
    F["palabras"] = F.id_nota.map(lambda i: K.palabras(textos[i]))
    # instrumento: código final de la base o de la revisión de ceros (para B_f3 y B_g0, lo que leyó la revisión de ceros; g0 sin código todavía)
    Pi = P.set_index(["id_nota", "id_victima"])
    f3all = K.leer_csv(COPIA_CEROS / "f6_codigos_finales.csv").set_index(["id_nota", "id_victima"])
    def cod_inst(r):
        k = (r.id_nota, r.id_victima)
        if k in Pi.index:
            x = Pi.loc[k]; x = x.iloc[0] if isinstance(x, pd.DataFrame) else x
            return x.codigo_final, x.fuente_codigo, x.fuente_texto, x.nombre_en_cuerpo
        if k in f3all.index:
            x = f3all.loc[k]; x = x.iloc[0] if isinstance(x, pd.DataFrame) else x
            return x.codigo_final, "ceros_" + x.fuente_codigo, x.origen_texto, x.nombre_en_cuerpo
        return "", "ceros_g0_sin_codigo", "", ""
    ci = F.apply(cod_inst, axis=1, result_type="expand")
    F[["codigo_instrumento", "fuente_codigo", "fuente_texto", "nombre_en_cuerpo"]] = ci
    F["en_64"] = F.id_victima.isin(sin).astype(int)
    F["un_medio"] = F.id_victima.isin(solo1).astype(int)
    F["peso"] = [(n / max(1, ((F.marco == m) & (F.estrato == e)).sum())) if pd.notna(n) and n else 1.0
                 for m, e, n in zip(F.marco, F.estrato, F.N)]

    # ---------------- tandas: un caso por par (un par puede estar en varios marcos)
    F["clave"] = F.id_nota + "|" + F.id_victima
    pares = F.drop_duplicates("clave")[["clave", "id_nota", "id_victima", "medio", "palabras"]].set_index("clave")
    tanda = {}
    for k in F[F.marco == "A"].clave: tanda.setdefault(k, 1)
    for k in F[F.marco == "B"].clave: tanda.setdefault(k, 2)
    Cc = F[F.marco == "C"]
    c0 = [k for k in Cc[Cc.estrato.str.startswith("C_0")].clave if k not in tanda]
    c1 = [k for k in Cc[Cc.estrato.str.startswith("C_1")].clave if k not in tanda]
    rnd.shuffle(c0); rnd.shuffle(c1)
    for k in c0[:SENUELO_T1]: tanda[k] = 1
    for k in c1[:SENUELO_T2]: tanda[k] = 2
    for k in c0[SENUELO_T1:] + c1[SENUELO_T2:]: tanda[k] = 3
    # orden: tanda 2 con las 64 primero (mitad de los señuelos mezclados en cada mitad)
    casos = []
    nid = 0
    claves_por_tanda = {}
    for t in (1, 2, 3):
        ks = [k for k, v in tanda.items() if v == t]
        rnd.shuffle(ks)
        if t == 2:
            prim = set(F[(F.marco == "B") & (F.en_64 == 1)].clave)
            a1 = [k for k in ks if k in prim]; a2 = [k for k in ks if k not in prim and k in set(F[F.marco == "B"].clave)]
            señ = [k for k in ks if k not in prim and k not in set(F[F.marco == "B"].clave)]
            h = len(señ) // 2
            p1 = a1 + señ[:h]; p2 = a2 + señ[h:]
            rnd.shuffle(p1); rnd.shuffle(p2)
            ks = p1 + p2
        claves_por_tanda[t] = ks
    ids = {}
    todos = [(t, k) for t in (1, 2, 3) for k in claves_por_tanda[t]]
    orden_id = list(range(len(todos))); rnd.shuffle(orden_id)          # id_caso al azar: no delata tanda ni orden
    for (t, k), j in zip(todos, orden_id):
        ids[k] = f"K{j + 1:03d}"
    for t in (1, 2, 3):
        ks = claves_por_tanda[t]
        reps = rnd.sample(ks[: max(1, len(ks) * 2 // 3)], N_REP)
        lista = [{"id": ids[k], "clave": k, "rep": ""} for k in ks]
        for j, k in enumerate(reps):
            pos_ins = rnd.randint(len(lista) * 2 // 3, len(lista))
            lista.insert(pos_ins, {"id": f"R{t}{j + 1}", "clave": k, "rep": ids[k]})
        for o, c in enumerate(lista):
            c["tanda"], c["orden"] = t, o + 1
        casos += lista
    # segundo lector: 20 % por tanda, sin repetidos
    s2 = set()
    for t in (1, 2, 3):
        ks = [c["id"] for c in casos if c["tanda"] == t and not c["rep"]]
        s2 |= set(rnd.sample(ks, round(len(ks) * FRAC_SEG)))

    # ---------------- tanda D: búsqueda manual
    sin_l = sorted(sin)
    D = rnd.sample(sin_l, N_D)
    medios = sorted(C.medio.unique(), key=lambda m: K.MEDIOS_NOMBRE.get(m, m))
    for v in D:
        fichas.setdefault(v, K.ficha(V, v))
    # celdas observadas por medio para cada víctima de D (para no pedir búsqueda donde no hay archivo)
    Cd = C[C.id_victima.isin(D)].set_index(["id_victima", "medio"]).codigo_celda.to_dict()

    # ---------------- salida
    vids = sorted({pares.loc[c["clave"], "id_victima"] for c in casos} | set(D))
    vmap = {v: f"V{j + 1:03d}" for j, v in enumerate(rnd.sample(vids, len(vids)))}
    nmap = {}
    app_casos = []
    for c in casos:
        r = pares.loc[c["clave"]]
        if r.id_nota not in nmap:
            nmap[r.id_nota] = f"N{len(nmap) + 1:04d}"
        app_casos.append({"id": c["id"], "t": c["tanda"], "o": c["orden"], "v": vmap[r.id_victima], "n": nmap[r.id_nota],
                          "medio": r.medio, "s2": int(c["id"] in s2),
                          "seg": round(segundos(r.palabras))})
    notas_app = {}
    for idn, nid_ in nmap.items():
        t = textos[idn]
        notas_app[nid_] = {"titulo": t["titulo"], "entradilla": t["entradilla"], "fecha": t["fecha"], "parrafos": t["parrafos"],
                           "url": t["url"], "solo_titular": t["solo_titular"]}
    vict_app = {vmap[v]: fichas[v] for v in vids}
    D_app = [{"id": f"D{j + 1:02d}", "v": vmap[v],
              "medios": [{"m": m, "obs": 0 if str(Cd.get((v, m), "")).startswith("NA") else 1} for m in medios]} for j, v in enumerate(D)]
    min_t = {t: round(sum(c["seg"] for c in app_casos if c["t"] == t) / 60) for t in (1, 2, 3)}
    n_t = {t: sum(1 for c in app_casos if c["t"] == t) for t in (1, 2, 3)}
    huella = hashlib.sha1(json.dumps([[c["id"], c["v"], c["n"]] for c in app_casos] + [[d["id"], d["v"]] for d in D_app]).encode()).hexdigest()[:8]
    lote = ("ENS-" if a.ensayo else "LH-") + huella
    meta = {"lote": lote, "creado": dt.datetime.now().isoformat(timespec="seconds"), "ensayo": a.ensayo,
            "medios": {m: K.MEDIOS_NOMBRE.get(m, m) for m in medios}, "n": n_t, "min": min_t,
            "min_D": N_D * 11 * 1.5}
    datos = {"meta": meta, "victimas": vict_app, "notas": notas_app, "casos": app_casos, "D": D_app}
    dest = K.AQUI / "pruebas" if a.ensayo else K.AQUI
    plantilla = (K.AQUI / "app_plantilla.html").read_text(encoding="utf-8")
    js = json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = plantilla.replace("/*__DATOS__*/null", js)
    (dest / ("lectura_ensayo_LOCAL.html" if a.ensayo else "lectura_LOCAL.html")).write_text(html, encoding="utf-8")

    # clave: una fila por (caso, marco); los repetidos llevan repetido_de
    filas_k = []
    for c in casos:
        r = pares.loc[c["clave"]]
        for x in F[F.clave == c["clave"]].itertuples():
            filas_k.append({"lote": lote, "id_caso": c["id"], "repetido_de": c["rep"], "tanda": c["tanda"], "orden": c["orden"],
                            "s2": int(c["id"] in s2), "marco": x.marco, "estrato": x.estrato, "N_estrato": int(x.N) if pd.notna(x.N) else "",
                            "peso": round(x.peso, 4), "id_nota": r.id_nota, "id_victima": r.id_victima, "medio": r.medio,
                            "codigo_instrumento": x.codigo_instrumento, "fuente_codigo": x.fuente_codigo,
                            "fuente_texto": x.fuente_texto, "nombre_en_cuerpo": x.nombre_en_cuerpo, "en_64": x.en_64,
                            "un_medio": x.un_medio, "palabras": x.palabras, "seg_estimados": round(segundos(x.palabras))})
    KK = pd.DataFrame(filas_k)
    KK.to_csv(dest / ("clave_casos_ensayo_LOCAL.csv" if a.ensayo else "clave_casos_LOCAL.csv"), index=False, encoding="utf-8")
    pd.DataFrame([{"lote": lote, "id_caso": d["id"], "id_victima": v} for d, v in zip(D_app, D)]).to_csv(
        dest / ("victimas_tanda_D_ensayo_LOCAL.csv" if a.ensayo else "victimas_tanda_D_LOCAL.csv"), index=False, encoding="utf-8")
    # marcos completos (para las ponderaciones de calcular_validacion.py; solo conteos)
    marcos = {"A": {"victimas_un_medio": len(solo1), "victimas_fragiles_varios": len(frag_v - solo1)},
              "B": marcoB, "C": marcoC, "C_lectores_fuera": otros, "sin_nota": len(sin), "victimas_nucleo": int(C.id_victima.nunique()),
              "victimas_con_nota": len(n1)}
    inf = {"lote": lote, "casos_por_tanda": n_t, "minutos_estimados": min_t,
           "palabras_mediana_por_tanda": {t: float(KK[KK.tanda == t].drop_duplicates("id_caso").palabras.median()) for t in (1, 2, 3)},
           "casos_unicos_por_tanda": {t: int(KK[(KK.tanda == t) & (KK.repetido_de == "")].id_caso.nunique()) for t in (1, 2, 3)},
           "casos_tanda2_primera_parte_64": int(KK[(KK.tanda == 2) & (KK.marco == "B") & (KK.en_64 == 1) & (KK.repetido_de == "")].id_caso.nunique()),
           "pares_por_marco": KK[KK.repetido_de == ""].groupby(["marco", "estrato"]).id_caso.nunique().to_dict(),
           "repetidos_por_tanda": N_REP, "segundo_lector": len(s2), "sin_texto": len(sin_texto),
           "tanda_D": {"victimas": N_D, "minutos_estimados": N_D * 11 * 1.5}, "marcos": marcos,
           "regla_tiempo": f"{SEG_BASE} s + {SEG_PALABRA} s por palabra, tope {SEG_TOPE} s"}
    inf["pares_por_marco"] = {f"{k[0]}|{k[1]}": v for k, v in inf["pares_por_marco"].items()}
    (dest / ("g01_informe_ensayo.json" if a.ensayo else "g01_informe.json")).write_text(
        json.dumps(inf, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(inf, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
