# Reanálisis, paso 07: la dirección del error de la cifra central (64 víctimas sin nota localizada de 418).
# (a) Hacia arriba: cuántas de las 354 víctimas con nota dependen de un solo par con código 1, de una sola nota, de un
#     solo medio, de notas cuyo 1 no lo confirmaron dos lectores (adjudicado, archivo de Internet leído solo por el lector
#     de reglas) o de notas con solo el titular. Si esos unos fueran falsos, la cifra sube.
# (b) Hacia abajo: cuántas de las 64 tienen pares leídos sin código final con un voto de 1 (A o B), pares en X o M,
#     celdas sin observar o ceros por corte. Si esas notas fueran verdaderas, la cifra baja.
# Escenarios explícitos (no es un modelo): se aplican reglas de conversión y se recuentan víctimas sin nota.
# Solo conteos. Uso: python -I -X utf8 07_direccion_error.py
import json, pandas as pd, numpy as np
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "comun"))
from rutas import BASE, ANALISIS  # noqa: E402
B = str(BASE) + "/"; DIR_RE = str(ANALISIS / "a01_base_y_cifra") + "/"
M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
P = pd.read_csv(B + "pares_v10.csv", dtype=str, keep_default_na=False)
N = P[(P.anio.isin(["2024", "2025"])) & (P.capa == "nacional") & (P.medio.isin(M11))].copy()
C = pd.read_csv(B + "celdas_v10.csv", dtype=str, keep_default_na=False)
C = C[(C.anio.isin(["2024", "2025"])) & (C.capa == "nacional") & (C.medio.isin(M11))].copy()
V = pd.read_csv(B + "victimas_v10.csv", dtype=str, keep_default_na=False); V = V[V.anio.isin(["2024", "2025"])]
assert len(V) == 418 and len(C) == 4598
C["uno"] = C.codigo_celda == "1"
g = C.groupby("id_victima").uno.sum(); con = g[g > 0].index; sin = g[g == 0].index
out = {"victimas": 418, "con_nota": len(con), "sin_nota": len(sin)}
# pares que sostienen cada 1: código final 1 dentro de la ventana
U = N[(N.codigo_final == "1") & (N.fuera_ventana != "1")].copy()
U["doble_lectura"] = U.fuente_codigo == "doble"; U["adjudicado"] = U.fuente_codigo == "adjudicado"; U["solo_reglas"] = U.fuente_codigo == "wayback"
U["solo_titular"] = U.fuente_texto == "solo_titular"
assert set(U.fuente_codigo) <= {"doble", "adjudicado", "wayback"}, set(U.fuente_codigo)
pv = U.groupby("id_victima").agg(pares=("id_nota", "size"), notas=("id_nota", "nunique"), medios=("medio", "nunique"),
                                   n_doble=("doble_lectura", "sum"), n_titular=("solo_titular", "sum"))
pv["n_doble_con_cuerpo"] = U[U.doble_lectura & ~U.solo_titular].groupby("id_victima").size().reindex(pv.index).fillna(0)
assert set(pv.index) == set(con)
fr = {
 "una_sola_nota": int((pv.notas == 1).sum()),
 "un_solo_medio": int((pv.medios == 1).sum()),
 "un_solo_par": int((pv.pares == 1).sum()),
 "ningun_1_con_doble_lectura (todos adjudicados o solo lector de reglas)": int((pv.n_doble == 0).sum()),
 "ningun_1_con_doble_lectura_sobre_cuerpo (adjudicado, solo reglas o solo titular)": int((pv.n_doble_con_cuerpo == 0).sum()),
 "todos_sus_1_de_solo_titular": int((pv.n_titular == pv.pares).sum()),
 "una_sola_nota_y_sin_doble_lectura_sobre_cuerpo": int(((pv.notas == 1) & (pv.n_doble_con_cuerpo == 0)).sum()),
}
out["fragilidad_de_las_354"] = fr
out["pares_1_por_fuente"] = U.fuente_codigo.value_counts().to_dict(); out["pares_1_solo_titular"] = int(U.solo_titular.sum())
# hacia abajo: las 64
L = N[(N.leida == "1")].copy()
L["voto1"] = (L.codigo_A == "1") | (L.codigo_B == "1")
pend = L[(L.codigo_final == "") & L.voto1]
xm = N[N.codigo_final.isin(["X", "M"])]
Cs = C[C.id_victima.isin(sin)]
abajo = {
 "con_par_pendiente_con_voto_1": int(pend[pend.id_victima.isin(sin)].id_victima.nunique()),
 "pares_pendientes_con_voto_1_en_las_64": int(pend.id_victima.isin(sin).sum()),
 "con_par_en_X": int(xm[(xm.codigo_final == "X") & xm.id_victima.isin(sin)].id_victima.nunique()),
 "con_par_en_M": int(xm[(xm.codigo_final == "M") & xm.id_victima.isin(sin)].id_victima.nunique()),
 "con_celda_sin_observar": int(Cs[Cs.codigo_celda.str.startswith("NA")].id_victima.nunique()),
 "con_cero_por_corte": int(Cs[Cs.codigo_celda == "0_corte"].id_victima.nunique()),
 "con_alguno_de_los_anteriores": int(len(set(pend[pend.id_victima.isin(sin)].id_victima) | set(xm[xm.id_victima.isin(sin)].id_victima) |
                                       set(Cs[Cs.codigo_celda.str.startswith("NA") | (Cs.codigo_celda == "0_corte")].id_victima))),
}
out["las_64"] = abajo
# pendientes con voto 1 en todo el núcleo y dónde caen
pc = pend.merge(C[["id_victima", "medio", "codigo_celda"]], on=["id_victima", "medio"], how="left")
out["pares_pendientes_con_voto_1"] = len(pend); out["sus_celdas_por_estado"] = pc.drop_duplicates(["id_victima", "medio"]).codigo_celda.value_counts().to_dict()
# escenarios
def sin_nota(unos_por_victima): return int((unos_por_victima.reindex(V.id_victima).fillna(0) == 0).sum())
base = C.groupby("id_victima").uno.sum()
esc = {"escenario 0 base": sin_nota(base)}
# arriba: se retiran los unos que no tienen doble lectura sobre cuerpo
Uf = U[U.doble_lectura & ~U.solo_titular]
cel_f = Uf.groupby(["id_victima", "medio"]).size()
esc["escenario 1 arriba: solo cuentan unos con doble lectura sobre cuerpo"] = sin_nota(cel_f.groupby(level=0).size())
Ua = U[~U.adjudicado]; esc["escenario 2 arriba: se retiran los unos adjudicados"] = sin_nota(Ua.groupby(["id_victima", "medio"]).size().groupby(level=0).size())
Ub = U[~U.solo_reglas]; esc["escenario 3 arriba: se retiran los unos del archivo de Internet (solo lector de reglas)"] = sin_nota(Ub.groupby(["id_victima", "medio"]).size().groupby(level=0).size())
Ut = U[~U.solo_titular]; esc["escenario 4 arriba: se retiran los unos de solo titular"] = sin_nota(Ut.groupby(["id_victima", "medio"]).size().groupby(level=0).size())
# abajo
nuevos = set(pend[pend.fuera_ventana != "1"].id_victima)
esc["escenario 5 abajo: todo par pendiente con un voto de 1 pasa a 1"] = int(len(set(sin) - nuevos))
nuevos_x = nuevos | set(xm[(xm.codigo_final == "X") & (xm.fuera_ventana != "1")].id_victima)
esc["escenario 6 abajo: además todo X pasa a 1"] = int(len(set(sin) - nuevos_x))
na_v = set(Cs[Cs.codigo_celda.str.startswith("NA")].id_victima)
esc["escenario 7 abajo: escenario 6 y además toda celda sin observar es nota (cota inferior ampliada)"] = int(len(set(sin) - nuevos_x - na_v))
esc["Cota inferior del protocolo (toda celda sin observar es nota)"] = int(len(set(sin) - na_v))
tit0 = N[(N.leida == "1") & (N.fuente_texto == "solo_titular") & (N.codigo_final != "1") & (N.fuera_ventana != "1")]
out["las_64"]["con_par_de_solo_titular_no_1"] = int(tit0.id_victima.isin(sin).sum() and tit0[tit0.id_victima.isin(sin)].id_victima.nunique())
esc["escenario 8 tope sin sentido sustantivo: todo par de solo titular leído como no 1 pasa a 1"] = int(len(set(sin) - set(tit0.id_victima)))
titn = tit0[tit0.codigo_A.isin(["M", "X"]) | tit0.codigo_B.isin(["M", "X"]) | (tit0.nombre_en_cuerpo == "1")]
out["las_64"]["con_par_de_solo_titular_con_nombre_detectado"] = int(titn[titn.id_victima.isin(sin)].id_victima.nunique())
esc["escenario 9 abajo: escenario 6 y además todo par de solo titular con el nombre detectado (A o B en M o X) pasa a 1"] = int(len(set(sin) - nuevos_x - set(titn.id_victima)))
mm = set(xm[(xm.codigo_final == "M") & (xm.fuera_ventana != "1")].id_victima)
esc["escenario 10 abajo: escenario 9 y además todo M pasa a 1"] = int(len(set(sin) - nuevos_x - set(titn.id_victima) - mm))
# los 375 pares leídos sin código final: en qué celdas caen
pen = N[(N.leida == "1") & (N.codigo_final == "")].merge(C[["id_victima", "medio", "codigo_celda"]], on=["id_victima", "medio"], how="left")
out["pares_leidos_sin_codigo_final"] = len(pen)
out["celdas_de_esos_pares_por_estado"] = pen.drop_duplicates(["id_victima", "medio"]).codigo_celda.value_counts().to_dict()
out["victimas_sin_nota_con_esos_pares"] = int(pen.id_victima.isin(sin).sum() and pen[pen.id_victima.isin(sin)].id_victima.nunique())
out["escenarios_sin_nota"] = esc
# matriz de fragilidad cruzada para el rango: lo peor hacia arriba y lo peor hacia abajo
sust = {k: v for k, v in esc.items() if not k.startswith("escenario 8") and not k.startswith("escenario 7") and not k.startswith("Cota")}
out["rango_escenarios_errores_de_lectura (sin tocar celdas sin observar)"] = {"minimo": min(sust.values()), "maximo": max(sust.values())}
out["rango_con_celdas_sin_observar"] = {"minimo": esc["escenario 7 abajo: escenario 6 y además toda celda sin observar es nota (cota inferior ampliada)"], "maximo": max(sust.values())}
json.dump(out, open(DIR_RE + "tablas/07_direccion_error.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
