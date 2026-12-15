# p02_cobertura.py: comprueba con datos SINTÉTICOS que los intervalos de calcular_validacion.py cubren el valor verdadero.
# Cada réplica inventa respuestas sin ruido de lectura con la verdad por estrato de p01 y recalcula Se, Sp y VPP.
# Salida: pruebas\resultados_SINTETICO\cobertura.json
import sys, json, pathlib
import numpy as np
import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent
CARPETA = AQUI.parent
sys.path.insert(0, str(CARPETA))
import calcular_validacion as CV
CV.SIM = 4000
clave = pd.read_csv(CARPETA / "clave_casos_LOCAL.csv", dtype=str, keep_default_na=False)
inf = json.loads((CARPETA / "g01_informe.json").read_text(encoding="utf-8"))
P_SI = {"A_un_medio": 0.90, "A_fragil_varios": 0.6, "B64_B_alfa": 0.25, "B64_B_beta": 0.05, "B64_B_f3": 0.08, "B64_B_g0": 0.15,
        "Bresto_B_alfa": 0.25, "Bresto_B_beta": 0.05, "Bresto_B_f3": 0.08, "Bresto_B_g0": 0.15,
        "C_1_doble": 0.95, "C_1_adjudicado": 0.75, "C_1_wayback": 0.85,
        "C_0_cuerpo": 0.002, "C_0_doble": 0.02, "C_0_adjudicado": 0.10, "C_0_wayback": 0.03}
N = inf["marcos"]["C"]
TP = sum(N[k] * P_SI[k] for k in N if k.startswith("C_1")); FP = sum(N[k] * (1 - P_SI[k]) for k in N if k.startswith("C_1"))
FN = sum(N[k] * P_SI[k] for k in N if k.startswith("C_0")); TN = sum(N[k] * (1 - P_SI[k]) for k in N if k.startswith("C_0"))
verdad = {"sensibilidad": TP / (TP + FN), "especificidad": TN / (TN + FP), "vpp": TP / (TP + FP)}
rng = np.random.default_rng(11)
casos = clave.drop_duplicates("id_caso")
prim = clave[clave.repetido_de == ""].drop_duplicates("id_caso").set_index("id_caso").estrato
cub = {k: 0 for k in verdad}; est = {k: [] for k in verdad}
REPS = 200
for r in range(REPS):
    v = {i: ("si" if rng.random() < P_SI[e] else "no") for i, e in prim.items()}
    R = pd.DataFrame({"lote": casos.lote, "lector": "SINTETICO", "tipo": "par", "id_caso": casos.id_caso, "tanda": casos.tanda,
                      "respuesta": [v[x.repetido_de or x.id_caso] for x in casos.itertuples()], "segundos": "30", "medio": casos.medio})
    o, _ = CV.calcular(clave, inf, R, "SINTETICO", np.random.default_rng(r), base=False)
    for k in verdad:
        x = o["C"][k]
        est[k].append(x["estimacion"])
        cub[k] += x["ic"][0] <= verdad[k] <= x["ic"][1]
res = {"verdad": verdad, "replicas": REPS, "cobertura_ic95": {k: cub[k] / REPS for k in verdad},
       "estimacion_media": {k: float(np.mean(v)) for k, v in est.items()},
       "estimacion_mediana": {k: float(np.median(v)) for k, v in est.items()}}
(AQUI / "resultados_SINTETICO").mkdir(exist_ok=True)
(AQUI / "resultados_SINTETICO" / "cobertura.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
