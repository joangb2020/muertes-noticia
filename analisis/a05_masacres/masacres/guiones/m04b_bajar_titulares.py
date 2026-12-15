# m04b_bajar_titulares.py: segunda vuelta. Baja el cuerpo de las notas cuyos unos salen solo del titular que da el
# mapa del sitio (leído por el lector A), para que también los lea el lector B. Misma tarea de red
# (masacres_canon_2026-12-11), tope total 1 500 (600 más que la primera vuelta), mismas reglas de la librería.
# Orden fijado antes de bajar:
#   T1  núcleo (2024 y 2025): celdas cuyo único sostén es un 1 de titular; una URL por celda, primero las celdas que son el
#       único 1 de su masacre, luego las demás (dentro de cada grupo, la URL que sostiene más celdas);
#   T2  núcleo: las demás URL de titular con 1 de esas celdas;
#   T3  2022 y 2023, igual que T1 y T2.
# Las capturas del archivo de Internet solo si no devuelve 429 (se suspenden tras dos 429 seguidos).
# Uso: python -I m04b_bajar_titulares.py [--seco]
import sys, pathlib, csv, time
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "herramientas")); sys.path.insert(0, str(AQUI / "guiones"))
import m_texto as T

TAREA, TOPE = "masacres_canon_2026-12-11", 1500
TIT = ["titular_del_mapa", "slug_del_archivo"]
X = pd.read_csv(AQUI / "datos_LOCAL/pares_final_LOCAL.csv", keep_default_na=False)
E = pd.read_csv(AQUI / "datos_LOCAL/candidatas_LOCAL.csv", keep_default_na=False, dtype={"wb_timestamp": str})
info = E.drop_duplicates(["url_c", "fuente"]).set_index(["url_c", "fuente"])
u = X[X.codigo == "1"].copy()
u["tit"] = (u.fuente_final == "solo_A") & u.fuente_texto.isin(TIT)
g = u.groupby(["id_masacre", "medio", "anio"]).tit.agg(["size", "sum"]).reset_index()
solo = g[g["size"] == g["sum"]]
grado = u.groupby("id_masacre").medio.nunique()
solo["unico"] = solo.id_masacre.map(grado).eq(1).astype(int)
pt = u[u.tit].merge(solo[["id_masacre", "medio", "unico"]], on=["id_masacre", "medio"])
toca = pt.groupby(["url_c", "fuente"]).size().rename("celdas")
pt = pt.join(toca, on=["url_c", "fuente"])
sel = []
for nombre, anios in (("T1", [2024, 2025]), ("T3", [2022, 2023])):
    p = pt[pt.anio.isin(anios)].sort_values(["unico", "celdas"], ascending=[False, False])
    primera = p.drop_duplicates(["id_masacre", "medio"]).drop_duplicates(["url_c", "fuente"])
    resto = p[~p.set_index(["url_c", "fuente"]).index.isin(primera.set_index(["url_c", "fuente"]).index)].drop_duplicates(["url_c", "fuente"])
    sel.append(primera.assign(grupo=nombre)); sel.append(resto.assign(grupo="T2" if nombre == "T1" else "T4"))
S = pd.concat(sel)
S = S.assign(o=S.grupo.map({"T1": 0, "T2": 1, "T3": 2, "T4": 3})).sort_values("o", kind="stable").drop_duplicates(["url_c", "fuente"])
S["pedida"] = [T.url_pedida(info.loc[(a, b), "url"], b, info.loc[(a, b), "wb_timestamp"]) for a, b in zip(S.url_c, S.fuente)]
S["ya_texto"] = [T.tiene_texto(info.loc[(a, b), "url"], i, b, info.loc[(a, b), "wb_timestamp"]) for a, b, i in zip(S.url_c, S.fuente, S.id_nota)]
S[["url_c", "fuente", "medio", "anio", "grupo", "unico", "celdas", "pedida", "ya_texto"]].to_csv(AQUI / "datos_LOCAL/seleccion_titulares_LOCAL.csv", index=False)
print("celdas sostenidas solo por titular:", len(solo), "| núcleo:", int(solo.anio.isin([2024, 2025]).sum()),
      "| que son el único 1 de su masacre:", int(solo.unico.sum()))
print("URL por grupo:", S.groupby("grupo").size().to_dict(), "| ya con texto en disco:", int(S.ya_texto.sum()))
print(S.groupby(["grupo", "medio"]).size().unstack(0, fill_value=0).to_string())
if "--seco" in sys.argv: sys.exit()

from prensa_web import Raspador, TopeAlcanzado
r = Raspador(raiz=str(MN / "02_datos"), tarea=TAREA, tope=TOPE)
print("peticiones ya hechas por la tarea:", r.n, flush=True)
reg = AQUI / "datos_LOCAL/bajadas_titulares_LOCAL.csv"
hechas = set(pd.read_csv(reg).query("http not in (0, 429, 503)").pedida) if reg.exists() else set()
nuevo = not reg.exists(); seguidos = 0
with open(reg, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if nuevo: w.writerow(["pedida", "grupo", "http", "desde_cache"])
    for z in S.itertuples():
        if z.pedida in hechas or z.ya_texto: continue
        if z.fuente == "wayback":
            if seguidos >= 2: continue
            time.sleep(15)
        try:
            d = r.bajar(z.pedida)
        except TopeAlcanzado:
            print("tope alcanzado"); break
        w.writerow([z.pedida, z.grupo, d.get("http"), int(bool(d.get("desde_cache")))]); f.flush()
        if z.fuente == "wayback": seguidos = seguidos + 1 if d.get("http") == 429 else 0
print("peticiones de red de la tarea al terminar:", r.n)
