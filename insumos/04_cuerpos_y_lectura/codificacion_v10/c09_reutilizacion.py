# c09_reutilizacion.py: reutilizacion de texto entre notas (replicas de agencia, comunicados reproducidos, notas copiadas).
# Cuerpo limpio (solo parrafos de papel "cuerpo", sin plantillas) -> tejas de 5 palabras normalizadas -> MinHash (128
# permutaciones, datasketch) -> LSH con umbral 0,2 para candidatos -> Jaccard y contencion exactos sobre las tejas.
# Contencion = |A y B| / min(|A|, |B|): capta la nota corta que copia parte de una larga.
# Se guardan los pares con Jaccard >= 0,10 o contencion >= 0,20 (la validacion de c09b fija el umbral de "replica").
# Salida: corpus_v10\reutilizacion_pares.csv (par de notas, similitudes, medios, fechas; sin texto).
import sys, json
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import numpy as np, pandas as pd
from datasketch import MinHash, MinHashLSH
from cv_comun import CORPUS, norm, leer_texto

K, PERM = 5, 128


def tejas(nota):
    t = norm(" ".join(p["t"] for p in nota.get("parrafos", []) if p.get("papel") == "cuerpo")).split()
    return {" ".join(t[i:i + K]) for i in range(len(t) - K + 1)}


if __name__ == "__main__":
    N = pd.read_csv(CORPUS / "notas.csv", dtype=str)
    N = N[N.fuente_texto.fillna("") != ""]
    S, M = {}, {}
    for r in N.itertuples():
        nota = leer_texto(r.id_nota)
        if nota is None:
            continue
        s = tejas(nota)
        if len(s) < 40:                      # notas de menos de unas 45 palabras: no se comparan
            continue
        m = MinHash(num_perm=PERM, seed=1)
        for x in s:
            m.update(x.encode("utf-8"))
        S[r.id_nota], M[r.id_nota] = s, m
    lsh = MinHashLSH(threshold=0.2, num_perm=PERM)
    for k, m in M.items():
        lsh.insert(k, m)
    info = N.set_index("id_nota")
    filas, vistos = [], set()
    for k, m in M.items():
        for j in lsh.query(m):
            if j == k or (j, k) in vistos:
                continue
            vistos.add((k, j))
            a, b = S[k], S[j]; inter = len(a & b)
            jac = inter / len(a | b); con = inter / min(len(a), len(b))
            if jac < 0.10 and con < 0.20:
                continue
            fecha = lambda x: x if isinstance(x, str) else ""
            u, v = k, j
            if fecha(info.loc[v, "fecha_publicacion"]) and fecha(info.loc[u, "fecha_publicacion"]) and \
                    fecha(info.loc[v, "fecha_publicacion"]) < fecha(info.loc[u, "fecha_publicacion"]):
                u, v = v, u                  # nota 1 = la publicada antes
            filas.append({"id_nota_1": u, "id_nota_2": v, "medio_1": info.loc[u, "medio"], "medio_2": info.loc[v, "medio"],
                          "fecha_1": fecha(info.loc[u, "fecha_publicacion"]), "fecha_2": fecha(info.loc[v, "fecha_publicacion"]),
                          "jaccard": round(jac, 4), "contencion": round(con, 4), "tejas_1": len(S[u]), "tejas_2": len(S[v]),
                          "mismo_medio": int(info.loc[u, "medio"] == info.loc[v, "medio"])})
    R = pd.DataFrame(filas)
    if len(R):
        R["dif_dias"] = [(pd.Timestamp(b) - pd.Timestamp(a)).days if a and b else "" for a, b in zip(R.fecha_1, R.fecha_2)]
        # tipo, con el umbral validado en c09b (reutilizacion_validacion.csv): entre medios, contencion >= 0,5 fue replica en
        # 4 de 4 pares leidos; de 0,35 a 0,5, 2 de 3; por debajo de 0,35, 0 de 5 (citas o parrafos de contexto en comun)
        R["tipo"] = np.select([R.mismo_medio == 1, R.contencion >= 0.5, R.contencion >= 0.35],
                              ["mismo_medio", "replica", "posible_replica"], default="cita_o_contexto_comun")
        R = R.sort_values("jaccard", ascending=False)
    R.to_csv(CORPUS / "reutilizacion_pares.csv", index=False)
    res = {"notas_comparadas": len(M), "pares_guardados": len(R)}
    if len(R):
        res.update({"jaccard_ge_0_3": int((R.jaccard >= 0.3).sum()), "contencion_ge_0_5": int((R.contencion >= 0.5).sum()),
                    "entre_medios_contencion_ge_0_5": int(((R.contencion >= 0.5) & (R.mismo_medio == 0)).sum()),
                    "pares_de_medios_contencion_ge_0_5": R[(R.contencion >= 0.5) & (R.mismo_medio == 0)].assign(par=lambda d: d.medio_1 + " > " + d.medio_2).groupby("par").size().sort_values(ascending=False).head(20).to_dict()})
    json.dump(res, open(CORPUS / "resumen_reutilizacion.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False, default=str)
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))
