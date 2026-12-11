# c07c_perdidas.py: los pares que la v9 dio por nota (codigo 1) y que ya no son candidatos en el instrumento v10
# (intermedios\instrumento_v10\perdidas_con_1_<anio>.csv, por md5 de la URL). Prioridad pedida en el protocolo: si son
# notas de la victima, la v10 pierde sensibilidad; si no, eran falsos positivos (via municipio del codificador A de la v9).
# Arma la lista de pares (id_nota, id_victima) y les aplica A; B y la adjudicacion se corren con el resto de la produccion.
# Salida: codificacion_v10\perdidas_pares.csv (sin texto ni nombres).
import sys, hashlib
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import INST, COD, v9_cache, id_nota, url_canonica, medio_de, cargar_victimas
from c03_codificador_A import codificar_A, Otras
import c04_codificador_B as c04

# el instrumento guarda md5 de su URL canonica (host y ruta); se busca entre las URL leidas en la v9 y en sus ausencias
urls = [x["url"] for _, _, x in v9_cache()]
from cv_comun import V9, EXT
for d, a in ((V9 / "resultados", 2025), (EXT / "resultados", 2024)):
    urls += pd.read_csv(d / f"negativas_codigo_{a}.csv", dtype=str).url.dropna().tolist()
url_de = {hashlib.md5(url_canonica(u).encode()).hexdigest(): u for u in urls}
filas = []
for anio in ("2024", "2025"):
    f = INST / f"perdidas_con_1_{anio}.csv"
    for r in pd.read_csv(f, dtype=str).itertuples():
        u = url_de.get(r.url_md5.replace(".json", ""))
        filas.append({"anio": anio, "id_victima": r.id_caso, "fuente_v9": r.fuente, "url_md5": r.url_md5,
                      "id_nota": id_nota(u) if u else "", "url_canonica": url_canonica(u) if u else "", "medio": medio_de(u) if u else ""})
P = pd.DataFrame(filas)
V = cargar_victimas(); O = Otras(V)
A = []
for r in P.itertuples():
    nota = c04.texto_nota(r.id_nota) if r.id_nota else None
    A.append(codificar_A(nota, V.loc[r.id_victima], O) if nota is not None else {"codigo_A": ""})
P = pd.concat([P, pd.DataFrame(A)], axis=1)
P["unica_nota_v9"] = P.id_victima.isin(["F2025_030", "L2025_008", "L2024_077", "L2024_100", "L2024_019", "L2024_024"]).astype(int)
P.to_csv(COD / "perdidas_pares.csv", index=False)
print(len(P), "sin URL en la cache v9:", int((P.id_nota == "").sum()), P.codigo_A.value_counts().to_dict())
print(P.groupby("unica_nota_v9").codigo_A.value_counts().to_dict())
