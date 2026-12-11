# d3b_comparar.py: compara una base escrita por d3_base.py con la base cerrada, archivo por archivo (SHA-256 contra el
# MANIFIESTO.json de la cerrada) y, si celdas o pares difieren, fila por fila. Solo conteos e identificadores internos.
# Uso: python -I d3b_comparar.py <carpeta> [--salida <json>]
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import dv_comun as dv

d = pathlib.Path(sys.argv[1])
m = {a["archivo"]: a for a in json.loads((dv.CERRADA / "MANIFIESTO.json").read_text(encoding="utf-8"))["archivos"]}
sal = {"carpeta": str(d), "archivos": {}}
for n, a in m.items():
    if n == "LEEME.md":
        continue
    f = d / n
    sal["archivos"][n] = "falta" if not f.exists() else ("idéntico" if dv.sha256(f) == a["sha256"] else "DISTINTO")
for n, claves in (("celdas_v10.csv", ["id_victima", "medio", "anio", "capa"]), ("pares_v10.csv", ["id_nota", "id_victima", "anio", "capa"]),
                  ("victimas_v10.csv", ["id_victima"]), ("hechos_v10.csv", ["id_hecho"])):
    if sal["archivos"].get(n) != "DISTINTO":
        continue
    A = pd.read_csv(dv.CERRADA / n, dtype=str).fillna(""); B = pd.read_csv(d / n, dtype=str).fillna("")
    X = A.merge(B, on=claves, how="outer", suffixes=("_cerrada", "_nueva"), indicator=True)
    det = {"filas_cerrada": len(A), "filas_nueva": len(B), "solo_cerrada": int((X._merge == "left_only").sum()),
           "solo_nueva": int((X._merge == "right_only").sum()), "columnas_que_difieren": {}}
    amb = X[X._merge == "both"]
    for c in A.columns:
        if c in claves or c not in B.columns:
            continue
        k = int((amb[c + "_cerrada"] != amb[c + "_nueva"]).sum())
        if k:
            det["columnas_que_difieren"][c] = k
    sal[n] = det
sal["identica"] = all(v == "idéntico" for v in sal["archivos"].values())
if "--salida" in sys.argv:
    pathlib.Path(sys.argv[sys.argv.index("--salida") + 1]).write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(sal, indent=1, ensure_ascii=False))
sys.exit(0 if sal["identica"] else 1)
