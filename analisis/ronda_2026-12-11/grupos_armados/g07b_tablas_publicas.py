# g07b: tablas publicas de la codificacion de atribucion, rehechas con un enmascarado coherente.
# Se corre despues de g05 y de g07 (preparar y unir) y sobrescribe sus salidas publicas:
#   - los grupos con menos de 20 menciones se unen en "otros grupos";
#   - "contexto" y "descarta" van juntos ("no atribuye"), porque "descarta" tiene menos de cinco pares;
#   - en los JSON, todo conteo de 1 a 4 va como "<5" y no se publican totales que lo dejen despejar.
# Tambien da la proporcion que atribuye por grupo segun cada lector (A, B y final), con intervalos por remuestreo de
# hechos para las diferencias entre grupos.
import os, json
import numpy as np
import pandas as pd

AQUI = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(AQUI, "tablas")
MIN = 5
U = pd.read_csv(os.path.join(AQUI, "LOCAL", "atribucion_final_LOCAL.csv"))
GR = ["ELN", "Clan del Golfo", "EMC", "Segunda Marquetalia y CNEB"]
U["grupo_pub"] = np.where(U.grupo_armado.isin(GR), U.grupo_armado, "Otros grupos (siete con menos de 20 menciones)")


def c(v):
    return "<5" if 0 < int(v) < MIN else int(v)


filas = []
for g, d in U.groupby("grupo_pub", sort=False):
    f = dict(grupo=g, menciones=len(d), notas=d.id_nota.nunique())
    for lector, col in [("reglas", "codigo_A"), ("modelo_local", "codigo_B"), ("final", "codigo_final")]:
        a = int((d[col] == "atribuye").sum())
        f[f"atribuye_{lector}"] = a; f[f"no_atribuye_{lector}"] = len(d) - a
        f[f"pct_atribuye_{lector}"] = round(100 * a / len(d), 1)
    filas.append(f)
T = pd.DataFrame(filas)
for lector in ["reglas", "modelo_local", "final"]:
    a, n = T[f"atribuye_{lector}"], T[f"no_atribuye_{lector}"]
    chico = ((a > 0) & (a < MIN)) | ((n > 0) & (n < MIN))
    T.loc[chico, f"pct_atribuye_{lector}"] = np.nan
    # si una de las dos es de 1 a 4, las dos van como "<5" (si no, se despeja con las menciones)
    T[f"atribuye_{lector}"] = a.map(c).astype(object); T[f"no_atribuye_{lector}"] = n.map(c).astype(object)
    T.loc[chico, [f"atribuye_{lector}", f"no_atribuye_{lector}"]] = "<5"
print(T.to_string())
T.to_csv(os.path.join(TAB, "g07_codigo_final_por_grupo.csv"), index=False)
for f in ["g05_unidades_resumen.csv"]:
    T[["grupo", "menciones", "notas", "atribuye_reglas", "no_atribuye_reglas"]].to_csv(os.path.join(TAB, f), index=False)

# diferencias entre grupos por remuestreo de hechos, para cada lector
U["hecho1"] = U.hechos_pos.astype(str).str.split(";").str[0]
h = pd.factorize(U.hecho1)[0]; H = h.max() + 1
rng = np.random.default_rng(20261211)
W = rng.multinomial(H, np.ones(H) / H, size=5000)
dif = {}
for lector, col in [("reglas", "codigo_A"), ("modelo_local", "codigo_B"), ("final", "codigo_final")]:
    prop = {}
    for g in ["EMC", "Clan del Golfo", "ELN"]:
        m = (U.grupo_armado == g).values
        num = np.bincount(h[m], weights=(U[col].values[m] == "atribuye").astype(float), minlength=H)
        den = np.bincount(h[m], minlength=H).astype(float)
        prop[g] = (W @ num) / np.maximum(W @ den, 1e-9)
    for a, b in [("EMC", "ELN"), ("EMC", "Clan del Golfo"), ("Clan del Golfo", "ELN")]:
        x = 100 * (prop[a] - prop[b])
        dif[f"{lector}: {a} menos {b}"] = [round(float(np.quantile(x, .025)), 1), round(float(np.quantile(x, .975)), 1)]
print(dif)

# JSON publicos
ac = json.load(open(os.path.join(TAB, "g07_acuerdo.json"), encoding="utf-8"))
ac["tabla_A_por_B"] = {a: {b: c(v) for b, v in fila.items()} for a, fila in ac["tabla_A_por_B"].items()}
ac["A_por_codigo"] = {k: c(v) for k, v in ac["A_por_codigo"].items()}
ac["B_por_codigo"] = {k: c(v) for k, v in ac["B_por_codigo"].items()}
ac["nota"] = "descarta casi no aparece (A lo usa en menos de cinco pares, B nunca): el kappa de tres codigos es en la practica el binario"
json.dump(ac, open(os.path.join(TAB, "g07_acuerdo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
fi = json.load(open(os.path.join(TAB, "g07_final.json"), encoding="utf-8"))
q = fi.pop("quien_atribuye_segun_B")
tot = sum(q.values())
pub = dict(desacuerdos=fi["desacuerdos"], adjudicador_eligio_modelo_local=fi["final_igual_B"],
           adjudicador_eligio_reglas=fi["final_igual_A"], adjudicador_eligio_un_tercer_codigo=c(fi["final_otro"]),
           final_atribuye=fi["final_por_codigo"]["atribuye"],
           final_no_atribuye=fi["final_por_codigo"]["contexto"] + fi["final_por_codigo"].get("descarta", 0),
           victimas_con_mencion=fi["victimas_con_mencion"], victimas_con_atribucion=fi["victimas_con_atribucion"],
           notas_con_atribucion=fi["notas_con_atribucion"],
           quien_atribuye_solo_modelo_local_pct={k: round(100 * v / tot) for k, v in q.items() if v >= MIN},
           quien_atribuye_nota="lo codifico solo el modelo local; porcentajes sobre los pares en que el modelo local y el codigo final dicen atribuye; categorias con menos de cinco pares omitidas",
           diferencias_por_grupo_ic95_puntos=dif,
           nota="kappa de cada lector frente al codigo final omitido: esta inflado por construccion")
json.dump(pub, open(os.path.join(TAB, "g07_final.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
fi["quien_atribuye_segun_B"] = q
json.dump(fi, open(os.path.join(AQUI, "LOCAL", "g07_final_completo_LOCAL.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
pm = pd.read_csv(os.path.join(TAB, "g07_codigo_final_por_medio.csv"))
print(pm.to_string())
