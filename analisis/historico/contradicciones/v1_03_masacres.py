# V1, paso 03: cotas de las 17 masacres sin nota localizada (lectura de prueba de F4) bajo cada regla de completación.
# Lee masacres_lectura_de_prueba/celdas_masacres.csv (agregado por celda, sin nombres) en solo lectura. Solo conteos.
# Uso: python -I -X utf8 v1_03_masacres.py
import pandas as pd
F4 = "<raiz_de_trabajo>/<carpeta_de_estudios>/masacres_lectura_de_prueba/"
S = pd.read_csv(F4 + "celdas_masacres.csv")
print("celdas:", len(S), "| masacres:", S.id_masacre.nunique())
print(S.estado.value_counts().to_string())
obs = S[~S.estado.isin(["sin archivo", "sin decidir"])]
print("observadas (sin archivo y sin decidir fuera):", len(obs), "| con nota:", int((S.y == 1).sum()),
      "| densidad sobre observadas:", round((S.y == 1).sum() / len(obs), 4), "| sobre posibles:", round((S.y == 1).sum() / len(S), 4))
g = S.groupby("id_masacre")
m = pd.DataFrame({"unos": g.y.apply(lambda s: int((s == 1).sum())),
                  "sd": g.estado.apply(lambda s: int((s == "sin decidir").sum())),
                  "sa": g.estado.apply(lambda s: int((s == "sin archivo").sum())),
                  "co": g.estado.apply(lambda s: int((s == "cero por corte").sum()))})
z = m[m.unos == 0]
print("sin nota:", len(z))
esc = {
    "base": len(z),
    "sin decidir como nota": int((z.sd == 0).sum()),
    "sin archivo como nota": int((z.sa == 0).sum()),
    "sin observar (sin archivo y sin decidir) como nota: cota del protocolo del núcleo": int(((z.sd == 0) & (z.sa == 0)).sum()),
    "por corte como nota": int((z.co == 0).sum()),
    "por corte y sin decidir como nota": int(((z.co == 0) & (z.sd == 0)).sum()),
    "por corte, sin decidir y sin archivo como nota": int(((z.co == 0) & (z.sd == 0) & (z.sa == 0)).sum()),
}
for k, v in esc.items(): print(f"{k}: {v}")
print("\nTipos de impedimento de las 17 (conteo de masacres con al menos una celda de cada tipo):")
print("con sin decidir:", int((z.sd > 0).sum()), "| con sin archivo:", int((z.sa > 0).sum()), "| con por corte:", int((z.co > 0).sum()))
print(pd.crosstab([z.sd > 0, z.sa > 0], z.co > 0).to_string())
