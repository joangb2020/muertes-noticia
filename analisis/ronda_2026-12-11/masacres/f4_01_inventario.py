# f4_01_inventario.py: inventario de la tabla de masacres de Indepaz ya en disco y lista del piloto 2024 y 2025.
# Sin red. Lee articulo_2026-12\datos_nuevos\<carpeta_masacres_indepaz>\masacres_2020_2026.csv (sacada de la página guardada).
# Escribe en masacres\: masacres_piloto_LOCAL.csv (una fila por masacre 2024-2025 con id interno, fecha, municipio
# normalizado y su departamento canónico del instrumento) y tablas de agregados inventario_*.csv.
import sys, pathlib, collections
import pandas as pd, numpy as np
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10"))
import instrumento as I

M = pd.read_csv(MN / "articulo_2026-12/datos_nuevos/<carpeta_masacres_indepaz>/masacres_2020_2026.csv")
M["fecha"] = pd.to_datetime(M.fecha)
print("filas:", len(M), "| tablas:", sorted(M.tabla.unique()), "| campos:", list(M.columns))
print("periodo:", M.fecha.min().date(), "a", M.fecha.max().date())
por_anio = M.groupby("anio").agg(masacres=("fecha", "size"), victimas=("n_victimas", "sum"),
                                 victimas_media=("n_victimas", "mean"), sin_numero=("n_victimas", lambda s: int(s.isna().sum())))
print(por_anio.round(2).to_string())
por_anio.round(2).to_csv(AQUI / "inventario_por_anio.csv")

P = M[M.anio.isin([2024, 2025])].copy().sort_values(["anio", "fecha", "dep", "mun"]).reset_index(drop=True)
P["dep_n"] = P.dep.map(I.canon_dep)
P["mun_n"] = P.mun.map(I.norm_v10)
CORRIGE = {("cienega", "magdalena"): "cienaga"}   # errata de la tabla de Indepaz (Ciénaga, Magdalena)
P["mun_n"] = [CORRIGE.get((m, d), m) for m, d in zip(P.mun_n, P.dep_n)]
print("masacres sin número de víctimas en 2024-2025:", int(P.n_victimas.isna().sum()))
# municipio en la tabla de municipios del instrumento (con su departamento)
ok = [(m in I.MUN_DEPS and d in I.MUN_DEPS[m]) for m, d in zip(P.mun_n, P.dep_n)]
P["mun_en_tabla"] = ok
print("\nmunicipio y departamento reconocidos por la tabla del instrumento:", sum(ok), "de", len(P))
for m, d in zip(P.mun_n[~P.mun_en_tabla], P.dep_n[~P.mun_en_tabla]):
    cerca = [x for x in I.MUN_DEPS if d in I.MUN_DEPS[x] and (m in x or x in m)]
    print("   no reconocido:", repr(m), "|", repr(d), "| parecidos en el departamento:", cerca[:5])
P["id_masacre"] = [f"M{a}_{i:03d}" for a, i in zip(P.anio, P.groupby("anio").cumcount() + 1)]
P[["id_masacre", "anio", "fecha", "dep", "mun", "dep_n", "mun_n", "n_victimas", "mun_en_tabla"]].to_csv(AQUI / "masacres_piloto_LOCAL.csv", index=False)

# víctimas por masacre
dist = P.groupby(["anio", "n_victimas"]).size().unstack(0, fill_value=0)
print("\nvíctimas por masacre (filas) por año (columnas):\n", dist.to_string())
dist.to_csv(AQUI / "inventario_victimas_por_masacre.csv")
# por departamento
dep = P.groupby(["dep_n", "anio"]).agg(masacres=("fecha", "size"), victimas=("n_victimas", "sum")).unstack(1, fill_value=0)
dep.columns = [f"{a}_{b}" for a, b in dep.columns]
dep["masacres_total"] = dep.filter(like="masacres_").sum(axis=1)
dep = dep.sort_values("masacres_total", ascending=False)
print("\npor departamento (canónico del instrumento):\n", dep.to_string())
dep.to_csv(AQUI / "inventario_por_departamento.csv")
print("\nmunicipios distintos:", P.groupby(["dep_n", "mun_n"]).ngroups, "| con dos o más masacres en el bienio:",
      int((P.groupby(["dep_n", "mun_n"]).size() >= 2).sum()))
# masacres del mismo municipio a 30 días o menos (pueden confundirse en la lectura)
P = P.sort_values("fecha")
cerca = 0
for (d, m), g in P.groupby(["dep_n", "mun_n"]):
    f = g.fecha.sort_values().values
    cerca += int(sum((f[1:] - f[:-1]).astype("timedelta64[D]").astype(int) <= 30))
print("pares de masacres consecutivas en el mismo municipio a 30 días o menos:", cerca)
# ¿hay dos masacres el mismo día en el mismo municipio?
print("misma fecha y municipio repetidos:", int(P.duplicated(["fecha", "dep_n", "mun_n"]).sum()))
