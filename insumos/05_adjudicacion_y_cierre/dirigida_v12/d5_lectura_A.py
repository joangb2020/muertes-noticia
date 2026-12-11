# d5_lectura_A.py: codificador A (reglas) sobre las notas recién bajadas, SOLO en las celdas de los bloques B y D.
# Usa las funciones de c07_ciclo.py sin editarlo (cargar_pares y vuelta sin red, con --ampliadas 3, como en el cierre): registra las
# candidatas, extrae lo que hay en la caché (c02, plantillas congeladas) y codifica A en los pares legibles. Dos diferencias con
# correr c07 tal cual, las dos para que la lectura sea dirigida y lo demás no se mueva:
#   1. c07 marcaría como leídos TODOS los pares de una nota que ya tiene texto. Las notas bajadas hoy son también candidatas de
#      otras celdas que no son de los bloques; esos pares se dejan como estaban (sin leer). Se cuentan.
#   2. Las filas de los pares que no son del conjunto se conservan byte a byte de pares_base_<anio>_ampliadas3.csv (el archivo del
#      cierre). Se cuenta en cuántas c07 habría escrito hoy algo distinto (no se aplican).
# Salidas: codificacion_v10\pares_base_<anio>_ampliadas3.csv (solo cambian las filas del conjunto que ahora tienen texto),
#          dirigida_v12\c07_sin_restringir_<anio>.csv (lo que c07 habría escrito, para auditar), dirigida_v12\lectura_A.json (conteos)
#          y dirigida_v12\pares_leidos_dirigida.csv (pares del conjunto leídos hoy, con su código A).
# Uso: python -I d5_lectura_A.py
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dv_comun as dv
sys.path.insert(0, str(dv.CV))
import pandas as pd


def main():
    import c07_ciclo as c07
    from cv_comun import cargar_victimas
    from c03_codificador_A import Otras
    c07.AMPLIADAS = 3
    V = cargar_victimas(); O = Otras(V)
    S = pd.read_csv(dv.DIRIGIDA / "pares_dirigida.csv", dtype=str).fillna("")
    conj = set(zip(S.id_nota, S.id_victima))
    bloque = {(a, b): c for a, b, c in zip(S.id_nota, S.id_victima, S.bloque)}
    sal, leidos = {}, []
    for anio in dv.ANIOS:
        f0 = dv.COD / f"pares_base_{anio}_ampliadas3.csv"
        frs = dv.RESPALDO / "codificacion_v10" / f0.name
        F0 = pd.read_csv(frs, dtype=str, keep_default_na=False)                 # siempre se parte del archivo del cierre
        P = c07.cargar_pares(anio)
        Q, info, _ = c07.vuelta(anio, P, V, O, con_red=False)
        fq = dv.DIRIGIDA / f"c07_sin_restringir_{anio}.csv"
        Q.drop(columns=["uno", "codigo_B_previo"]).to_csv(fq, index=False)       # exactamente lo que c07 escribiría
        Qs = pd.read_csv(fq, dtype=str, keep_default_na=False)
        k0 = list(zip(F0.id_nota, F0.id_victima)); kq = list(zip(Qs.id_nota, Qs.id_victima))
        d = {"c07_hoy": {k: info[k] for k in ("pares", "pares_leidos", "celdas", "celdas_con_1")},
             "pares_archivo_del_cierre": len(F0), "pares_c07_hoy": len(Qs),
             "pares_solo_en_el_cierre": len(set(k0) - set(kq)), "pares_solo_en_c07_hoy": len(set(kq) - set(k0)),
             "mismas_columnas": list(F0.columns) == list(Qs.columns)}
        Qi = Qs.set_index(["id_nota", "id_victima"])
        F = F0.copy(); idx = pd.MultiIndex.from_arrays([F.id_nota, F.id_victima])
        en_q = idx.isin(Qi.index)
        qa = Qi.reindex(idx)                                                     # Q alineado con F0 (NaN si el par no está en Q)
        es_conj = pd.Series([k in conj for k in k0], index=F.index)
        era_leida = F.leida.isin(["1", "1.0"])
        q_leida = pd.Series(qa.leida.isin(["1", "1.0"]).to_numpy(), index=F.index)
        nuevas = es_conj & ~era_leida & q_leida                                  # pares del conjunto que hoy tienen texto
        colA = ["leida"] + [c for c in F.columns if c == "codigo_A" or c.startswith("A_")]
        # controles sobre lo que NO se toca
        viejas = era_leida & pd.Series(en_q, index=F.index)
        dif_cols = {c: int((F.loc[viejas, c].to_numpy() != qa[c][viejas.to_numpy()].to_numpy()).sum()) for c in colA}
        d["pares_ya_leidos_donde_c07_hoy_escribiria_otra_cosa"] = {c: n for c, n in dif_cols.items() if n}
        d["pares_ya_leidos_que_c07_hoy_daria_por_no_leidos"] = int((era_leida & pd.Series(en_q, index=F.index) & ~q_leida).sum())
        arrastre = ~es_conj & ~era_leida & q_leida
        d["pares_de_otras_celdas_con_texto_que_se_dejan_sin_leer"] = int(arrastre.sum())
        d["de_ellos_con_codigo_A_1"] = int((arrastre & pd.Series((qa.codigo_A == "1").to_numpy(), index=F.index)).sum())
        d["celdas_de_esos_pares"] = int(F[arrastre].groupby(["id_victima", "medio"]).ngroups)
        for c in colA:
            F.loc[nuevas, c] = qa[c][nuevas.to_numpy()].to_numpy()
        F.to_csv(f0, index=False)
        G = F[es_conj].copy(); G["bloque"] = [bloque[(a, b)] for a, b in zip(G.id_nota, G.id_victima)]
        G["leida_hoy"] = nuevas[es_conj].astype(int)
        d["conjunto"] = {"pares": int(es_conj.sum()), "leidos_hoy": int(nuevas.sum()), "siguen_sin_leer": int((es_conj & ~F.leida.isin(["1", "1.0"])).sum()),
                         "codigo_A_de_los_leidos_hoy": G[G.leida_hoy == 1].codigo_A.value_counts().to_dict(),
                         "por_bloque": {b: {"pares": len(g), "leidos_hoy": int(g.leida_hoy.sum()),
                                            "A_1": int(((g.leida_hoy == 1) & (g.codigo_A == "1")).sum())} for b, g in G.groupby("bloque")},
                         "leidos_hoy_por_medio": G[G.leida_hoy == 1].medio.value_counts().to_dict(),
                         "A_1_por_medio": G[(G.leida_hoy == 1) & (G.codigo_A == "1")].medio.value_counts().to_dict(),
                         "celdas_con_algun_A_1": int(G[(G.leida_hoy == 1) & (G.codigo_A == "1")].groupby(["id_victima", "medio"]).ngroups),
                         "victimas_con_algun_A_1": int(G[(G.leida_hoy == 1) & (G.codigo_A == "1")].id_victima.nunique())}
        leidos.append(G[G.leida_hoy == 1][["id_nota", "id_victima", "medio", "bloque", "tipo", "prioridad_ampliada", "codigo_A"]].assign(anio=anio))
        sal[anio] = d
        print(anio, json.dumps(d, ensure_ascii=False), flush=True)
    pd.concat(leidos).to_csv(dv.DIRIGIDA / "pares_leidos_dirigida.csv", index=False)
    (dv.DIRIGIDA / "lectura_A.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
