# Reanálisis, paso 09: brecha PDET y comparación por rol bajo error de medición diferencial.
# Para cada grupo (PDET y no PDET; líderes y firmantes): víctimas sin nota localizada, ceros sin candidatas, celdas sin
# observar, unos que no tuvieron doble lectura sobre cuerpo, y cuánto error diferencial borraría o invertiría la brecha.
# Modelo de error explícito (no estimado): una fracción m de las víctimas con cobertura verdadera del grupo de mayor
# proporción sin nota quedó sin nota localizada por error del instrumento, y ninguna del otro grupo:
#   sin_obs_g = t_g + m (1 - t_g)  =>  la brecha se borra con m* = (s_A - s_B) / (1 - s_B).
# Y el caso contrario (falsos positivos en el grupo de menor proporción): fracción f de sus víctimas con nota que en
# verdad no la tiene: se borra con f* = (s_A - s_B) / (1 - s_B) sobre las con nota del grupo B... se da en víctimas.
# Remuestreo por municipios (5 000 réplicas, semilla 20261216; las mismas que B_territorio/t04_contrastes.py) para el intervalo de la brecha observada.
# Solo conteos. Uso: python -I -X utf8 09_brechas_error_diferencial.py
import json, pandas as pd, numpy as np
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "comun"))
from rutas import BASE, ANALISIS  # noqa: E402
B = str(BASE) + "/"; DIR_RE = str(ANALISIS / "a01_base_y_cifra") + "/"
M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
V = pd.read_csv(B + "victimas_v10.csv", dtype=str, keep_default_na=False); V = V[V.anio.isin(["2024", "2025"])]
# Guion de la etapa local: la tabla de territorio por víctima vive en la carpeta de trabajo y no se publica.
MN = pathlib.Path(r"<raiz_de_trabajo>")
TERR_LOCAL = MN / "articulo_2026-12" / "datos_nuevos" / "B_territorio_2026-12-11" / "victimas_territorio_LOCAL.csv"
if not TERR_LOCAL.exists():
    sys.exit("09_brechas_error_diferencial.py es un guion de la etapa local: falta la tabla de territorio por víctima "
             f"({TERR_LOCAL.relative_to(MN).as_posix()} bajo la carpeta de trabajo), que no se publica. Su salida "
             "agregada está versionada en analisis/a01_base_y_cifra/tablas/09_brechas_error_diferencial.json.")
T = pd.read_csv(TERR_LOCAL, dtype=str)
V = V.merge(T[["id_victima", "pdet", "cod"]], on="id_victima", how="left"); assert V.pdet.notna().all() and len(V) == 418
C = pd.read_csv(B + "celdas_v10.csv", dtype=str, keep_default_na=False)
C = C[(C.anio.isin(["2024", "2025"])) & (C.capa == "nacional") & (C.medio.isin(M11))]
P = pd.read_csv(B + "pares_v10.csv", dtype=str, keep_default_na=False)
P = P[(P.anio.isin(["2024", "2025"])) & (P.capa == "nacional") & (P.medio.isin(M11))]
U = P[(P.codigo_final == "1") & (P.fuera_ventana != "1")]
fuerte = U[(U.fuente_codigo == "doble") & (U.fuente_texto != "solo_titular")].groupby("id_victima").size()
g = C.assign(uno=C.codigo_celda == "1").groupby("id_victima").uno.sum()
V = V.set_index("id_victima"); V["sin"] = g.reindex(V.index) == 0
V["na"] = C.assign(na=C.codigo_celda.str.startswith("NA")).groupby("id_victima").na.sum().reindex(V.index)
V["debil"] = (~V.sin) & (fuerte.reindex(V.index).fillna(0) == 0)
out = {}
for nombre, col, a, b in (("PDET", "pdet", "1", "0"), ("rol", "rol", "Firmante", "Líder")):
    r = {}
    for lab in (a, b):
        vs = V[V[col] == lab].index; cs = C[C.id_victima.isin(vs)]
        r[lab] = {"victimas": len(vs), "sin_nota": int(V.loc[vs, "sin"].sum()), "pct_sin_nota": round(100 * V.loc[vs, "sin"].mean(), 1),
                  "cota_inferior": int((V.loc[vs, "sin"] & (V.loc[vs, "na"] == 0)).sum()),
                  "celdas": len(cs), "pct_cero_sin_candidata": round(100 * (cs.codigo_celda == "0_sin_candidatas").mean(), 1),
                  "pct_cero_por_corte": round(100 * (cs.codigo_celda == "0_corte").mean(), 2),
                  "pct_sin_observar": round(100 * cs.codigo_celda.str.startswith("NA").mean(), 1),
                  "con_nota_sin_doble_lectura_sobre_cuerpo": int(V.loc[vs, "debil"].sum())}
    sa, sb = r[a]["sin_nota"] / r[a]["victimas"], r[b]["sin_nota"] / r[b]["victimas"]
    alto, bajo = (a, b) if sa >= sb else (b, a); s_hi, s_lo = max(sa, sb), min(sa, sb)
    n_hi = r[alto]["victimas"]; n_lo = r[bajo]["victimas"]
    r["brecha_puntos"] = round(100 * (sa - sb), 1)
    r["borra_falsos_negativos_en_" + alto] = {"fraccion_de_las_cubiertas": round((s_hi - s_lo) / (1 - s_lo), 3),
                                              "victimas": round((s_hi - s_lo) / (1 - s_lo) * (1 - s_hi) * n_hi / (1 - (s_hi - s_lo) / (1 - s_lo)), 1)}
    # equivalente directo: cuántas víctimas sin nota del grupo alto deberían tener nota para igualar proporciones
    r["victimas_sin_nota_del_grupo_alto_que_deberian_tener_nota_para_igualar"] = round(r[alto]["sin_nota"] - s_lo * n_hi, 1)
    r["victimas_con_nota_del_grupo_bajo_que_deberian_ser_falsas_para_igualar"] = round(s_hi * n_lo - r[bajo]["sin_nota"], 1)
    out[nombre] = r
# brecha PDET con remuestreo por municipios
rng = np.random.default_rng(20261216); mun = V.groupby("cod")
grupos = [df for _, df in mun]; bs = []
for _ in range(5000):
    s = pd.concat([grupos[i] for i in rng.integers(0, len(grupos), len(grupos))])
    p1 = s[s.pdet == "1"].sin.mean(); p0 = s[s.pdet == "0"].sin.mean(); bs.append(100 * (p1 - p0))
out["PDET"]["brecha_ic95_municipios"] = [round(float(np.percentile(bs, 2.5)), 1), round(float(np.percentile(bs, 97.5)), 1)]
out["PDET"]["municipios"] = len(grupos)
json.dump(out, open(DIR_RE + "tablas/09_brechas_error_diferencial.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
