# a6c_unir_B.py: lleva los códigos B de la ampliación a los archivos que lee c07b_pares.py, sin cambiar ningún código anterior.
# Copia de dirigida_v12\d6c_unir_B.py para 2024 y 2025 nacionales: las ampliadas se AGREGAN al final de pares_B_ampl_<anio>.csv;
# los pares del instrumento y extra, al final de pares_B_<anio>.csv. Ninguno de esos pares tenía fila de B (no se habían leído):
# se comprueba. Siempre parte de los archivos del respaldo de esta ampliación (estado tras la dirigida): se puede volver a correr sin
# duplicar. Comprueba versión, huella y modelo de cada fila.
# Salida de conteos: intermedios\ampliada_v12\B_union.json. Uso: python -I a6c_unir_B.py
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import av_comun as av

R = av.RESPALDO / "codificacion_v10"
sal = {}
for anio in av.ANIOS:
    f = av.AMPLIADA / f"pares_B_{anio}.csv"
    x = pd.read_csv(f, dtype=str, keep_default_na=False) if f.exists() else pd.DataFrame()
    if len(x):
        assert ((x.B_version == "b_v3") & (x.B_huella == av.HUELLA_B) & (x.B_digest == av.DIGEST_B) | (x.codigo_B == "")).all(), f"versión de B en {anio}"
    L = pd.read_csv(av.AMPLIADA / f"lista_B_{anio}.csv", dtype=str)
    d = {"pares_en_la_lista": len(L), "con_fila_de_B": len(x),
         "sin_codigo_o_con_problemas": int(((x.codigo_B == "") | (x.B_problemas != "")).sum()) if len(x) else 0,
         "codigo_B": x.codigo_B.value_counts().to_dict() if len(x) else {}}
    previos = [pd.read_csv(R / g, dtype=str, keep_default_na=False)[["id_nota", "id_victima"]] for g in
               (f"pares_B_ampl_{anio}.csv", f"pares_B_resto_{anio}.csv", f"pares_B_{anio}.csv") if (R / g).exists()]
    ya = set(map(tuple, pd.concat(previos).values))
    for tipo_amp, arch in ((True, f"pares_B_ampl_{anio}.csv"), (False, f"pares_B_{anio}.csv")):
        A0 = pd.read_csv(R / arch, dtype=str, keep_default_na=False)
        g = x.merge(L[["id_nota", "id_victima", "tipo"]], on=["id_nota", "id_victima"], how="left") if len(x) else pd.DataFrame(columns=["tipo"])
        g = g[(g.tipo == "ampliada") == tipo_amp].drop(columns="tipo")
        # un par que ya tenía fila de B (una corrida anterior lo registró y lo codificó) conserva su fila: no se duplica
        dup = pd.Series([(a, b) in ya for a, b in zip(g.id_nota, g.id_victima)], index=g.index, dtype=bool)
        if dup.any():
            prev = pd.concat([pd.read_csv(R / h, dtype=str, keep_default_na=False) for h in
                              (f"pares_B_ampl_{anio}.csv", f"pares_B_resto_{anio}.csv", f"pares_B_{anio}.csv") if (R / h).exists()])
            pv = prev.drop_duplicates(["id_nota", "id_victima"], keep="last").set_index(["id_nota", "id_victima"]).codigo_B
            iguales = sum(pv.get((a, b)) == c for a, b, c in zip(g[dup].id_nota, g[dup].id_victima, g[dup].codigo_B))
            d[f"{arch}_pares_que_ya_tenian_B"] = {"pares": int(dup.sum()), "mismo_codigo_hoy": int(iguales)}
        g = g[~dup]
        pd.concat([A0, g.reindex(columns=A0.columns)], ignore_index=True).to_csv(av.COD / arch, index=False)
        d[arch] = {"filas_antes": len(A0), "agregadas": len(g)}
    sal[anio] = d
(av.AMPLIADA / "B_union.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(sal, indent=1, ensure_ascii=False))
