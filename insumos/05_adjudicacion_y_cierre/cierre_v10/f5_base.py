# f5_base.py: base v10 cerrada 2022 a 2026 (1 de diciembre de 2026). Sin red.
#   1. c07b_pares.py para los cinco años nacionales y los cinco regionales (pares_<anio>[_regional].csv y verdad_v10_*.csv).
#   2. Celdas con verdad.py (estricta) y con el corte declarado del comité de la v10 (base_comun.celdas_completas); comprueba que el
#      estado por celda es el mismo que escribió c07b.
#   3. Escribe en 02_datos\base_v10_cerrada\: matriz de celdas, pares sin texto ni URL, víctimas, hechos y medios sin nombres ni URL,
#      cifras por año, capa y medio, y la comparación celda por celda con la provisional de 2024 y 2025 (que NO se toca).
# Uso: python -I f5_base.py [--sin-c07b]
import sys, json, subprocess, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import base_comun as bc

PY = __import__("sys").executable
CV = bc.RAIZ / "02_datos" / "scripts" / "codificacion_v10"
OUT = bc.RAIZ / "02_datos" / "base_v10_cerrada"; OUT.mkdir(exist_ok=True)
PROV = bc.RAIZ / "04_analisis" / "red" / "comite" / "pruebas_datos" / "salidas" / "v10p_matriz_2024_2025.csv"
PANEL8 = ["espectador", "blu", "cambio", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
TIPO_MEDIO = {"espectador": "comercial", "caracol": "comercial", "infobae": "comercial", "blu": "comercial", "cambio": "comercial",
              "heraldo": "regional con sede (marco nacional)", "vanguardia": "regional con sede (marco nacional)",
              "lasilla": "independiente o alternativo", "las2orillas": "independiente o alternativo",
              "colombiainforma": "independiente o alternativo", "verdadabierta": "independiente o alternativo", "pulzo": "fuera del marco"}
ORDEN = ["1", "0_leido", "0_sin_candidatas", "0_corte", "NA_sin_archivo", "NA_estructural", "NA_pendiente", "NA_fuera_marco"]
if "--grupos" in sys.argv:          # prueba parcial: --grupos 2024,2025,2022r,... (r = regional); la base final usa todos
    bc.GRUPOS = [(g.rstrip("r"), g.endswith("r")) for g in sys.argv[sys.argv.index("--grupos") + 1].split(",")]
    OUT = OUT / "_prueba_parcial"; OUT.mkdir(exist_ok=True)

if "--sin-c07b" not in sys.argv:
    for anio, reg in bc.GRUPOS:
        r = subprocess.run([PY, "-I", "-u", str(CV / "c07b_pares.py"), anio] + (["--fuente", "regional"] if reg else []),
                           capture_output=True, text=True, cwd=str(CV))
        print(r.stdout.strip()[-600:], r.stderr.strip()[-600:], flush=True)
        if r.returncode != 0:
            sys.exit(f"c07b falló en {anio} {reg}")

# ------------------------------------------------------------------------------------------- celdas y pares
CEL, PAR, CAMBIO_VACIAS = [], [], []
reg_adj = bc.COD / "adjudicacion_clave" / "cierre_registro.csv"
ADJ = pd.read_csv(reg_adj, dtype=str) if reg_adj.exists() else pd.DataFrame(columns=["par", "codigo_adjudicado"])
for anio, reg in bc.GRUPOS:
    P = bc.cargar_pares(anio, reg); C = bc.cargar_celdas(anio, reg)
    Z, P = bc.celdas_completas(P, C, anio, reg)
    Zc = pd.read_csv(bc.COD / f"verdad_v10_{anio}{bc.suf(reg)}.csv", dtype=str)
    chk = Z[["id_caso", "medio", "estado_verdad"]].merge(Zc[["id_caso", "medio", "estado_verdad"]], on=["id_caso", "medio"], suffixes=("", "_c07b"))
    # la única diferencia admitida con c07b: celdas con pares de notas sin texto visible (base_comun.notas_sin_texto_visible)
    sv = P[P.fuente_codigo == "sin_texto_visible"]
    vac = set(zip(sv.id_victima, sv.medio))
    chk["vacia"] = [(a, b) in vac for a, b in zip(chk.id_caso, chk.medio)]
    assert len(chk) == len(Z) and (chk[~chk.vacia].estado_verdad == chk[~chk.vacia].estado_verdad_c07b).all(), f"verdad distinta de c07b en {anio} {reg}"
    CAMBIO_VACIAS.append({"anio": anio, "capa": "regional" if reg else "nacional", "pares_sin_texto": len(sv),
                          "celdas_con_pares_sin_texto": int(chk.vacia.sum()),
                          "celdas_que_cambian_de_estado": int((chk.vacia & (chk.estado_verdad != chk.estado_verdad_c07b)).sum()),
                          "cambios": {f"{a} a {b}": int(n) for (a, b), n in chk[chk.vacia & (chk.estado_verdad != chk.estado_verdad_c07b)]
                                      .groupby(["estado_verdad_c07b", "estado_verdad"]).size().items()}})
    # pares adjudicados en el cierre por celda
    P["adj_cierre"] = P.adj_par.isin(set(ADJ.par)) if "adj_par" in P else False
    a = P.groupby(["id_victima", "medio"]).adj_cierre.sum().rename("n_adjudicados_cierre").reset_index().rename(columns={"id_victima": "id_caso"})
    Z = Z.merge(a, on=["id_caso", "medio"], how="left").fillna({"n_adjudicados_cierre": 0})
    CEL.append(Z); PAR.append(P.assign(capa=Z.capa.iloc[0]))
Z = pd.concat(CEL, ignore_index=True).rename(columns={"id_caso": "id_victima"})
# El Heraldo no tiene archivo antes de septiembre de 2024 y el instrumento no le abrió celdas en 2022 y 2023: se agregan como
# NA sin archivo para que la matriz nacional tenga las mismas columnas los cinco años (celda_agregada = 1).
ag = []
for anio in ("2022", "2023"):
    ids = Z[(Z.anio == anio) & (Z.capa == "nacional")].id_victima.unique()
    if not ((Z.anio == anio) & (Z.medio == "heraldo")).any():
        ag.append(pd.DataFrame({"id_victima": ids, "medio": "heraldo", "anio": anio, "capa": "nacional", "estado_verdad": "no_observada",
                                "codigo_celda": "NA_sin_archivo", "fuente_codigo": "archivo del medio (sin celdas en el instrumento)",
                                "obs_estricta": False, "celda_agregada": 1}))
Z["celda_agregada"] = 0
Z = pd.concat([Z] + ag, ignore_index=True)
for c in ("n_candidatas", "n_leidas", "n_pendientes", "n_x", "n_no_amp", "n_amp", "n_amp_leidas", "n_noamp_sin_resolver", "n_desacuerdo",
          "n_sin_leer", "n_pendiente_B", "n_adjudicados_cierre", "n_amp_no_registradas"):
    Z[c] = Z[c].fillna(0).astype(int)
Z["marco"] = np.where(Z.capa == "regional", "regional", np.where(Z.medio == "pulzo", "fuera del marco", "once medios"))
Z["panel8"] = ((Z.capa == "nacional") & Z.medio.isin(PANEL8)).astype(int)
Z["z_estricta"] = Z.z
cols = ["id_victima", "medio", "anio", "capa", "marco", "panel8", "codigo_celda", "z_estricta", "z_corte", "fuente_codigo", "estado_verdad",
        "estado_instrumento", "obs_estricta", "alcance", "n_candidatas", "n_leidas", "n_pendientes", "n_x", "n_no_amp", "n_amp", "n_amp_leidas",
        "n_amp_no_registradas", "n_desacuerdo", "n_sin_leer", "n_pendiente_B", "n_adjudicados_cierre", "celda_agregada"]
Z = Z.reindex(columns=cols).sort_values(["anio", "capa", "id_victima", "medio"]).reset_index(drop=True)
Z.to_csv(OUT / "celdas_v10.csv", index=False, encoding="utf-8")

P = pd.concat(PAR, ignore_index=True)
pc = ["id_nota", "id_victima", "medio", "anio", "capa", "tipo", "regla", "cierta", "prioridad", "prioridad_ampliada", "leida", "fuente_texto",
      "fecha_publicacion", "fuente_fecha", "dias_desde_hecho", "fuera_ventana", "confirmacion", "nombre_en_cuerpo", "codigo_A", "codigo_B",
      "B_codigo_crudo", "B_regla_sin_nombre", "B_nombra", "B_es_otra_victima", "B_apellido_coincide", "B_trata_muerte", "B_rol_nombrado",
      "B_responsable", "B_atribuye", "B_voces", "B_estigma", "B_quien_estigma", "B_agencia", "B_organizacion_social", "B_hecho_colectivo",
      "B_replica_agencia", "B_formato", "B_version", "B_huella", "B_modelo", "B_digest", "codigo_adjudicado", "adj_gana", "adj_par",
      "adj_cierre", "fuente_codigo", "codigo_final"]
P.reindex(columns=pc).to_csv(OUT / "pares_v10.csv", index=False, encoding="utf-8")

# ------------------------------------------------------------------------------------------- víctimas, hechos y medios
V = pd.read_csv(bc.INT / "victimas_2016_2026.csv", dtype=str)
V = V[V.anio.isin(["2022", "2023", "2024", "2025", "2026"])]
vc = ["id", "anio", "rol", "sector", "sector_indepaz", "departamento", "municipio", "region", "divipola_mpio", "divipola_dpto", "lat", "lon",
      "fecha", "id_hecho", "victimas_hecho", "dist_bogota_km", "dist_capital_km", "capital_dep", "sexo_inferido", "sexo_lista",
      "ventana_electoral", "figura_publica", "tambien_lider", "responsable_lista", "fuente_lista", "fecha_consulta", "en_v9"]
V = V[vc].rename(columns={"id": "id_victima"})
n11 = Z[Z.marco == "once medios"]
res = n11.groupby("id_victima").agg(unos_nac=("codigo_celda", lambda s: int((s == "1").sum())),
                                    na_nac=("codigo_celda", lambda s: int(s.str.startswith("NA").sum())))
res["sin_nota_nac"] = (res.unos_nac == 0).astype(int)
p8 = Z[Z.panel8 == 1].groupby("id_victima").codigo_celda.apply(lambda s: int((s == "1").sum())).rename("unos_panel8")
rg = Z[Z.capa == "regional"]
rr = rg.groupby("id_victima").agg(celdas_reg_en_alcance=("alcance", lambda s: int((s == "dentro").sum())),
                                  unos_reg=("codigo_celda", lambda s: int((s == "1").sum())))
pul = Z[Z.marco == "fuera del marco"].groupby("id_victima").codigo_celda.apply(lambda s: int((s == "1").sum())).rename("unos_pulzo")
V = V.merge(res, left_on="id_victima", right_index=True, how="left").merge(p8, left_on="id_victima", right_index=True, how="left") \
     .merge(rr, left_on="id_victima", right_index=True, how="left").merge(pul, left_on="id_victima", right_index=True, how="left")
V.to_csv(OUT / "victimas_v10.csv", index=False, encoding="utf-8")
H = V.groupby("id_hecho").agg(anio=("anio", "first"), fecha=("fecha", "first"), departamento=("departamento", "first"),
                              municipio=("municipio", "first"), divipola_mpio=("divipola_mpio", "first"),
                              victimas_en_lista=("id_victima", "size"), victimas_hecho_indepaz=("victimas_hecho", "first"),
                              lideres=("rol", lambda s: int((s == "Líder").sum())), firmantes=("rol", lambda s: int((s == "Firmante").sum())),
                              victimas_con_nota_nac=("sin_nota_nac", lambda s: int((s == 0).sum())),
                              victimas_con_nota_reg=("unos_reg", lambda s: int((s > 0).sum()))).reset_index()
H.to_csv(OUT / "hechos_v10.csv", index=False, encoding="utf-8")
AM = pd.read_csv(bc.REGD / "alcance_medios.csv", dtype=str)
filas = []
for (m, capa), g in Z.groupby(["medio", "capa"]):
    f = {"medio": m, "capa": capa, "tipo": TIPO_MEDIO.get(m, "regional (capa regional, dentro de su alcance)"),
         "marco": g.marco.iloc[0], "panel8": int(m in PANEL8 and capa == "nacional")}
    if capa == "regional":
        a = AM[AM.medio == m]
        f.update(nombre=a.nombre.iloc[0] if len(a) else m, alcance=a.region.iloc[0] if len(a) else "", criterio_alcance=a.criterio.iloc[0] if len(a) else "")
    for anio, ga in g.groupby("anio"):
        ga = ga[ga.codigo_celda != "NA_estructural"]
        f[f"obs_{anio}"] = round(float(ga.obs_estricta.astype(str).isin(["True", "1"]).mean()), 3) if len(ga) else np.nan
    filas.append(f)
M = pd.DataFrame(filas)
nom = {"espectador": "El Espectador", "caracol": "Caracol Radio", "infobae": "Infobae", "blu": "Blu Radio", "cambio": "Cambio", "heraldo": "El Heraldo",
       "vanguardia": "Vanguardia", "lasilla": "La Silla Vacía", "las2orillas": "Las2orillas", "colombiainforma": "Colombia Informa",
       "verdadabierta": "Verdad Abierta", "pulzo": "Pulzo"}
M["nombre"] = M.nombre.fillna(M.medio.map(nom)) if "nombre" in M else M.medio.map(nom)
M.to_csv(OUT / "medios_v10.csv", index=False, encoding="utf-8")

# ------------------------------------------------------------------------------------------- cifras
def cifras(g):
    d = {k: int((g.codigo_celda == k).sum()) for k in ORDEN}
    d["celdas"] = len(g); d["unos"] = d["1"]
    d["ceros_corte_total"] = d["0_leido"] + d["0_sin_candidatas"] + d["0_corte"]
    d["NA_total"] = d["NA_sin_archivo"] + d["NA_estructural"] + d["NA_pendiente"] + d["NA_fuera_marco"]
    return d


def sin_1(g):
    vv = g.groupby("id_victima").codigo_celda.apply(lambda x: (x == "1").any())
    return len(vv), int((~vv).sum()), round(100 * float((~vv).mean()), 1) if len(vv) else np.nan


T = []
grupos = [((a, m), g) for (a, m), g in Z.groupby(["anio", "marco"])] + [((a, "panel de ocho"), g) for a, g in Z[Z.panel8 == 1].groupby("anio")]
for (anio, marco), g in grupos:
    s = {"anio": anio, "marco": marco, **cifras(g)}
    s["victimas"], s["victimas_sin_ningun_1"], s["pct_sin_ningun_1"] = sin_1(g)
    if marco == "regional":                 # solo celdas dentro del alcance; Radio Nacional tiene alcance nacional, se separa
        gi = g[g.alcance == "dentro"]
        s["victimas_regional_en_alcance"], s["sin_1_regional_en_alcance"], _ = sin_1(gi)
        s["victimas_regional_sede_en_alcance"], s["sin_1_regional_sede_en_alcance"], _ = sin_1(gi[gi.medio != "radionacional"])
    T.append(s)
T = pd.DataFrame(T)
T = T[["anio", "marco", "victimas", "celdas"] + ORDEN + ["ceros_corte_total", "NA_total", "victimas_sin_ningun_1", "pct_sin_ningun_1"] +
      [c for c in ("victimas_regional_en_alcance", "sin_1_regional_en_alcance", "victimas_regional_sede_en_alcance",
                   "sin_1_regional_sede_en_alcance") if c in T]].sort_values(["anio", "marco"])
T.to_csv(OUT / "cifras_anio.csv", index=False, encoding="utf-8")
TM = pd.DataFrame([{"anio": a, "capa": c, "medio": m, **cifras(g)} for (a, c, m), g in Z.groupby(["anio", "capa", "medio"])])
TM.to_csv(OUT / "cifras_medio_anio.csv", index=False, encoding="utf-8")
print(T.to_string())

# ------------------------------------------------------------------------------------------- comparación con la provisional
Pv = pd.read_csv(PROV, dtype={"anio": str})
TIPO_PROV = {"leido": "0_leido", "sin ninguna candidata": "0_sin_candidatas", "corte: ampliadas sin leer": "0_corte",
             "corte: instrumento leído, ampliadas leídas o sin ampliadas": "0_corte", "ventana no observada": "NA_sin_archivo",
             "pendiente del instrumento": "NA_pendiente"}
Pv["codigo_prov"] = np.where(Pv.z_corte == 1, "1", Pv.tipo_cero.fillna("").map(TIPO_PROV).fillna(Pv.tipo_na.fillna("").map(TIPO_PROV)))
Zc = Z[(Z.marco == "once medios") & Z.anio.isin(["2024", "2025"])]
X = Pv.rename(columns={"id_caso": "id_victima", "z_corte": "z_corte_prov"})[["id_victima", "medio", "anio", "z_corte_prov", "codigo_prov"]].merge(
    Zc[["id_victima", "medio", "anio", "z_corte", "codigo_celda", "n_adjudicados_cierre", "n_desacuerdo"]], on=["id_victima", "medio", "anio"], how="outer", indicator=True)
f = lambda v: "NA" if pd.isna(v) else str(int(v))
X["cambio_z_corte"] = [f"{f(a)} a {f(b)}" for a, b in zip(X.z_corte_prov, X.z_corte)]
X["difiere_z"] = [f(a) != f(b) for a, b in zip(X.z_corte_prov, X.z_corte)]
X["difiere_tipo"] = X.codigo_prov != X.codigo_celda
X["origen"] = np.select([X._merge != "both", X.difiere_z & (X.n_adjudicados_cierre > 0), X.difiere_z,
                         X.difiere_tipo & (X.n_adjudicados_cierre > 0), X.difiere_tipo],
                        ["celda solo en una de las dos", "adjudicación del cierre", "OTRO (revisar)", "adjudicación del cierre (mismo z_corte)",
                         "regla de borde de la tipología"], "")
D = X[X.difiere_z | X.difiere_tipo | (X._merge != "both")].drop(columns=["_merge"])
D.to_csv(OUT / "comparacion_provisional_2024_2025.csv", index=False, encoding="utf-8")
resumen = {"celdas_provisional": len(Pv), "celdas_cerrada_once_medios_2024_2025": len(Zc),
           "difieren_en_z_corte": int(X.difiere_z.sum()), "difieren_solo_en_tipo": int((~X.difiere_z & X.difiere_tipo).sum()),
           "por_origen": D.origen.value_counts().to_dict(),
           "cambios_z_corte": X[X.difiere_z].groupby(["anio", "cambio_z_corte"]).size().rename("celdas").reset_index().to_dict(orient="records"),
           "provisional": {a: {"unos": int((g.z_corte_prov == 1).sum()), "ceros": int((g.z_corte_prov == 0).sum()), "NA": int(g.z_corte_prov.isna().sum())}
                           for a, g in X[X._merge != "right_only"].groupby("anio")},
           "cerrada": {a: {"unos": int((g.z_corte == 1).sum()), "ceros": int((g.z_corte == 0).sum()), "NA": int(g.z_corte.isna().sum())}
                       for a, g in X[X._merge != "left_only"].groupby("anio")}}
resumen["regla_sin_texto_visible"] = CAMBIO_VACIAS
json.dump(resumen, open(OUT / "comparacion_provisional_resumen.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
print(json.dumps(resumen, indent=1, ensure_ascii=False, default=str))
