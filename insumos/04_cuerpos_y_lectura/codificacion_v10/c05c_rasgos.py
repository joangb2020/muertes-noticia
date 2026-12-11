# c05c_rasgos.py: validacion de los campos de encuadre de B contra la muestra ciega del revisor de la construccion
# (00_revision\construccion\lectura_codificacion\salidas\lc08_etiquetas_revisor.csv: 30 notas, 15 por anio, todos los medios;
# definiciones por atribucion, no por mencion). El revisor es otro modelo de lenguaje: esto mide acuerdo entre codificadores
# automaticos, no validez. Unidad: nota (union de los pares de la nota con codigo B 1 o M).
# Pares: cada nota de la muestra con sus victimas de pruebas_v9\A\entrega\data\nota_victima.csv.
# Salidas: codificacion_v10\calibracion\rasgos_pares.csv (para B), rasgos_B_<version>.csv y rasgos_comparacion_<version>.csv.
# Uso: python -I c05c_rasgos.py <version> [--texto v9]
import sys, json
sys.path.insert(0, __import__("pathlib").Path(__file__).resolve().parent.as_posix())
import pandas as pd
from cv_comun import COD, REV, V9, v9_cache, id_nota
import c04_codificador_B as c04

ver = sys.argv[1]
if "--texto" in sys.argv and sys.argv[sys.argv.index("--texto") + 1] == "v9":
    c04.PREFERIR_V9 = True
CAL = COD / "calibracion"; CAL.mkdir(exist_ok=True)
url_md5 = {f: x["url"] for _, f, x in v9_cache()}
M = pd.read_csv(REV / "lc01c_mapa_alineado.csv", dtype=str)
nota_url = {(r.anio, r.nota): url_md5.get(r.url_md5) for r in M.itertuples()}
Et = pd.read_csv(REV / "lc08_etiquetas_revisor.csv", dtype=str)
NV = pd.read_csv(V9 / "entrega" / "data" / "nota_victima.csv", dtype=str)
P = NV.merge(Et[["anio", "nota"]], on=["anio", "nota"])
P["id_nota"] = [id_nota(nota_url[(a, n)]) for a, n in zip(P.anio, P.nota)]
P = P.rename(columns={"id": "id_victima"})[["anio", "nota", "id_nota", "id_victima", "medio"]].drop_duplicates(["id_nota", "id_victima"])
P.to_csv(CAL / "rasgos_pares.csv", index=False)
sufijo = "_v9texto" if c04.PREFERIR_V9 else ""
B = c04.correr(P, CAL / f"rasgos_B_{ver}{sufijo}.csv", version=ver)
B = B.merge(P[["id_nota", "id_victima", "anio", "nota"]], on=["id_nota", "id_victima"])
B = B[B.codigo_B.isin(["1", "M"])]
vz = lambda s: set(x.split(":")[0] for x in str(s).split(";") if x)
por_nota = B.groupby(["anio", "nota"]).agg(resp=("B_responsable", lambda s: set(s)), voces=("B_voces", lambda s: set().union(*[vz(x) for x in s])),
                                           estigma=("B_estigma", lambda s: any(str(x) == "True" for x in s))).reset_index()
X = Et.merge(por_nota, on=["anio", "nota"], how="left")
X["con_B"] = X.resp.notna()
mapa = {"resp_disidencias": ("resp", "disidencias_farc"), "resp_eln": ("resp", "eln"), "resp_clan": ("resp", "clan_del_golfo"),
        "resp_otro": ("resp", "otro_grupo_armado"), "armados_desc": ("resp", "desconocidos"),
        "voz_indepaz": ("voces", "indepaz"), "voz_defensoria": ("voces", "defensoria"), "voz_fiscalia": ("voces", "fiscalia"),
        "voz_fuerza": ("voces", "fuerza_publica"), "voz_autoridad": ("voces", "autoridad_local"), "voz_onu": ("voces", "onu_mision"),
        "voz_comunes": ("voces", "comunes_jep"), "voz_org": ("voces", "organizacion_social"), "voz_familia": ("voces", "familia_comunidad"),
        "duda": ("estigma", True)}
viejo = pd.read_csv(REV / "lc08_comparacion.csv").set_index("rasgo_revisor")
filas = []
Y = X[X.con_B & (X.nota_de_la_victima == "1")]
for k, (campo, val) in mapa.items():
    r = Y[k].astype(int) == 1
    b = Y[campo].map(lambda s: (val in s) if isinstance(s, set) else bool(s) == val)
    vp, fp, fn, vn = int((r & b).sum()), int((~r & b).sum()), int((r & ~b).sum()), int((~r & ~b).sum())
    filas.append({"rasgo": k, "n": len(Y), "vp": vp, "fp": fp, "fn": fn, "vn": vn,
                  "precision_B": round(vp / (vp + fp), 2) if vp + fp else None, "exhaustividad_B": round(vp / (vp + fn), 2) if vp + fn else None,
                  "precision_regex_v9": viejo.loc[k, "precision"] if k in viejo.index else None,
                  "exhaustividad_regex_v9": viejo.loc[k, "exhaustividad"] if k in viejo.index else None})
C = pd.DataFrame(filas)
C.to_csv(CAL / f"rasgos_comparacion_{ver}{sufijo}.csv", index=False)
print("notas de la muestra", len(X), "con encuadre de B", int(X.con_B.sum()), "notas de la victima segun el revisor y con B", len(Y))
print(C.to_string(index=False))
