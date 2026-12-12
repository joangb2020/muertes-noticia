# m01_inventario.py: lista de masacres de Indepaz 2022 a 2025 (tabla ya en disco) con ids internos. Sin red.
# Igual que f4_01 (mismo orden y misma errata corregida), extendido a 2022 y 2023. Comprueba que los ids de 2024 y 2025
# coinciden con los de la lectura de prueba.
# Escribe datos_LOCAL/masacres_LOCAL.csv (municipio y fecha: no sale de la carpeta) y tablas/m01_*.csv (agregados).
import sys, pathlib
import pandas as pd, numpy as np
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios_2>/masacres_parte3/anio2026"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10"))
import instrumento as I
(AQUI / "datos_LOCAL").mkdir(exist_ok=True); (AQUI / "tablas").mkdir(exist_ok=True)

ANIOS = [2026]   # tercera parte: solo 2026
M = pd.read_csv(MN / "<carpeta_masacres_indepaz>/masacres_2020_2026.csv")
M["fecha"] = pd.to_datetime(M.fecha)
P = M[M.anio.isin(ANIOS)].copy().sort_values(["anio", "fecha", "dep", "mun"]).reset_index(drop=True)
P["dep_n"] = P.dep.map(I.canon_dep)
P["mun_n"] = P.mun.map(I.norm_v10)
DEPTOS = set(I.canon_dep(d) for d in M.dep.dropna().unique()) & {"atlantico", "antioquia", "cauca", "narino", "valle del cauca", "huila",
    "casanare", "magdalena", "caldas", "putumayo", "norte de santander", "cundinamarca", "risaralda", "bolivar", "cordoba", "sucre"}
# filas de 2022 y 2023 con departamento y municipio intercambiados en la tabla de Indepaz
inter = P.mun_n.isin(DEPTOS) & ~P.dep_n.isin(DEPTOS)
print("filas con departamento y municipio intercambiados (se corrigen):", int(inter.sum()))
if inter.any(): P.loc[inter, ["dep_n", "mun_n"]] = list(zip(P.loc[inter, "mun_n"], P.loc[inter, "dep_n"].map(I.norm_v10)))
P["dep_n"] = P.dep_n.replace({"norte santander": "norte de santander"})
# erratas de escritura del municipio (forma de la tabla de municipios del instrumento): tabla en datos_LOCAL/CORRIGE_LOCAL.csv
# (nombra municipios de hechos concretos); un hecho en dos municipios se ancla en el primero
CORRIGE = {(r.mun_tabla, r.dep_n): r.mun_correcto for r in pd.read_csv(AQUI / "datos_LOCAL/CORRIGE_LOCAL.csv").itertuples()}
P["mun_n"] = [CORRIGE.get((m, d), m) for m, d in zip(P.mun_n, P.dep_n)]
fdep = AQUI / "datos_LOCAL/CORRIGE_DEP_LOCAL.csv"     # errata de departamento (tercera parte, 2026)
if fdep.exists():
    CD = {(r.mun_n, r.dep_tabla): r.dep_correcto for r in pd.read_csv(fdep).itertuples()}
    P["dep_n"] = [CD.get((m, d), d) for m, d in zip(P.mun_n, P.dep_n)]
P["mun_en_tabla"] = [(m in I.MUN_DEPS and d in I.MUN_DEPS[m]) for m, d in zip(P.mun_n, P.dep_n)]
for m, d in zip(P.mun_n[~P.mun_en_tabla], P.dep_n[~P.mun_en_tabla]):
    cerca = [x for x in I.MUN_DEPS if d in I.MUN_DEPS[x] and (m in x or x in m)]
    print("   no reconocido:", repr(m), "|", repr(d), "| parecidos:", cerca[:5])
P["id_masacre"] = [f"M{a}_{i:03d}" for a, i in zip(P.anio, P.groupby("anio").cumcount() + 1)]
# municipio con cabecera urbana grande: capital de departamento (atributo para el tipo urbano o rural, por regla)
V = pd.read_csv(MN / "02_datos/base_v12_ampliada/victimas_v10.csv", dtype=str)
capitales = {(I.norm_v10(m), I.canon_dep(d)) for m, d, c in zip(V.municipio, V.departamento, V.capital_dep) if c in ("1", "True", "true")}
P["capital_dep"] = [int((m, d) in capitales) for m, d in zip(P.mun_n, P.dep_n)]
P[["id_masacre", "anio", "fecha", "dep", "mun", "dep_n", "mun_n", "n_victimas", "mun_en_tabla", "capital_dep"]].to_csv(
    AQUI / "datos_LOCAL/masacres_LOCAL.csv", index=False)

# comprobación contra la lectura de prueba
F4 = pd.read_csv(MN / "<carpeta_de_estudios>/masacres_lectura_de_prueba/masacres_piloto_LOCAL.csv")
x = P[P.anio.isin([2024, 2025])][["id_masacre", "fecha", "mun_n", "dep_n"]].merge(F4[["id_masacre", "fecha", "mun_n", "dep_n"]], on="id_masacre")
x["igual"] = (x.fecha_x.astype(str).str[:10] == x.fecha_y.astype(str).str[:10]) & (x.mun_n_x == x.mun_n_y)
print("ids 2024-2025 iguales a la lectura de prueba:", int(x.igual.sum()), "de", len(F4))

sys.path.insert(0, str(AQUI / "guiones")); import m_privacidad as PV
a = P.groupby("anio").agg(masacres=("fecha", "size"), victimas=("n_victimas", "sum"), sin_numero=("n_victimas", lambda s: int(s.isna().sum())),
                          con_3=("n_victimas", lambda s: int((s == 3).sum())), con_4=("n_victimas", lambda s: int((s == 4).sum())),
                          con_5_o_mas=("n_victimas", lambda s: int((s >= 5).sum())), en_capital=("capital_dep", "sum"),
                          municipios=("mun_n", "nunique"))
a.to_csv(AQUI / "datos_LOCAL/m01_por_anio_LOCAL.csv")            # sin máscara: solo para los guiones
# público: tamaño en dos tramos (3; 4 o más, con la masacre sin número de víctimas) y región por año, con «<5» y supresión
pub = pd.DataFrame({"masacres": a.masacres, "victimas": a.victimas.astype(int), "con_3": a.con_3,
                    "con_4_o_mas_o_sin_dato": a.masacres - a.con_3})
PV.enmascarar(pub.reset_index(), ["masacres", "con_3", "con_4_o_mas_o_sin_dato"]).to_csv(AQUI / "tablas/m01_por_anio.csv", index=False)
V2 = pd.read_csv(MN / "02_datos/base_v12_ampliada/victimas_v10.csv", dtype=str)
REG = V2.assign(d=V2.departamento.map(I.canon_dep)).groupby("d").region.agg(lambda s: s.value_counts().index[0]).to_dict()
reg = P.assign(region=P.dep_n.map(REG)).groupby(["region", "anio"]).size().unstack(fill_value=0)
PV.enmascarar(reg.reset_index(), [c for c in reg.columns]).to_csv(AQUI / "tablas/m01_por_region.csv", index=False)
print(PV.enmascarar(pub.reset_index(), ["masacres", "con_3", "con_4_o_mas_o_sin_dato"]).to_string())
print("municipios distintos 2022-2025:", P.groupby(["dep_n", "mun_n"]).ngroups)
