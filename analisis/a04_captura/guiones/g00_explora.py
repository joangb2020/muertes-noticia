import pandas as pd
B = r"<raiz_de_trabajo>\02_datos\base_v12_ampliada"
c = pd.read_csv(B + r"\celdas_v10.csv", dtype=str)
v = pd.read_csv(B + r"\victimas_v10.csv", dtype=str)
print(c.shape, v.shape)
print(c.groupby(["capa", "marco"]).size())
n = c[(c.marco == "once medios") & (c.anio.isin(["2024", "2025"]))]
print("nucleo", n.shape, n.id_victima.nunique(), n.medio.nunique())
print(n.codigo_celda.value_counts())
print(n.estado_verdad.value_counts())
print(n.fuente_codigo.value_counts())
print(n.z_corte.value_counts(dropna=False))
print(n.tipo_hueco.value_counts(dropna=False))
print(n.cobertura_segundo.value_counts(dropna=False).head(10))
print(n.lectura_dirigida.value_counts(dropna=False))
r = c[(c.capa == "regional") & (c.anio.isin(["2024", "2025"]))]
print("regional", r.shape)
print(r.codigo_celda.value_counts())
print(r.alcance.value_counts(dropna=False))
print(r.groupby("medio").codigo_celda.value_counts().unstack(fill_value=0))
vv = v[v.anio.isin(["2024", "2025"])]
print("victimas 24-25", len(vv))
for col in ["rol", "victimas_hecho", "sin_nota_nac", "unos_nac", "na_nac", "tambien_lider", "figura_publica", "sexo_inferido"]:
    print(vv[col].value_counts(dropna=False).sort_index().to_string())
