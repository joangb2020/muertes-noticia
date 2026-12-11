# f4_09_resumen.py: tablas de agregados para el informe. Sin red. Lee celdas_masacres.csv, lectura_LOCAL.csv,
# candidatas_LOCAL.csv, seleccion_bajar_LOCAL.csv y bajadas_LOCAL.csv.
# 1. Estados de las celdas por año.  2. Masacres sin nota localizada con cotas (sin decidir como 0 o como 1; las celdas sin
# archivo no se completan).  3. Muestra B de las URL S: cuántas dieron un 1, y cuántas celdas «cero por corte» lo cambiarían.
# 4. Fuente del texto de los unos (titular, cuerpo).  Escribe resumen_*.csv.
import pathlib
import numpy as np, pandas as pd
AQUI = pathlib.Path("<raiz_de_trabajo>/<carpeta_de_estudios>/masacres")
S = pd.read_csv(AQUI / "celdas_masacres.csv")
L = pd.read_csv(AQUI / "lectura_LOCAL.csv", keep_default_na=False)
SEL = pd.read_csv(AQUI / "seleccion_bajar_LOCAL.csv")
BJ = pd.read_csv(AQUI / "bajadas_LOCAL.csv")

t = S.pivot_table(index="estado", columns="anio", values="medio", aggfunc="size", fill_value=0)
t["total"] = t.sum(axis=1); print(t.to_string()); t.to_csv(AQUI / "resumen_estados_celdas.csv")

g = S.groupby("id_masacre")
m = pd.DataFrame({"unos": g.y.apply(lambda s: (s == 1).sum()), "sin_decidir": g.estado.apply(lambda s: (s == "sin decidir").sum()),
                  "sin_archivo": g.estado.apply(lambda s: (s == "sin archivo").sum()),
                  "corte": g.estado.apply(lambda s: (s == "cero por corte").sum())})
r = {"masacres": len(m), "sin_nota": int((m.unos == 0).sum()),
     "sin_nota_si_sin_decidir_fueran_1": int(((m.unos == 0) & (m.sin_decidir == 0)).sum()),
     "sin_nota_y_todo_observado_sin_corte": int(((m.unos == 0) & (m.sin_decidir == 0) & (m.sin_archivo == 0) & (m.corte == 0)).sum()),
     "media_medios_con_nota": m.unos.mean(), "media_medios_si_sin_decidir_fueran_1": (m.unos + m.sin_decidir).mean()}
r["pct_sin_nota"] = 100 * r["sin_nota"] / r["masacres"]
r["pct_sin_nota_cota_baja"] = 100 * r["sin_nota_si_sin_decidir_fueran_1"] / r["masacres"]
for k, v in r.items(): print(f"{k}: {round(v, 2) if isinstance(v, float) else v}")
pd.DataFrame([r]).to_csv(AQUI / "resumen_sin_nota.csv", index=False)

# muestra B (URL S)
b = SEL[SEL.grupo == "B"]
lb = L[L.url_c.isin(b.url_c)]
leidas = lb[lb.fuente_texto != "titular_del_mapa"].url_c.nunique()
unos = lb[lb.codigo == "1"]
corte = set(map(tuple, S[S.estado == "cero por corte"][["id_masacre", "medio"]].values))
n_marco = int(b.N_marco_B.iloc[0]) if len(b) else 0
rb = {"urls_S_sin_texto_marco": n_marco, "muestra": len(b), "leidas_con_texto": leidas, "urls_con_algun_1": unos.url_c.nunique(),
      "pares_1": len(unos), "estimado_urls_S_con_1_en_el_marco": n_marco * unos.url_c.nunique() / max(leidas, 1),
      "celdas_cero_por_corte": len(corte)}
for k, v in rb.items(): print(f"{k}: {round(v, 1) if isinstance(v, float) else v}")
pd.DataFrame([rb]).to_csv(AQUI / "resumen_muestra_S.csv", index=False)

u = L[L.codigo == "1"]
f = u.groupby(["fuente_texto", "regla"]).size().unstack(fill_value=0); print(f.to_string()); f.to_csv(AQUI / "resumen_unos_por_fuente.csv")
print("peticiones:", len(BJ), "| http:", BJ.http.value_counts().to_dict())
