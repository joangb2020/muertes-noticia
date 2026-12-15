"""Reúne en captura/cifras_captura.csv (clave, valor, fuente) todas las cifras de los dos informes.
Solo conteos, proporciones y estimaciones agregadas; nada por víctima."""
import json
import os
import numpy as np
import pandas as pd

CAP = r"<raiz_de_trabajo>\articulo_2026-12\captura"
R = CAP + r"\resultados"
filas = []


def add(clave, valor, fuente):
    if isinstance(valor, (float, np.floating)):
        valor = round(float(valor), 3)
    filas.append((clave, valor, fuente))


# paso 1
c = json.load(open(CAP + r"\datos\control_paso1.json", encoding="utf-8"))
for k in ["victimas", "medios", "celdas_con_nota", "ceros", "sin_observar", "sin_nota", "sin_nota_once_observados",
          "celdas_na_en_sin_nota", "victimas_2024", "victimas_2025", "sin_nota_trat_ii", "sin_nota_trat_ii_todo_observado",
          "heraldo_2024_na", "heraldo_2024_unos"]:
    add(f"p1.{k}", c[k], "datos/control_paso1.json")
for k, v in c["via_celdas_con_nota"].items():
    add(f"p1.via.{k}", v, "datos/control_paso1.json")
for k, v in c["regionales"].items():
    add(f"p1.regionales.{k}", v, "datos/control_paso1.json")
# cota regional bien definida: sin nota en 19 listas y sin celdas sin observar (fuera de alcance no cuenta)
M = pd.read_csv(CAP + r"\datos\matriz_nucleo.csv", index_col=0)
RG = pd.read_csv(CAP + r"\datos\matriz_regional.csv", index_col=0, dtype=str, keep_default_na=False).loc[M.index]
sin19 = ((M == 1).sum(axis=1) == 0) & ((RG == "1").sum(axis=1) == 0)
na19 = M.isna().sum(axis=1) + (RG == "NA").sum(axis=1)
add("p1.regionales.sin_nota_19_listas_todo_observado", int((sin19 & (na19 == 0)).sum()), "datos/matriz_*.csv")

# paso 2
d = json.load(open(R + r"\p2_descriptivo.json", encoding="utf-8"))
for f in d["frecuencias"]:
    add(f"p2.frecuencia.{f['medios_con_nota']}", f["victimas"], "resultados/p2_frecuencias.csv")
for f in d["codiciosa"]:
    add(f"p2.codiciosa.paso{f['paso']}", f["victimas_con_nota"], "resultados/p2_curva_codiciosa.csv")
add("p2.codiciosa.once_medios", d["codiciosa_final"]["victimas_con_nota"], "resultados/p2_descriptivo.json")
for f in d["azar"]:
    add(f"p2.azar.media.k{f['medios']}", f["media"], "resultados/p2_curva_azar.csv")

# paso 3
T = pd.read_csv(R + r"\p3_tabla_estimadores.csv")
for _, r in T.iterrows():
    base = f"p3.{r.tratamiento}.{r.id}"
    for col in ["f0", "lo", "hi", "error", "verdad"]:
        if pd.notna(r[col]):
            add(f"{base}.{col}", r[col], "resultados/p3_tabla_estimadores.csv")
    add(f"{base}.ic_cubre", bool(r.ic_cubre_verdad), "resultados/p3_tabla_estimadores.csv")
v = json.load(open(R + r"\p3_verificacion_python.json", encoding="utf-8"))
for k, x in v.items():
    add(f"p3.verificacion.{k}", x, "resultados/p3_verificacion_python.json")
L = pd.read_csv(R + r"\p3_lcmcr_diagnostico.csv")
for var, g in L.groupby("variante"):
    add(f"p3.lcmcr_diag.{var}.mediana_min", g.mediana.min(), "resultados/p3_lcmcr_diagnostico.csv")
    add(f"p3.lcmcr_diag.{var}.mediana_max", g.mediana.max(), "resultados/p3_lcmcr_diagnostico.csv")

# paso 4
S = pd.read_csv(R + r"\p4_resumen_por_k.csv")
for _, r in S.iterrows():
    for col in ["mediana", "p25", "p75"]:
        add(f"p4.k{int(r.k)}.{r.metodo}.rel_{col}", r[col], "resultados/p4_resumen_por_k.csv")

# paso 5
for pre, nom in [("p5", "p5_dependencia.json"), ("m8", "m8_dependencia.json")]:
    if os.path.exists(R + "\\" + nom):
        j = json.load(open(R + "\\" + nom, encoding="utf-8"))
        for k, x in j.items():
            if isinstance(x, dict):
                for kk, xx in x.items():
                    add(f"{pre}.dep.{k}.{kk}", xx, "resultados/" + nom)
            elif isinstance(x, list):
                add(f"{pre}.dep.{k}", "; ".join(map(str, x)), "resultados/" + nom)
            else:
                add(f"{pre}.dep.{k}", x, "resultados/" + nom)

# paso 6 (solo sumas; los estratos sueltos de tamaño del hecho no se informan)
SUMA6 = pd.read_csv(R + r"\p6_suma_estratos.csv")
for _, r in SUMA6.iterrows():
    add(f"p6.{r.variable}.{r.id}.f0", r.f0, "resultados/p6_suma_estratos.csv")
    add(f"p6.{r.variable}.{r.id}.error", r.error, "resultados/p6_suma_estratos.csv")
E6 = pd.read_csv(R + r"\p6_estratos_LOCAL.csv")
for _, r in E6[E6.variable.isin(["rol", "anio"])].iterrows():
    add(f"p6.estrato.{r.variable}.{r.estrato}.{r.id}.f0", r.f0, "resultados/p6_estratos_LOCAL.csv")
    add(f"p6.estrato.{r.variable}.{r.estrato}.verdad", int(r.verdad), "resultados/p6_estratos_LOCAL.csv")

# paso 7
I = pd.read_csv(R + r"\p7_info.csv")
for _, r in I.iterrows():
    add(f"p7.{r.clave}", r.valor, "resultados/p7_info.csv")
P7 = pd.read_csv(R + r"\p7_resumen.csv")
for _, r in P7.iterrows():
    for col in ["error_sim_mediana", "error_sim_p2_5", "error_sim_p97_5", "error_observado", "percentil_observado", "simulaciones"]:
        add(f"p7.{r.id}.{col}", r[col], "resultados/p7_resumen.csv")
A7 = pd.read_csv(R + r"\p7_ajuste_rasch_LOCAL.csv")
add("p7.esperado_k0", A7.esperado_rasch[0], "resultados/p7_ajuste_rasch_LOCAL.csv")
add("p7.esperado_k1", A7.esperado_rasch[1], "resultados/p7_ajuste_rasch_LOCAL.csv")
add("p7.esperado_k2", A7.esperado_rasch[2], "resultados/p7_ajuste_rasch_LOCAL.csv")
add("p7.esperado_k7_o_mas", A7.esperado_rasch[7:].sum(), "resultados/p7_ajuste_rasch_LOCAL.csv")

# paso 8
E8 = pd.read_csv(R + r"\p8_enlace_LOCAL.csv")
for _, r in E8.iterrows():
    add(f"p8.{r.variante}.{r.id}.error", r.error_N, "resultados/p8_enlace_LOCAL.csv")
for var, g in E8.groupby("variante"):
    add(f"p8.{var}.celdas_quitadas", int(g.celdas_quitadas.iloc[0]), "resultados/p8_enlace_LOCAL.csv")
    add(f"p8.{var}.verdad", int(g.verdad.iloc[0]), "resultados/p8_enlace_LOCAL.csv")

# réplica de cuatro años
if os.path.exists(R + r"\m8_tabla_estimadores.csv"):
    m8 = json.load(open(CAP + r"\datos\marco8\control_marco8.json", encoding="utf-8"))
    for a, dd in m8["por_anio"].items():
        for k, x in dd.items():
            add(f"m8.control.{a}.{k}", x, "datos/marco8/control_marco8.json")
    T8 = pd.read_csv(R + r"\m8_tabla_estimadores.csv")
    for _, r in T8.iterrows():
        base = f"m8.{r.grupo}.{r.tratamiento}.{r.id}"
        for col in ["f0", "lo", "hi", "error", "verdad", "cota", "universo"]:
            if pd.notna(r[col]):
                add(f"{base}.{col}", r[col], "resultados/m8_tabla_estimadores.csv")
        add(f"{base}.ic_cubre", bool(r.ic_cubre_verdad), "resultados/m8_tabla_estimadores.csv")
if os.path.exists(R + r"\lcmcr_previas.csv"):
    LP = pd.read_csv(R + r"\lcmcr_previas.csv")
    for _, r in LP.iterrows():
        add(f"lcmcr_previa.{r.datos}.a{r.a_alpha}_b{r.b_alpha}.K{int(r.K)}.s{int(r.semilla)}.mediana", r.mediana,
            "resultados/lcmcr_previas.csv")

out = pd.DataFrame(filas, columns=["clave", "valor", "fuente"]).drop_duplicates()
assert out.clave.is_unique, out.clave[out.clave.duplicated()].tolist()
out.to_csv(CAP + r"\cifras_captura.csv", index=False, encoding="utf-8")
print(len(out), "cifras")
