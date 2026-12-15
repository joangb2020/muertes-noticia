# p01_sintetico.py: respuestas SINTÉTICAS (inventadas) para probar calcular_validacion.py. No son lecturas de nadie.
# Genera dos CSV con el formato de la aplicación (lector «SINTETICO_1» y «SINTETICO_2», este solo en la submuestra s2),
# con una verdad conocida por estrato, y comprueba que el cálculo recupera la sensibilidad y la especificidad implícitas.
# Salidas solo en pruebas\: lecturas_exportadas_SINTETICO\*.csv y resultados_SINTETICO\.
import sys, json, pathlib, subprocess
import numpy as np
import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent
CARPETA = AQUI.parent
rng = np.random.default_rng(7)
clave = pd.read_csv(CARPETA / "clave_casos_LOCAL.csv", dtype=str, keep_default_na=False)
inf = json.loads((CARPETA / "g01_informe.json").read_text(encoding="utf-8"))
lote = clave.lote.iloc[0]
# verdad sintética: probabilidad de «sí» por estrato
P_SI = {"A_un_medio": 0.90, "A_fragil_varios": 0.6, "B64_B_alfa": 0.25, "B64_B_beta": 0.05, "B64_B_f3": 0.08, "B64_B_g0": 0.15,
        "Bresto_B_alfa": 0.25, "Bresto_B_beta": 0.05, "Bresto_B_f3": 0.08, "Bresto_B_g0": 0.15,
        "C_1_doble": 0.95, "C_1_adjudicado": 0.75, "C_1_wayback": 0.85,
        "C_0_cuerpo": 0.002, "C_0_doble": 0.02, "C_0_adjudicado": 0.10, "C_0_wayback": 0.03}
caso = clave[clave.repetido_de == ""].drop_duplicates("id_caso")
# un par puede estar en varios marcos: su verdad se toma del primer estrato
verdad = {}
for r in caso.itertuples():
    p = P_SI[r.estrato]
    u = rng.random()
    verdad[r.id_caso] = "si" if u < p else ("nose" if u > 0.985 else ("mencion" if rng.random() < 0.1 else "no"))
def ruido(v, q):
    return v if rng.random() > q else rng.choice(["si", "mencion", "no", "nose"])
filas1, filas2 = [], []
todos = clave.drop_duplicates("id_caso")
for r in todos.itertuples():
    base = verdad[r.repetido_de] if r.repetido_de else verdad[r.id_caso]
    v1 = ruido(base, 0.04)
    seg = int(rng.gamma(4, 15))
    fila = {"lote": lote, "lector": "SINTETICO_1", "tipo": "par", "id_caso": r.id_caso, "tanda": r.tanda, "orden": r.orden, "s2": r.s2,
            "respuesta": v1, "duda": int(rng.random() < .05), "comentario": "", "segundos": seg, "visitas": 1, "primera": "", "ultima": "",
            "medio": r.medio, "url_hallada": ""}
    filas1.append(fila)
    if r.s2 == "1":
        filas2.append({**fila, "lector": "SINTETICO_2", "respuesta": ruido(base, 0.10), "segundos": int(rng.gamma(4, 15))})
dv = pd.read_csv(CARPETA / "victimas_tanda_D_LOCAL.csv", dtype=str)
medios = sorted(clave.medio.unique())
for j, r in enumerate(dv.itertuples()):
    hall = rng.random() < 0.2
    for k, m in enumerate(medios):
        res = "encontre" if (hall and k == 0) else "no_encontre"
        filas1.append({"lote": lote, "lector": "SINTETICO_1", "tipo": "busqueda", "id_caso": r.id_caso, "tanda": "D", "orden": "", "s2": 0,
                       "respuesta": res, "duda": 0, "comentario": "", "segundos": "", "visitas": "", "primera": "", "ultima": "",
                       "medio": m, "url_hallada": "https://ejemplo.invalid/sintetico" if res == "encontre" else ""})
d = AQUI / "lecturas_exportadas_SINTETICO"; d.mkdir(exist_ok=True)
pd.DataFrame(filas1).to_csv(d / "lecturas_SINTETICO_1.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(filas2).to_csv(d / "lecturas_SINTETICO_2.csv", index=False, encoding="utf-8-sig")

# Se y Sp implícitas en la verdad sintética (esperadas, sin ruido de lectura)
N = {k: v for k, v in inf["marcos"]["C"].items()}
TP = sum(N[k] * P_SI[k] for k in N if k.startswith("C_1")); FP = sum(N[k] * (1 - P_SI[k]) for k in N if k.startswith("C_1"))
FN = sum(N[k] * P_SI[k] for k in N if k.startswith("C_0")); TN = sum(N[k] * (1 - P_SI[k]) for k in N if k.startswith("C_0"))
esperado = {"sensibilidad": TP / (TP + FN), "especificidad": TN / (TN + FP), "vpp": TP / (TP + FP)}
print("ESPERADO (sintético, sin ruido de lectura):", json.dumps(esperado))
py = sys.executable
r = subprocess.run([py, "-I", "-X", "utf8", str(CARPETA / "calcular_validacion.py"), "--csv", str(d / "lecturas_SINTETICO_1.csv"),
                    str(d / "lecturas_SINTETICO_2.csv"), "--principal", "SINTETICO_1", "--salida", str(AQUI / "resultados_SINTETICO")],
                   capture_output=True, text=True, encoding="utf-8")
print(r.stdout[-6000:], r.stderr[-3000:])
(AQUI / "resultados_SINTETICO" / "esperado.json").write_text(json.dumps(esperado, indent=1), encoding="utf-8")
