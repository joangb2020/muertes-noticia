# m08_base.py: la base de masacres. Sin red.
# Entradas: datos_LOCAL/pares_final_LOCAL.csv (m07), candidatas, cobertura de celdas (m02), lista de masacres (m01), cruce
# con la lista de líderes y firmantes (m02), salidas de B (atributos del hecho).
# Salidas LOCAL (identifican hechos): datos_LOCAL/masacres_atributos_LOCAL.csv (municipio, fecha, departamento, atributos),
#   datos_LOCAL/celdas_masacres_LOCAL.csv (todas las columnas).
# Salidas para el repositorio (solo id interno y agregados): tablas/base_celdas_masacres.csv (id interno, año, medio,
#   estado y y en las dos máscaras), tablas/base_masacres.csv (id interno, año, región, categoría de número de víctimas,
#   tipo por reglas, grado; sin departamento, municipio ni fecha), tablas/m08_estados.csv, tablas/m08_sin_nota.csv.
# Atributos por reglas (no por lectura humana):
#   urbana_capital   el municipio es capital de departamento (tabla de víctimas de la base)
#   ambito_reglas    sobre el texto de las notas con código final 1: «urbano» si alguna dice barrio o casco urbano y ninguna
#                    vereda, corregimiento, zona rural o finca; «rural» al revés; «mixto» si las dos; «sin_dato» si ninguna
#   fosa_reglas      alguna nota con 1 habla de fosa o de hallazgo de cuerpos o restos
#   ambito_B, fosa_B, responsable_B: lo que dice el lector B en los pares con código final 1 (voto de mayoría)
#   conflicto_B      el responsable que atribuyen las notas (B) es un grupo armado (ELN, disidencias, Clan del Golfo, otro)
#   victimas_lista   número de víctimas de la lista de líderes y firmantes que murieron en la masacre
import sys, pathlib, re, json
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10")); sys.path.insert(0, str(AQUI / "guiones"))
import instrumento as I
import m_celdas as MC, m_texto as T

ONCE = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
X = pd.read_csv(AQUI / "datos_LOCAL/pares_final_LOCAL.csv", keep_default_na=False)
E = pd.read_csv(AQUI / "datos_LOCAL/candidatas_LOCAL.csv", keep_default_na=False, dtype={"wb_timestamp": str})
CO = pd.read_csv(AQUI / "datos_LOCAL/cobertura_celdas_LOCAL.csv")
P = pd.read_csv(AQUI / "datos_LOCAL/masacres_LOCAL.csv", parse_dates=["fecha"])
VM = pd.read_csv(AQUI / "datos_LOCAL/victimas_en_masacre_LOCAL.csv", dtype=str)
V = pd.read_csv(MN / "02_datos/base_v12_ampliada/victimas_v10.csv", dtype=str)
REG = V.assign(d=V.departamento.map(I.canon_dep)).groupby("d").region.agg(lambda s: s.value_counts().index[0]).to_dict()

Lx = X.copy(); Lx["codigo"] = Lx.codigo.replace({"sin_codigo_final": "X"})
S_sim = MC.estados(CO, Lx, E, "simetrica").rename(columns={"estado": "estado_sim", "y": "y_sim"})
S_act = MC.estados(CO, Lx, E, "actual")[["id_masacre", "medio", "estado", "y"]].rename(columns={"estado": "estado_act", "y": "y_act"})
S = S_sim.merge(S_act, on=["id_masacre", "medio"])
S.to_csv(AQUI / "datos_LOCAL/celdas_masacres_LOCAL.csv", index=False)
import m_privacidad as PV
IDP = PV.ids_publicos()
S[["id_masacre", "anio", "medio", "estado_sim", "y_sim", "estado_act", "y_act"]].to_csv(AQUI / "datos_LOCAL/base_celdas_masacres_LOCAL.csv", index=False)
# versión pública: id al azar (sin año ni orden de fecha), sin año en la fila (va en base_masacres, generalizado)
S.assign(id_publico=S.id_masacre.map(IDP))[["id_publico", "medio", "estado_sim", "y_sim", "estado_act", "y_act"]].sort_values(
    ["id_publico", "medio"]).to_csv(AQUI / "tablas/base_celdas_masacres.csv", index=False)
est = pd.concat([S.groupby(["anio", "estado_sim"]).size().rename("simetrica"), S.groupby(["anio", "estado_act"]).size().rename("actual")], axis=1).fillna(0).astype(int)
est.index.names = ["anio", "estado"]
print(est.unstack(0, fill_value=0).to_string()); est.to_csv(AQUI / "tablas/m08_estados.csv")

# ---- atributos por reglas sobre las notas con 1
RX_URB = re.compile(r"\b(barrio\w*|casco urbano|zona urbana|comuna \d+|urbanizacion\w*)\b")
RX_RUR = re.compile(r"\b(vereda\w*|corregimiento\w*|zona rural|area rural|finca\w*|caserio\w*|resguardo\w*|inspeccion de policia)\b")
RX_FOSA = re.compile(r"\b(fosa\w*|restos oseos|hallazgo de (?:los )?cuerpos|hallaron (?:los )?cuerpos|encontraron (?:los )?cuerpos|cuerpos sin vida|hallados sin vida|encontrados sin vida)\b")
info = E.drop_duplicates(["url_c", "fuente"]).set_index(["url_c", "fuente"])
unos = X[X.codigo == "1"]
txt = {}
for r in unos.drop_duplicates(["url_c", "fuente"]).itertuples():
    u = info.loc[(r.url_c, r.fuente)]
    t = T.texto(u.url, r.id_nota, r.medio, r.fuente, u.wb_timestamp)
    tx = " " + I.norm_v10((t["titulo"] if t else u.titulo) + " " + " ".join(t["cuerpo"] if t else [])) + " "
    txt[(r.url_c, r.fuente)] = (bool(RX_URB.search(tx)), bool(RX_RUR.search(tx)), bool(RX_FOSA.search(tx)))
reglas = {}
for k, g in unos.groupby("id_masacre"):
    v = [txt[(a, b)] for a, b in zip(g.url_c, g.fuente)]
    u_, r_, f_ = any(x[0] for x in v), any(x[1] for x in v), any(x[2] for x in v)
    reglas[k] = {"ambito_reglas": "mixto" if u_ and r_ else "urbano" if u_ else "rural" if r_ else "sin_dato", "fosa_reglas": int(f_)}
fB = AQUI / "datos_LOCAL/lectura_B_LOCAL.csv"
bat = {}
if fB.exists():
    B = pd.read_csv(fB, dtype=str, keep_default_na=False)
    B = B.merge(unos[["id_masacre", "id_nota"]], on=["id_masacre", "id_nota"])
    B = B[B.codigo_B.isin(["1", "M"])]
    for k, g in B.groupby("id_masacre"):
        amb = g.B_ambito[g.B_ambito != "no_dice"].value_counts()
        res = g.B_responsable[~g.B_responsable.isin(["ninguno", "no_aplica", ""])].value_counts()
        bat[k] = {"ambito_B": amb.index[0] if len(amb) else "no_dice", "fosa_B": int((g.B_fosa == "True").mean() >= 0.5),
                  "responsable_B": res.index[0] if len(res) else "ninguno", "notas_B": len(g)}
A = P.copy()
A["region"] = A.dep_n.map(REG)
A["cat_victimas"] = np.where(A.n_victimas >= 5, "5 o más", np.where(A.n_victimas == 4, "4", np.where(A.n_victimas == 3, "3", "sin dato")))
A["victimas_lista"] = A.id_masacre.map(VM.groupby("id_masacre").size()).fillna(0).astype(int)
for k in ("ambito_reglas", "fosa_reglas"):
    A[k] = A.id_masacre.map(lambda i: reglas.get(i, {}).get(k, "sin_dato" if k == "ambito_reglas" else 0))
for k, d in (("ambito_B", "no_dice"), ("fosa_B", 0), ("responsable_B", "ninguno"), ("notas_B", 0)):
    A[k] = A.id_masacre.map(lambda i: bat.get(i, {}).get(k, d))
A["conflicto_B"] = A.responsable_B.isin(["eln", "disidencias_farc", "clan_del_golfo", "otro_grupo_armado"]).astype(int)
for m in ("sim", "act"):
    g = S.groupby("id_masacre").agg(grado=(f"y_{m}", lambda s: int((s == 1).sum())), obs=(f"y_{m}", lambda s: int(s.notna().sum())))
    A[f"grado_{m}"] = A.id_masacre.map(g.grado); A[f"obs_{m}"] = A.id_masacre.map(g.obs)
A["sin_nota"] = (A.grado_act == 0).astype(int)
A["todo_observado_resuelto"] = A.id_masacre.map(S.groupby("id_masacre").y_act.apply(lambda s: int(s.notna().all())))
A.to_csv(AQUI / "datos_LOCAL/masacres_atributos_LOCAL.csv", index=False)
A["sin_nota_sim"] = (A.grado_sim == 0).astype(int)
A["todo_observado_resuelto_sim"] = A.id_masacre.map(S.groupby("id_masacre").y_sim.apply(lambda s: int(s.notna().all())))
A.to_csv(AQUI / "datos_LOCAL/masacres_atributos_LOCAL.csv", index=False)
# versión pública: id al azar; solo año, región y tamaño en dos tramos, generalizados hasta que cada combinación tenga al
# menos cinco masacres (primero el tamaño, luego la región); grados y sin nota en la máscara simétrica. Sin víctimas de la
# lista, municipio, fecha ni atributos leídos de las notas.
R = pd.DataFrame({"id_publico": A.id_masacre.map(IDP), "anio": A.anio, "region": A.region,
                  "tamano": np.where(A.n_victimas == 3, "3", "4 o más o sin dato"),
                  "grado_sim": A.grado_sim, "obs_sim": A.obs_sim, "sin_nota_sim": A.sin_nota_sim})
for col, val in (("tamano", "sin publicar"), ("region", "otras regiones")):
    n = R.groupby(["anio", "region", "tamano"]).id_publico.transform("size")
    R.loc[n < 5, col] = val
n = R.groupby(["anio", "region", "tamano"]).id_publico.transform("size")
R.loc[n < 5, ["region", "tamano"]] = ["sin publicar", "sin publicar"]
while True:   # si el grupo «sin publicar» de un año sigue con menos de cinco, se le suma el grupo más pequeño de ese año
    k = R.groupby(["anio", "region", "tamano"]).size()
    chicos = k[k < 5]
    if chicos.empty: break
    a = chicos.index[0][0]
    otros = k.loc[a].drop(("sin publicar", "sin publicar"), errors="ignore").sort_values()
    r_, t_ = otros.index[0]
    R.loc[(R.anio == a) & (R.region == r_) & (R.tamano == t_), ["region", "tamano"]] = ["sin publicar", "sin publicar"]
R.sort_values("id_publico").to_csv(AQUI / "tablas/base_masacres.csv", index=False)

# ---- sin nota y sus cotas: principal con la máscara simétrica (la de todo el capítulo); la de la base como sensibilidad
filas = []
for (nm, per) in (("2024-2025", [2024, 2025]), ("2022-2023", [2022, 2023]), ("2022-2025", [2022, 2023, 2024, 2025])):
    a = A[A.anio.isin(per)]; s = S[S.anio.isin(per)]
    f = {"periodo": nm, "masacres": len(a)}
    for m, col in (("sim", "sin_nota_sim"), ("act", "sin_nota")):
        sn = a[a[col] == 1].id_masacre; ss = s[s.id_masacre.isin(sn)]
        sind1 = ss.groupby("id_masacre")[f"estado_{m}"].apply(lambda e: (e == "sin decidir").any())
        tor = "todo_observado_resuelto_sim" if m == "sim" else "todo_observado_resuelto"
        f.update({f"sin_nota_{m}": len(sn), f"pct_{m}": 100 * len(sn) / len(a), f"si_sin_decidir_fueran_1_{m}": len(sn) - int(sind1.sum()),
                  f"cota_inferior_{m}": int(a[(a[col] == 1) & (a[tor] == 1)].shape[0])})
    filas.append(f)
SN = pd.DataFrame(filas); SN.to_csv(AQUI / "datos_LOCAL/m08_sin_nota_LOCAL.csv", index=False)
SP = SN.copy(); cc = [c for c in SP.columns if c.startswith(("sin_nota", "si_sin", "cota"))]
for c in cc: SP[c] = SP[c].map(lambda v: "<5" if PV.pequeno(v) else v)
SP.drop(columns=[c for c in SP.columns if c.startswith("pct")]).to_csv(AQUI / "tablas/m08_sin_nota.csv", index=False)
print(SN.round(1).to_string(index=False))
for per in ([2024, 2025], [2022, 2023, 2024, 2025]):
    s = S[S.anio.isin(per)]
    print(per, "celdas", len(s), "| observadas sim", int(s.y_sim.notna().sum()), "unos sim", int((s.y_sim == 1).sum()),
          "densidad sim", round((s.y_sim == 1).sum() / s.y_sim.notna().sum(), 3),
          "| observadas act", int(s.y_act.notna().sum()), "unos act", int((s.y_act == 1).sum()), "densidad act", round((s.y_act == 1).sum() / s.y_act.notna().sum(), 3))
print(A.groupby("anio")[["ambito_reglas"]].value_counts().unstack(fill_value=0).to_string())
print("fosa por reglas:", A.groupby("anio").fosa_reglas.sum().to_dict(), "| conflicto (B):", A.groupby("anio").conflicto_B.sum().to_dict())
