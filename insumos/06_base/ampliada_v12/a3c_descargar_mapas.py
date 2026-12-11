# a3c_descargar_mapas.py: baja las candidatas de las celdas que cambian por un mapa diario recuperado (tarea 2), con la librería
# canónica y dentro del tope de 80 peticiones de las tareas ampliada_v12_* (mapas y notas juntos).
# Qué se baja (criterio de lectura del cierre: instrumento y extra, y ampliadas hasta la prioridad 3):
#   - las notas de los pares NUEVOS de la evidencia (mapas_evidencia_nueva.csv; las extra_saturada no son candidatas);
#   - las candidatas aún sin leer de las celdas que pasan a observadas (mapas_celdas_cambian.csv), para que puedan codificarse.
# Solo lo que no está en cache_web. Un proceso por sitio: correr solo cuando no haya otra descarga sobre el mismo sitio.
# Salidas: intermedios\ampliada_v12\mapas_lista_descarga.csv [LOCAL: trae URL] y descargas_mapas_<medio>.csv (sin URL).
# Uso: python -I a3c_descargar_mapas.py [--sin-red]
import sys, hashlib, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import av_comun as av
sys.path.insert(0, str(av.CV))
from cv_comun import id_nota

lee = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
EN = lee(av.AMPLIADA / "mapas_evidencia_nueva.csv")
CC = lee(av.AMPLIADA / "mapas_celdas_cambian.csv")
filas = []
for anio in sorted(set(EN.anio) | set(CC.anio)):
    E = lee(av.INST / f"evidencia_{anio}.csv")
    E["id_nota"] = E.url.map(id_nota)
    u = E.drop_duplicates("id_nota").set_index("id_nota").url
    en = EN[(EN.anio == anio) & (EN.tipo.isin(["instrumento", "extra"]) | ((EN.tipo == "ampliada") & (pd.to_numeric(EN.prioridad_ampliada, errors="coerce") <= 3)))]
    for r in en.itertuples():
        filas.append({"id_nota": r.id_nota, "id_victima": r.id_caso, "medio": r.medio, "anio": anio, "motivo": f"par nuevo ({r.tipo})", "url": u[r.id_nota]})
    B = lee(av.COD / f"pares_base_{anio}_ampliadas3.csv")
    cel = set(zip(CC[CC.anio == anio].id_caso, CC[CC.anio == anio].medio))
    b = B[pd.Series([(v, m) in cel for v, m in zip(B.id_victima, B.medio)], index=B.index) & ~B.leida.isin(["1", "1.0"])]
    b = b[(b.tipo != "ampliada") | (pd.to_numeric(b.prioridad_ampliada, errors="coerce") <= 3)]
    for r in b.itertuples():
        filas.append({"id_nota": r.id_nota, "id_victima": r.id_victima, "medio": r.medio, "anio": anio, "motivo": f"sin leer en celda que pasa a observada ({r.tipo})", "url": r.url})
L = pd.DataFrame(filas, columns=["id_nota", "id_victima", "medio", "anio", "motivo", "url"])


def en_cache(x):
    c = hashlib.sha1(x.encode("utf-8")).hexdigest()
    return (av.DATOS / "cache_web" / c[:2] / f"{c}.json.gz").exists()


L["en_cache"] = L.url.map(en_cache).astype(int)
L.to_csv(av.AMPLIADA / "mapas_lista_descarga.csv", index=False)
N = L[L.en_cache == 0].drop_duplicates("id_nota")
print("pares", len(L), "| por motivo", L.motivo.value_counts().to_dict(), "| notas distintas", L.id_nota.nunique(),
      "| por bajar", len(N), N.medio.value_counts().to_dict(), "| peticiones ya usadas de la tarea 2:", av.usadas_total(), "de", av.TOPE_TOTAL)
if "--sin-red" in sys.argv:
    sys.exit(0)
sys.path.insert(0, str(av.RAIZ / "herramientas"))
from prensa_web import Raspador, TopeAlcanzado
for medio, g in N.groupby("medio"):
    r = Raspador(raiz=av.DATOS, tarea=f"ampliada_v12_{medio}", tope=av.TOPE_TOTAL)
    out = []
    for x in g.itertuples():
        if av.usadas_total() + 1 > av.TOPE_TOTAL:
            print("tope total de 80: se para"); break
        try:
            d = r.bajar(x.url)
        except TopeAlcanzado:
            print("tope de la tarea"); break
        out.append({"id_nota": x.id_nota, "medio": medio, "http": d["http"], "desde_cache": int(bool(d.get("desde_cache"))),
                    "t": dt.datetime.now().isoformat(timespec="seconds")})
    pd.DataFrame(out).to_csv(av.AMPLIADA / f"descargas_mapas_{medio}.csv", index=False)
    print(medio, "pedidas", len(out), pd.Series([o["http"] for o in out]).value_counts().to_dict(), "| peticiones de la tarea 2:", av.usadas_total())
