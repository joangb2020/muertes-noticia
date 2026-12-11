# d5b_confirmar_y_listas.py: después de d5_lectura_A.py. Para 2024 y 2025:
#   1. c07d_confirmar.py (sin editar): confirmación por el cuerpo de todos los pares leídos; da nombre_en_cuerpo.
#      Control: las filas de los pares que ya estaban leídos en el cierre deben salir iguales a las del respaldo. Si alguna cambia,
#      se conserva la del cierre y se cuenta (lo ya validado no se mueve).
#   2. c12_prioridad.py (sin editar): listas de trabajo de B con el criterio del cierre (van a B los pares del instrumento y extra
#      y las ampliadas con el nombre en el cuerpo; las ampliadas sin el nombre quedan en 0 o X por la confirmación).
#   3. Lista de B de esta tanda: los pares leídos hoy que cumplen ese criterio (intermedios\dirigida_v12\lista_B_<anio>.csv).
# Además, A para La Opinión (capa regional, cinco años): con el titular ya extraído (d6_laopinion.py y c02), vuelve a codificar A
# con la misma función del cierre (codificar_A) SOLO en los pares de esas 121 notas y deja su lista de B
# (lista_B_laopinion_<anio>.csv). Las demás filas de pares_base_<anio>_regional.csv no se tocan.
# Salida de conteos: intermedios\dirigida_v12\confirmar_y_listas.json. Uso: python -I d5b_confirmar_y_listas.py
import sys, json, subprocess, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dv_comun as dv
sys.path.insert(0, str(dv.CV))
import pandas as pd
import c04_codificador_B as c04
from c03_codificador_A import codificar_A, Otras
from cv_comun import cargar_victimas

sal = {}
L = pd.read_csv(dv.DIRIGIDA / "pares_leidos_dirigida.csv", dtype=str).fillna("")
for anio in dv.ANIOS:
    d = {}
    for guion in ("c07d_confirmar.py", "c12_prioridad.py"):
        r = subprocess.run([dv.PY, "-I", "-u", str(dv.CV / guion), anio], capture_output=True, text=True, cwd=str(dv.CV))
        (dv.DIRIGIDA / "logs" / f"{guion[:-3]}_{anio}.log").write_text(r.stdout + r.stderr, encoding="utf-8")
        if r.returncode != 0:
            sys.exit(f"{guion} {anio} falló: ver logs")
        if guion.startswith("c07d"):
            fc = dv.COD / f"confirmacion_{anio}.csv"
            C1 = pd.read_csv(fc, dtype=str, keep_default_na=False)
            C0 = pd.read_csv(dv.RESPALDO / "codificacion_v10" / fc.name, dtype=str, keep_default_na=False)
            X = C0.merge(C1, on=["id_nota", "id_victima"], how="outer", suffixes=("_0", "_1"), indicator=True)
            amb = X[X._merge == "both"]
            dif = amb[(amb.confirmacion_0 != amb.confirmacion_1) | (amb.nombre_en_cuerpo_0 != amb.nombre_en_cuerpo_1) | (amb.sugerencia_0 != amb.sugerencia_1)]
            d["confirmacion"] = {"filas_cierre": len(C0), "filas_hoy": len(C1), "nuevas": int((X._merge == "right_only").sum()),
                                 "del_cierre_que_faltan_hoy": int((X._merge == "left_only").sum()), "del_cierre_que_cambian": len(dif)}
            if len(dif) or (X._merge == "left_only").any():        # lo ya validado no se mueve: filas del cierre tal cual, más las nuevas
                nuevas = C1.merge(C0[["id_nota", "id_victima"]], on=["id_nota", "id_victima"], how="left", indicator=True)
                pd.concat([C0, nuevas[nuevas._merge == "left_only"].drop(columns="_merge")]).to_csv(fc, index=False)
                d["confirmacion"]["se_conservan_las_filas_del_cierre"] = True
                subprocess.run([dv.PY, "-I", "-u", str(dv.CV / "c12_prioridad.py"), anio], check=True, cwd=str(dv.CV))
    C1 = pd.read_csv(dv.COD / f"confirmacion_{anio}.csv", dtype=str, keep_default_na=False)
    g = L[L.anio == anio].merge(C1[["id_nota", "id_victima", "confirmacion", "nombre_en_cuerpo"]], on=["id_nota", "id_victima"], how="left").fillna("")
    aB = g[(g.tipo != "ampliada") | (g.nombre_en_cuerpo == "1")]
    pri = pd.read_csv(dv.COD / f"pares_prioritarios_{anio}.csv", dtype=str); res = pd.read_csv(dv.COD / f"pares_resto_{anio}.csv", dtype=str)
    enc12 = set(zip(pri.id_nota, pri.id_victima)) | set(zip(res.id_nota, res.id_victima))
    assert all((a, b) in enc12 for a, b in zip(aB.id_nota, aB.id_victima)), "un par de la lista de B no está en las listas de c12"
    aB[["id_nota", "id_victima", "tipo", "bloque", "medio"]].to_csv(dv.DIRIGIDA / f"lista_B_{anio}.csv", index=False)
    d["leidos_hoy"] = len(g)
    d["confirmacion_de_los_leidos_hoy"] = pd.crosstab(g.tipo, g.confirmacion).to_dict()
    d["a_B"] = {"pares": len(aB), "por_tipo": aB.tipo.value_counts().to_dict(), "por_bloque": aB.bloque.value_counts().to_dict(),
                "por_medio": aB.medio.value_counts().to_dict(), "con_A_1": int((aB.codigo_A == "1").sum())}
    d["ampliadas_sin_nombre_que_quedan_por_el_cuerpo"] = {"0 (no)": int(((g.tipo == "ampliada") & (g.confirmacion == "no")).sum()),
                                                          "X (identifica sin nombre)": int(((g.tipo == "ampliada") & (g.confirmacion == "identifica_sin_nombre")).sum()),
                                                          "otras": g[(g.tipo == "ampliada") & ~g.confirmacion.isin(["no", "identifica_sin_nombre", "nombre"])].confirmacion.value_counts().to_dict()}
    d["A_1_sin_nombre_en_cuerpo_ampliadas"] = int(((g.tipo == "ampliada") & (g.codigo_A == "1") & (g.nombre_en_cuerpo != "1")).sum())
    sal[anio] = d
    print(anio, json.dumps(d, ensure_ascii=False), flush=True)

# ---------------------------------------------------------------------------------- La Opinión (capa regional)
T = pd.read_csv(dv.DIRIGIDA / "laopinion_titular.csv", dtype=str)
lo = set(T[T.titular_fiable == "1"].id_nota)
V = cargar_victimas(); O = Otras(V)
sal["laopinion"] = {}
todos = []
for anio in ("2022", "2023", "2024", "2025", "2026"):
    f = dv.COD / f"pares_base_{anio}_regional.csv"
    F = pd.read_csv(dv.RESPALDO / "codificacion_v10" / f.name, dtype=str, keep_default_na=False)      # se parte del archivo del cierre
    m = F.id_nota.isin(lo) & F.leida.isin(["1", "1.0"])
    antes = F.loc[m, "codigo_A"].copy()
    sin_titular = 0
    for i in F.index[m]:
        nota = c04.texto_nota(F.at[i, "id_nota"])
        if nota is None or not (nota.get("titulo") or "").strip():
            sin_titular += 1; continue
        a = codificar_A(nota, V.loc[F.at[i, "id_victima"]], O)
        for k, v in a.items():
            F.at[i, k] = str(v)
    F.to_csv(f, index=False)
    g = F[m]
    g[["id_nota", "id_victima"]].to_csv(dv.DIRIGIDA / f"lista_B_laopinion_{anio}.csv", index=False)
    todos.append(g[["id_nota", "id_victima", "medio", "tipo", "codigo_A"]].assign(anio=anio, codigo_A_cierre=antes.to_numpy()))
    sal["laopinion"][anio] = {"pares": int(m.sum()), "sin_titular_en_el_texto_limpio": sin_titular, "codigo_A": g.codigo_A.value_counts().to_dict(),
                              "celdas": int(g.groupby(["id_victima", "medio"]).ngroups),
                              "celdas_con_A_1": int(g[g.codigo_A == "1"].groupby(["id_victima", "medio"]).ngroups)}
    print("laopinion", anio, json.dumps(sal["laopinion"][anio], ensure_ascii=False), flush=True)
pd.concat(todos).to_csv(dv.DIRIGIDA / "pares_laopinion.csv", index=False)
(dv.DIRIGIDA / "confirmar_y_listas.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
