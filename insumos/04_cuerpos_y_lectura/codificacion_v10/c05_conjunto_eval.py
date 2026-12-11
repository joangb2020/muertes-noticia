# c05_conjunto_eval.py: conjunto de pares para calibrar y evaluar el codificador B, y su particion desarrollo y evaluacion.
# Referencias (todas automaticas; ninguna humana):
#   v9_2025:  relectura de 2025 (219 pares; codigo final = acuerdo A-B o adjudicador automatico de la v9).
#   v9_2024:  pares de doble codificacion de 2024 (doble = 1).
#   v9_laultima: relectura de La Ultima (censo, 111 pares).
#   v9_neg:   pares de la lectura de ausencias con codigo del modelo de lenguaje de la v9.
#   rev_*:    etiquetas del revisor automatico de la construccion (lc04c celdas via municipio, lc04d pares M, X y otros).
# Particion: 30 % de las NOTAS a desarrollo (estratificada por conjunto y codigo de referencia), 70 % a evaluacion; ninguna
# nota en las dos. Semilla fija. Salida: codificacion_v10\eval_pares.csv (sin nombres ni texto).
import sys, csv, json, hashlib
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import numpy as np, pandas as pd
from cv_comun import V9, EXT, REV, COD, SEMILLA, id_nota, id_nota_v0, v9_cache

def leer(f):
    try:
        return pd.read_csv(f, dtype=str, engine="python")
    except pd.errors.ParserError:      # motivos con comas sin comillas: se parte en las dos primeras comas
        lin = f.read_text(encoding="utf-8").splitlines()
        cab = lin[0].split(",")
        return pd.DataFrame([x.split(",", len(cab) - 1) for x in lin[1:] if x.strip()], columns=cab)

filas = []
R = leer(V9 / "resultados" / "relectura_adjudicada.csv")
for r in R[R.leida == "1"].itertuples():
    filas.append(dict(conjunto="v9_2025", anio="2025", url=r.url, id_victima=r.id_caso, medio=r.medio, regla=r.regla_celda,
                      v9_A=r.codigo_reglas, v9_B=r.codigo_llm, v9_final=r.codigo_final, etiqueta_revisor=""))
E = leer(EXT / "resultados" / "relectura_2024.csv")
for r in E[E.doble == "1"].itertuples():
    filas.append(dict(conjunto="v9_2024", anio="2024", url=r.url, id_victima=r.id_caso, medio=r.medio, regla=r.regla_celda,
                      v9_A=r.codigo_reglas, v9_B=r.codigo_llm, v9_final=r.codigo_final, etiqueta_revisor=""))
L = leer(EXT / "resultados" / "laultima_relectura.csv")
for r in L.itertuples():
    filas.append(dict(conjunto="v9_laultima", anio=r.anio, url=r.url, id_victima=r.id_caso, medio="laultima", regla=r.regla,
                      v9_A=r.codigo_reglas, v9_B=r.codigo_llm, v9_final=r.codigo_final, etiqueta_revisor=""))
for a, d in ((2025, V9 / "resultados"), (2024, EXT / "resultados")):
    c = leer(d / f"negativas_codigo_{a}.csv"); l = leer(d / f"negativas_llm_{a}.csv"); j = leer(d / f"negativas_adjudicado_{a}.csv")
    m = c.merge(l[["uid", "codigo_llm"]], on="uid").merge(j[["uid", "codigo_adjudicado"]], on="uid", how="left")
    for r in m.itertuples():
        fin = r.codigo_reglas if r.codigo_reglas == r.codigo_llm else r.codigo_adjudicado
        filas.append(dict(conjunto="v9_neg", anio=str(a), url=r.url, id_victima=r.id_caso, medio=r.medio, regla="ausencia",
                          v9_A=r.codigo_reglas, v9_B=r.codigo_llm, v9_final=fin, etiqueta_revisor="", uid=r.uid))
D = pd.DataFrame(filas)

# etiquetas del revisor: nota (n0001/m0001) -> url por el mapa alineado; uid de ausencias -> url
url_md5 = {f: x["url"] for _, f, x in v9_cache()}
M = pd.read_csv(REV / "lc01c_mapa_alineado.csv", dtype=str)
nota_url = {(r.anio, r.nota): url_md5.get(r.url_md5) for r in M.itertuples()}
uid_url = {}
for a, d in ((2025, V9 / "resultados"), (2024, EXT / "resultados")):
    c = leer(d / f"negativas_codigo_{a}.csv"); uid_url.update(dict(zip(c.uid, c.url)))
uid_url.update(dict(zip(R.uid, R.url)))
rev = []
P = leer(REV / "lc04d_etiquetas_pares.csv")
for r in P.itertuples():
    u = uid_url.get(r.nota_o_uid) if r.nota_o_uid[0] in "gu" else nota_url.get((r.anio, r.nota_o_uid))
    rev.append(dict(conjunto=f"rev_{r.conjunto}", anio=r.anio, url=u, id_victima=r.id, medio=r.medio, v9_A=r.codigo_reglas,
                    etiqueta_revisor=r.etiqueta_revisor))
C = leer(REV / "lc04c_etiquetas_via_municipio.csv")
for r in C.itertuples():
    for n in r.notas.split():
        rev.append(dict(conjunto="rev_via_municipio", anio=r.anio, url=nota_url.get((r.anio, n)), id_victima=r.id, medio=r.medio,
                        v9_A="1", etiqueta_revisor=r.etiqueta_revisor.replace("?", "") if len(r.notas.split()) == 1 or r.etiqueta_revisor == "0" else ""))
RV = pd.DataFrame(rev)
print("etiquetas del revisor sin URL:", int(RV.url.isna().sum()))
RV = RV[RV.url.notna()]
# une: si el par ya esta en un conjunto de la v9, se le agrega la etiqueta del revisor
# la particion se sortea sobre el id de la primera version (id_nota_v0) para que no cambie al alinear la URL canonica con el
# instrumento v10; el id que se guarda es el vigente
D["id_nota"] = D.url.map(id_nota_v0); RV["id_nota"] = RV.url.map(id_nota_v0)
D = D.merge(RV[["id_nota", "id_victima", "etiqueta_revisor", "conjunto"]].rename(columns={"etiqueta_revisor": "et_rev", "conjunto": "conj_rev"}),
            on=["id_nota", "id_victima"], how="outer", indicator=True)
solo_rev = D._merge == "right_only"
D.loc[solo_rev, "conjunto"] = D.loc[solo_rev, "conj_rev"]
rvd = RV.set_index(["id_nota", "id_victima"])
for k in ("url", "anio", "medio", "v9_A"):
    D.loc[solo_rev, k] = [rvd.loc[(a, b), k] if not isinstance(rvd.loc[(a, b), k], pd.Series) else rvd.loc[(a, b), k].iloc[0]
                          for a, b in zip(D.loc[solo_rev, "id_nota"], D.loc[solo_rev, "id_victima"])]
D["etiqueta_revisor"] = D.et_rev.fillna("")
D = D.drop(columns=["et_rev", "_merge"]).drop_duplicates(["id_nota", "id_victima", "conjunto"])
# un par puede estar en dos conjuntos de la v9 (misma URL leida dos veces): se queda el primero
D = D.drop_duplicates(["id_nota", "id_victima"])
D["ref"] = D.v9_final.fillna("").where(D.v9_final.notna() & (D.v9_final != ""), D.etiqueta_revisor)
# particion por nota, estratificada por conjunto y por la referencia de la nota (maximo codigo)
rng = np.random.default_rng(SEMILLA)
nota = D.groupby("id_nota").agg(conj=("conjunto", "first"), ref=("ref", lambda s: "1" if "1" in set(s) else ("M" if "M" in set(s) else (s.iloc[0] or "?"))))
dev = set()
for _, g in nota.groupby(["conj", "ref"]):
    ids = g.index.to_numpy(); rng.shuffle(ids)
    k = int(round(0.3 * len(ids)))
    dev |= set(ids[:k])
D["particion"] = np.where(D.id_nota.isin(dev), "desarrollo", "evaluacion")
D["id_nota"] = D.url.map(id_nota)
D = D.drop(columns=["url"]).sort_values(["conjunto", "id_nota", "id_victima"])
D.to_csv(COD / "eval_pares.csv", index=False)
print(D.groupby(["conjunto", "particion"]).size().unstack(fill_value=0))
print(pd.crosstab(D.ref, D.particion))
print("notas", D.id_nota.nunique(), "pares", len(D))
