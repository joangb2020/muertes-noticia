"""Paso 1 de E14: matriz 418 x 11 (1, 0, NA) del núcleo, covariables, regionales y vía de cada celda.
Solo lectura de la base; escribe en captura/datos/ (identificadores internos, sin nombres)."""
import json
import pandas as pd
import numpy as np

MN = r"<raiz_de_trabajo>"
B = MN + r"\02_datos\base_v12_ampliada"
OUT = MN + r"\articulo_2026-12\captura\datos"
import os
os.makedirs(OUT, exist_ok=True)

c = pd.read_csv(B + r"\celdas_v10.csv", dtype=str)
v = pd.read_csv(B + r"\victimas_v10.csv", dtype=str)
anios = ["2024", "2025"]
n = c[(c.marco == "once medios") & (c.anio.isin(anios))].copy()
n["z"] = pd.to_numeric(n.z_corte)
M = n.pivot(index="id_victima", columns="medio", values="z")
medios = sorted(M.columns)
M = M[medios]

ctrl = {
    "victimas": int(M.shape[0]),
    "medios": int(M.shape[1]),
    "celdas_con_nota": int((M == 1).sum().sum()),
    "ceros": int((M == 0).sum().sum()),
    "sin_observar": int(M.isna().sum().sum()),
}
unos = (M == 1).sum(axis=1)
nas = M.isna().sum(axis=1)
ctrl["sin_nota"] = int((unos == 0).sum())
ctrl["sin_nota_once_observados"] = int(((unos == 0) & (nas == 0)).sum())
esperado = {"victimas": 418, "medios": 11, "celdas_con_nota": 1075, "ceros": 3268,
            "sin_observar": 255, "sin_nota": 64, "sin_nota_once_observados": 28}
ctrl["coincide"] = all(ctrl[k] == esperado[k] for k in esperado)
# cruce con la columna de la base
vv = v[v.anio.isin(anios)].set_index("id_victima")
ctrl["coincide_sin_nota_nac"] = bool((vv.loc[M.index, "sin_nota_nac"].astype(int) == (unos == 0).astype(int)).all())
print(json.dumps(ctrl, indent=1, ensure_ascii=False))
if not (ctrl["coincide"] and ctrl["coincide_sin_nota_nac"]):
    raise SystemExit("CONTROL NO COINCIDE: PARAR")

# celdas sin observar en víctimas sin nota (las que deciden la cota)
ctrl["celdas_na_en_sin_nota"] = int(nas[unos == 0].sum())

# tratamiento ii: el heraldo 2024
anio = vv.loc[M.index, "anio"]
h24 = (anio == "2024")
ctrl["victimas_2024"] = int(h24.sum())
ctrl["victimas_2025"] = int((~h24).sum())
otras = M.drop(columns="heraldo")
unos_sin_h = (otras == 1).sum(axis=1)
nas_sin_h = otras.isna().sum(axis=1)
sin_nota_ii = ((unos == 0) | (h24 & (unos_sin_h == 0)))
ctrl["sin_nota_trat_ii"] = int(sin_nota_ii.sum())
# cota inferior en ii: sin nota y todas sus listas operantes observadas
na_ii = np.where(h24, nas_sin_h, nas)
ctrl["sin_nota_trat_ii_todo_observado"] = int((sin_nota_ii & (na_ii == 0)).sum())
ctrl["heraldo_2024_na"] = int(M.loc[h24, "heraldo"].isna().sum())
ctrl["heraldo_2024_unos"] = int((M.loc[h24, "heraldo"] == 1).sum())

# covariables
cov = pd.DataFrame(index=M.index)
cov["anio"] = anio.astype(int)
cov["rol"] = vv.loc[M.index, "rol"].map({"Líder": "lider", "Firmante": "firmante"})
cov["varias"] = (vv.loc[M.index, "victimas_hecho"].astype(int) > 1).astype(int)
cov["id_hecho"] = vv.loc[M.index, "id_hecho"]
assert cov.rol.notna().all()

# vía de la celda con nota
n["via"] = n.fuente_codigo
via = n[n.z == 1].pivot(index="id_victima", columns="medio", values="via").reindex(index=M.index, columns=medios)
ctrl["via_celdas_con_nota"] = {k: int(x) for k, x in n[n.z == 1].fuente_codigo.value_counts().items()}

# regionales: 1, 0, NA (sin observar) y E (fuera de su alcance)
r = c[(c.capa == "regional") & (c.anio.isin(anios))].copy()
r["z"] = pd.to_numeric(r.z_corte)
r["est"] = np.where(r.alcance == "fuera", "E", np.where(r.z.isna(), "NA", r.z.map(lambda x: str(int(x)) if pd.notna(x) else "NA")))
R = r.pivot(index="id_victima", columns="medio", values="est").reindex(M.index)
reg = {
    "celdas_dentro_alcance": int((R != "E").sum().sum()),
    "celdas_fuera_alcance": int((R == "E").sum().sum()),
    "unos": int((R == "1").sum().sum()),
    "ceros": int((R == "0").sum().sum()),
    "na_dentro": int((R == "NA").sum().sum()),
    "victimas_con_algun_regional_en_alcance": int((R != "E").any(axis=1).sum()),
}
unos_reg = (R == "1").sum(axis=1)
reg["victimas_con_nota_regional"] = int((unos_reg > 0).sum())
reg["sin_nota_19_listas"] = int(((unos == 0) & (unos_reg == 0)).sum())
reg["sin_nota_nac_con_regional_en_alcance"] = int(((unos == 0) & (R != "E").any(axis=1)).sum())
ctrl["regionales"] = reg

M.to_csv(OUT + r"\matriz_nucleo.csv", na_rep="NA")
cov.to_csv(OUT + r"\covariables.csv")
via.to_csv(OUT + r"\via_celdas.csv")
R.to_csv(OUT + r"\matriz_regional.csv")
with open(OUT + r"\control_paso1.json", "w", encoding="utf-8") as f:
    json.dump(ctrl, f, indent=1, ensure_ascii=False)
print(json.dumps(ctrl, indent=1, ensure_ascii=False))
print("medios", medios)
print("capturas por medio", (M == 1).sum().to_dict())
print("na por medio", M.isna().sum().to_dict())
