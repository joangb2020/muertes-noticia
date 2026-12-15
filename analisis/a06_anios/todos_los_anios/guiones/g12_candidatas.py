# G2, paso g12 (parte 2): candidatas de primera pasada para un año anterior a 2022, cinco medios del panel largo. Sin red.
# Uso: python -I -X utf8 g12_candidatas.py <anio>
# El instrumento de la base sin cambios (02_datos/scripts/instrumento_v10: correr.correr_v10, mismas reglas N, P, R, extra,
# márgenes de fecha y regla de cobertura por día); solo se le indica dónde están los mapas de G2 (mapas_LOCAL/<anio>) y el
# periodo del año (29 de diciembre del anterior a 21 de enero del siguiente). Las víctimas son las de la lista de Indepaz ya
# en disco (02_datos/intermedios/victimas_2016_2026.csv, con nombres solo en memoria).
# Se escriben en datos_LOCAL/anteriores/<anio>/: celdas, evidencia, candidatas (todas) y cobertura por día; la primera
# pasada son las prioridades 1 a 5 (la búsqueda ampliada, prioridad 6 en adelante, no se lee en este panel).
import sys, pathlib, time
MN = pathlib.Path(r"<raiz_de_trabajo>")
G2 = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MN / "02_datos/scripts/instrumento_v10"))
import pandas as pd
import datos as D
import correr as C

P5 = ["blu", "colombiainforma", "las2orillas", "vanguardia", "verdadabierta"]
anio = int(sys.argv[1])
MIS = G2 / "mapas_LOCAL"
_orig = D.carpeta_mapas
D.carpeta_mapas = lambda a, medio=None, nuevos=False: (MIS / str(a)) if a < 2022 else _orig(a, medio, nuevos)
D.PERIODO[anio] = (f"{anio - 1}-12-29", f"{anio + 1}-01-21")
out = G2 / "datos_LOCAL" / "anteriores" / str(anio); out.mkdir(parents=True, exist_ok=True)
t = time.time()
cel, ev, cand, fiab, cob, amp = C.correr_v10(anio, P5)
cel.to_csv(out / "celdas_LOCAL.csv", index=False); ev.to_csv(out / "evidencia_LOCAL.csv", index=False)
cand.to_csv(out / "candidatas_LOCAL.csv", index=False); fiab.to_csv(out / "fecha_confiable.csv", index=False)
cob.to_csv(out / "cobertura_LOCAL.csv", index=False)
print(anio, len(cel), "celdas;", len(cand), "URL candidatas", f"{time.time() - t:.0f} s")
print(pd.crosstab(cand.medio, cand.prioridad, margins=True).to_string())
print("observadas por medio:", cel.groupby("medio").obs_estricta.mean().round(3).to_dict())
print(fiab[["medio", "fuente_dominante_sin_pagina", "fecha_confiable", "base", "margen_antes", "margen_despues"]].to_string())
