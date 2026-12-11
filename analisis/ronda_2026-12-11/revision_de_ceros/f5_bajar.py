# f5_bajar.py: baja los cuerpos de las candidatas nuevas que no tienen texto en disco (única parte con red).
# Solo herramientas/prensa_web.py (robots.txt, pausa por sitio, agente de usuario genérico, bitácora y tope). Tarea
# revision_ceros_2026-12-11, tope 250 peticiones de red (las servidas de la caché no cuentan). Orden de prioridad:
# primero las anclas de nombre (G1, G2, G3), luego el municipio (G4); dentro, por cercanía al hecho. No salta muros de pago.
# Escribe f5_bajadas_LOCAL.csv (direcciones: no sale de esta carpeta). Imprime solo conteos.
import pathlib
import sys

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MN = pathlib.Path(r"<raiz_de_trabajo>")
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(MN / "herramientas"))
from prensa_web import Raspador, TopeAlcanzado  # noqa: E402

TOPE = 250
C = pd.read_csv(AQUI / "candidatas_LOCAL.csv", dtype=str, keep_default_na=False)
# Prioridad (el tope no alcanza para las 1 162 direcciones sin texto): 1 = dos palabras del nombre (G1) o nombre en el cuerpo;
# 2 = apellido raro con violencia (G2 y G3); 3 = apellido con violencia (G3); 4 = apellido raro sin violencia (G2);
# 5 = solo municipio (G4). Orden de bajada: prioridades 1 y 2 en cualquier ventana; después 3, 4 y 5 solo si la fecha del
# mapa cae en la ventana del protocolo con margen (de -3 a +24 días); la 5 en orden aleatorio con semilla fija, hasta el
# tope. Lo que no se baja queda anotado y se extrapola con la tasa de aciertos de su prioridad (f7).


def prioridad(g):
    if "G1" in g or "G0" in g:
        return 1
    if "G2" in g and "G3" in g:
        return 2
    return 3 if "G3" in g else (4 if "G2" in g else 5)


C["prioridad"] = C.reglas_g.map(prioridad)
C["en_ventana"] = C.demora_mapa.astype(int).between(-3, 24).astype(int)
C["azar"] = pd.Series(range(len(C))).sample(frac=1, random_state=20261214).argsort().values
C.to_csv(AQUI / "candidatas_prioridad_LOCAL.csv", index=False)
X = C[(C.con_texto == "0") & ((C.prioridad <= 2) | (C.en_ventana == 1))].sort_values(["prioridad", "azar"])
urls = list(dict.fromkeys(X.url))
print("direcciones sin texto extraído:", len(urls), "| ya en la caché web:", int((X.drop_duplicates("url").en_cache_web == "1").sum()))
r = Raspador(raiz=str(MN / "02_datos"), tarea="revision_ceros_2026-12-11", tope=TOPE)
hechas = {}
for k, u in enumerate(urls):
    try:
        d = r.bajar(u)
        hechas[u] = (str(d["http"]), int(bool(d.get("desde_cache"))))
    except TopeAlcanzado:
        hechas[u] = ("tope", 0)
    except Exception as e:
        hechas[u] = (f"error_{type(e).__name__}", 0)
    if (k + 1) % 25 == 0:
        print(f"   {k + 1} direcciones, {r.n} peticiones de red", flush=True)
X = X.drop_duplicates("url")[["url", "medio"]].copy()
X["http"] = [hechas[u][0] for u in X.url]
X["desde_cache"] = [hechas[u][1] for u in X.url]
X.to_csv(AQUI / "f5_bajadas_LOCAL.csv", index=False, encoding="utf-8")
print("peticiones de red:", r.n, "de", TOPE)
print(pd.crosstab(X.medio, X.http).to_string())
