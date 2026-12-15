# f06_bajar.py: baja los cuerpos de las coincidencias NUEVAS (f05: corpus de violencia de Media Cloud y mapas locales;
# f02b: el residuo de los catálogos anteriores) para las víctimas del núcleo que siguen sin nota en el marco ampliado
# integrado (f01, sin las que tienen nota en la capa regional de la base). Solo coincidencias ciertas (N, P o R), fuera
# de los once medios, no leídas antes; como mucho MAX_URL direcciones por víctima y medio (las más cercanas a la fecha),
# como e1. Red solo con herramientas/prensa_web.py, tarea marco_ampliado_2026-12-11b, tope de la tarea 600 (acumulado).
# Salida: f06_bajadas_LOCAL.csv (direcciones: no compartir). Imprime solo conteos.
import pathlib
import sys
from urllib.parse import urlsplit

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
CR = MN / "articulo_2026-12" / "fuentes_externas" / "cruce"
sys.path.insert(0, str(CR / "marco_ampliado_2026-12-11"))
import ma_comun as M                                   # noqa: E402
from prensa_web import Raspador, TopeAlcanzado         # noqa: E402

TAREA, TOPE, MAX_URL = "marco_ampliado_2026-12-11b", 600, 2
v = pd.read_csv(M.MN / "02_datos" / "base_v12_ampliada" / "victimas_v10.csv", dtype=str, keep_default_na=False)
V = pd.read_csv(AQUI / "f01_victimas_LOCAL.csv", dtype=str, keep_default_na=False).merge(v[["id_victima", "unos_reg"]], on="id_victima")
quedan = set(V[(V.escalon == "sigue sin nota") & (V.unos_reg == "0")].id_victima)
print("víctimas sin nota en el marco integrado (antes de esta lectura):", len(quedan))
T = pd.read_csv(AQUI / "tipo_medio.csv", dtype=str, keep_default_na=False).set_index("medio").tipo

P05 = pd.read_csv(AQUI / "f05_pares_LOCAL.csv", dtype=str, keep_default_na=False).rename(columns={"id_caso": "id_victima"})
P05 = P05[(P05.cierta == "1") & P05.id_victima.isin(quedan)].copy()
RES = pd.read_csv(AQUI / "f02b_lista_LOCAL.csv", dtype=str, keep_default_na=False)
RES = RES[RES.id_victima.isin(quedan)].assign(catalogo=RES.catalogo + " (residuo)")
X = pd.concat([P05[["id_victima", "anio", "medio", "catalogo", "url", "regla", "demora"]],
               RES[["id_victima", "anio", "medio", "catalogo", "url", "regla", "demora"]]], ignore_index=True)
X = X[X.medio.map(T).fillna("sin_clasificar") != "dentro del marco"].copy()
X["id_nota"] = [M.id_nota(u) for u in X.url]
leidos = set()
for f, a, b in ((CR / "marco_ampliado_2026-12-11" / "d6_codigos_finales.csv", "id_nota", "id_victima"),
                (CR / "lectura_mediacloud_2026-12-11" / "e5_codigos_finales.csv", "id_nota", "id_victima")):
    Z = pd.read_csv(f, dtype=str, keep_default_na=False)
    leidos |= set(zip(Z[a], Z[b]))
A = pd.read_csv(AQUI / "f02a_recuperadas_LOCAL.csv", dtype=str, keep_default_na=False)
leidos |= set(zip([M.id_nota(u) for u in A.url], A.id_victima))
X = X[[k not in leidos for k in zip(X.id_nota, X.id_victima)]].copy()
X["orden_regla"] = X.regla.map({"N": 0, "P": 1, "R": 2})
X["demora_abs"] = pd.to_numeric(X.demora, errors="coerce").abs().fillna(999)
X = X.sort_values(["id_victima", "medio", "orden_regla", "demora_abs"]).drop_duplicates(["id_victima", "id_nota"])
X = X.groupby(["id_victima", "medio"], sort=False).head(MAX_URL).copy()
X["host"] = [urlsplit(u).netloc for u in X.url]
X["tipo_medio"] = X.medio.map(T).fillna("sin_clasificar")
print("pares por bajar:", len(X), "|", X.url.nunique(), "direcciones |", X.id_victima.nunique(), "víctimas |", X.host.nunique(), "sitios")
print("por catálogo:", X.catalogo.value_counts().to_dict(), "| por regla:", X.regla.value_counts().to_dict())
print("por tipo de medio:", X.tipo_medio.value_counts().to_dict())

r = Raspador(raiz=str(M.MN / "02_datos"), tarea=TAREA, tope=TOPE)
print("peticiones de la tarea antes:", r.n)
hechas = {}
for k, u in enumerate(X.url.drop_duplicates()):
    try:
        d = r.bajar(u)
        hechas[u] = (str(d["http"]), int(bool(d.get("desde_cache"))))
    except TopeAlcanzado:
        hechas[u] = ("tope", 0)
    except Exception as e:
        hechas[u] = (f"error_{type(e).__name__}", 0)
X["http"] = [hechas[u][0] for u in X.url]
X["desde_cache"] = [hechas[u][1] for u in X.url]
X.to_csv(AQUI / "f06_bajadas_LOCAL.csv", index=False)
print("peticiones de la tarea después:", r.n)
print("estado por dirección:", X.drop_duplicates("url").http.value_counts().to_dict())
