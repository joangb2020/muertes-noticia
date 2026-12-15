# p10_seleccion_2026.py: qué direcciones de 2026 bajar (grupo R4 de p05_bajar.py). Sin red.
# Solo masacres hasta el 2 de octubre de 2026 (el mismo corte de la lista de líderes que se usa en la comparación) y celdas
# sin un 1 con cuerpo. Orden: (a) una URL por celda cuyo único 1 es un titular; (b) URL pendientes o X con ancla de lugar en
# celdas sin decidir; (c) el resto de titulares con 1; (d) URL «masacre» sin lugar de celdas «cero por corte».
# Escribe parte3/datos_LOCAL/seleccion_2026_LOCAL.csv.
import sys, pathlib
import numpy as np, pandas as pd
F14 = pathlib.Path("<raiz_de_trabajo>/<carpeta_de_estudios>/masacres")
B = F14 / "parte3/anio2026"
sys.path.insert(0, str(B / "guiones"))
import m_celdas as MC, m_texto as T
P = pd.read_csv(B / "datos_LOCAL/masacres_LOCAL.csv")
ok = set(P[P.fecha <= "2026-10-02"].id_masacre)
E = pd.read_csv(B / "datos_LOCAL/candidatas_LOCAL.csv", keep_default_na=False, dtype={"wb_timestamp": str})
A = pd.read_csv(B / "datos_LOCAL/lectura_A_LOCAL.csv", keep_default_na=False).rename(columns={"codigo_A": "codigo"})
CO = pd.read_csv(B / "datos_LOCAL/cobertura_celdas_LOCAL.csv")
S = MC.estados(CO, A, E, "simetrica")
A = A[A.id_masacre.isin(ok)]
tit = A.fuente_texto.isin(["titular_del_mapa", "slug_del_archivo"])
cuerpo1 = A[(A.codigo == "1") & ~tit].groupby(["id_masacre", "medio"]).size()
t1 = A[(A.codigo == "1") & tit].copy()
t1["solo"] = [(a, b) not in cuerpo1.index for a, b in zip(t1.id_masacre, t1.medio)]
sind = set(map(tuple, S[S.estado == "sin decidir"][["id_masacre", "medio"]].values))
corte = set(map(tuple, S[S.estado == "cero por corte"][["id_masacre", "medio"]].values))
pend = A[tit & A.codigo.isin(["pendiente", "X"])]
ga = t1[t1.solo].drop_duplicates(["id_masacre", "medio"])
gb = pend[(pend.regla != "S") & np.array([(a, b) in sind for a, b in zip(pend.id_masacre, pend.medio)])]
gc = t1[~t1.url_c.isin(ga.url_c)]
gd = pend[(pend.regla == "S") & np.array([(a, b) in corte for a, b in zip(pend.id_masacre, pend.medio)])]
sel = pd.concat([ga.assign(g="a"), gb.assign(g="b"), gc.assign(g="c"), gd.assign(g="d")]).drop_duplicates("url_c")
info = E.drop_duplicates(["url_c", "fuente"]).set_index(["url_c", "fuente"])
sel["pedida"] = [T.url_pedida(info.loc[(u, f), "url"], f, info.loc[(u, f), "wb_timestamp"]) for u, f in zip(sel.url_c, sel.fuente)]
sel[["pedida", "fuente", "g", "medio"]].to_csv(F14 / "parte3/datos_LOCAL/seleccion_2026_LOCAL.csv", index=False)
print("masacres hasta el corte:", len(ok), "| URL por grupo:", sel.g.value_counts().to_dict())
