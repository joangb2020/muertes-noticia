# a5b_confirmar_y_listas.py: después de a5_lectura_A.py, para 2024 y 2025 nacionales (copia de dirigida_v12\d5b sin La Opinión):
#   1. c07d_confirmar.py (sin editar): confirmación por el cuerpo de todos los pares leídos (da nombre_en_cuerpo). Las filas de los
#      pares que ya estaban leídos antes de esta ampliación deben salir iguales a las del respaldo; si alguna cambia, se conserva la vieja y
#      se cuenta (lo ya validado no se mueve).
#   2. c12_prioridad.py (sin editar): listas de trabajo de B con el criterio del cierre (van a B los pares del instrumento y extra y las
#      ampliadas con el nombre en el cuerpo; las ampliadas sin el nombre quedan en 0 o X por la confirmación).
#   3. Lista de B de esta ampliación: los pares leídos hoy que cumplen ese criterio (intermedios\ampliada_v12\lista_B_<anio>.csv).
# Salida de conteos: intermedios\ampliada_v12\confirmar_y_listas.json. Uso: python -I a5b_confirmar_y_listas.py
import sys, json, subprocess, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import av_comun as av

sal = {}
L = pd.read_csv(av.AMPLIADA / "pares_leidos_ampliada.csv", dtype=str).fillna("")
for anio in av.ANIOS:
    d = {}
    for guion in ("c07d_confirmar.py", "c12_prioridad.py"):
        r = subprocess.run([av.PY, "-I", "-u", str(av.CV / guion), anio], capture_output=True, text=True, cwd=str(av.CV))
        (av.AMPLIADA / "logs" / f"{guion[:-3]}_{anio}.log").write_text(r.stdout + r.stderr, encoding="utf-8")
        if r.returncode != 0:
            sys.exit(f"{guion} {anio} falló: ver logs")
        if guion.startswith("c07d"):
            fc = av.COD / f"confirmacion_{anio}.csv"
            C1 = pd.read_csv(fc, dtype=str, keep_default_na=False)
            C0 = pd.read_csv(av.RESPALDO / "codificacion_v10" / fc.name, dtype=str, keep_default_na=False)
            X = C0.merge(C1, on=["id_nota", "id_victima"], how="outer", suffixes=("_0", "_1"), indicator=True)
            amb = X[X._merge == "both"]
            dif = amb[(amb.confirmacion_0 != amb.confirmacion_1) | (amb.nombre_en_cuerpo_0 != amb.nombre_en_cuerpo_1) | (amb.sugerencia_0 != amb.sugerencia_1)]
            d["confirmacion"] = {"filas_antes": len(C0), "filas_hoy": len(C1), "nuevas": int((X._merge == "right_only").sum()),
                                 "de_antes_que_faltan_hoy": int((X._merge == "left_only").sum()), "de_antes_que_cambian": len(dif)}
            if len(dif) or (X._merge == "left_only").any():
                nuevas = C1.merge(C0[["id_nota", "id_victima"]], on=["id_nota", "id_victima"], how="left", indicator=True)
                pd.concat([C0, nuevas[nuevas._merge == "left_only"].drop(columns="_merge")]).to_csv(fc, index=False)
                d["confirmacion"]["se_conservan_las_filas_de_antes"] = True
                subprocess.run([av.PY, "-I", "-u", str(av.CV / "c12_prioridad.py"), anio], check=True, cwd=str(av.CV))
    C1 = pd.read_csv(av.COD / f"confirmacion_{anio}.csv", dtype=str, keep_default_na=False)
    g = L[L.anio == anio].merge(C1[["id_nota", "id_victima", "confirmacion", "nombre_en_cuerpo"]], on=["id_nota", "id_victima"], how="left").fillna("")
    aB = g[(g.tipo != "ampliada") | (g.nombre_en_cuerpo == "1")]
    pri = pd.read_csv(av.COD / f"pares_prioritarios_{anio}.csv", dtype=str); res = pd.read_csv(av.COD / f"pares_resto_{anio}.csv", dtype=str)
    enc12 = set(zip(pri.id_nota, pri.id_victima)) | set(zip(res.id_nota, res.id_victima))
    assert all((a, b) in enc12 for a, b in zip(aB.id_nota, aB.id_victima)), "un par de la lista de B no está en las listas de c12"
    aB[["id_nota", "id_victima", "tipo", "procedencia", "medio"]].to_csv(av.AMPLIADA / f"lista_B_{anio}.csv", index=False)
    d["leidos_hoy"] = len(g)
    d["confirmacion_de_los_leidos_hoy"] = pd.crosstab(g.tipo, g.confirmacion).to_dict()
    d["a_B"] = {"pares": len(aB), "por_tipo": aB.tipo.value_counts().to_dict(), "por_procedencia": aB.procedencia.value_counts().to_dict(),
                "por_medio": aB.medio.value_counts().to_dict(), "con_A_1": int((aB.codigo_A == "1").sum()),
                "en_celdas_que_ya_son_1": int((aB.codigo_celda_dirigida == "1").sum())}
    d["ampliadas_sin_nombre_que_quedan_por_el_cuerpo"] = {"0 (no)": int(((g.tipo == "ampliada") & (g.confirmacion == "no")).sum()),
                                                          "X (identifica sin nombre)": int(((g.tipo == "ampliada") & (g.confirmacion == "identifica_sin_nombre")).sum())}
    d["A_1_sin_nombre_en_cuerpo_ampliadas"] = int(((g.tipo == "ampliada") & (g.codigo_A == "1") & (g.nombre_en_cuerpo != "1")).sum())
    sal[anio] = d
    print(anio, json.dumps(d, ensure_ascii=False), flush=True)
(av.AMPLIADA / "confirmar_y_listas.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
