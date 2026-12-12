# g10: cruce con masacres (estudio de masacres). Parte 1, disponible: presencia Indepaz 2022 en los municipios de las masacres de
# 2022 a 2025 (inventario m01 de F14, datos_LOCAL\masacres_LOCAL.csv, solo lectura) frente a la de las victimas de la
# lista de los mismos años. Parte 2, grupos nombrados en las notas de masacres frente a las de lideres: requiere la tabla
# final de notas de F14 con texto; si no existe todavia, el guion lo dice y no la calcula.
import os, json
import numpy as np
import pandas as pd

MN = r"<raiz_de_trabajo>"
AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "tablas")
F14 = os.path.join(MN, "<carpeta_de_estudios>", "masacres")
FAMS = ["Clan del Golfo", "Disidencias", "ELN", "Otros narcoparamilitares"]

M = pd.read_csv(os.path.join(F14, "datos_LOCAL", "masacres_LOCAL.csv"))
import re, unicodedata
from rapidfuzz import process, fuzz


def norm(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", s).split())


D = pd.read_csv(os.path.join(MN, "articulo_2026-12", "datos_nuevos", "publicos", "crudos", "divipola_municipios_DANE.csv"), dtype=str)
D.columns = ["cod_dpto", "dpto", "divipola", "mpio", "tipo", "lon", "lat"]
D["dn"] = D.dpto.map(norm); D["mn"] = D.mpio.map(norm)
ALIAS_D = {"bogota": "bogota d c", "valle": "valle del cauca", "san andres": "archipielago de san andres providencia y santa catalina"}
ALIAS_M = {"cali": "santiago de cali", "bogota": "bogota d c", "tumaco": "san andres de tumaco", "cucuta": "san jose de cucuta",
           "buga": "guadalajara de buga", "cartagena": "cartagena de indias", "mariquita": "san sebastian de mariquita"}


def cod(dep, mun):
    dn = ALIAS_D.get(norm(dep), norm(dep)); mn = ALIAS_M.get(norm(mun), norm(mun))
    c = D[D.dn == dn]
    if not len(c):
        m = process.extractOne(dn, D.dn.unique().tolist(), scorer=fuzz.ratio)
        c = D[D.dn == m[0]] if m and m[1] >= 85 else c
    e = c[c.mn == mn]
    if len(e):
        return e.divipola.iloc[0]
    m = process.extractOne(mn, c.mn.tolist(), scorer=fuzz.ratio) if len(c) else None
    return c[c.mn == m[0]].divipola.iloc[0] if m and m[1] >= 88 else None


M["divipola"] = [cod(a, b) for a, b in zip(M.dep_n, M.mun_n)]
print("masacres:", len(M), "| sin DIVIPOLA:", int(M.divipola.isna().sum()))
M = M[M.divipola.notna()].copy()
M["divipola"] = M.divipola.astype(int)
P = pd.read_csv(os.path.join(AQUI, "LOCAL", "municipios_presencia.csv")).set_index("divipola")
cols = [f"I_{f}_2022" for f in FAMS] + ["I_n3_2022", "pdet"]
M = M.join(P[cols], on="divipola")
V = pd.read_csv(os.path.join(AQUI, "LOCAL", "victimas_presencia_LOCAL.csv"))
V = V[V.anio.between(2022, 2025)]
filas = []
for nom, d in [("masacres 2022 a 2025", M), ("víctimas de la lista 2022 a 2025", V),
               ("masacres 2024 y 2025", M[M.anio >= 2024]), ("víctimas de la lista 2024 y 2025", V[V.anio >= 2024])]:
    f = dict(conjunto=nom, n=len(d), pct_ninguna=round(100 * float((d.I_n3_2022 == 0).mean()), 1),
             pct_una=round(100 * float((d.I_n3_2022 == 1).mean()), 1), pct_disputa=round(100 * float((d.I_n3_2022 >= 2).mean()), 1),
             pct_pdet=round(100 * float(d.pdet.mean()), 1))
    for fa in FAMS:
        f["pct_" + fa] = round(100 * float(d[f"I_{fa}_2022"].mean()), 1)
    filas.append(f)
T = pd.DataFrame(filas)
print(T.to_string())
T.to_csv(os.path.join(TAB, "g10_masacres_presencia.csv"), index=False)
# prueba: la disputa y el PDET son atributos del municipio, asi que la unidad de
# remuestreo es el municipio: se remuestrean con reemplazo los municipios que tienen masacres o victimas, cada uno con
# todas sus masacres y todas sus victimas (10 000 remuestras). Ademas, la comparacion con cada municipio contado una vez.
V["divipola"] = V.mpio.astype(int)
mun = sorted(set(M.divipola) | set(V.divipola))
idx = {m: k for k, m in enumerate(mun)}
K = len(mun)
def vec(d, col):
    a = np.zeros(K); n = np.zeros(K)
    np.add.at(a, d.divipola.map(idx).values, d[col].values.astype(float)); np.add.at(n, d.divipola.map(idx).values, 1)
    return a, n
M["disp"] = (M.I_n3_2022 >= 2).astype(int); V["disp"] = (V.I_n3_2022 >= 2).astype(int)
rng = np.random.default_rng(20261211)
W = rng.multinomial(K, np.ones(K) / K, size=10000)
res = dict(masacres=len(M), victimas_lista_2022_2025=len(V), municipios_con_masacre=int(M.divipola.nunique()),
           municipios_con_victima=int(V.divipola.nunique()))
for col, et in [("disp", "disputa"), ("pdet", "pdet")]:
    am, nm = vec(M, col); av, nv = vec(V, col)
    obs = am.sum() / nm.sum() - av.sum() / nv.sum()
    b = (W @ am) / (W @ nm) - (W @ av) / (W @ nv)
    res[et] = dict(pct_masacres=round(100 * am.sum() / nm.sum(), 1), pct_victimas=round(100 * av.sum() / nv.sum(), 1),
                   diferencia_puntos=round(100 * obs, 1), ic95_remuestreo_municipios=[round(100 * float(np.quantile(b, .025)), 1),
                   round(100 * float(np.quantile(b, .975)), 1)],
                   pct_municipios_con_masacre=round(100 * float(M.drop_duplicates("divipola")[col].mean()), 1),
                   pct_municipios_con_victima=round(100 * float(V.drop_duplicates("divipola")[col].mean()), 1))
fin = [f for f in os.listdir(os.path.join(F14)) if f.upper().startswith("RESULTADOS")]
res["parte2_notas_de_masacres"] = ("no hecha: F14 no ha dejado RESULTADOS.md ni su tabla final de notas con texto "
                                   "al correr este guion") if not fin else "F14 terminó: ver guion de la parte 2"
print(res)
json.dump(res, open(os.path.join(TAB, "g10_masacres.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
