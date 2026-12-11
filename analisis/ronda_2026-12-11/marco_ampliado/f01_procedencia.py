# f01_procedencia.py: paso 1 del estudio del marco ampliado. Reconstruye, desde los archivos de las lecturas previas, de dónde sale cada
# escalón de la escalera 64, 63, 47, 43 del núcleo (2024 y 2025, 418 víctimas). Sin red y sin tocar la base.
# Entradas (solo lectura):
#   base_v12_ampliada/victimas_v10.csv            -> las 64 sin nota y sus atributos
#   cruce/marco_ampliado_2026-12-11/d6_codigos_finales.csv y propuesta_pares_LOCAL.csv (lectura GDELT, 10 dic)
#   cruce/lectura_mediacloud_2026-12-11/e5_codigos_finales.csv y e4_mapa_LOCAL.csv (lectura Media Cloud, 11 dic)
#   cruce/pares_gdelt_LOCAL.csv, cruce/pares_locales_LOCAL.csv, mediacloud/pares_mc_LOCAL.csv (catálogos)
#   tipo_medio.csv (de esta carpeta: clasificación declarada de cada medio)
# Salidas: f01_victimas_LOCAL.csv (una fila por víctima de las 64), f01_unos_LOCAL.csv (pares con 1),
#          procedencia_f01.csv (solo agregados). Imprime conteos.
import pathlib
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "02_datos" / "scripts" / "codificacion_v10"))
from cv_comun import id_nota  # noqa: E402

FE = MN / "articulo_2026-12" / "fuentes_externas"
CR = FE / "cruce"
MA = CR / "marco_ampliado_2026-12-11"
LM = CR / "lectura_mediacloud_2026-12-11"
BASE = MN / "02_datos" / "base_v12_ampliada"

v = pd.read_csv(BASE / "victimas_v10.csv", dtype=str, keep_default_na=False)
nuc = v[v.anio.isin(["2024", "2025"])]
SN = nuc[nuc.sin_nota_nac == "1"].copy()
sn = set(SN.id_victima)
assert len(nuc) == 418 and len(sn) == 64, (len(nuc), len(sn))
T = pd.read_csv(AQUI / "tipo_medio.csv", dtype=str, keep_default_na=False).set_index("medio")


def tipo(m):
    return T.tipo.get(m, "sin_clasificar")


# --- catálogos: qué catálogo trae cada par (id_nota, víctima) ---
cat = []
for f, nombre in ((CR / "pares_gdelt_LOCAL.csv", "GDELT"), (CR / "pares_locales_LOCAL.csv", "GDELT locales"),
                  (FE / "mediacloud" / "pares_mc_LOCAL.csv", "Media Cloud")):
    P = pd.read_csv(f, dtype=str, keep_default_na=False, usecols=["id_caso", "url", "regla", "cierta"])
    P = P[P.id_caso.isin(sn)]
    P["id_nota"] = [id_nota(u) for u in P.url]
    P["catalogo"] = nombre
    cat.append(P)
C = pd.concat(cat, ignore_index=True)
cat_par = C.groupby(["id_nota", "id_caso"]).catalogo.agg(lambda s: " + ".join(sorted(set(s)))).to_dict()

# --- lectura 1 (GDELT, d6) ---
d6 = pd.read_csv(MA / "propuesta_pares_LOCAL.csv", dtype=str, keep_default_na=False)
d6 = d6[d6.id_victima.isin(sn)].copy()
d6["lectura_ronda"] = "GDELT 10 dic (d6)"
d6["lectura"] = d6.fuente_codigo.map({"acuerdo_AB": "acuerdo A y B", "adjudicado": "adjudicación ciega",
                                      "control_primera_lectura": "control t5"}).fillna(d6.fuente_codigo)
# --- lectura 2 (Media Cloud y GDELT locales, e5) ---
e5 = pd.read_csv(LM / "e5_codigos_finales.csv", dtype=str, keep_default_na=False)
e5 = e5[e5.id_victima.isin(sn)].copy()
e5["lectura_ronda"] = "Media Cloud 11 dic (e5)"
e5["lectura"] = e5.fuente_codigo.map({"acuerdo": "acuerdo A y B", "adjudicado": "adjudicación ciega"}).fillna(e5.fuente_codigo)
cols = ["id_victima", "medio", "regla", "id_nota", "texto_fuente", "palabras_cuerpo", "codigo_A", "codigo_B",
        "codigo_adjudicado", "codigo_final", "lectura", "lectura_ronda"]
L = pd.concat([d6[cols], e5[cols]], ignore_index=True)
L["catalogo"] = [cat_par.get((a, b), "") for a, b in zip(L.id_nota, L.id_victima)]
L.loc[(L.catalogo == "") & (L.lectura_ronda.str.startswith("GDELT")), "catalogo"] = "GDELT (lectura previa)"
L["dentro"] = L.medio.map(lambda m: tipo(m) == "dentro del marco")
L["tipo_medio"] = L.medio.map(tipo)
L["con_cuerpo"] = (pd.to_numeric(L.palabras_cuerpo, errors="coerce").fillna(0) > 0).astype(int)

U = L[L.codigo_final == "1"].copy()
U.to_csv(AQUI / "f01_unos_LOCAL.csv", index=False)
print("pares leídos de las 64:", len(L), "| con 1:", len(U), "| víctimas con 1:", U.id_victima.nunique())
print("medios sin clasificar:", sorted(set(L.medio) - set(T.index)))

# --- escalones ---
# 64 -> 63: 1 dentro del marco (El Heraldo, celda sin archivo) en la lectura 1.
# 63 -> 47: 1 fuera del marco en la lectura 1.
# 47 -> 43: 1 en la lectura 2 sin 1 en la lectura 1.
u1 = U[U.lectura_ronda.str.startswith("GDELT")]
u2 = U[U.lectura_ronda.str.startswith("Media")]
e63 = set(u1[u1.dentro].id_victima)
e47 = set(u1.id_victima) - e63
e43 = set(u2.id_victima) - set(u1.id_victima)
print("escalón 64->63:", len(e63), "| 63->47:", len(e47), "| 47->43:", len(e43),
      "| quedan:", 64 - len(e63) - len(e47) - len(e43))
print("de la lectura 2, víctimas con 1 que ya tenían 1 en la lectura 1:", len(set(u2.id_victima) & set(u1.id_victima)))
esc = {**{i: "64 a 63" for i in e63}, **{i: "63 a 47" for i in e47}, **{i: "47 a 43" for i in e43}}

# X pendientes (sin 1 en ninguna lectura y con algún X)
X = L[L.codigo_final == "X"]
xpend = set(X.id_victima) - set(U.id_victima)
print("víctimas con X y sin 1:", len(xpend), "| de solo titular todas:", bool((X[X.id_victima.isin(xpend)].con_cuerpo == 0).all()))

# --- una fila por víctima ---
filas = []
for r in SN.itertuples():
    uu = U[U.id_victima == r.id_victima]
    s = esc.get(r.id_victima, "sigue sin nota")
    if s == "47 a 43":
        uu = uu[uu.lectura_ronda.str.startswith("Media")]
    elif s in ("64 a 63", "63 a 47"):
        uu = uu[uu.lectura_ronda.str.startswith("GDELT")]
    tipos = sorted(set(uu.tipo_medio))
    orden = ["dentro del marco", "nacional fuera del marco", "regional", "local pequeño"]
    t_mejor = next((t for t in orden if t in tipos), "")
    filas.append({
        "id_victima": r.id_victima, "anio": r.anio, "rol": r.rol, "region": r.region, "departamento": r.departamento,
        "victimas_hecho": r.victimas_hecho, "escalon": s, "n_medios_con_1": uu.medio.nunique(),
        "medios_con_1": " | ".join(sorted(set(uu.medio))), "tipos_medio": " | ".join(tipos), "tipo_principal": t_mejor,
        "catalogos": " | ".join(sorted(set(" + ".join(uu.catalogo).split(" + ")) - {""})),
        "reglas": " | ".join(sorted(set(uu.regla))), "lecturas": " | ".join(sorted(set(uu.lectura))),
        "algun_1_con_cuerpo": int(uu.con_cuerpo.max()) if len(uu) else "",
        "x_pendiente": int(r.id_victima in xpend),
        "pares_leidos": int((L.id_victima == r.id_victima).sum()),
    })
F = pd.DataFrame(filas)
F.to_csv(AQUI / "f01_victimas_LOCAL.csv", index=False)

# --- procedencia agregada ---
G = F[F.escalon != "sigue sin nota"].copy()
agg = []
for s in ("64 a 63", "63 a 47", "47 a 43"):
    g = G[G.escalon == s]
    for dim, col in (("tipo de medio (el más cercano al marco)", "tipo_principal"), ("catálogo", "catalogos"),
                     ("regla", "reglas"), ("lectura", "lecturas"), ("cuerpo leído", "algun_1_con_cuerpo"), ("rol", "rol"),
                     ("año", "anio")):
        for k, n in g[col].astype(str).value_counts().items():
            agg.append({"escalon": s, "victimas_escalon": len(g), "dimension": dim, "valor": k, "victimas": n})
A = pd.DataFrame(agg)
A["victimas_publicable"] = A.victimas.map(lambda n: "<5" if 1 <= n <= 4 else str(n))
A.drop(columns="victimas").to_csv(AQUI / "procedencia_f01.csv", index=False)
pd.set_option("display.width", 220)
print(A[["escalon", "victimas_escalon", "dimension", "valor", "victimas"]].to_string(index=False))
# coincidencia con propuesta_victimas_nucleo (lectura 1)
PV = pd.read_csv(MA / "propuesta_victimas_nucleo.csv", dtype=str, keep_default_na=False)
print("propuesta: sin nota (b) =", int((PV.sin_nota_b == "1").sum()), "| (c) =", int((PV.sin_nota_c == "1").sum()),
      "| X pendiente en (c) =", int(PV.c_pendiente_X.astype(int).sum()))
c_ok = set(PV[PV.sin_nota_c == "0"].id_victima) == (e63 | e47)
print("¿las 17 de la propuesta (c) son las mismas que reconstruyo aquí?", c_ok)
print("X pendientes de la propuesta frente a las de aquí:", sorted(set(PV[PV.c_pendiente_X == "1"].id_victima)) == sorted(
    xpend & set(PV.id_victima)), "| X pendientes que la lectura 2 resolvió con 1:",
    len(set(PV[PV.c_pendiente_X == "1"].id_victima) & set(u2.id_victima)))
