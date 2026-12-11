# c13_resumen.py: cifras de produccion por anio y fuente para el informe (lee pares_<anio>[_regional].csv y verdad_v10_*.csv).
# Salida: codificacion_v10\resumen_produccion.json
import sys, json
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import COD

res = {}
for f in sorted(COD.glob("pares_20[0-9][0-9]*.csv")):
    nombre = f.stem.replace("pares_", "")
    if not (nombre[:4].isdigit() and (len(nombre) == 4 or nombre.endswith("_regional"))):
        continue
    P = pd.read_csv(f, dtype=str).fillna("")
    L = P[P.leida == "1"]
    r = {"pares": len(P), "leidos": len(L), "por_tipo": P.tipo.value_counts().to_dict(),
         "con_B": int((L.codigo_B != "").sum()), "fuente_codigo": L.fuente_codigo.value_counts().to_dict(),
         "codigo_final": L.codigo_final.value_counts().to_dict(), "codigo_A": L.codigo_A.value_counts().to_dict(),
         "codigo_B": L.codigo_B.value_counts().to_dict(), "solo_titular": int((L.fuente_texto == "solo_titular").sum()),
         "B_regla_sin_nombre": int((L.B_regla_sin_nombre == "1").sum()), "fuera_ventana": int((L.fuera_ventana == "1").sum()),
         "desacuerdos_AB": int(((L.codigo_A != "") & (L.codigo_B != "") & (L.codigo_A != L.codigo_B)).sum()),
         "adjudicados_gana": L.adj_gana.value_counts().to_dict()}
    unos = L[L.codigo_final == "1"]
    if len(unos):
        enc = {}
        for c in ("B_rol_nombrado", "B_responsable", "B_agencia", "B_formato"):
            enc[c] = unos[c].value_counts().head(8).to_dict()
        enc["B_hecho_colectivo"] = int((unos.B_hecho_colectivo == "True").sum())
        enc["B_replica_agencia"] = int((unos.B_replica_agencia == "True").sum())
        enc["B_estigma"] = int((unos.B_estigma == "True").sum())
        enc["voces"] = unos.B_voces.str.split(";").explode().str.split(":").str[0].value_counts().drop("", errors="ignore").head(10).to_dict()
        r["encuadre_en_pares_1"] = enc
    fz = COD / f"verdad_v10_{nombre}.csv"
    if fz.exists():
        Z = pd.read_csv(fz, dtype=str)
        r["verdad_estados"] = Z.estado_verdad.value_counts().to_dict()
        Z["z1"] = Z.z.isin(["1", "1.0"])
        vict = Z.groupby("id_caso").agg(z1=("z1", "any"), pend=("estado_verdad", lambda s: s.isin(["candidatas_pendientes", "ambigua"]).any()))
        r["victimas"] = len(vict); r["victimas_con_nota"] = int(vict.z1.sum())
        r["victimas_sin_nota"] = int((~vict.z1).sum()); r["victimas_sin_nota_con_pendientes"] = int(((~vict.z1) & vict.pend).sum())
    res[nombre] = r
json.dump(res, open(COD / "resumen_produccion.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
for k, v in res.items():
    print(k, {x: v.get(x) for x in ("pares", "leidos", "con_B", "fuente_codigo", "codigo_final", "victimas", "victimas_con_nota", "victimas_sin_nota", "victimas_sin_nota_con_pendientes")})
