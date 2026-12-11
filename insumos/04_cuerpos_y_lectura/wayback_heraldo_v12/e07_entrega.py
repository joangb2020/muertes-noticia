# e07_entrega.py: entrega de la lectura de El Heraldo en el archivo de Internet. Sin red. Une la evidencia (e04), las páginas intentadas (e06) y los códigos A (e06) en
#   pares_candidatos.csv  una fila por par (víctima del conjunto, nota archivada), columnas de pares_v10.csv hasta donde aplica más
#                         las del segundo instrumento; sin dirección ni titular (la clave de caché lleva a la página archivada)
#   celdas_wayback.csv    una fila por celda del conjunto con conteos y la marca propuesta
#   lista_B.csv           pares que deben ir a B con el criterio del cierre (id_nota, id_victima)
#   resumen_entrega.json  conteos del informe
# Uso: python -I e07_entrega.py
import sys, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from e2_comun import *

COB = {"cobertura_segundo": 0.62, "cobertura_segundo_ic95": "0.58-0.66", "cobertura_segundo_union": 0.67}
LECT = {1, 2, 3, 11, 12, 13}


def main():
    E = pd.read_csv(SAL / "evidencia_LOCAL.csv", dtype=str, keep_default_na=False)
    E["prioridad"] = E.prioridad.astype(int)
    PG = pd.read_csv(SAL / "paginas.csv", dtype=str, keep_default_na=False) if (SAL / "paginas.csv").exists() else pd.DataFrame(columns=["id_nota", "http"])
    PA = pd.read_csv(SAL / "pares_A.csv", dtype=str, keep_default_na=False) if (SAL / "pares_A.csv").exists() else pd.DataFrame(columns=["id_nota", "id_victima"])
    ok = PG[PG.http == "200"].drop_duplicates("id_nota", keep="last").set_index("id_nota")
    ult = PG.drop_duplicates("id_nota", keep="last").set_index("id_nota")
    conj = pd.read_csv(SAL / "conjunto.csv", dtype=str, keep_default_na=False)
    PA = PA.drop_duplicates(["id_nota", "id_victima"], keep="last")
    P = E.merge(PA, on=["id_nota", "id_victima"], how="left").fillna("")
    P["fuente_fecha_estimada"] = P.fuente_fecha                  # ruta, reloj_id o captura (e03); la de la página va en fuente_fecha
    P["medio"], P["anio"], P["capa"] = "heraldo", "2024", "nacional"
    P["clave_cache"] = [ok.clave_cache.get(i, ult.clave_cache.get(i, "")) if len(PG) else "" for i in P.id_nota]
    P["captura"] = P.timestamp.str[:8]
    P["http_pagina"] = P.id_nota.map(ult.http).fillna("") if len(PG) else ""
    P["fuente_texto"] = P.id_nota.map(ok.fuente_texto).fillna("") if len(ok) else ""
    P["fecha_publicacion"] = P.id_nota.map(ok.fecha_publicacion).fillna("") if len(ok) else ""
    P["fuente_fecha"] = P.id_nota.map(ok.fuente_fecha).fillna("") if len(ok) else ""
    P["palabras"] = P.id_nota.map(ok.palabras).fillna("") if len(ok) else ""
    P["error_pagina"] = P.id_nota.map(ok.error).fillna("") if len(ok) else ""
    P["leida"] = ((P.fuente_texto != "") & (P.codigo_A != "")).astype(int)
    d = pd.to_numeric(P.dias_desde_hecho, errors="coerce")
    P["fuera_ventana"] = [int(x < -3 or x > 21) if not np.isnan(x) and f in ("ld_publicado", "og_publicado") else "" for x, f in zip(d, P.fuente_fecha)]
    # estado de lectura del par
    a_leer = P.prioridad.isin(LECT | {4, 5})                     # se leyó hasta la prioridad 5 del instrumento y 3 de la ampliada
    cel1 = set(P[(P.leida == 1) & (P.codigo_A == "1")].id_victima)
    P["estado_lectura"] = np.select(
        [P.leida == 1, (P.http_pagina == "200") & (P.leida == 0), (P.http_pagina != "") & (P.http_pagina != "200"),
         a_leer & P.id_victima.isin(cel1), a_leer, ~a_leer],
        ["leida", "sin_texto_legible", "fallo_http", "celda_ya_con_A1", "sin_bajar_cupo", "fuera_del_corte"], default="")
    # criterio del cierre para B (c07d y c12): instrumento y extra leídos; ampliadas leídas solo con el nombre en el cuerpo
    P["va_a_B"] = ((P.leida == 1) & ((P.tipo != "ampliada") | (P.nombre_en_cuerpo == "1"))).astype(int)
    abiertas = set(P.id_victima) - cel1
    P["prioritario_B"] = ((P.va_a_B == 1) & ((P.codigo_A == "1") | P.id_victima.isin(abiertas))).astype(int)
    amp_sin = (P.leida == 1) & (P.tipo == "ampliada") & (P.nombre_en_cuerpo != "1")
    P["codigo_cuerpo"] = np.where(amp_sin, np.where(P.confirmacion == "no", "0", "X"), "")
    P["fuente_codigo"] = np.where(amp_sin, "cuerpo", np.where(P.va_a_B == 1, "pendiente_B", ""))
    P["codigo_final"] = P.codigo_cuerpo
    P["fuente_segundo"] = "wayback"; P["segundo_instrumento"] = "wayback_cdx"; P["tipo_hueco"] = "migracion"
    for k, v in COB.items(): P[k] = v
    P = P.rename(columns={"forma": "forma_url", "fecha_est": "fecha_estimada", "motivo": "motivo_instrumento"})
    cols = ["id_nota", "id_victima", "medio", "anio", "capa", "tipo", "regla", "cierta", "prioridad", "prioridad_ampliada", "leida",
            "fuente_texto", "fecha_publicacion", "fuente_fecha", "dias_desde_hecho", "fuera_ventana", "confirmacion", "nombre_en_cuerpo",
            "codigo_A", "A_forma_nombre", "A_posiciones", "A_posiciones_total", "A_tokens_fuertes", "A_parrafo", "A_termino_muerte",
            "A_municipio_en_texto", "A_sin_nombre_rol_lugar", "A_otras_victimas", "A_otras_ids", "codigo_B", "fuente_codigo", "codigo_final",
            "va_a_B", "prioritario_B", "codigo_cuerpo", "clave_cache", "captura", "forma_url", "fecha_estimada", "seccion", "http_pagina",
            "palabras", "error_pagina", "estado_lectura", "sin_nota", "motivo_instrumento", "fuente_segundo", "segundo_instrumento",
            "tipo_hueco", "cobertura_segundo", "cobertura_segundo_ic95", "cobertura_segundo_union", "fuente_fecha_estimada"]
    P["codigo_B"] = ""
    P = P.sort_values(["id_victima", "prioridad", "id_nota"])
    P[cols].to_csv(SAL / "pares_candidatos.csv", index=False)
    P[P.va_a_B == 1][["id_nota", "id_victima", "prioritario_B"]].to_csv(SAL / "lista_B.csv", index=False)
    # celdas
    C = conj.copy()
    g = P.groupby("id_victima")
    C["n_pares_wayback"] = C.id_victima.map(g.size()).fillna(0).astype(int)
    C["n_pares_hasta_p3"] = C.id_victima.map(P[P.prioridad.isin(LECT)].groupby("id_victima").size()).fillna(0).astype(int)
    C["n_leidos_wayback"] = C.id_victima.map(P[P.leida == 1].groupby("id_victima").size()).fillna(0).astype(int)
    C["n_A1_wayback"] = C.id_victima.map(P[(P.leida == 1) & (P.codigo_A == "1")].groupby("id_victima").size()).fillna(0).astype(int)
    C["n_A1_en_ventana"] = C.id_victima.map(P[(P.leida == 1) & (P.codigo_A == "1") & (P.fuera_ventana.astype(str) != "1")].groupby("id_victima").size()).fillna(0).astype(int)
    C["n_sin_bajar"] = C.id_victima.map(P[P.estado_lectura.isin(["sin_bajar_cupo", "fallo_http"])].groupby("id_victima").size()).fillna(0).astype(int)
    C["marca_propuesta"] = np.where(C.n_A1_en_ventana > 0, "1 si B o el adjudicador lo confirman (fuente_codigo = wayback)", "NA_sin_archivo")
    C["tipo_hueco"] = "migracion"; C["segundo_instrumento"] = "wayback_cdx"
    for k, v in COB.items(): C[k] = v
    C.to_csv(SAL / "celdas_wayback.csv", index=False)
    cnt = lambda s: {str(k): int(v) for k, v in collections.Counter(s).items()}
    L = P[P.leida == 1]; A1 = L[L.codigo_A == "1"]
    res = {"pares": len(P), "notas": int(P.id_nota.nunique()), "pares_por_prioridad": cnt(P.prioridad),
           "estado_lectura_pares": cnt(P.estado_lectura),
           "notas_hasta_p3": int(P[P.prioridad.isin(LECT)].id_nota.nunique()),
           "notas_hasta_p3_leidas": int(P[P.prioridad.isin(LECT) & (P.leida == 1)].id_nota.nunique()),
           "notas_hasta_p3_no_bajadas_por_celda_con_A1": int(P[P.prioridad.isin(LECT) & (P.estado_lectura == "celda_ya_con_A1")].id_nota.nunique() - P[P.prioridad.isin(LECT) & (P.leida == 1) & P.id_nota.isin(P[P.estado_lectura == "celda_ya_con_A1"].id_nota)].id_nota.nunique()),
           "notas_hasta_p3_sin_bajar_cupo": int(P[P.prioridad.isin(LECT) & (P.estado_lectura == "sin_bajar_cupo")].id_nota.nunique()),
           "paginas_intentadas": int(PG.id_nota.nunique()), "paginas_http": cnt(PG.drop_duplicates("id_nota", keep="last").http),
           "paginas_con_texto": int((ok.fuente_texto != "").sum()) if len(ok) else 0,
           "paginas_por_fuente_fecha": cnt(ok.fuente_fecha) if len(ok) else {}, "paginas_errores": cnt(ok.error) if len(ok) else {},
           "pares_leidos": len(L), "codigo_A_leidos": cnt(L.codigo_A),
           "pares_A1": len(A1), "pares_A1_fuera_ventana": int((A1.fuera_ventana.astype(str) == "1").sum()),
           "celdas_con_A1": int(A1.id_victima.nunique()), "celdas_con_A1_en_ventana": int((C.n_A1_en_ventana > 0).sum()),
           "celdas_con_A1_sin_nota": int(A1[A1.sin_nota == "1"].id_victima.nunique()),
           "pares_A1_por_tipo": cnt(A1.tipo), "confirmacion_leidos": cnt(L.confirmacion),
           "pares_a_B": int(P.va_a_B.sum()), "pares_a_B_prioritarios": int(P.prioritario_B.sum()),
           "pares_codigo_por_cuerpo": cnt(P[P.codigo_cuerpo != ""].codigo_cuerpo),
           "celdas": len(C), "celdas_sin_nota": int((C.sin_nota == "1").sum()), "celdas_leidas": int((C.n_leidos_wayback > 0).sum()),
           "celdas_con_candidatas_sin_bajar": int((C.n_sin_bajar > 0).sum())}
    (SAL / "resumen_entrega.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
