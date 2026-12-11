# c07b_pares.py: tabla final de pares de un anio y verdad por celda con la funcion del instrumento v10 (verdad.py).
# Entradas: codificacion_v10\pares_base_<anio>[_ampliadas3].csv (c07: pares de la evidencia y de la busqueda ampliada, leida,
#           campos de A), pares_B_<anio>.csv y pares_B_ampl_<anio>.csv (c04), confirmacion_<anio>.csv (c07d),
#           adjudicacion_clave\*_adjudicado.csv (c06 unir), corpus_v10\notas.csv e instrumento_v10\celdas_<anio>.csv.
# Codigo final del par (codigo_final): el comun si A y B coinciden ("doble"); el del adjudicador si no ("adjudicado"); el de B si A
# no pudo codificar ("B"); en las candidatas ampliadas sin el nombre en el cuerpo, 0 o X segun la confirmacion por el cuerpo
# ("cuerpo"). Fuera de ventana: un 1 cuya fecha de publicacion (JSON-LD o meta) cae fuera de [t - 3, t + 21] se entrega como "F".
# Salidas: codificacion_v10\pares_<anio>.csv (sin texto ni nombres), codigos_v10_<anio>.csv (contrato de entrada de verdad.py:
#          id_caso, url_canonica, codigo, fuente, version, nombre_en_cuerpo), candidatas_v10_<anio>.csv y verdad_v10_<anio>.csv.
# Uso: python -I c07b_pares.py <anio>
import sys, importlib.util
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import numpy as np, pandas as pd
from cv_comun import COD, CORPUS, INST, RAIZ, cargar_victimas

anio = sys.argv[1]
REG = "--fuente" in sys.argv and sys.argv[sys.argv.index("--fuente") + 1] == "regional"
SUF = "_regional" if REG else ""
DIR_CEL = COD.parent / "medios_regionales" if REG else INST
fb = COD / f"pares_base_{anio}{SUF}_ampliadas3.csv"
P = pd.read_csv(fb if fb.exists() else COD / f"pares_base_{anio}{SUF}.csv", dtype=str).fillna("")
P = P.replace(r"^(-?\d+)\.0$", r"\1", regex=True)          # enteros que la union con faltantes dejo como 1.0
Bs = [pd.read_csv(COD / f, dtype=str).fillna("") for f in (f"pares_B_ampl_{anio}{SUF}.csv", f"pares_B_resto_{anio}{SUF}.csv", f"pares_B_{anio}{SUF}.csv") if (COD / f).exists()]
B = pd.concat(Bs).drop_duplicates(["id_nota", "id_victima"], keep="last") if Bs else pd.DataFrame(columns=["id_nota", "id_victima", "codigo_B"])
B = B.drop(columns=[c for c in ("fuente_texto", "codigo_A") if c in B.columns])
P = P.drop(columns=[c for c in P.columns if c.startswith("B_") or c == "codigo_B"]).merge(B, on=["id_nota", "id_victima"], how="left").fillna("")
fc = COD / f"confirmacion_{anio}{SUF}.csv"
Cf = pd.read_csv(fc, dtype=str)[["id_nota", "id_victima", "confirmacion", "nombre_en_cuerpo"]] if fc.exists() else pd.DataFrame(columns=["id_nota", "id_victima", "confirmacion", "nombre_en_cuerpo"])
P = P.merge(Cf, on=["id_nota", "id_victima"], how="left").fillna("")
adj = [pd.read_csv(f, dtype=str) for f in sorted((COD / "adjudicacion_clave").glob("*_adjudicado.csv"))] if (COD / "adjudicacion_clave").exists() else []
J = pd.concat(adj) if adj else pd.DataFrame(columns=["id_nota", "id_victima", "codigo_adjudicado", "gana", "parrafo", "par"])
# Cierre de la v10 (1-dic-2026): primero los códigos válidos y después los duplicados. c06 unir escribe todos los pares de la clave,
# también los que quedaron sin respuesta (código vacío); si se quitaban antes los duplicados, una fila sin respuesta de una tanda
# posterior borraba la adjudicación válida del mismo par en otra tanda (eval o perdidas).
J = J[J.codigo_adjudicado.isin(["1", "M", "0", "X"])].drop_duplicates(["id_nota", "id_victima"], keep="last")
J = J.rename(columns={"parrafo": "adj_parrafo", "par": "adj_par", "gana": "adj_gana"})[["id_nota", "id_victima", "codigo_adjudicado", "adj_gana", "adj_parrafo", "adj_par"]]
P = P.merge(J, on=["id_nota", "id_victima"], how="left").fillna("")
leida = P.leida == "1"
acuerdo = leida & (P.codigo_A != "") & (P.codigo_A == P.codigo_B)
amp_sin_nombre = leida & (P.tipo == "ampliada") & (P.codigo_B == "") & P.confirmacion.isin(["no", "identifica_sin_nombre"])
P["fuente_codigo"] = np.select(
    [acuerdo, leida & (P.codigo_B != "") & (P.codigo_A != "") & (P.codigo_adjudicado != ""), leida & (P.codigo_B != "") & (P.codigo_A == ""),
     amp_sin_nombre, leida & (P.codigo_B != "") & (P.codigo_A != "") & (P.codigo_A != P.codigo_B), leida & (P.codigo_B == "")],
    ["doble", "adjudicado", "B", "cuerpo", "pendiente_adjudicacion", "pendiente_B"], default="")
P["codigo_final"] = np.select([P.fuente_codigo == "doble", P.fuente_codigo == "adjudicado", P.fuente_codigo == "B", P.fuente_codigo == "cuerpo"],
                              [P.codigo_A, P.codigo_adjudicado, P.codigo_B, np.where(P.confirmacion == "no", "0", "X")], default="")
# fuera de ventana por la fecha de publicacion de la propia nota
N = pd.read_csv(CORPUS / "notas.csv", dtype=str).fillna("")
fp = dict(zip(N.id_nota, N.fecha_publicacion)); ff = dict(zip(N.id_nota, N.fuente_fecha)); ft = dict(zip(N.id_nota, N.fuente_texto))
V = cargar_victimas()
P["fecha_publicacion"] = P.id_nota.map(fp).fillna(""); P["fuente_fecha"] = P.id_nota.map(ff).fillna(""); P["fuente_texto"] = P.id_nota.map(ft).fillna("")
fh = P.id_victima.map(V.fecha)
dias = [(pd.Timestamp(f) - h).days if f and pd.notna(h) else np.nan for f, h in zip(P.fecha_publicacion, fh)]
P["dias_desde_hecho"] = dias
P["fuera_ventana"] = [int(d < -3 or d > 21) if not np.isnan(d) and fu in ("ld_publicado", "og_publicado") else "" for d, fu in zip(dias, P.fuente_fecha)]
P["anio"] = anio
cols = ["id_nota", "id_victima", "medio", "anio", "url_canonica", "tipo", "regla", "cierta", "prioridad", "prioridad_ampliada", "leida",
        "fuente_texto", "fecha_publicacion", "fuente_fecha", "dias_desde_hecho", "fuera_ventana", "confirmacion", "nombre_en_cuerpo",
        "codigo_A", "A_forma_nombre", "A_posiciones", "A_posiciones_total", "A_tokens_fuertes", "A_parrafo", "A_termino_muerte",
        "A_municipio_en_texto", "A_sin_nombre_rol_lugar", "A_otras_victimas", "A_otras_ids",
        "codigo_B", "B_codigo_crudo", "B_regla_sin_nombre", "B_nombra", "B_es_otra_victima", "B_apellido_coincide", "B_ficha_mismo_hecho",
        "B_parrafo", "B_trata_muerte", "B_otras_victimas", "B_rol_nombrado", "B_responsable", "B_atribuye", "B_voces", "B_estigma",
        "B_quien_estigma", "B_agencia", "B_organizacion_social", "B_hecho_colectivo", "B_replica_agencia", "B_formato", "B_problemas",
        "B_segundos", "B_truncado", "B_version", "B_huella", "B_modelo", "B_digest",
        "codigo_adjudicado", "adj_gana", "adj_parrafo", "adj_par", "fuente_codigo", "codigo_final"]
P.reindex(columns=cols).to_csv(COD / f"pares_{anio}{SUF}.csv", index=False)
# contrato de verdad.py
K = P[P.codigo_final != ""].copy()
K["codigo"] = np.where((K.codigo_final == "1") & (K.fuera_ventana.astype(str) == "1"), "F", K.codigo_final)
K = K.rename(columns={"id_victima": "id_caso", "fuente_codigo": "fuente"})
K["version"] = np.where(K.B_version != "", K.B_version + "_" + K.B_huella, "confirmar_por_cuerpo")
K[["id_caso", "url_canonica", "codigo", "fuente", "version", "nombre_en_cuerpo"]].to_csv(COD / f"codigos_v10_{anio}{SUF}.csv", index=False)
cand = P.rename(columns={"id_victima": "id_caso"})[["id_caso", "medio", "url_canonica", "tipo", "prioridad_ampliada"]].copy()
cand["prioridad_ampliada"] = pd.to_numeric(cand.prioridad_ampliada, errors="coerce")
cand.to_csv(COD / f"candidatas_v10_{anio}{SUF}.csv", index=False)
spec = importlib.util.spec_from_file_location("verdad", RAIZ / "02_datos" / "scripts" / "instrumento_v10" / "verdad.py")
vd = importlib.util.module_from_spec(spec); spec.loader.exec_module(vd)
C = pd.read_csv(DIR_CEL / f"celdas_{anio}.csv", dtype=str)
C["obs_estricta"] = C.obs_estricta.isin(["1", "True", "true", "1.0"])
pm = 3 if (cand.tipo == "ampliada").any() else None
Z = vd.verdad_celdas(C, cand, K[["id_caso", "url_canonica", "codigo", "fuente", "nombre_en_cuerpo"]], prioridad_max_ampliada=pm)
Z.to_csv(COD / f"verdad_v10_{anio}{SUF}.csv", index=False)
print(anio, "pares", len(P), "leidos", int(leida.sum()), P.fuente_codigo.value_counts().to_dict())
print("codigo final", P.codigo_final.value_counts().to_dict(), "fuera de ventana", int((P.fuera_ventana.astype(str) == "1").sum()))
print(Z.estado_verdad.value_counts().to_dict())
