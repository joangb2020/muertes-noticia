# f02b_residuo.py: paso 2b del estudio del marco ampliado. Para las víctimas del núcleo que siguen sin nota tras la escalera (43, de
# f01_victimas_LOCAL.csv), junta TODAS las coincidencias ciertas (N, P o R) en medios fuera del marco de los tres
# catálogos (GDELT, GDELT locales, Media Cloud: corpus del tema y días completos; el de violencia entra en f05) y quita
# las ya leídas (d6, e5) y las que trata f02a. Lo que queda es la lista por leer. Sin red.
# Salida: f02b_lista_LOCAL.csv (direcciones: no compartir). Imprime solo conteos.
import pathlib
import sys
from urllib.parse import urlsplit

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
AQUI = pathlib.Path(__file__).resolve().parent
MN = pathlib.Path(r"<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "02_datos" / "scripts" / "codificacion_v10"))
from cv_comun import id_nota  # noqa: E402

FE = MN / "articulo_2026-12" / "fuentes_externas"
CR = FE / "cruce"
V = pd.read_csv(AQUI / "f01_victimas_LOCAL.csv", dtype=str, keep_default_na=False)
quedan = set(V[V.escalon == "sigue sin nota"].id_victima)
T = pd.read_csv(AQUI / "tipo_medio.csv", dtype=str, keep_default_na=False).set_index("medio").tipo
print("víctimas que siguen sin nota:", len(quedan))

P = []
for f, nombre in ((CR / "pares_gdelt_LOCAL.csv", "GDELT"), (CR / "pares_locales_LOCAL.csv", "GDELT locales"),
                  (FE / "mediacloud" / "pares_mc_LOCAL.csv", "Media Cloud")):
    X = pd.read_csv(f, dtype=str, keep_default_na=False)
    X = X[X.id_caso.isin(quedan) & (X.cierta == "1")].copy()
    X["catalogo"] = nombre
    P.append(X)
P = pd.concat(P, ignore_index=True).rename(columns={"id_caso": "id_victima"})
P["tipo_medio"] = P.medio.map(T).fillna("sin_clasificar")
P = P[P.tipo_medio != "dentro del marco"].copy()
P["id_nota"] = [id_nota(u) for u in P.url]
P["demora_abs"] = pd.to_numeric(P.demora, errors="coerce").abs()
P = (P.sort_values(["id_victima", "medio", "regla", "demora_abs"])
      .groupby(["id_nota", "id_victima"], as_index=False)
      .agg(medio=("medio", "first"), url=("url", "first"), regla=("regla", "min"), demora=("demora", "first"),
           catalogo=("catalogo", lambda s: " + ".join(sorted(set(s)))), tipo_medio=("tipo_medio", "first"),
           anio=("anio", "first"), rol=("rol", "first")))
print("coincidencias ciertas fuera del marco (pares nota y víctima):", len(P), "| víctimas:", P.id_victima.nunique())

leidos = set()
d6 = pd.read_csv(CR / "marco_ampliado_2026-12-11" / "d6_codigos_finales.csv", dtype=str, keep_default_na=False)
e5 = pd.read_csv(CR / "lectura_mediacloud_2026-12-11" / "e5_codigos_finales.csv", dtype=str, keep_default_na=False)
leidos |= set(zip(d6.id_nota, d6.id_victima)) | set(zip(e5.id_nota, e5.id_victima))
f2a = pd.read_csv(AQUI / "f02a_recuperadas_LOCAL.csv", dtype=str, keep_default_na=False) if (AQUI / "f02a_recuperadas_LOCAL.csv").exists() else pd.DataFrame(columns=["url", "id_victima"])
en_f2a = set(zip([id_nota(u) for u in f2a.url], f2a.id_victima))
P["estado"] = ["leído antes" if k in leidos else ("en f02a" if k in en_f2a else "por leer") for k in zip(P.id_nota, P.id_victima)]
print("estado:", P.estado.value_counts().to_dict())
R = P[P.estado == "por leer"].copy()
R["host"] = [urlsplit(u).netloc for u in R.url]
print("por leer:", len(R), "pares |", R.url.nunique(), "direcciones |", R.id_victima.nunique(), "víctimas |", R.host.nunique(), "sitios")
print("por regla:", R.regla.value_counts().to_dict(), "| por catálogo:", R.catalogo.value_counts().to_dict())
print("por tipo de medio:", R.tipo_medio.value_counts().to_dict())
print("por medio:", R.medio.value_counts().to_dict())
R.to_csv(AQUI / "f02b_lista_LOCAL.csv", index=False)
