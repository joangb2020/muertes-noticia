# V1, paso 02: tamaño de la partición reservada de calibración del lector B (474 frente a 476).
# Lee 02_datos/intermedios/codificacion_v10/eval_pares.csv (salida de c05_conjunto_eval.py) en solo lectura.
# Solo conteos. Uso: python -I -X utf8 v1_02_particion.py
import pandas as pd
F = "<raiz_de_trabajo>/02_datos/intermedios/codificacion_v10/eval_pares.csv"
D = pd.read_csv(F, dtype=str, keep_default_na=False)
print("columnas:", list(D.columns))
print("pares:", len(D), "notas:", D.id_nota.nunique())
print(D.particion.value_counts().to_string())
print(pd.crosstab(D.conjunto, D.particion, margins=True))
ev = D[D.particion == "evaluacion"]
print("evaluación con ref no vacía:", int((ev.ref != "").sum()), "; con ref vacía:", int((ev.ref == "").sum()))
for c in [c for c in D.columns if c.startswith("cod") or c.startswith("B") or c.startswith("v10")]:
    print(c, "vacío en evaluación:", int((ev[c] == "").sum()))
print("duplicados (id_nota, id_victima) en evaluación:", int(ev.duplicated(["id_nota", "id_victima"]).sum()))
