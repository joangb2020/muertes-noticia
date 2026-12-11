# a5_lectura_A.py: codificador A (reglas) sobre todo lo nuevo de la ampliación, en 2024 y 2025 nacionales, sin red.
# Usa c07_ciclo.py sin editarlo (cargar_pares y ampliación con --ampliadas 3 y con_red=False, como en el cierre y en la dirigida):
# registra las candidatas, extrae lo que hay en la caché (c02, plantillas congeladas) y codifica A en los pares legibles.
# A diferencia de la dirigida, la lectura NO se restringe a un bloque: se lee todo par de 2024 y 2025 cuya nota tenga texto (lo que
# c07 haría), para que la lectura del núcleo sea pareja. Tres diferencias con correr c07 tal cual:
#   1. Las filas que ya estaban en pares_base_<anio>_ampliadas3.csv se conservan byte a byte; solo cambian los campos de lectura y A
#      de los pares que antes no estaban leídos y hoy tienen texto. Se cuenta en cuántos pares ya leídos c07 escribiría hoy otra cosa
#      (debe ser 0; no se aplica).
#   2. Ampliadas no registradas: c07 no registra las ampliadas de una celda con un 1 provisional (A o B). En las celdas que en la base
#      dirigida NO son 1 (el 1 provisional no quedó), se registran ahora las ampliadas hasta la 3 del instrumento con el mismo formato
#      que usa c07 (tipo ampliada, prioridad 10 + p). Se agregan al final del archivo.
#   3. Pares nuevos de la evidencia del instrumento (mapas recuperados, a3b_instrumento_mapas.py): c07 los registra; se agregan al final.
# Procedencia de cada par leído hoy (marca de la base): mapa_recuperado (par nuevo de un mapa recuperado), colateral (par que ya
# estaba registrado y cuya nota bajó la lectura dirigida), nucleo_completo (nota bajada en esta ampliación o ampliada registrada ahora).
# Salidas: codificacion_v10\pares_base_<anio>_ampliadas3.csv; ampliada_v12\c07_sin_restringir_<anio>.csv (lo que c07 escribiría),
#          ampliada_v12\pares_leidos_ampliada.csv (pares leídos hoy con procedencia y código A) y lectura_A.json (conteos).
# Uso: python -I a5_lectura_A.py
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import av_comun as av
sys.path.insert(0, str(av.CV))


def main():
    import c07_ciclo as c07
    from cv_comun import cargar_victimas, id_nota
    from c03_codificador_A import Otras
    c07.AMPLIADAS = 3
    V = cargar_victimas(); O = Otras(V)
    lee = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
    Cd = lee(av.BASE_DIRIGIDA / "celdas_v10.csv")
    COL = lee(av.AMPLIADA / "colateral_pares.csv"); colat = set(zip(COL.id_nota, COL.id_victima))
    bajadas = set()
    for f in av.AMPLIADA.glob("descargas_nucleo_*.csv"):
        x = lee(f); bajadas |= set(x[(x.http == "200") & (x.desde_cache == "0")].id_nota)
    fm = av.AMPLIADA / "mapas_evidencia_nueva.csv"
    MP = lee(fm) if fm.exists() else pd.DataFrame(columns=["id_nota", "id_caso"])
    mapa = set(zip(MP.id_nota, MP.id_caso))
    # notas bajadas para las celdas que pasan a observadas por un mapa recuperado (a3c_descargar_mapas.py)
    notas_mapa = set()
    for f in av.AMPLIADA.glob("descargas_mapas_*.csv"):
        x = lee(f); notas_mapa |= set(x[(x.http == "200") & (x.desde_cache == "0")].id_nota)
    sal, leidos, nuevos_reg = {}, [], []
    for anio in av.ANIOS:
        f0 = av.COD / f"pares_base_{anio}_ampliadas3.csv"
        F0 = pd.read_csv(av.RESPALDO / "codificacion_v10" / f0.name, dtype=str, keep_default_na=False)   # estado tras la dirigida
        P = c07.cargar_pares(anio)
        # 2. ampliadas no registradas en celdas que no son 1 en la base dirigida
        no1 = set(map(tuple, Cd[(Cd.anio == anio) & (Cd.capa == "nacional") & (Cd.codigo_celda != "1")][["id_victima", "medio"]].values))
        A = pd.read_csv(av.INST / f"candidatas_ampliadas_{anio}.csv", dtype=str)
        A["p"] = A.prioridad.astype(float).astype(int)
        A = A[A.p <= 3].assign(id_caso=lambda d: d.ids.str.split(";")).explode("id_caso")
        ya = set(zip(P.id_victima, P.url_canonica)) | set(zip(F0.id_victima, F0.url_canonica))
        A = A[[(i, m) in no1 and (i, u) not in ya for i, m, u in zip(A.id_caso, A.medio, A.url_canonica)]]
        A = A.assign(tipo="ampliada", regla="", cierta="", prioridad=10 + A.p, prioridad_ampliada=A.p.astype(str))
        A = A[["id_caso", "medio", "url", "url_canonica", "tipo", "regla", "cierta", "fecha", "fuente_fecha", "prioridad", "prioridad_ampliada"]]
        A["id_nota"] = A.url.map(id_nota); A = A.rename(columns={"id_caso": "id_victima"})
        no_reg = set(zip(A.id_nota, A.id_victima))
        P = pd.concat([P, A], ignore_index=True).sort_values("prioridad").drop_duplicates(["id_nota", "id_victima"]).reset_index(drop=True)
        Q, info, _ = c07.vuelta(anio, P, V, O, con_red=False)
        fq = av.AMPLIADA / f"c07_sin_restringir_{anio}.csv"
        Q.drop(columns=["uno", "codigo_B_previo"]).to_csv(fq, index=False)
        Qs = pd.read_csv(fq, dtype=str, keep_default_na=False)
        k0 = list(zip(F0.id_nota, F0.id_victima)); kq = list(zip(Qs.id_nota, Qs.id_victima))
        d = {"c07_hoy": {k: info[k] for k in ("pares", "pares_leidos", "celdas", "celdas_con_1")},
             "pares_archivo_previo": len(F0), "pares_c07_hoy": len(Qs), "pares_solo_en_el_archivo_previo": len(set(k0) - set(kq)),
             "pares_nuevos_de_c07_hoy": len(set(kq) - set(k0)), "mismas_columnas": list(F0.columns) == list(Qs.columns)}
        Qi = Qs.set_index(["id_nota", "id_victima"])
        F = F0.copy(); idx = pd.MultiIndex.from_arrays([F.id_nota, F.id_victima])
        en_q = pd.Series(idx.isin(Qi.index), index=F.index)
        qa = Qi.reindex(idx)
        era_leida = F.leida.isin(["1", "1.0"])
        q_leida = pd.Series(qa.leida.isin(["1", "1.0"]).to_numpy(), index=F.index)
        nuevas = ~era_leida & q_leida
        colA = ["leida"] + [c for c in F.columns if c == "codigo_A" or c.startswith("A_")]
        viejas = era_leida & en_q
        dif_cols = {c: int((F.loc[viejas, c].to_numpy() != qa[c][viejas.to_numpy()].to_numpy()).sum()) for c in colA}
        d["pares_ya_leidos_donde_c07_hoy_escribiria_otra_cosa"] = {c: n for c, n in dif_cols.items() if n}
        d["pares_ya_leidos_que_c07_hoy_daria_por_no_leidos"] = int((viejas & ~q_leida).sum())
        for c in colA:
            F.loc[nuevas, c] = qa[c][nuevas.to_numpy()].to_numpy()
        # filas nuevas (ampliadas no registradas y pares de mapas recuperados), al final, con las columnas del archivo
        s0 = set(k0)
        nq = Qs[[k not in s0 for k in kq]].reindex(columns=F.columns)
        F = pd.concat([F, nq], ignore_index=True)
        F.to_csv(f0, index=False)
        nuevos_reg.append(nq[["id_nota", "id_victima", "medio", "tipo", "prioridad_ampliada", "leida"]].assign(
            anio=anio, origen=["mapa_recuperado" if x in mapa else "no_registrada" if x in no_reg else "otra" for x in zip(nq.id_nota, nq.id_victima)]))
        nuevas = pd.concat([nuevas, nq.leida.isin(["1", "1.0"])], ignore_index=True)
        G = F[nuevas].copy()
        k = list(zip(G.id_nota, G.id_victima))
        G["procedencia"] = ["mapa_recuperado" if ((a, b) in mapa or a in notas_mapa) else "colateral" if (a, b) in colat
                            else "nucleo_completo" if (a in bajadas or (a, b) in no_reg) else "otra" for a, b in k]
        G["fila_nueva"] = [int(x not in s0) for x in k]
        cn = Cd[(Cd.anio == anio) & (Cd.capa == "nacional")].set_index(["id_victima", "medio"]).codigo_celda
        G["codigo_celda_dirigida"] = [cn.get((v, m), "") for v, m in zip(G.id_victima, G.medio)]
        d["filas_nuevas"] = {"total": len(nq), "ampliadas_no_registradas": int(sum(x in no_reg for x in zip(nq.id_nota, nq.id_victima))),
                             "de_mapas_recuperados": int(sum(x in mapa for x in zip(nq.id_nota, nq.id_victima))),
                             "leidas_hoy": int(nq.leida.isin(["1", "1.0"]).sum())}
        d["leidos_hoy"] = {"pares": len(G), "por_procedencia": G.procedencia.value_counts().to_dict(),
                           "por_tipo": G.tipo.value_counts().to_dict(), "codigo_A": G.codigo_A.value_counts().to_dict(),
                           "A_1_por_procedencia": G[G.codigo_A == "1"].procedencia.value_counts().to_dict(),
                           "A_1_por_medio": G[G.codigo_A == "1"].medio.value_counts().to_dict(),
                           "por_codigo_celda_dirigida": G.codigo_celda_dirigida.value_counts().to_dict(),
                           "celdas_con_algun_A_1": int(G[G.codigo_A == "1"].groupby(["id_victima", "medio"]).ngroups),
                           "victimas_con_algun_A_1": int(G[G.codigo_A == "1"].id_victima.nunique())}
        d["siguen_sin_leer_en_2024_2025"] = int((~F.leida.isin(["1", "1.0"])).sum())
        leidos.append(G[["id_nota", "id_victima", "medio", "tipo", "prioridad_ampliada", "codigo_A", "procedencia", "fila_nueva",
                         "codigo_celda_dirigida"]].assign(anio=anio))
        sal[anio] = d
        print(anio, json.dumps(d, ensure_ascii=False), flush=True)
    pd.concat(leidos).to_csv(av.AMPLIADA / "pares_leidos_ampliada.csv", index=False)
    pd.concat(nuevos_reg).to_csv(av.AMPLIADA / "pares_registrados_ampliada.csv", index=False)
    (av.AMPLIADA / "lectura_A.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
