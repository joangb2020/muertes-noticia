# c12_prioridad.py: orden de trabajo de B por utilidad para la verdad por celda.
#   prioritarios: pares de celdas sin ningun 1 de A (deciden si la celda es 0, pendiente o 1) y pares con codigo A = 1 (confirman el 1).
#   resto: los demas pares leidos (celdas que ya tienen un 1 de A): no cambian la verdad de su celda; sirven para el encuadre.
# Solo pares que van a B: primera pasada, extra y ampliados con el nombre en el cuerpo.
# Salidas: codificacion_v10\pares_prioritarios_<anio>[_regional].csv y pares_resto_<anio>[_regional].csv.
# Uso: python -I c12_prioridad.py <anio> [--fuente regional]
import sys
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import COD

anio = sys.argv[1]
SUF = "_regional" if "--fuente" in sys.argv and sys.argv[sys.argv.index("--fuente") + 1] == "regional" else ""
fb = COD / f"pares_base_{anio}{SUF}_ampliadas3.csv"
P = pd.read_csv(fb if fb.exists() else COD / f"pares_base_{anio}{SUF}.csv", dtype=str).fillna("")
P = P[P.leida.isin(["1", "1.0"])]
fc = COD / f"confirmacion_{anio}{SUF}.csv"
if fc.exists():
    P = P.merge(pd.read_csv(fc, dtype=str)[["id_nota", "id_victima", "nombre_en_cuerpo"]], on=["id_nota", "id_victima"], how="left").fillna("")
else:
    P["nombre_en_cuerpo"] = ""
P = P[(P.tipo != "ampliada") | (P.nombre_en_cuerpo == "1")]
con1 = set(map(tuple, P[P.codigo_A == "1"][["id_victima", "medio"]].values))
abierta = pd.Series([(i, m) not in con1 for i, m in zip(P.id_victima, P.medio)], index=P.index)
pri = P[(P.codigo_A == "1") | abierta]
resto = P.drop(pri.index)
pri[["id_nota", "id_victima"]].to_csv(COD / f"pares_prioritarios_{anio}{SUF}.csv", index=False)
resto[["id_nota", "id_victima"]].to_csv(COD / f"pares_resto_{anio}{SUF}.csv", index=False)
print(anio, SUF, "para B", len(P), "prioritarios", len(pri), "resto", len(resto))
