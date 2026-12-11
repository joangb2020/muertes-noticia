# a6d_c07b.py: c07b_pares.py (sin editar) para 2024 y 2025 nacionales, los dos grupos que la ampliación toca. Reescribe
# pares_<anio>.csv, codigos_v10, candidatas_v10 y verdad_v10 de esos grupos.
# Controles frente al respaldo de esta ampliación (estado tras la dirigida): en los pares que no se leyeron hoy, solo pueden cambiar las
# columnas de la nota (fuente_texto, fecha_publicacion, fuente_fecha, dias_desde_hecho, fuera_ventana); ningún par leído antes cambia
# de código final.
# Salida: intermedios\ampliada_v12\c07b.json y logs\c07b_<anio>.log. Uso: python -I a6d_c07b.py
import sys, json, subprocess, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import av_comun as av

L = pd.read_csv(av.AMPLIADA / "pares_leidos_ampliada.csv", dtype=str)
hoy = set(zip(L.id_nota, L.id_victima))
NOTA = ["fuente_texto", "fecha_publicacion", "fuente_fecha", "dias_desde_hecho", "fuera_ventana"]
sal = {}
for anio in av.ANIOS:
    r = subprocess.run([av.PY, "-I", "-u", str(av.CV / "c07b_pares.py"), anio], capture_output=True, text=True, cwd=str(av.CV))
    (av.AMPLIADA / "logs" / f"c07b_{anio}.log").write_text(r.stdout + r.stderr, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"c07b falló en {anio}")
    P1 = pd.read_csv(av.COD / f"pares_{anio}.csv", dtype=str, keep_default_na=False)
    P0 = pd.read_csv(av.RESPALDO / "codificacion_v10" / f"pares_{anio}.csv", dtype=str, keep_default_na=False)
    m1 = pd.Series([k in hoy for k in zip(P1.id_nota, P1.id_victima)], index=P1.index)
    X = P0.merge(P1, on=["id_nota", "id_victima"], how="outer", suffixes=("_0", "_1"), indicator=True)
    amb = X[X._merge == "both"]
    no_hoy = amb[[k not in hoy for k in zip(amb.id_nota, amb.id_victima)]]
    cols = [c for c in P0.columns if c not in ("id_nota", "id_victima")]
    cambia = {c: int((no_hoy[c + "_0"] != no_hoy[c + "_1"]).sum()) for c in cols}
    leid0 = amb[amb.leida_0 == "1"]
    g = P1[m1]
    d = {"pares": len(P1), "pares_antes": len(P0), "pares_nuevos": int((X._merge == "right_only").sum()),
         "pares_que_desaparecen": int((X._merge == "left_only").sum()), "pares_leidos_hoy": int(m1.sum()),
         "no_leidos_hoy_columnas_que_cambian": {c: n for c, n in cambia.items() if n},
         "no_leidos_hoy_cambios_fuera_de_las_columnas_de_la_nota": int(sum(n for c, n in cambia.items() if c not in NOTA)),
         "leidos_antes_que_cambian_de_codigo_final": int((leid0.codigo_final_0 != leid0.codigo_final_1).sum()),
         "hoy_fuente_codigo": g.fuente_codigo.replace("", "(sin leer)").value_counts().to_dict(),
         "hoy_codigo_final": g.codigo_final.replace("", "(sin código)").value_counts().to_dict(),
         "hoy_fuera_de_ventana_con_1": int(((g.fuera_ventana == "1") & (g.codigo_final == "1")).sum()),
         "hoy_AxB": {f"A={x} B={y}": int(n) for (x, y), n in g[(g.codigo_B != "")].groupby(["codigo_A", "codigo_B"]).size().items()}}
    sal[anio] = d
    print(anio, json.dumps(d, ensure_ascii=False), flush=True)
(av.AMPLIADA / "c07b.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
