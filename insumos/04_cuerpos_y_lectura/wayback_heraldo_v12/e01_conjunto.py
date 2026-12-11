# e01_conjunto.py: conjunto de la lectura de El Heraldo en el archivo de Internet. Celdas de El Heraldo «NA_sin_archivo» de víctimas de 2024 (once medios) cuya ventana
# tiene días sin mapa propio (antes del 6-sep-2024, tipo A del piloto). Sin red. Escribe conjunto.csv y conjunto.json.
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from e2_comun import *

h = celdas_heraldo_2024()
print("celdas heraldo 2024 (once medios):", len(h), h.codigo_celda.value_counts().to_dict())
na = h[h.codigo_celda == "NA_sin_archivo"]
A = na[na.dias_sin_mapa_propio > 0].copy()
otras = na[na.dias_sin_mapa_propio == 0]
A[["id_victima", "medio", "anio", "codigo_celda", "sin_nota", "dias_sin_mapa_propio", "n_candidatas", "lectura_dirigida"]].to_csv(SAL / "conjunto.csv", index=False)
res = {"celdas_heraldo_2024": len(h), "codigo_celda": h.codigo_celda.value_counts().to_dict(),
       "na_sin_archivo": len(na), "tipo_A_conjunto": len(A), "na_sin_archivo_sin_dias_premigracion": len(otras),
       "conjunto_de_victimas_sin_nota": int(A.sin_nota.sum()),
       "dias_sin_mapa_propio_por_celda": A.dias_sin_mapa_propio.value_counts().sort_index().to_dict(),
       "ventana_entera_sin_mapa": int((A.dias_sin_mapa_propio == 25).sum()),
       "inicio_mas_temprano_mes": str(A.v0.min())[:7], "fin_mas_tardio_mes": str(A.v1.max())[:7],
       "celdas_por_mes_del_hecho": A.t.dt.strftime("%Y-%m").value_counts().sort_index().to_dict()}
(SAL / "conjunto.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, indent=1, ensure_ascii=False))
