# g00b_explorar.py: formato de victimas_pos y regiones (solo pantalla).
import os, sys
import pandas as pd
MN = r"<raiz_de_trabajo>"
sys.path.insert(0, os.path.join(MN, "exposicion_2026-12", "texto_nuevo"))
from comun_texto import cargar_notas
U = cargar_notas()
print(U[["victimas_pos", "hechos_pos", "n_victimas_pos", "grupo", "medio"]].head(5).to_string())
V = pd.read_csv(os.path.join(MN, "02_datos", "base_v12_ampliada", "victimas_v10.csv"))
nuc = V[V.anio.isin([2024, 2025])]
print("region:", nuc.region.value_counts().to_dict())
print("dptos:", nuc.divipola_dpto.nunique(), "mpios:", nuc.divipola_mpio.nunique())
print("unos_nac describe:", nuc.unos_nac.describe().to_dict(), "sin_nota_nac sum:", nuc.sin_nota_nac.sum())
print(nuc[["id_victima", "id_hecho", "fecha", "rol", "unos_nac", "na_nac", "sin_nota_nac"]].head(3).to_string())
try:
    import statsmodels; print("statsmodels", statsmodels.__version__)
except Exception as e:
    print("sin statsmodels", e)
import networkx; print("networkx", networkx.__version__)
