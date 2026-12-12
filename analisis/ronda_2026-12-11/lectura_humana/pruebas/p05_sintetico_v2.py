# p05_sintetico_v2.py: respuestas SINTÉTICAS (inventadas) para probar calcular_validacion_v2.py. No son lecturas de nadie.
# Como p01, con el formato de la aplicación v2 y una búsqueda independiente con estados conocidos:
#   D01 nota en la ventana; D02 nota solo después de t+21; D03 no evaluable; D04 nota en la ventana y además una nota «sí» en
#   lo descartado de la tanda 2 (debe contarse una sola vez); el resto no hallada.
# Comprueba la unión por víctima, la clasificación y el intervalo de población finita. Salidas solo en pruebas\.
import sys, json, pathlib, subprocess
import numpy as np
import pandas as pd

AQUI = pathlib.Path(__file__).resolve().parent
F10 = AQUI.parent
rng = np.random.default_rng(7)
clave = pd.read_csv(F10 / "clave_casos_LOCAL.csv", dtype=str, keep_default_na=False)
lote = clave.lote.iloc[0]
dv = pd.read_csv(F10 / "victimas_tanda_D_LOCAL.csv", dtype=str)
vD = dict(zip(dv.id_caso, dv.id_victima))
P_SI = {"A_un_medio": 0.90, "A_fragil_varios": 0.6, "B64_B_alfa": 0.25, "B64_B_beta": 0.05, "B64_B_f3": 0.08, "B64_B_g0": 0.15,
        "Bresto_B_alfa": 0.25, "Bresto_B_beta": 0.05, "Bresto_B_f3": 0.08, "Bresto_B_g0": 0.15,
        "C_1_doble": 0.95, "C_1_adjudicado": 0.75, "C_1_wayback": 0.85,
        "C_0_cuerpo": 0.002, "C_0_doble": 0.02, "C_0_adjudicado": 0.10, "C_0_wayback": 0.03}
# D04 debe tener pares en la primera parte de la tanda 2: se elige la primera víctima de la búsqueda que los tenga
b64 = clave[(clave.marco == "B") & (clave.en_64 == "1") & (clave.repetido_de == "")]
con_b = [c for c in dv.id_caso if vD[c] in set(b64.id_victima)]
d_union = con_b[0]
otros = [c for c in dv.id_caso if c != d_union]
plan = {otros[0]: "ventana", otros[1]: "despues", otros[2]: "no_evaluable", d_union: "ventana"}
v_union = vD[d_union]
caso = clave[clave.repetido_de == ""].drop_duplicates("id_caso")
verdad = {}
for r in caso.itertuples():
    u = rng.random()
    verdad[r.id_caso] = "si" if u < P_SI[r.estrato] else ("nose" if u > 0.985 else ("mencion" if rng.random() < 0.1 else "no"))
# en los pares de la primera parte de la tanda 2: solo la víctima de la unión tiene «sí» (las demás de la búsqueda, «no»)
for r in b64.itertuples():
    if r.id_victima in set(vD.values()):
        verdad[r.id_caso] = "si" if r.id_victima == v_union else "no"
filas = []
victD = set(vD.values())
for r in clave.drop_duplicates("id_caso").itertuples():
    v = verdad[r.repetido_de] if r.repetido_de else verdad[r.id_caso]
    filas.append({"lote": lote, "version_app": 2, "lector": "SINTETICO_V2", "tipo": "par", "id_caso": r.id_caso, "tanda": r.tanda,
                  "orden": r.orden, "s2": r.s2, "respuesta": v, "duda": 0, "comentario": "", "segundos": int(rng.gamma(4, 15)),
                  "visitas": 1, "primera": "", "ultima": "", "medio": r.medio, "url_hallada": "", "fecha_hallada": "",
                  "dias_desde_hecho": "", "clase_ventana": "", "busqueda_completa_antes": 1 if r.id_victima in victD else "",
                  "fin_busqueda": ""})
medios = sorted(clave.medio.unique())
for c in dv.id_caso:
    p = plan.get(c, "nada")
    for k, m in enumerate(medios):
        res, dias, cl = "no_encontre", "", ""
        if k == 0 and p in ("ventana", "despues"):
            res, dias, cl = "encontre", (5 if p == "ventana" else 30), ("ventana" if p == "ventana" else "posterior")
        if p == "no_evaluable" and k < 3:
            res = "no_evaluable"
        filas.append({"lote": lote, "version_app": 2, "lector": "SINTETICO_V2", "tipo": "busqueda", "id_caso": c, "tanda": "D",
                      "orden": "", "s2": 0, "respuesta": res, "duda": 0, "comentario": "", "segundos": "", "visitas": "",
                      "primera": "", "ultima": "", "medio": m, "url_hallada": "https://ejemplo.invalid/s" if res == "encontre" else "",
                      "fecha_hallada": "", "dias_desde_hecho": dias, "clase_ventana": cl, "busqueda_completa_antes": "",
                      "fin_busqueda": ""})
d = AQUI / "lecturas_exportadas_SINTETICO_v2"; d.mkdir(exist_ok=True)
f = d / "lecturas_v2_SINTETICO_V2.csv"
pd.DataFrame(filas).to_csv(f, index=False, encoding="utf-8-sig")
sal = AQUI / "resultados_SINTETICO_v2"
r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(F10 / "calcular_validacion_v2.py"), "--csv", str(f),
                    "--principal", "SINTETICO_V2", "--salida", str(sal)], capture_output=True, text=True, encoding="utf-8")
print(r.stdout[-2500:], r.stderr[-3000:])
o = json.loads((sal / "validacion.json").read_text(encoding="utf-8"))
c, D = o["cifra"], o["D"]
chk = {"busqueda: 2 en ventana": D["con_nota_en_ventana"] == 2, "busqueda: 1 solo después": D["con_nota_solo_despues"] == 1,
       "busqueda: 1 no evaluable": D["no_evaluables"] == 1, "busqueda: 14 evaluables": D["evaluables"] == 14,
       "union: la víctima doble cuenta una vez": c["salen_union"] == c["salen_por_B"] + c["salen_por_busqueda"] - c["salen_por_las_dos"]
       and c["salen_por_las_dos"] >= 1,
       "cifra = 64 - union + entran": c["corregida"] == c["base"] - c["salen_union"] + c["entran_por_A"],
       "orden: 0 respondidos antes de la búsqueda": o["orden"]["respondidos_antes_de_la_busqueda"] == 0,
       "población finita: el intervalo contiene 64 x 2/14": D["ic_poblacion_finita_64"][0] <= 64 * 2 / 14 <= D["ic_poblacion_finita_64"][1]}
for k, v in chk.items():
    print(("BIEN  " if v else "FALLA ") + k)
print("intervalo de población finita (2 de 14, N = 64):", D["ic_poblacion_finita_64"])
(AQUI / "p05_salida.txt").write_text("\n".join(("BIEN  " if v else "FALLA ") + k for k, v in chk.items()) +
                                     f"\nintervalo de población finita: {D['ic_poblacion_finita_64']}\n", encoding="utf-8")
