# f1_anatomia.py: anatomía de las celdas en cero del núcleo (2024 y 2025, once medios), solo lectura de la base.
# Clasifica cada cero por la evidencia que lo sostiene (sin candidatas, leído con candidatas descartadas, por corte) y por
# los códigos de sus candidatas leídas (0, M, X, fuera de ventana), y lo cruza con medio, año, rol y grado de la víctima.
# Escribe anatomia_ceros.csv (solo agregados) y ceros_LOCAL.csv (una fila por celda en cero, identificadores internos;
# no sale de esta carpeta). Imprime solo conteos.
import pathlib
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
pd.set_option("display.width", 220)
MN = pathlib.Path(r"<raiz_de_trabajo>")
AQUI = pathlib.Path(__file__).resolve().parent
BASE = MN / "02_datos" / "base_v12_ampliada"

C = pd.read_csv(BASE / "celdas_v10.csv", dtype=str, keep_default_na=False)
V = pd.read_csv(BASE / "victimas_v10.csv", dtype=str, keep_default_na=False)
P = pd.read_csv(BASE / "pares_v10.csv", dtype=str, keep_default_na=False,
                usecols=["id_nota", "id_victima", "medio", "anio", "tipo", "regla", "cierta", "prioridad", "leida",
                         "fuera_ventana", "codigo_A", "codigo_B", "codigo_final", "fuente_texto", "nombre_en_cuerpo"])
C = C[C.anio.isin(["2024", "2025"]) & (C.marco == "once medios")].copy()
assert len(C) == 4598, len(C)
V = V[V.anio.isin(["2024", "2025"])]
assert len(V) == 418
C = C.merge(V[["id_victima", "rol", "unos_nac", "sin_nota_nac"]], on="id_victima", how="left")
C["grado"] = C.unos_nac.astype(int)
C["grado_c"] = pd.cut(C.grado, [-1, 0, 1, 2, 4, 11], labels=["0", "1", "2", "3-4", "5+"]).astype(str)
Z = C[C.codigo_celda.str.startswith("0_")].copy()
print("celdas del núcleo:", len(C), "| en cero:", len(Z), "| por tipo:", Z.codigo_celda.value_counts().to_dict())

# Pares de las celdas en cero
P = P[P.anio.isin(["2024", "2025"])]
Pz = P.merge(Z[["id_victima", "medio"]], on=["id_victima", "medio"])
Pz["leida_b"] = Pz.leida.isin(["1", "1.0", "True"])
Pz["fv"] = Pz.fuera_ventana.isin(["1", "1.0", "True"])
L = Pz[Pz.leida_b]
print("pares en celdas en cero:", len(Pz), "| leídos:", len(L))
print("código final de los pares leídos en celdas en cero:", L.codigo_final.value_counts().to_dict())
print("leídos fuera de ventana:", int(L.fv.sum()))
g = L.assign(c0=(L.codigo_final == "0") & ~L.fv, cM=(L.codigo_final == "M") & ~L.fv, cX=(L.codigo_final == "X") & ~L.fv,
             cfv=L.fv, c1fv=(L.codigo_final == "1") & L.fv, sin_cod=(L.codigo_final == "") & ~L.fv,
             nN=(L.regla == "N"), nNc=(L.regla == "N") & (L.cierta == "1"), solo_tit=(L.fuente_texto == "solo_titular"),
             nom_cuerpo=L.nombre_en_cuerpo.isin(["1", "1.0", "True"]))
agg = g.groupby(["id_victima", "medio"]).agg(n_leidos=("leida_b", "size"), n_0=("c0", "sum"), n_M=("cM", "sum"),
                                             n_X=("cX", "sum"), n_fuera_ventana=("cfv", "sum"), n_1_fuera=("c1fv", "sum"),
                                             n_sin_codigo=("sin_cod", "sum"), n_regla_N=("nN", "sum"), n_N_cierta=("nNc", "sum"),
                                             n_solo_titular=("solo_tit", "sum"), n_nombre_cuerpo=("nom_cuerpo", "sum")).reset_index()
nl = Pz[~Pz.leida_b].groupby(["id_victima", "medio"]).size().rename("n_no_leidos").reset_index()
Z = Z.merge(agg, on=["id_victima", "medio"], how="left").merge(nl, on=["id_victima", "medio"], how="left")
for c in ["n_leidos", "n_0", "n_M", "n_X", "n_fuera_ventana", "n_1_fuera", "n_sin_codigo", "n_regla_N", "n_N_cierta",
          "n_solo_titular", "n_nombre_cuerpo", "n_no_leidos"]:
    Z[c] = Z[c].fillna(0).astype(int)


def evidencia(r):
    if r.codigo_celda == "0_sin_candidatas":
        return "a_sin_candidatas"
    if r.codigo_celda == "0_corte":
        return "d_corte"
    if r.n_M > 0 or r.n_X > 0:
        return "c_leido_con_M_o_X"
    if r.n_1_fuera > 0:
        return "c_leido_con_1_fuera_de_ventana"
    return "b_leido_solo_0"


Z["evidencia"] = Z.apply(evidencia, axis=1)
Z["fragil"] = ((Z.n_M > 0) | (Z.n_X > 0) | (Z.n_1_fuera > 0) | (Z.n_nombre_cuerpo > 0)).astype(int)
print("\nEvidencia que sostiene el cero:")
print(Z.evidencia.value_counts().sort_index().to_string())
print("ceros con M detrás:", int((Z.n_M > 0).sum()), "| con X detrás:", int((Z.n_X > 0).sum()),
      "| con M o X:", int(((Z.n_M > 0) | (Z.n_X > 0)).sum()),
      "| con un 1 fuera de ventana:", int((Z.n_1_fuera > 0).sum()),
      "| con el nombre en el cuerpo de alguna candidata:", int((Z.n_nombre_cuerpo > 0).sum()),
      "| frágiles (cualquiera de esos):", int(Z.fragil.sum()))
print("ceros con candidata por regla N cierta (leída y descartada):", int((Z.n_N_cierta > 0).sum()))
print("ceros cuya única lectura fue de solo titular:", int(((Z.n_solo_titular == Z.n_leidos) & (Z.n_leidos > 0)).sum()))
print("candidatas leídas por cero leído: mediana", Z[Z.n_leidos > 0].n_leidos.median(), "| media",
      round(Z[Z.n_leidos > 0].n_leidos.mean(), 1))

filas = []
for dim in ["medio", "anio", "rol", "grado_c"]:
    tz = pd.crosstab(Z[dim], Z.evidencia)
    tc = C.groupby(dim).size().rename("celdas")
    t1 = C[C.codigo_celda == "1"].groupby(dim).size().rename("con_nota")
    t = pd.concat([tc, t1, tz], axis=1).fillna(0).astype(int)
    t["en_cero"] = tz.sum(axis=1).reindex(t.index).fillna(0).astype(int)
    t["con_M_o_X"] = Z[(Z.n_M > 0) | (Z.n_X > 0)].groupby(dim).size().reindex(t.index).fillna(0).astype(int)
    t["frageis"] = Z[Z.fragil == 1].groupby(dim).size().reindex(t.index).fillna(0).astype(int)
    t["pct_sin_candidatas"] = (100 * t.get("a_sin_candidatas", 0) / t.en_cero).round(1)
    print(f"\nPor {dim}:")
    print(t.to_string())
    t = t.reset_index().rename(columns={dim: "nivel"})
    t.insert(0, "dimension", dim)
    filas.append(t)
tot = pd.DataFrame([{"dimension": "total", "nivel": "núcleo", "celdas": len(C), "con_nota": int((C.codigo_celda == "1").sum()),
                     **Z.evidencia.value_counts().to_dict(), "en_cero": len(Z),
                     "con_M_o_X": int(((Z.n_M > 0) | (Z.n_X > 0)).sum()), "frageis": int(Z.fragil.sum())}])
A = pd.concat([tot] + filas, ignore_index=True).fillna(0)
A.rename(columns={"frageis": "frágiles"}).to_csv(AQUI / "anatomia_ceros.csv", index=False, encoding="utf-8")

# Medio por grado: dónde se concentran los ceros
print("\nCeros por medio y grado de la víctima:")
print(pd.crosstab(Z.medio, Z.grado_c, margins=True).to_string())
print("\nCeros de víctimas sin nota (grado 0):", int((Z.grado == 0).sum()), "en", Z[Z.grado == 0].id_victima.nunique(), "víctimas")

Z[["id_victima", "medio", "anio", "rol", "grado", "grado_c", "codigo_celda", "evidencia", "fragil", "n_candidatas", "n_leidos",
   "n_0", "n_M", "n_X", "n_fuera_ventana", "n_1_fuera", "n_no_leidos", "n_regla_N", "n_N_cierta", "n_solo_titular",
   "n_nombre_cuerpo", "n_amp", "n_amp_leidas"]].to_csv(AQUI / "ceros_LOCAL.csv", index=False, encoding="utf-8")
print("\nescritos anatomia_ceros.csv y ceros_LOCAL.csv")
