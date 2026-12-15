# g02_tamanos.py: ancho esperado de los intervalos de la tanda C (sensibilidad, especificidad, VPP) con 100, 150 o 200 pares.
# Simulación bajo SUPUESTOS declarados (no son mediciones): tasas por estrato abajo. Marcos (N por estrato) de g01_informe.json.
# Intervalo: el mismo de calcular_validacion.py (distribución de confianza de Clopper y Pearson por estrato, simulada).
# Salida: tamanos.csv y g02_salida.txt
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import calcular_validacion as CV
import numpy as np
import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent
N = json.loads((AQUI / "g01_informe.json").read_text(encoding="utf-8"))["marcos"]["C"]
# supuestos: probabilidad de que la persona diga «sí»; para los unos del instrumento es el VPP, para los ceros la omisión
SUP = {"C_1_doble": 0.97, "C_1_adjudicado": 0.80, "C_1_wayback": 0.90,
       "C_0_cuerpo": 0.001, "C_0_doble": 0.01, "C_0_adjudicado": 0.10, "C_0_wayback": 0.02}
# reparto del diseño (fracción del total): el usado en g01 (60 unos, 90 ceros) y uno con más ceros sin nombre
REPARTOS = {"g01 (40 % unos)": {"C_1_doble": 40, "C_1_adjudicado": 10, "C_1_wayback": 10, "C_0_cuerpo": 40, "C_0_doble": 30,
                                 "C_0_adjudicado": 10, "C_0_wayback": 10},
            "más ceros sin nombre": {"C_1_doble": 30, "C_1_adjudicado": 8, "C_1_wayback": 7, "C_0_cuerpo": 65, "C_0_doble": 25,
                                     "C_0_adjudicado": 8, "C_0_wayback": 7}}
rng = np.random.default_rng(1)


def simular(n_tot, rep, reps=400, draws=3000):
    tot = sum(rep.values())
    n = {k: max(3, round(v * n_tot / tot)) for k, v in rep.items()}
    w = {"se": [], "sp": [], "vpp": [], "se_lo": []}
    for _ in range(reps):
        TP = FP = FN = TN = 0
        for k, nk in n.items():
            x = rng.binomial(nk, SUP[k])
            p = CV.jeffreys(x, nk, rng, draws)
            if k.startswith("C_1"):
                TP = TP + N[k] * p; FP = FP + N[k] * (1 - p)
            else:
                FN = FN + N[k] * p; TN = TN + N[k] * (1 - p)
        for nom, v in (("se", TP / (TP + FN)), ("sp", TN / (TN + FP)), ("vpp", TP / (TP + FP))):
            lo, hi = np.percentile(v, [2.5, 97.5])
            w[nom].append(hi - lo)
            if nom == "se":
                w["se_lo"].append(lo)
    return n, {k: float(np.median(v)) for k, v in w.items()}


filas = []
TPv = sum(N[k] * SUP[k] for k in N if k.startswith("C_1")); FNv = sum(N[k] * SUP[k] for k in N if k.startswith("C_0"))
FPv = sum(N[k] * (1 - SUP[k]) for k in N if k.startswith("C_1")); TNv = sum(N[k] * (1 - SUP[k]) for k in N if k.startswith("C_0"))
verdad = {"se": TPv / (TPv + FNv), "sp": TNv / (TNv + FPv), "vpp": TPv / (TPv + FPv)}
for nom, rep in REPARTOS.items():
    for n_tot in (100, 150, 200):
        n, w = simular(n_tot, rep)
        filas.append({"reparto": nom, "pares": n_tot, "ancho_sensibilidad": w["se"], "limite_inferior_sensibilidad": w["se_lo"],
                      "ancho_especificidad": w["sp"], "ancho_vpp": w["vpp"], "ceros_sin_nombre": n["C_0_cuerpo"]})
T = pd.DataFrame(filas)
T.to_csv(AQUI / "tamanos.csv", index=False, encoding="utf-8")
txt = (f"Supuestos (no medidos): {SUP}\nVerdad implícita: {verdad}\n\n" + T.round(3).to_string(index=False))
(AQUI / "g02_salida.txt").write_text(txt, encoding="utf-8")
print(txt)
