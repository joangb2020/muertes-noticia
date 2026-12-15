# Reanálisis, paso 06a: valores crudos de las columnas de lectura de pares_v10.csv en el núcleo (solo conteos).
# Uso: python -I -X utf8 06a_explora_pares.py
import pandas as pd
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "comun"))
from rutas import BASE, ANALISIS  # noqa: E402
B = str(BASE) + "/"
M11 = ["espectador", "caracol", "infobae", "blu", "cambio", "heraldo", "vanguardia", "lasilla", "las2orillas", "colombiainforma", "verdadabierta"]
P = pd.read_csv(B + "pares_v10.csv", dtype=str, keep_default_na=False)
print("filas totales", len(P))
N = P[(P.anio.isin(["2024", "2025"])) & (P.capa == "nacional") & (P.medio.isin(M11))]
print("núcleo", len(N))
for c in ["tipo", "regla", "prioridad", "prioridad_ampliada", "leida", "fuente_texto", "codigo_A", "codigo_B", "codigo_adjudicado", "adj_gana",
          "adj_par", "adj_cierre", "fuente_codigo", "codigo_final", "fuera_ventana", "nombre_en_cuerpo", "lectura_dirigida", "adj_dirigida",
          "lectura_ampliada", "adj_ampliada", "B_codigo_crudo"]:
    print("\n==", c); print(N[c].value_counts(dropna=False).head(25).to_string())
