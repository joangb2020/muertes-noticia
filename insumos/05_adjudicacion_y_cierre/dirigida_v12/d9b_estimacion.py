# d9b_estimacion.py: antes de adjudicar, cuántas celdas podrían pasar a nota y cuántas víctimas dejarían de estar sin ninguna.
# Con base_comun.celdas_completas (misma verdad.py y mismo corte) sobre pares_<grupo>.csv tal como los deja c07b, en tres escenarios:
#   minimo    solo cuentan los 1 donde A y B coinciden (los desacuerdos quedan pendientes, como están hoy);
#   sin_1     todos los desacuerdos pendientes se resuelven sin 1 (lo mismo que el mínimo en unos; dice cuántas celdas quedarían en 0);
#   maximo    todos los desacuerdos pendientes con un 1 en juego (A = 1 o B = 1) se resuelven en 1; los demás, sin 1.
# En La Opinión, las adjudicaciones del cierre hechas sobre texto vacío se tratan como desacuerdos pendientes.
# Compara cada escenario con la base cerrada, celda a celda, en los once medios de 2024 y 2025 y en la capa regional.
# Salida: intermedios\dirigida_v12\estimacion_antes_de_adjudicar.json. Uso: python -I d9b_estimacion.py
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dv_comun as dv
sys.path.insert(0, str(dv.CIERRE))
import pandas as pd
import base_comun as bc

Z0 = pd.read_csv(dv.CERRADA / "celdas_v10.csv", dtype=str, keep_default_na=False)
CD = pd.read_csv(dv.DIRIGIDA / "celdas_dirigida.csv", dtype=str)
LO = pd.read_csv(dv.DIRIGIDA / "pares_laopinion.csv", dtype=str)
lo = set(zip(LO.id_nota, LO.id_victima))
marc = {(a, b, c): d for a, b, c, d in zip(CD.id_victima, CD.medio, CD.anio, CD.bloque)}
sal = {}
GR = [("2024", False), ("2025", False)] + [(a, True) for a in ("2022", "2023", "2024", "2025", "2026")]
ESC = {}
for anio, reg in GR:
    P = bc.cargar_pares(anio, reg); C = bc.cargar_celdas(anio, reg)
    r = pd.Series([(a, b) in lo for a, b in zip(P.id_nota, P.id_victima)], index=P.index)
    r &= (P.fuente_codigo == "adjudicado") & ~P.adj_par.str.contains("_dirigida_")
    P.loc[r, "fuente_codigo"] = "pendiente_adjudicacion"; P.loc[r, "codigo_final"] = ""
    D = P[P.fuente_codigo == "pendiente_adjudicacion"]
    uno = (D.codigo_A == "1") | (D.codigo_B == "1")
    sin1 = {(a, b): ("0" if "1" in (ca, cb) else (ca if ca in ("0", "M") else (cb if cb in ("0", "M") else "0")))
            for a, b, ca, cb in zip(D.id_nota, D.id_victima, D.codigo_A, D.codigo_B)}
    con1 = dict(sin1); con1.update({(a, b): "1" for a, b in zip(D[uno].id_nota, D[uno].id_victima)})
    for nombre, ov in (("minimo", None), ("sin_1", sin1), ("maximo", con1)):
        Z, _ = bc.celdas_completas(P, C, anio, reg, override=ov)
        Z = Z.rename(columns={"id_caso": "id_victima"})[["id_victima", "medio", "anio", "capa", "codigo_celda"]]
        ESC.setdefault(nombre, []).append(Z)
    sal[f"desacuerdos_pendientes_{anio}{'_regional' if reg else ''}"] = {"pares": len(D), "con_un_1_en_juego": int(uno.sum())}
K = ["id_victima", "medio", "anio", "capa"]
for nombre, zs in ESC.items():
    Z = pd.concat(zs).merge(Z0[K + ["codigo_celda", "marco"]].rename(columns={"codigo_celda": "cerrada"}), on=K, how="left")
    Z["bloque"] = [marc.get((a, b, c), "") if capa == "nacional" else "" for a, b, c, capa in zip(Z.id_victima, Z.medio, Z.anio, Z.capa)]
    d = {}
    n11 = Z[(Z.marco == "once medios")]
    for anio, g in n11.groupby("anio"):
        v = g.groupby("id_victima").apply(lambda x: pd.Series({"antes": (x.cerrada == "1").any(), "ahora": (x.codigo_celda == "1").any()}), include_groups=False)
        cam = g[g.cerrada != g.codigo_celda]
        d[anio] = {"celdas_que_pasan_a_1": int(((g.cerrada != "1") & (g.codigo_celda == "1")).sum()),
                   "celdas_que_dejan_de_ser_1": int(((g.cerrada == "1") & (g.codigo_celda != "1")).sum()),
                   "pasan_a_1_por_medio": g[(g.cerrada != "1") & (g.codigo_celda == "1")].medio.value_counts().to_dict(),
                   "pasan_a_1_por_bloque": g[(g.cerrada != "1") & (g.codigo_celda == "1")].bloque.replace("", "SIN MARCA").value_counts().to_dict(),
                   "victimas_sin_ninguna_nota_cerrada": int((~v.antes).sum()), "victimas_sin_ninguna_nota_escenario": int((~v.ahora).sum()),
                   "victimas_que_dejan_de_estar_sin_nota": int((~v.antes & v.ahora).sum()),
                   "cambios_de_celda": {f"{a} a {b}": int(n) for (a, b), n in cam.groupby(["cerrada", "codigo_celda"]).size().items()},
                   "cambios_fuera_de_los_bloques": int((cam.bloque == "").sum()),
                   "codigo_de_las_celdas_de_los_bloques": g[g.bloque != ""].groupby("bloque").codigo_celda.value_counts().unstack(fill_value=0).to_dict(orient="index")}
    rg = Z[Z.capa == "regional"]
    cam = rg[rg.cerrada != rg.codigo_celda]
    d["regional"] = {"cambios_de_celda_por_anio": {a: {f"{x} a {y}": int(n) for (x, y), n in g.groupby(["cerrada", "codigo_celda"]).size().items()} for a, g in cam.groupby("anio")},
                     "cambios_fuera_de_la_opinion": int((cam.medio != "laopinion").sum()),
                     "la_opinion_por_codigo": rg[rg.medio == "laopinion"].codigo_celda.value_counts().to_dict()}
    sal[nombre] = d
(dv.DIRIGIDA / "estimacion_antes_de_adjudicar.json").write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(sal, indent=1, ensure_ascii=False))
