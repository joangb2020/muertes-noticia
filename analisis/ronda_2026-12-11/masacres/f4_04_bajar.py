# f4_04_bajar.py: baja los cuerpos que faltan, con la librería del proyecto. Tarea masacres_piloto_2026-12-11, tope 250.
# Uso: python -I f4_04_bajar.py [--seco]   (--seco: solo lista lo que bajaría)
# Selección (fija y escrita antes de bajar):
#   A. Celdas «sin decidir»: sus URL pendientes o X de las reglas P1, P2 y D que no tienen texto en disco, en orden de
#      prioridad (P1 ambigua, P2 cierta, D, P2 ambigua, P1 cierta con fecha por confirmar); se toma primero una URL por celda
#      (la que toca más celdas sin decidir) y luego las demás, hasta 200 peticiones.
#   B. Muestra aleatoria simple de URL S sin texto (semilla 20261211) con lo que quede del tope menos 5 de reserva: sirve para
#      estimar cuántas celdas «cero por corte» tendrían nota.
# Solo páginas HTML de notas (rutas de los mapas de los medios); nada de PDF ni de buscadores. La librería aplica robots.txt,
# ritmo por sitio, vetos y el tope, y guarda el HTML en 02_datos\cache_web (no sale del equipo).
import sys, pathlib, csv
import numpy as np, pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
AQUI = MN / "<carpeta_de_estudios>/masacres"
sys.path.insert(0, str(MN / "herramientas")); sys.path.insert(0, str(AQUI))
import f4_celdas as FC

TAREA, TOPE, TOPE_A, RESERVA = "masacres_piloto_2026-12-11", 250, 200, 5
seco = "--seco" in sys.argv
E = pd.read_csv(AQUI / "candidatas_LOCAL.csv", keep_default_na=False)
Lc = pd.read_csv(AQUI / "lectura_LOCAL.csv", keep_default_na=False)
CO = pd.read_csv(AQUI / "cobertura_celdas.csv")
S = FC.estados(CO, Lc, E)
print(S.estado.value_counts().to_string())
sind = set(map(tuple, S[S.estado == "sin decidir"][["id_masacre", "medio"]].values))
PR = {("P1", 0): 1, ("P2", 1): 2, ("D", 0): 3, ("P2", 0): 4, ("P1", 1): 5}
x = Lc[(Lc.fuente_texto == "titular_del_mapa") & Lc.codigo.isin(["pendiente", "X"]) & (Lc.regla != "S")].copy()
x = x[[(a, b) in sind for a, b in zip(x.id_masacre, x.medio)]]
x["pr"] = [PR.get((r, c), 6) for r, c in zip(x.regla, x.cierta)]
url = E.drop_duplicates("url_c").set_index("url_c").url
toca = x.groupby("url_c").apply(lambda g: len(set(zip(g.id_masacre, g.medio)))).rename("celdas")
x = x.join(toca, on="url_c").sort_values(["pr", "celdas"], ascending=[True, False])
primera = x.drop_duplicates(["id_masacre", "medio"]).drop_duplicates("url_c")
resto = x[~x.url_c.isin(primera.url_c)].drop_duplicates("url_c")
A = pd.concat([primera, resto]).drop_duplicates("url_c").head(TOPE_A)
print("\nA. URL para celdas sin decidir:", len(x.url_c.unique()), "candidatas; se toman", len(A),
      "| celdas sin decidir que toca la selección:", len(set(zip(x[x.url_c.isin(A.url_c)].id_masacre, x[x.url_c.isin(A.url_c)].medio))), "de", len(sind))
s = Lc[(Lc.fuente_texto == "titular_del_mapa") & (Lc.regla == "S") & (Lc.codigo == "pendiente")].drop_duplicates("url_c")
s = s[~s.url_c.isin(A.url_c)].sort_values("url_c")
rng = np.random.default_rng(20261211)
nB = max(0, TOPE - RESERVA - len(A))
B = s.iloc[sorted(rng.choice(len(s), size=min(nB, len(s)), replace=False))] if nB else s.head(0)
print("B. muestra S:", len(B), "de", len(s), "URL S sin texto")
sel = pd.concat([A.assign(grupo="A"), B.assign(grupo="B", pr=9)])[["url_c", "medio", "grupo", "pr"]]
sel["url"] = sel.url_c.map(url)
sel["N_marco_B"] = len(s)
sel.to_csv(AQUI / "seleccion_bajar_LOCAL.csv", index=False)
print(sel.groupby(["grupo", "medio"]).size().unstack(0, fill_value=0).to_string())
if seco: sys.exit()

from prensa_web import Raspador, TopeAlcanzado
r = Raspador(raiz=str(MN / "02_datos"), tarea=TAREA, tope=TOPE)
print("peticiones ya hechas por la tarea:", r.n)
reg = AQUI / "bajadas_LOCAL.csv"
nuevo = not reg.exists()
with open(reg, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if nuevo: w.writerow(["url_c", "grupo", "http", "desde_cache"])
    for z in sel.itertuples():
        try:
            d = r.bajar(z.url)
        except TopeAlcanzado:
            print("tope alcanzado"); break
        w.writerow([z.url_c, z.grupo, d.get("http"), int(bool(d.get("desde_cache")))]); f.flush()
print("peticiones de red de la tarea al terminar:", r.n)
