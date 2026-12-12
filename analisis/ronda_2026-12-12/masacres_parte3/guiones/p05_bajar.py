# p05_bajar.py: tercera vuelta de red. Misma tarea (masacres_canon_2026-12-11), tope total 4 000 (2 500 más que la segunda).
# Orden fijado antes de bajar:
#   R1  2022 y 2023: las direcciones de titulares con 1 que no alcanzaron a bajarse (T3 y T4 de m04b);
#   R2  2022 y 2023: las direcciones «masacre» sin lugar de celdas «cero por corte» que no se bajaron (G5 de m04);
#   R3  capa regional: direcciones con ancla de lugar (P1, P2, D) que el lector A no pudo decidir por la dirección (p02);
#   R4  2026: lo que deje p10 en datos_LOCAL/seleccion_2026_LOCAL.csv, si existe.
# Solo páginas HTML; robots.txt, pausas y vetos de la librería; el archivo de Internet se salta si responde 429.
# Uso: python -I p05_bajar.py [--seco] [--grupos R1,R2,R3,R4]
import sys, pathlib, csv, time
import pandas as pd
MN = pathlib.Path("<raiz_de_trabajo>")
F14 = MN / "<carpeta_de_estudios>/masacres"; AQ = F14 / "parte3"
sys.path.insert(0, str(MN / "herramientas"))
TAREA, TOPE = "masacres_canon_2026-12-11", 4000
grupos = sys.argv[sys.argv.index("--grupos") + 1].split(",") if "--grupos" in sys.argv else ["R1", "R2", "R3", "R4"]
hechas = set()
for f, col in ((F14 / "datos_LOCAL/bajadas_LOCAL.csv", "pedida"), (F14 / "datos_LOCAL/bajadas_titulares_LOCAL.csv", "pedida"), (AQ / "datos_LOCAL/bajadas_p3_LOCAL.csv", "pedida")):
    if f.exists():
        b = pd.read_csv(f); hechas |= set(b[~b.http.isin([0, 429, 503])][col])
sel = []
T = pd.read_csv(F14 / "datos_LOCAL/seleccion_titulares_LOCAL.csv")
sel.append(T[T.grupo.isin(["T3", "T4"])].assign(g="R1")[["pedida", "g", "fuente"]])
G = pd.read_csv(F14 / "datos_LOCAL/seleccion_bajar_LOCAL.csv")
sel.append(G[G.grupo == "G5"].assign(g="R2")[["pedida", "g", "fuente"]])
O = pd.read_csv(AQ / "datos_LOCAL/regional_pares_LOCAL.csv")
r3 = O[(O.fuente_texto == "direccion") & O.codigo_A.isin(["pendiente", "X"]) & (O.regla != "S")].drop_duplicates("url")
sel.append(pd.DataFrame({"pedida": r3.url, "g": "R3", "fuente": "mapa"}))
f4 = AQ / "datos_LOCAL/seleccion_2026_LOCAL.csv"
if f4.exists():
    s4 = pd.read_csv(f4); sel.append(pd.DataFrame({"pedida": s4.pedida, "g": "R4", "fuente": s4.fuente}))
S = pd.concat(sel).drop_duplicates("pedida")
S = S[S.g.isin(grupos) & ~S.pedida.isin(hechas)]
print("por bajar:", S.g.value_counts().to_dict(), flush=True)
if "--seco" in sys.argv: sys.exit()
from prensa_web import Raspador, TopeAlcanzado
r = Raspador(raiz=str(MN / "02_datos"), tarea=TAREA, tope=TOPE)
print("peticiones ya hechas por la tarea:", r.n, flush=True)
reg = AQ / "datos_LOCAL/bajadas_p3_LOCAL.csv"; nuevo = not reg.exists(); seg = 0
with open(reg, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if nuevo: w.writerow(["pedida", "grupo", "http", "desde_cache"])
    for z in S.itertuples():
        if z.fuente == "wayback":
            if seg >= 2: continue
            time.sleep(15)
        try:
            d = r.bajar(z.pedida)
        except TopeAlcanzado:
            print("tope alcanzado"); break
        w.writerow([z.pedida, z.g, d.get("http"), int(bool(d.get("desde_cache")))]); f.flush()
        if z.fuente == "wayback": seg = seg + 1 if d.get("http") == 429 else 0
print("peticiones de red de la tarea al terminar:", r.n)
