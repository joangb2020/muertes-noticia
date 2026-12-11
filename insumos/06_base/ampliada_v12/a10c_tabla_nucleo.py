# a10c_tabla_nucleo.py: tabla del núcleo (once medios, 2024 y 2025, 418 víctimas) con las tres bases en columnas y las
# sensibilidades, y los controles de cierre. Sin red. Solo lee las bases y las salidas de contraste; escribe
# intermedios\ampliada_v12\heraldo_E4\tabla_nucleo.json y tabla_nucleo.md (solo conteos).
#   Columnas: cerrada, dirigida y ampliada (de base_v12_ampliada\celdas_v10.csv, que trae los tres códigos de celda); filas
#   repetidas con la regla de festivos apagada (intermedios\ampliada_v12\base_sin_regla_festivos), con la variante amplia
#   (base_regla_festivos_amplia) y con El Heraldo fuera de 2024 (diez medios en 2024: se quitan las celdas de El Heraldo de 2024
#   antes de calcular, en las tres bases).
#   Controles: (a) celdas que cambian frente al ensayo sin El Heraldo (deben ser todas de El Heraldo de 2024); (b) pares leídos en
#   el cierre y en la dirigida que cambian de código final, con su código y fuente anteriores (deben venir todos de un desacuerdo
#   pendiente sin código); (c) peticiones de red por tarea frente a sus topes.
# Uso: python -I a10c_tabla_nucleo.py [--base <carpeta>]
import sys, json, csv, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import av_comun as av
import pandas as pd

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
BASE = pathlib.Path(arg("--base", str(av.DATOS / "base_v12_ampliada")))
SINF = av.AMPLIADA / "base_sin_regla_festivos"; AMPL = av.AMPLIADA / "base_regla_festivos_amplia"
ENSAYO = av.AMPLIADA / "base_sin_heraldo_2026-12-03"
OUT = av.AMPLIADA / "heraldo_E4"
lee = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
K = ["id_victima", "medio", "anio", "capa"]


def capas(z, col, sin_heraldo_2024=False):
    n = z[z.anio.isin(av.ANIOS) & (z.marco == "once medios")]
    if sin_heraldo_2024:
        n = n[~((n.medio == "heraldo") & (n.anio == "2024"))]
    g = n.groupby("id_victima")
    con1 = g[col].apply(lambda s: (s == "1").any())
    obs11 = g[col].apply(lambda s: not s.str.startswith("NA").any())
    sin_corte = g[col].apply(lambda s: not (s == "0_corte").any())
    unos = g[col].apply(lambda s: int((s == "1").sum()))
    sin = ~con1
    sa = n[n.id_victima.isin(set(con1[sin].index)) & n[col].str.startswith("NA")]
    anio_v = g.anio.first()
    return {"victimas": len(con1), "sin_nota": int(sin.sum()),
            "sin_nota_2024": int((sin & (anio_v == "2024")).sum()), "sin_nota_2025": int((sin & (anio_v == "2025")).sum()),
            "sin_nota_once_observados": int((sin & obs11).sum()), "de_esas_sin_ningun_cero_por_corte": int((sin & obs11 & sin_corte).sum()),
            "celdas_que_deciden_la_cota": len(sa), "deciden_por_clase": sa[col].value_counts().to_dict(),
            "deciden_por_clase_y_medio": {f"{a} | {b}": int(c) for (a, b), c in sa.groupby([col, "medio"]).size().items()},
            "celdas_con_nota": int((n[col] == "1").sum()), "cero_por_corte": int((n[col] == "0_corte").sum()),
            "sin_archivo": int((n[col] == "NA_sin_archivo").sum()), "pendiente": int((n[col] == "NA_pendiente").sum()),
            "victimas_con_una_sola_celda_con_nota": int((unos == 1).sum())}


Z = lee(BASE / "celdas_v10.csv")
T = {"cerrada": capas(Z, "codigo_celda_cerrada"), "dirigida": capas(Z, "codigo_celda_dirigida"), "ampliada": capas(Z, "codigo_celda")}
T["sin_heraldo_2024"] = {"cerrada": capas(Z, "codigo_celda_cerrada", True), "dirigida": capas(Z, "codigo_celda_dirigida", True),
                         "ampliada": capas(Z, "codigo_celda", True)}
for nombre, d in (("festivos_apagada", SINF), ("festivos_amplia", AMPL), ("ensayo_sin_heraldo", ENSAYO)):
    if (d / "celdas_v10.csv").exists():
        z = lee(d / "celdas_v10.csv")
        T[nombre] = {"ampliada": capas(z, "codigo_celda"), "ampliada_sin_heraldo_2024": capas(z, "codigo_celda", True)}

ctl = {}
# (a) frente al ensayo sin El Heraldo
if (ENSAYO / "celdas_v10.csv").exists():
    E = lee(ENSAYO / "celdas_v10.csv")
    x = Z[K + ["codigo_celda", "z_corte"]].merge(E[K + ["codigo_celda", "z_corte"]], on=K, suffixes=("", "_ens"), how="outer", indicator=True)
    dif = x[(x._merge != "both") | (x.codigo_celda != x.codigo_celda_ens) | (x.z_corte != x.z_corte_ens)]
    ctl["frente_al_ensayo_sin_heraldo"] = {"celdas_distintas": len(dif),
                                           "de_heraldo_2024_nacional": int(((dif.medio == "heraldo") & (dif.anio == "2024") & (dif.capa == "nacional")).sum()),
                                           "cambios": {f"{a} a {b}": int(c) for (a, b), c in dif.groupby(["codigo_celda_ens", "codigo_celda"]).size().items()}}
# (b) pares leídos antes que cambian de código final
P = lee(BASE / "pares_v10.csv"); kp = ["id_nota", "id_victima", "anio", "capa"]
for nombre, d in (("cierre", av.CERRADA), ("dirigida", av.BASE_DIRIGIDA)):
    Q = lee(d / "pares_v10.csv")
    m = P.merge(Q[kp + ["leida", "codigo_final", "fuente_codigo"]], on=kp, suffixes=("", "_antes"))
    m = m[(m.leida_antes == "1") & (m.lectura_dirigida != "titular_laopinion") & (m.codigo_final != m.codigo_final_antes)]
    ctl[f"pares_leidos_en_{nombre}_que_cambian_de_codigo_final"] = {
        "pares": len(m), "venian_sin_codigo_de_pendiente_adjudicacion": int(((m.codigo_final_antes == "") & (m.fuente_codigo_antes == "pendiente_adjudicacion")).sum()),
        "de_un_codigo_a_otro_distinto (error)": int(((m.codigo_final_antes != "") & (m.codigo_final != "")).sum()),
        "a_sin_codigo (error)": int((m.codigo_final == "").sum()),
        "ahora": {f"{a} a {b} ({c})": int(n) for (a, b, c), n in m.groupby(["fuente_codigo_antes", "codigo_final", "fuente_codigo"]).size().items()}}
# (c) red
red = {}
for f in sorted((av.DATOS / "bitacoras").glob("*.csv")):
    if not (f.stem.startswith(("ampliada_v12_", "nucleo_v12_")) or f.stem == "wayback_heraldo_v12"):
        continue
    with open(f, encoding="utf-8") as g:
        filas = [r for r in csv.DictReader(g) if r.get("desde_cache") == "0"]
    red[f.stem] = {"peticiones": len(filas), "http": pd.Series([r["http"] for r in filas]).value_counts().to_dict()}
tot = lambda p: sum(v["peticiones"] for k, v in red.items() if k.startswith(p))
ctl["red"] = {"por_tarea": red, "mapas_caidos (tope 80)": tot("ampliada_v12_"), "nucleo (tope 1000)": tot("nucleo_v12_"),
              "wayback_heraldo (tope 210)": tot("wayback_heraldo_v12")}

(OUT / "tabla_nucleo.json").write_text(json.dumps({"tabla": T, "controles": ctl}, indent=1, ensure_ascii=False), encoding="utf-8")
F = [("Víctimas sin nota", "sin_nota"), ("Sin nota en 2024", "sin_nota_2024"), ("Sin nota en 2025", "sin_nota_2025"),
     ("Sin nota, once medios observados", "sin_nota_once_observados"), ("De esas, sin ningún cero por corte", "de_esas_sin_ningun_cero_por_corte"),
     ("Celdas que deciden la cota", "celdas_que_deciden_la_cota"), ("Celdas con nota", "celdas_con_nota"), ("Ceros por corte", "cero_por_corte"),
     ("Celdas sin archivo (todas)", "sin_archivo"), ("Celdas pendientes (todas)", "pendiente"),
     ("Víctimas con una sola celda con nota", "victimas_con_una_sola_celda_con_nota")]
lin = ["| | Cerrada | Dirigida | Ampliada |", "|---|---|---|---|"]
lin += [f"| {t} | {T['cerrada'][k]} | {T['dirigida'][k]} | {T['ampliada'][k]} |" for t, k in F]
lin += ["", "Sin El Heraldo en 2024 (diez medios en 2024):", "", "| | Cerrada | Dirigida | Ampliada |", "|---|---|---|---|"]
S = T["sin_heraldo_2024"]
lin += [f"| {t} | {S['cerrada'][k]} | {S['dirigida'][k]} | {S['ampliada'][k]} |" for t, k in F]
for nombre, rot in (("festivos_apagada", "Regla de festivos apagada"), ("festivos_amplia", "Regla de festivos amplia"), ("ensayo_sin_heraldo", "Ensayo sin El Heraldo")):
    if nombre in T:
        lin += ["", f"{rot} (ampliada; y sin El Heraldo en 2024):", "", "| | Ampliada | Sin El Heraldo en 2024 |", "|---|---|---|"]
        lin += [f"| {t} | {T[nombre]['ampliada'][k]} | {T[nombre]['ampliada_sin_heraldo_2024'][k]} |" for t, k in F]
lin += ["", "Celdas que deciden la cota por clase y medio (ampliada): " + json.dumps(T["ampliada"]["deciden_por_clase_y_medio"], ensure_ascii=False)]
(OUT / "tabla_nucleo.md").write_text("\n".join(lin) + "\n", encoding="utf-8")
print("\n".join(lin)); print(json.dumps(ctl, indent=1, ensure_ascii=False))
