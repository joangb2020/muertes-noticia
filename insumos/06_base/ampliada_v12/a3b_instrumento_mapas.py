# a3b_instrumento_mapas.py: pasa el instrumento v10 (correr.correr_v10, sin editarlo) sobre los mapas diarios recuperados por
# a3_mapas.py pedir, para TODAS las víctimas del año cuya ventana incluye esos días, y parchea sus salidas del medio.
# Los mapas de 2024 y 2025 viven fuera del proyecto (propuestas\..., de la v9) y no se tocan: las filas recuperadas se agregan EN
# MEMORIA (D.mapa y D.dias envueltos), con el mismo formato de la descarga original (url, fecha, titulo; día con 200 y n filas).
# Para que nada más se mueva, las frecuencias de palabras del año (apellido raro, INS-15) se calculan con los mapas SIN parchear
# de todos los medios, como en la corrida original, y se fijan.
#   paso 1 (control): correr_v10(año, [medio]) sin parchear (s0) frente a las filas del medio en celdas, evidencia, cobertura,
#           candidatas_a_leer y candidatas_ampliadas del instrumento. Hoy no es idéntico en unas pocas filas: desde la corrida original
#           se leyeron más páginas y la fecha de algunas notas pasa a venir de la página (D.paginas_leidas). Se cuenta.
#   paso 2: la misma corrida con los días recuperados (s1). Se aplica a esos cinco archivos de intermedios\instrumento_v10\
#           (respaldados en respaldo_antes_ampliada_2026-12-03) SOLO la diferencia entre s1 y s0: filas que el parche agrega, quita o
#           cambia. Lo demás del archivo queda como estaba. candidatas_ampliadas_corte3 y muestra_ampliadas_p45 NO se rehacen (la
#           muestra es aleatoria entre medios; c07 de 2024 y 2025 no la lee).
# Salidas: intermedios\ampliada_v12\mapas_instrumento.json (conteos), mapas_celdas_cambian.csv (celdas cuyo estado o candidatas
#          cambian) y mapas_evidencia_nueva.csv (pares nuevos de la evidencia, sin URL ni titular).
# Uso: python -I a3b_instrumento_mapas.py [--control-solo]
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import av_comun as av
sys.path.insert(0, str(av.IV))
import datos as D, instrumento as I, correr as R

F_FILAS = av.AMPLIADA / "mapas_recuperados_LOCAL.csv"
F_DIAS = av.AMPLIADA / "mapas_dias.csv"
ARCH = {"celdas": "celdas_{a}.csv", "evidencia": "evidencia_{a}.csv", "cobertura": "cobertura_{a}.csv",
        "candidatas": "candidatas_a_leer_{a}.csv", "ampliadas": "candidatas_ampliadas_{a}.csv"}
_mapa0, _dias0 = D.mapa, D.dias
PARCHE = {}                                          # (anio, medio) -> (filas nuevas del mapa, días recuperados {dia: n})


def mapa(anio, medio, nuevos=False):
    m = _mapa0(anio, medio, nuevos)
    if (anio, medio) in PARCHE and m is not None:
        nuevas = PARCHE[(anio, medio)][0]
        m = pd.concat([m, nuevas[~nuevas.url.isin(set(m.url))][list(m.columns)]], ignore_index=True)
    return m


def dias(anio, medio, nuevos=False):
    d = _dias0(anio, medio, nuevos)
    if (anio, medio) in PARCHE and d is not None:
        rec = PARCHE[(anio, medio)][1]
        d = pd.concat([d, pd.DataFrame({"dia": list(rec), "code": 200, "n": list(rec.values())})], ignore_index=True)
    return d


D.mapa, D.dias = mapa, dias


def frec_fija(anio):
    """Frecuencias del año con los mapas sin parchear de todos los medios (igual que la corrida original)."""
    ini, fin = D.PERIODO[anio]
    pag = D.paginas_leidas()
    en = {}
    for medio in D.medios_disponibles(anio, list(I.MEDIOS), nuevos=True):
        m = R.notas_resueltas(anio, medio, pag)
        if m is None: continue
        x = m.copy(); x["fecha_dt"] = pd.to_datetime(x.fecha, errors="coerce")
        en[medio] = x[(x.fecha_dt >= ini) & (x.fecha_dt <= fin)]
    return R.frecuencias(en)


def salida(anio, medio):
    cel, ev, cand, fiab, cob, amp = R.correr_v10(anio, [medio])
    return {"celdas": cel, "evidencia": ev, "cobertura": cob, "candidatas": cand, "ampliadas": amp}


def comparable(df):
    """Mismo formato que al leer el CSV escrito por correr.py (texto)."""
    import io
    b = io.StringIO(); df.to_csv(b, index=False); b.seek(0)
    return pd.read_csv(b, dtype=str, keep_default_na=False)


def main():
    solo_control = "--control-solo" in sys.argv
    T = pd.read_csv(F_DIAS, dtype=str, keep_default_na=False)
    rec = T[(T.http_hoy == "200") & (T.n_hoy.replace("", "0").astype(int) > 0)]
    if rec.empty:
        print("ningún mapa recuperado: nada que hacer"); return
    res = {"mapas_recuperados": len(rec), "por_medio": rec.medio.value_counts().to_dict(), "mapas_pedidos": len(T),
           "http_hoy": T.http_hoy.value_counts().to_dict()}
    # filas de los mapas recuperados: las que guardó a3_mapas.py y, si falta alguno (el intento de las 17:05 se detuvo antes de
    # escribirlas), las de la página ya guardada en cache_web (sin red: Raspador.bajar devuelve la caché), con la misma función.
    Fi = pd.read_csv(F_FILAS, dtype=str, keep_default_na=False) if F_FILAS.exists() else pd.DataFrame(columns=["medio", "dia_pedido", "url", "fecha", "titulo"])
    sys.path.insert(0, str(av.RAIZ / "herramientas"))
    from prensa_web import Raspador
    import a3_mapas
    for r in rec.itertuples():
        if ((Fi.medio == r.medio) & (Fi.dia_pedido == r.dia)).any():
            continue
        rs = Raspador(raiz=av.DATOS, tarea=f"ampliada_v12_{r.medio}", tope=0)       # tope 0: no puede pedir nada a la red
        d = rs.bajar(a3_mapas.url_mapa(r.medio, r.dia))
        assert d.get("desde_cache"), "el mapa no está en la caché"
        f = I._parse_urlset_v9(d.get("html") or "")
        assert len(f) == int(r.n_hoy), "la caché no da las mismas filas que se contaron al bajar"
        Fi = pd.concat([Fi, pd.DataFrame([{"medio": r.medio, "dia_pedido": r.dia, **x} for x in f])], ignore_index=True)
        res[f"filas_leidas_de_la_cache {r.medio} {r.dia}"] = len(f)
    Fi.to_csv(F_FILAS, index=False)
    cambios, nuevos_pares = [], []
    for anio in (2024, 2025):
        ini, fin = D.PERIODO[anio]
        r_a = rec[(rec.dia >= ini) & (rec.dia <= fin)]
        if r_a.empty: continue
        frec = frec_fija(anio)
        R.frecuencias = lambda _en, f=frec: f
        for medio, g in r_a.groupby("medio"):
            PARCHE.pop((anio, medio), None)
            base = {k: pd.read_csv(av.INST / v.format(a=anio), dtype=str, keep_default_na=False) for k, v in ARCH.items()}
            s0 = {k: comparable(v) for k, v in salida(anio, medio).items()}
            ctrl = {}
            for k in ARCH:
                b = base[k][base[k].medio == medio].reset_index(drop=True)
                s = s0[k].reindex(columns=b.columns).reset_index(drop=True)
                ctrl[k] = {"filas_archivo": len(b), "filas_hoy": len(s), "identicas": bool(b.equals(s)),
                           "filas_distintas": int((b != s).any(axis=1).sum()) if len(b) == len(s) else None}
            res[f"{anio} {medio} control (el instrumento de hoy sin parchear frente al archivo)"] = ctrl
            print(anio, medio, "control", ctrl, flush=True)
            if solo_control:
                continue
            filas = Fi[(Fi.medio == medio) & Fi.dia_pedido.isin(set(g.dia))][["url", "fecha", "titulo"]].drop_duplicates("url")
            PARCHE[(anio, medio)] = (filas, {d: int(n) for d, n in zip(g.dia, g.n_hoy)})
            s1 = {k: comparable(v) for k, v in salida(anio, medio).items()}
            PARCHE.pop((anio, medio))
            c0 = s0["celdas"].set_index(["id_caso", "medio"]); c1 = s1["celdas"].set_index(["id_caso", "medio"])
            cols = ["obs_estricta", "estado_instrumento", "y", "n_candidatas", "n_ampliadas"]
            dif = (c0[cols] != c1[cols].reindex(c0.index)).any(axis=1)
            cc = c0[dif][cols].join(c1[cols], rsuffix="_nuevo").reset_index().assign(anio=str(anio))
            cambios.append(cc)
            k0 = set(zip(s0["evidencia"].id_caso, s0["evidencia"].url_canonica, s0["evidencia"].tipo))
            e1 = s1["evidencia"]
            en = e1[[(a, b, c) not in k0 for a, b, c in zip(e1.id_caso, e1.url_canonica, e1.tipo)]]
            sys.path.insert(0, str(av.CV))
            from cv_comun import id_nota
            nuevos_pares.append(en[["id_caso", "medio", "tipo", "regla", "cierta", "prioridad_ampliada"]].assign(
                anio=str(anio), id_nota=en.url.map(id_nota)))
            res[f"{anio} {medio}"] = {"filas_de_mapa_agregadas": len(filas), "dias": len(g),
                                      "celdas_que_pasan_a_observadas": int(((cc.obs_estricta == "False") & (cc.obs_estricta_nuevo == "True")).sum()),
                                      "celdas_con_cambio": len(cc), "pares_nuevos_en_la_evidencia": len(en),
                                      "pares_nuevos_por_tipo": en.tipo.value_counts().to_dict()}
            # Se aplica SOLO la diferencia que causan los días recuperados (s1 frente a s0, las dos corridas de hoy). Las diferencias
            # entre el instrumento de hoy sin parchear y el archivo (más páginas leídas desde la corrida original, que cambian la fuente
            # de la fecha de unas pocas notas) no se aplican: el archivo conserva lo que tenía.
            delta = {}
            for k, v in ARCH.items():
                f = av.INST / v.format(a=anio)
                b = base[k].copy(); a0 = s0[k].reindex(columns=b.columns); a1 = s1[k].reindex(columns=b.columns)
                llave = {"celdas": ["id_caso", "medio"], "cobertura": ["medio", "dia"], "candidatas": ["url_canonica"],
                         "ampliadas": ["url_canonica"], "evidencia": list(b.columns)}[k]
                i0 = a0.set_index(llave); i1 = a1.set_index(llave)
                quitar = i0.index.difference(i1.index); poner = i1.index.difference(i0.index)
                comunes = i0.index.intersection(i1.index)
                cambian = comunes[(i0.loc[comunes] != i1.loc[comunes]).any(axis=1)] if k != "evidencia" and len(comunes) else comunes[:0]
                ib = b.set_index(llave)
                if k != "evidencia":
                    assert ib.index.is_unique, f"llave repetida en {f.name}"
                faltan = [x for x in list(quitar) + list(cambian) if x not in ib.index]
                assert not faltan, f"{f.name}: {len(faltan)} filas que el parche quita o cambia no están en el archivo"
                mb = ib.index.isin(quitar)
                b = b[~mb].copy()
                if len(cambian):
                    ib = b.set_index(llave)
                    pos = ib.index.get_indexer(cambian)
                    for c in b.columns:
                        if c not in llave:
                            b.iloc[pos, b.columns.get_loc(c)] = i1.loc[cambian, c].to_numpy()
                add = i1.loc[poner].reset_index()[list(b.columns)] if len(poner) else b.iloc[:0]
                if len(add):                       # al final del bloque del medio (o del archivo)
                    pm = b.index[b.medio == medio]
                    j = (b.index.get_loc(pm.max()) + 1) if len(pm) and k in ("celdas", "evidencia", "cobertura") else len(b)
                    b = pd.concat([b.iloc[:j], add, b.iloc[j:]], ignore_index=True)
                b.to_csv(f, index=False)
                delta[k] = {"quitadas": len(quitar), "agregadas": len(poner), "cambiadas": len(cambian)}
            res[f"{anio} {medio}"]["delta_aplicado"] = delta
            print(anio, medio, json.dumps(res[f"{anio} {medio}"], ensure_ascii=False), flush=True)
    if cambios:
        pd.concat(cambios).to_csv(av.AMPLIADA / "mapas_celdas_cambian.csv", index=False)
    if nuevos_pares:
        pd.concat(nuevos_pares).to_csv(av.AMPLIADA / "mapas_evidencia_nueva.csv", index=False)
    (av.AMPLIADA / "mapas_instrumento.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
