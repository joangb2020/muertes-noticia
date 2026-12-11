# g00_explorar.py: exploracion de insumos (solo imprime conteos a pantalla; no escribe nada).
import os, sys
import pandas as pd
MN = r"<raiz_de_trabajo>"
sys.path.insert(0, os.path.join(MN, "exposicion_2026-12", "texto_nuevo"))
from comun_texto import cargar_notas

U = cargar_notas()
print("notas:", len(U))
print("columnas:", list(U.columns))
V = pd.read_csv(os.path.join(MN, "02_datos", "base_v12_ampliada", "victimas_v10.csv"))
print("victimas base:", len(V), "anios", V.anio.value_counts().to_dict())
nuc = V[V.anio.isin([2024, 2025])]
print("nucleo victimas:", len(nuc))
print("responsable_lista (nucleo) top 40:")
print(nuc.responsable_lista.fillna("(vacio)").value_counts().head(40).to_string())
print("faltantes:", nuc.responsable_lista.isna().sum())
G = pd.read_csv(os.path.join(MN, "articulo_2026-12", "datos_nuevos", "publicos", "ucdp", "ucdp_colombia_2022_2025.csv"))
print("UCDP filas:", len(G), G.fuente.value_counts().to_dict())
print(G.side_a.value_counts().to_string())
print(G.side_b.value_counts().head(30).to_string())
