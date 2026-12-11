# a9b_estimacion.py: antes de adjudicar, cómo quedaría el núcleo (once medios, 2024 y 2025) con la ampliación. Copia de
# dirigida_v12\d9b_estimacion.py para 2024 y 2025 nacionales, con la regla de festivos (--festivos, como a9) y tres escenarios:
#   minimo    solo cuentan los 1 donde A y B coinciden (los desacuerdos quedan pendientes, como están hoy);
#   sin_1     todos los desacuerdos pendientes se resuelven sin 1;
#   maximo    todos los desacuerdos pendientes con un 1 en juego (A = 1 o B = 1) se resuelven en 1; los demás, sin 1.
# Usa base_comun.celdas_completas (misma verdad.py y mismo corte) sobre pares_<anio>.csv tal como los deja c07b. Compara con la
# dirigida y la cerrada. Salida: intermedios\ampliada_v12\estimacion_antes_de_adjudicar[_<variante>].json.
# Uso: python -I a9b_estimacion.py [--festivos festivo|volumen|no]
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import av_comun as av
sys.path.insert(0, str(av.CIERRE))
import pandas as pd
import base_comun as bc
import festivos as FE

variante = sys.argv[sys.argv.index("--festivos") + 1] if "--festivos" in sys.argv else "festivo"
FEST, _ = FE.activar(bc, variante)
lee = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
K = ["id_victima", "medio", "anio"]
Zd = lee(av.BASE_DIRIGIDA / "celdas_v10.csv"); Zd = Zd[(Zd.capa == "nacional") & Zd.anio.isin(av.ANIOS)]


def capas(z, col):
    n = z[z.marco == "once medios"]
    g = n.groupby("id_victima")
    con1 = g[col].apply(lambda s: (s == "1").any())
    obs11 = g[col].apply(lambda s: not s.str.startswith("NA").any())
    sin_corte = g[col].apply(lambda s: not (s == "0_corte").any())
    unos = g[col].apply(lambda s: int((s == "1").sum()))
    sin = ~con1
    sa = n[n.id_victima.isin(set(con1[sin].index)) & n[col].str.startswith("NA")]
    return {"victimas": len(con1), "sin_nota": int(sin.sum()), "sin_nota_once_observados": int((sin & obs11).sum()),
            "de_esas_sin_ningun_cero_por_corte": int((sin & obs11 & sin_corte).sum()),
            "celdas_que_deciden_la_cota": len(sa), "deciden_la_cota_por_clase": sa[col].value_counts().to_dict(),
            "sin_archivo_de_victimas_sin_nota": int((sa[col] == "NA_sin_archivo").sum()),
            "celdas_con_nota": int((n[col] == "1").sum()), "cero_por_corte": int((n[col] == "0_corte").sum()),
            "cero_leido": int((n[col] == "0_leido").sum()), "cero_sin_candidatas": int((n[col] == "0_sin_candidatas").sum()),
            "sin_archivo": int((n[col] == "NA_sin_archivo").sum()), "pendiente": int((n[col] == "NA_pendiente").sum()),
            "victimas_con_una_sola_celda_con_nota": int((unos == 1).sum())}


ESC, sal = {}, {"regla_de_festivos": variante, "celdas_festivo": {f"{a}": len(s) for (a, r), s in FEST.items()}}
for anio in av.ANIOS:
    P = bc.cargar_pares(anio, False); C = bc.cargar_celdas(anio, False)
    D = P[P.fuente_codigo == "pendiente_adjudicacion"]
    uno = (D.codigo_A == "1") | (D.codigo_B == "1")
    sin1 = {(a, b): ("0" if "1" in (ca, cb) else (ca if ca in ("0", "M") else (cb if cb in ("0", "M") else "0")))
            for a, b, ca, cb in zip(D.id_nota, D.id_victima, D.codigo_A, D.codigo_B)}
    con1 = dict(sin1); con1.update({(a, b): "1" for a, b in zip(D[uno].id_nota, D[uno].id_victima)})
    for nombre, ov in (("minimo", None), ("sin_1", sin1), ("maximo", con1)):
        Z, _ = bc.celdas_completas(P, C, anio, False, override=ov)
        ESC.setdefault(nombre, []).append(Z.rename(columns={"id_caso": "id_victima"})[["id_victima", "medio", "anio", "codigo_celda"]])
    sal[f"desacuerdos_pendientes_{anio}"] = {"pares": len(D), "con_un_1_en_juego": int(uno.sum())}
base = Zd[K + ["marco", "codigo_celda", "lectura_dirigida"]].rename(columns={"codigo_celda": "dirigida"})
sal["dirigida"] = capas(base, "dirigida")
for nombre, zs in ESC.items():
    Z = pd.concat(zs).merge(base, on=K, how="left")
    n = Z[Z.marco == "once medios"]
    cam = n[n.dirigida != n.codigo_celda]
    sal[nombre] = {**capas(Z, "codigo_celda"),
                   "celdas_que_cambian_frente_a_la_dirigida": len(cam),
                   "cambios": {f"{a} a {b}": int(k) for (a, b), k in cam.groupby(["dirigida", "codigo_celda"]).size().items()},
                   "pasan_a_1_por_medio": cam[cam.codigo_celda == "1"].medio.value_counts().to_dict(),
                   "dejan_de_ser_1": int(((cam.dirigida == "1") & (cam.codigo_celda != "1")).sum())}
f = av.AMPLIADA / ("estimacion_antes_de_adjudicar.json" if variante == "festivo" else f"estimacion_antes_de_adjudicar_{variante}.json")
f.write_text(json.dumps(sal, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(sal, indent=1, ensure_ascii=False))
