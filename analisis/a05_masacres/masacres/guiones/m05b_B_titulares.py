# m05b_B_titulares.py: control de los unos que el lector A dio solo por el titular del mapa (o el slug) y que nadie más leyó.
# Muestra aleatoria simple de 200 de esos pares (semilla 20261219), leídos por el lector B con el mismo modelo, parámetros e
# instrucción de m05, pero con solo el titular como texto (sin cuerpo: es lo único que hay en disco). Mide qué parte de esos
# unos confirma B. No cambia ningún código: es una medida de la precisión de la regla del titular.
# Candado de Ollama como en m05. Salidas: datos_LOCAL/b_titulares/ (crudo) y tablas/m05b_titulares.csv.
import sys, pathlib, json, time
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(AQUI / "guiones")); sys.path.insert(0, str(MN / "02_datos/scripts/codificacion_v10"))
import m05_lector_B as M5
import b_modelo as BM
import instrumento as I

OUT = AQUI / "datos_LOCAL/b_titulares"; OUT.mkdir(parents=True, exist_ok=True)
X = pd.read_csv(AQUI / "datos_LOCAL/pares_final_LOCAL.csv", keep_default_na=False)
T = X[(X.codigo == "1") & (X.fuente_final == "solo_A") & X.fuente_texto.isin(["titular_del_mapa", "slug_del_archivo"])]
S = T.sample(n=min(200, len(T)), random_state=20261219)
E = pd.read_csv(AQUI / "datos_LOCAL/candidatas_LOCAL.csv", keep_default_na=False, dtype={"wb_timestamp": str})
info = E.drop_duplicates(["url_c", "fuente", "id_masacre"]).set_index(["url_c", "fuente", "id_masacre"])
P, nombres = M5.fichas()
print("unos solo por titular:", len(T), "| muestra:", len(S), flush=True)
M5.tomar_candado()
try:
    for r in S.itertuples():
        f = OUT / f"{r.id_nota[:16]}_{r.id_masacre}.json"
        if f.exists(): continue
        u = info.loc[(r.url_c, r.fuente, r.id_masacre)]
        tit = u.titulo or I.slug(u.url).replace("-", " ")
        nota = {"titulo": tit, "descripcion": "", "parrafos": [], "medio_nombre": M5.MEDIO.get(r.medio, r.medio),
                "fecha_publicacion": u.fecha_nota, "solo_titular": False}
        usuario, inf = M5.mensaje(nota, r.id_masacre, P, nombres)
        js = BM.llamar(M5.VER, M5.MODELO, usuario)
        f.write_text(json.dumps(js, ensure_ascii=False), encoding="utf-8")
finally:
    M5.soltar_candado()
fil = []
for r in S.itertuples():
    js = json.loads((OUT / f"{r.id_nota[:16]}_{r.id_masacre}.json").read_text(encoding="utf-8"))
    fil.append({"anio": r.anio, "medio": r.medio, "regla": r.regla, "codigo_B": js.get("codigo", "")})
F = pd.DataFrame(fil)
res = F.groupby("codigo_B").size().rename("pares").reset_index()
res["pct"] = 100 * res.pares / len(F)
res.to_csv(AQUI / "datos_LOCAL/m05b_titulares_LOCAL.csv", index=False)
sys.path.insert(0, str(AQUI / "guiones")); import m_privacidad as PV
PV.enmascarar(res, ["pares"], filas_con_total=False, cols_con_total=True).drop(columns="pct").to_csv(AQUI / "tablas/m05b_titulares.csv", index=False)
n1 = int((F.codigo_B == "1").sum()); p = n1 / len(F)
lo, hi = p - 1.96 * np.sqrt(p * (1 - p) / len(F)), p + 1.96 * np.sqrt(p * (1 - p) / len(F))
print(res.to_string(index=False)); print(f"B confirma {n1} de {len(F)} ({100*p:.1f} %, IC 95 % {100*lo:.1f} a {100*hi:.1f})")
print(pd.crosstab(F.regla, F.codigo_B).to_string())
