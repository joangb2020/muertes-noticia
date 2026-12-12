# m04_bajar.py: baja los cuerpos que faltan con la librería del proyecto. Tarea masacres_canon_2026-12-11, tope 900 en total.
# Uso: python -I m04_bajar.py [--seco] [--max N]
# Solo cuentan las celdas que aún no tienen nota (una celda con un 1 no cambia). Orden de prioridad, fijado antes de bajar:
#   G1  2024 y 2025, celdas «sin decidir»: URL pendientes o X de las reglas P1, P2, D sin texto (P1 ambigua, P2 cierta, D,
#       P2 ambigua, P1 cierta con fecha por confirmar); primero una URL por celda (la que toca más celdas), luego el resto.
#   (orden de bajada: G1, G3, G2, G4, G5; G2 con 15 s de pausa extra y se suspende tras tres 429 seguidos)
#   G2  El Heraldo 2024 antes del 6 de septiembre: capturas del archivo de Internet de las direcciones candidatas sin texto
#       (reglas P1, P2, D; luego S), en celdas sin nota.
#   G3  2024 y 2025, URL S (masacre sin lugar en el titular) sin texto en celdas «cero por corte».
#   G4  2022 y 2023, como G1.
#   G5  2022 y 2023, como G3.
# Solo páginas HTML de notas (rutas de los mapas) y capturas del archivo de Internet con sufijo id_; nada de PDF ni de
# buscadores. La librería aplica robots.txt, ritmo por sitio, vetos y el tope, y guarda el HTML en 02_datos\cache_web.
import sys, pathlib, csv, time
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "herramientas")); sys.path.insert(0, str(AQUI / "guiones"))
import m_celdas as MC, m_texto as T

TAREA, TOPE = "masacres_canon_2026-12-11", 900
seco = "--seco" in sys.argv
MAX = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else TOPE
E = pd.read_csv(AQUI / "datos_LOCAL/candidatas_LOCAL.csv", keep_default_na=False, dtype={"wb_timestamp": str})
Lc = pd.read_csv(AQUI / "datos_LOCAL/lectura_A_LOCAL.csv", keep_default_na=False).rename(columns={"codigo_A": "codigo"})
CO = pd.read_csv(AQUI / "datos_LOCAL/cobertura_celdas_LOCAL.csv")
S = MC.estados(CO, Lc, E, mascara="actual")
print(S.groupby(["anio", "estado"]).size().unstack(0, fill_value=0).to_string())
sin1 = set(map(tuple, S[S.estado != "con nota"][["id_masacre", "medio"]].values))
sind = set(map(tuple, S[S.estado == "sin decidir"][["id_masacre", "medio"]].values))
corte = set(map(tuple, S[S.estado == "cero por corte"][["id_masacre", "medio"]].values))
info = E.drop_duplicates(["url_c", "fuente"]).set_index(["url_c", "fuente"])
sin_texto = Lc.fuente_texto.isin(["titular_del_mapa", "slug_del_archivo"])
PR = {("P1", 0): 1, ("P2", 1): 2, ("D", 0): 3, ("P2", 0): 4, ("P1", 1): 5}


def grupo(x, celdas):
    x = x[[(a, b) in celdas for a, b in zip(x.id_masacre, x.medio)]].copy()
    if len(x) == 0: return x
    x["pr"] = [PR.get((r, c), 6) for r, c in zip(x.regla, x.cierta)]
    toca = x.groupby("url_c").apply(lambda g: len(set(zip(g.id_masacre, g.medio)))).rename("celdas")
    x = x.join(toca, on="url_c").sort_values(["pr", "celdas"], ascending=[True, False])
    primera = x.drop_duplicates(["id_masacre", "medio"]).drop_duplicates("url_c")
    resto = x[~x.url_c.isin(primera.url_c)].drop_duplicates("url_c")
    return pd.concat([primera, resto]).drop_duplicates("url_c")


pend = Lc[sin_texto & Lc.codigo.isin(["pendiente", "X"])]
g1 = grupo(pend[pend.anio.isin([2024, 2025]) & (pend.regla != "S") & (pend.fuente == "mapa")], sind)
g2 = grupo(pend[(pend.fuente == "wayback")], sin1)
g3 = grupo(pend[pend.anio.isin([2024, 2025]) & (pend.regla == "S") & (pend.fuente == "mapa")], corte)
g4 = grupo(pend[pend.anio.isin([2022, 2023]) & (pend.regla != "S") & (pend.fuente == "mapa")], sind)
g5 = grupo(pend[pend.anio.isin([2022, 2023]) & (pend.regla == "S") & (pend.fuente == "mapa")], corte)
sel = pd.concat([g.assign(grupo=n) for n, g in (("G1", g1), ("G3", g3), ("G2", g2), ("G4", g4), ("G5", g5))]).drop_duplicates(["url_c", "fuente"])
sel["url"] = [info.loc[(u, f), "url"] for u, f in zip(sel.url_c, sel.fuente)]
sel["ts"] = [info.loc[(u, f), "wb_timestamp"] for u, f in zip(sel.url_c, sel.fuente)]
sel["pedida"] = [T.url_pedida(u, f, t) for u, f, t in zip(sel.url, sel.fuente, sel.ts)]
sel[["url_c", "medio", "anio", "fuente", "grupo", "pr", "pedida"]].to_csv(AQUI / "datos_LOCAL/seleccion_bajar_LOCAL.csv", index=False)
print("\nURL por grupo y medio:\n", sel.groupby(["grupo", "medio"]).size().unstack(0, fill_value=0).to_string())
print("total:", len(sel))
for n in ("G1", "G2", "G3", "G4", "G5"):
    s = sel[sel.grupo == n]
    print(n, "URL", len(s), "| celdas que toca:", len(set(zip(pend[pend.url_c.isin(s.url_c)].id_masacre, pend[pend.url_c.isin(s.url_c)].medio)) & sin1))
if seco: sys.exit()

from prensa_web import Raspador, TopeAlcanzado
r = Raspador(raiz=str(MN / "02_datos"), tarea=TAREA, tope=TOPE)
print("peticiones ya hechas por la tarea:", r.n, flush=True)
reg = AQUI / "datos_LOCAL/bajadas_LOCAL.csv"
hechas = set(pd.read_csv(reg).query("http not in (0, 429, 503)").pedida) if reg.exists() else set()
nuevo = not reg.exists()
n0 = r.n
seguidos_429 = 0
with open(reg, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if nuevo: w.writerow(["pedida", "grupo", "http", "desde_cache"])
    for z in sel.itertuples():
        if z.pedida in hechas: continue
        if r.n - n0 >= MAX: print("máximo de esta corrida"); break
        if z.fuente == "wayback" and "--sin-archivo" in sys.argv: continue   # el archivo limita con 429: se deja para otra corrida
        if z.fuente == "wayback":
            if seguidos_429 >= 3: continue          # el archivo de Internet está limitando: se deja el resto para otra corrida
            time.sleep(15)                          # pausa extra (además de la de la librería) para no recibir 429
        try:
            d = r.bajar(z.pedida)
        except TopeAlcanzado:
            print("tope alcanzado"); break
        w.writerow([z.pedida, z.grupo, d.get("http"), int(bool(d.get("desde_cache")))]); f.flush()
        if z.fuente == "wayback": seguidos_429 = seguidos_429 + 1 if d.get("http") == 429 else 0
print("peticiones de red de la tarea al terminar:", r.n)
