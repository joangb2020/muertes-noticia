# n06_infobae_2025.py: Infobae 2025 completo, despues de rellenar el hueco del 15-ago al 28-dic-2025 (n01c_infobae_2025.py).
#  1. Mapa de Infobae para todo el periodo de 2025 (29-dic-2024 a 21-ene-2026), en crudos/mapas/2025/infobae.csv e
#     infobae_dias.csv (formato que leen instrumento.py y emparejador.py), uniendo en orden de dia:
#       piloto (pruebas_v6/noticia/ronda2/datos/sitemaps/infobae*.csv: 29-dic-2024 a 14-ago-2025, solo lectura),
#       hueco (crudos/mapas/2025/infobae_hueco*.csv: 15-ago a 28-dic-2025),
#       mapa de 2026 de esta fase (crudos/mapas/2026/infobae*.csv: 29-dic-2025 a 21-ene-2026).
#  2. Cobertura por dia (reglas de a03) en intermedios/medios_nacionales/cobertura_2025_infobae.csv.
#  3. Emparejamiento provisional (reglas v9) de las victimas de 2025 de la lista comun con ese mapa:
#     celdas_2025_infobae_provisional.csv y evidencia_urls_2025_infobae_provisional.csv; y candidatas extra (viol_ampliada y
#     grafias, como n03) en candidatas_extra_2025_infobae.csv. Compara con las celdas de Infobae de la v9 (celdas_2025_v2.csv).
#  4. (solo con --cuerpos) Cuerpos de las URL candidatas (positivos, inciertas y extra) que no estaban en la evidencia de Infobae 2025 de la v9:
#     tarea nac_cuerpos2025infobae_infobae; filas en cuerpos_partes/2025infobae_infobae.csv y cuerpos_2025_infobae.csv.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_nac import MAPAS, INTER, PERIODOS, PIL, RAIZ
import instrumento as ins
import n02_emparejar as w

ini, fin = PERIODOS[2025]
C = ["url", "fecha", "titulo"]
piloto = pd.read_csv(PIL / "datos" / "sitemaps" / "infobae.csv")
dpil = pd.read_csv(PIL / "datos" / "sitemaps" / "infobae_dias.csv", names=["dia", "code", "n"], dtype=str)
hueco = pd.read_csv(MAPAS / "2025" / "infobae_hueco.csv")
dhue = pd.read_csv(MAPAS / "2025" / "infobae_hueco_dias.csv", names=["dia", "code", "n"], dtype=str)
m26 = pd.read_csv(MAPAS / "2026" / "infobae.csv")
d26 = pd.read_csv(MAPAS / "2026" / "infobae_dias.csv", names=["dia", "code", "n"], dtype=str)
m26 = m26[m26.pieza <= str(fin)]; d26 = d26[d26.dia <= str(fin)]
# el piloto agrego del 29 al 31-dic-2024 al final de su archivo: cada fila recibe el dia pedido (repeticion por n) y todo
# se ordena por dia, de modo que las filas sigan el orden de infobae_dias.csv (lo exige la fecha corregida de emparejador.py)
import numpy as np
assert pd.to_numeric(dpil.n).sum() == len(piloto)
piloto["pieza"] = np.repeat(dpil.dia.values, pd.to_numeric(dpil.n).values); piloto["fuente_fecha"] = "piloto"
mapa = pd.concat([piloto, hueco, m26], ignore_index=True).sort_values("pieza", kind="stable").reset_index(drop=True)
dias = pd.concat([dpil, dhue, d26], ignore_index=True).sort_values("dia", kind="stable").reset_index(drop=True)
assert dias.dia.is_monotonic_increasing and not dias.dia.duplicated().any(), "dias fuera de orden o repetidos"
assert pd.to_numeric(dias.n).sum() == len(mapa), "las filas del mapa no suman los n por dia"
(MAPAS / "2025").mkdir(exist_ok=True)
mapa.to_csv(MAPAS / "2025" / "infobae.csv", index=False)
dias.to_csv(MAPAS / "2025" / "infobae_dias.csv", index=False, header=False)
print("mapa Infobae 2025:", len(mapa), "filas;", len(dias), "dias (piloto", len(dpil), "+ hueco", len(dhue), "+ 2026", len(d26), ")", flush=True)

# cobertura
DIAS = pd.date_range(str(ini), str(fin))
dd = dias.assign(code=dias.code, n=pd.to_numeric(dias.n))
ok, huecov, cnt, fila = ins.cobertura_medio("infobae", mapa[C], dd, DIAS)
s = dd.drop_duplicates("dia", keep="last").assign(dia=lambda x: pd.to_datetime(x.dia)).set_index("dia")
cob = pd.DataFrame({"medio": "infobae", "dia": [str(x.date()) for x in DIAS], "url_mapa": cnt.values,
                    "http_mapa_diario": [str(s.loc[x, "code"]) if x in s.index else "" for x in DIAS],
                    "url_mapa_diario": [int(s.loc[x, "n"]) if x in s.index else "" for x in DIAS],
                    "hueco_volumen": huecov.astype(int).values, "cubierto": ok.astype(int).values,
                    "origen": ["piloto" if x <= pd.Timestamp("2025-08-14") else ("hueco" if x <= pd.Timestamp("2025-12-28") else "mapa 2026") for x in DIAS]})
cob.to_csv(INTER / "cobertura_2025_infobae.csv", index=False)
print("cobertura:", fila, flush=True)

# emparejamiento provisional (reglas v9) de las victimas de 2025
cp = ins.preparar_casos(w.casos_nuevos(2025))
cel, ev, _ = ins.emparejar(cp, {"infobae": mapa[C]}, {"infobae": dd}, ini, fin, medios={"infobae": "nacional"})
tres = ins.estados(cel, cp.set_index("id_caso").fecha, {"infobae": ok})
tres.to_csv(INTER / "celdas_2025_infobae_provisional.csv", index=False)
ev.to_csv(INTER / "evidencia_urls_2025_infobae_provisional.csv", index=False)
v9 = pd.read_csv(PIL / "resultados" / "celdas_2025_v2.csv"); v9 = v9[v9.medio == "infobae"]
print("celdas 2025 Infobae:", len(tres), tres.estado.value_counts().to_dict(), flush=True)
cmp = tres.merge(v9[["id_caso", "y", "incierta"]], on="id_caso", how="left", suffixes=("", "_v9"))
print("frente a la v9 (y): igual", int((cmp.y == cmp.y_v9).sum()), "| 0 a 1", int(((cmp.y_v9 == 0) & (cmp.y == 1)).sum()),
      "| 1 a 0", int(((cmp.y_v9 == 1) & (cmp.y == 0)).sum()), "| sin par en la v9", int(cmp.y_v9.isna().sum()), flush=True)

# candidatas extra (mismas variantes que n03)
REF = RAIZ / "00_revision" / "construccion" / "instrumento" / "scripts"
sys.path.insert(0, str(REF))
import comun_ins, emparejador   # noqa: E402
comun_ins.SM[2025.5] = MAPAS / "2025"; comun_ins.RANGO[2025.5] = (str(ini), str(fin))
_, e1 = emparejador.emparejar(2025.5, casos=cp, medios=["infobae"], viol_ampliada=True)
extra = e1[~e1.url.isin(set(ev.url))].assign(origen="viol_ampliada")
extra.to_csv(INTER / "candidatas_extra_2025_infobae.csv", index=False)
print("extra viol_ampliada URL:", extra.url.nunique(), flush=True)

# cuerpos de las candidatas nuevas
from n04_cuerpos import bajar, leidas_v9, unir   # noqa: E402
ev9 = pd.read_csv(PIL / "resultados" / "evidencia_urls_2025_v2.csv"); viejas = set(ev9[ev9.medio == "infobae"].url)
e = ev.merge(tres[["id_caso", "medio", "y", "incierta", "estado"]], on=["id_caso", "medio"])
e["prioridad"] = e.apply(lambda r: 1 if r.y == 1 else (2 if r.estado == "lectura ambigua" else 3), axis=1)
plan = pd.concat([e, extra.assign(prioridad=4)])
plan = plan[~plan.url.isin(viejas)]
print("URL nuevas candidatas (reglas v9):", plan.url.nunique(), flush=True)
# desde el 27-nov (03:40) los cuerpos de 2024 y 2025 los baja el frente de corpus con las candidatas del v10: solo con --cuerpos
if len(plan) and "--cuerpos" in sys.argv:
    bajar("2025infobae", plan, leidas_v9(), INTER / "cuerpos_2025_infobae.csv", ["infobae"])
    unir(["2025infobae"], INTER / "cuerpos_2025_infobae.csv")
