# Reanálisis, paso 06: el flujo de lectura del núcleo contado sin huecos, desde pares_v10.csv y celdas_v10.csv (solo lectura).
# Pares candidatos -> con texto -> leídos por A -> leídos por B -> desacuerdos -> adjudicados -> código final -> celdas.
# Resuelve 17 546 frente a 17 539, 769 desacuerdos frente a 390, 396 o 400 adjudicados, y fija el subconjunto del kappa.
# Solo conteos. Uso: python -I -X utf8 06_flujo_lectura.py
import json, pandas as pd, numpy as np
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "comun"))
from rutas import BASE, ANALISIS  # noqa: E402
B = str(BASE) + "/"; DIR_RE = str(ANALISIS / "a01_base_y_cifra") + "/"
M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
P = pd.read_csv(B + "pares_v10.csv", dtype=str, keep_default_na=False)
N = P[(P.anio.isin(["2024", "2025"])) & (P.capa == "nacional") & (P.medio.isin(M11))].copy()
out = {}
def ct(a, b): return pd.crosstab(N[a].replace("", "(vacío)"), N[b].replace("", "(vacío)"), margins=True)
out["pares_candidatos"] = len(N); out["notas_distintas"] = N.id_nota.nunique()
out["con_texto"] = int((N.fuente_texto != "").sum()); out["leidos"] = int((N.leida == "1").sum())
print("== fuente_texto por leida\n", ct("fuente_texto", "leida"))
print("\n== tipo por leida\n", ct("tipo", "leida"))
# lector A y B
A = N.codigo_A; Bc = N.codigo_B
out["leidos_por_A"] = int((A != "").sum()); out["leidos_por_B"] = int((Bc != "").sum())
out["B_sin_A"] = int(((Bc != "") & (A == "")).sum())
ab = N[(A != "") & (Bc != "")]
out["leidos_por_A_y_B"] = len(ab); out["desacuerdos_A_B_4_codigos"] = int((ab.codigo_A != ab.codigo_B).sum())
out["acuerdo_4_codigos"] = float((ab.codigo_A == ab.codigo_B).mean())
def kappa(x, y):
    cats = sorted(set(x) | set(y)); po = float(np.mean(x == y))
    pe = float(sum(np.mean(x == c) * np.mean(y == c) for c in cats)); return po, pe, (po - pe) / (1 - pe)
po, pe, k4 = kappa(ab.codigo_A.to_numpy(), ab.codigo_B.to_numpy())
po2, pe2, k2 = kappa((ab.codigo_A == "1").to_numpy(), (ab.codigo_B == "1").to_numpy())
out["kappa_4_codigos"] = {"po": po, "pe": pe, "kappa": k4, "n": len(ab)}
out["kappa_binario"] = {"po": po2, "pe": pe2, "kappa": k2, "n": len(ab), "desacuerdos_binarios": int(((ab.codigo_A == "1") != (ab.codigo_B == "1")).sum())}
print("\n== A por B (pares con los dos)\n", pd.crosstab(ab.codigo_A, ab.codigo_B, margins=True))
# adjudicación
dis = ab[ab.codigo_A != ab.codigo_B]
print("\n== desacuerdos: adj_gana\n", dis.adj_gana.replace("", "(vacío)").value_counts().to_string())
print("\n== desacuerdos: fuente_codigo\n", dis.fuente_codigo.replace("", "(vacío)").value_counts().to_string())
print("\n== desacuerdos: codigo_final\n", dis.codigo_final.replace("", "(vacío)").value_counts().to_string())
print("\n== desacuerdos: tipo de desacuerdo (A>B)\n", (dis.codigo_A + ">" + dis.codigo_B).value_counts().to_string())
out["desacuerdos_con_adjudicacion_registrada"] = int((dis.adj_gana != "").sum())
for gana in ("A", "B", "otro"):
    out[f"desacuerdos_adjudicador_eligio_{gana}"] = int((dis.adj_gana == gana).sum())
out["desacuerdos_codigo_adjudicado_no_vacio"] = int((dis.codigo_adjudicado != "").sum())
out["todos_codigo_adjudicado_no_vacio"] = int((N.codigo_adjudicado != "").sum()); out["todos_adj_gana_no_vacio"] = int((N.adj_gana != "").sum())
out["todos_fuente_codigo_adjudicado"] = int((N.fuente_codigo == "adjudicado").sum())
print("\n== adj_gana por fuente_codigo (todos)\n", ct("adj_gana", "fuente_codigo"))
print("\n== codigo_adjudicado no vacío: fuente_codigo\n", N[N.codigo_adjudicado != ""].fuente_codigo.replace("", "(vacío)").value_counts().to_string())
print("\n== codigo_adjudicado no vacío fuera de los desacuerdos A-B: (A, B)\n",
      (N[(N.codigo_adjudicado != "") & ~N.index.isin(dis.index)].codigo_A.replace("", "_") + "|" + N[(N.codigo_adjudicado != "") & ~N.index.isin(dis.index)].codigo_B.replace("", "_")).value_counts().to_string())
print("\n== desacuerdos con decisión binaria igual (los dos no-1) frente a distinta: código final\n",
      pd.crosstab(((dis.codigo_A == "1") != (dis.codigo_B == "1")).map({True: "difieren en 1", False: "solo 0/M/X"}), dis.codigo_final.replace("", "(vacío)"), margins=True))
# código final y fuente
print("\n== fuente_codigo por codigo_final (todos)\n", ct("fuente_codigo", "codigo_final"))
print("\n== leida por codigo_final\n", ct("leida", "codigo_final"))
# de pares con código final 1 a celdas con nota
C = pd.read_csv(B + "celdas_v10.csv", dtype=str, keep_default_na=False)
C = C[(C.anio.isin(["2024", "2025"])) & (C.capa == "nacional") & (C.medio.isin(M11))]
uno = N[N.codigo_final == "1"]
celdas_con_par1 = uno.groupby(["id_victima", "medio"]).size()
out["pares_final_1"] = len(uno); out["notas_distintas_final_1"] = uno.id_nota.nunique()
out["celdas_con_al_menos_un_par_1"] = len(celdas_con_par1)
u1 = uno.copy(); u1["dentro"] = u1.fuera_ventana != "1"
cel_dentro = u1[u1.dentro].groupby(["id_victima", "medio"]).size()
out["pares_final_1_fuera_ventana"] = int((uno.fuera_ventana == "1").sum())
out["celdas_con_par1_en_ventana"] = len(cel_dentro)
cel1 = C[C.codigo_celda == "1"].set_index(["id_victima", "medio"]).index
out["celdas_con_nota"] = len(cel1)
out["celdas_nota_sin_par1_en_ventana"] = int(len(set(cel1) - set(cel_dentro.index)))
out["celdas_par1_en_ventana_no_nota"] = int(len(set(cel_dentro.index) - set(cel1)))
out["celdas_nota_sin_ningun_par1"] = int(len(set(cel1) - set(celdas_con_par1.index)))
falta = set(cel1) - set(cel_dentro.index)
if falta:
    Cf = C.set_index(["id_victima", "medio"]).loc[list(falta)]
    print("\n== celdas con nota sin par 1 en ventana: fuente_codigo, lectura_dirigida\n", Cf.fuente_codigo.value_counts().to_string(), "\n", Cf.lectura_dirigida.value_counts().to_string())
sob = set(cel_dentro.index) - set(cel1)
if sob:
    Cs = C.set_index(["id_victima", "medio"]).loc[list(sob)]
    print("\n== celdas con par 1 en ventana que no son nota: codigo_celda\n", Cs.codigo_celda.value_counts().to_string())
# pares por celda con nota: cuántas notas sostienen cada 1
n_por_celda = cel_dentro.reindex(list(cel1)).fillna(0)
out["celdas_nota_con_un_solo_par1"] = int((n_por_celda == 1).sum())
# pares leídos sin código final
out["leidos_sin_codigo_final"] = int(((N.leida == "1") & (N.codigo_final == "")).sum())
print("\n== leídos sin código final: fuente_codigo\n", N[(N.leida == "1") & (N.codigo_final == "")].fuente_codigo.replace("", "(vacío)").value_counts().to_string())
print("\n== leídos sin código final: (A, B)\n", (N[(N.leida == "1") & (N.codigo_final == "")].codigo_A + "|" + N[(N.leida == "1") & (N.codigo_final == "")].codigo_B).value_counts().to_string())
json.dump(out, open(DIR_RE + "tablas/06_flujo_lectura.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n", json.dumps(out, ensure_ascii=False, indent=1))
