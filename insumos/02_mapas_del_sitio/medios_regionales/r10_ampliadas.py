# r10_ampliadas.py plan | <medio>: cuerpos de la busqueda ampliada del instrumento v10 (VAL-02) en los medios regionales.
# Corte pedido en el protocolo:
#   - censo de las URL de prioridad 1 a 3 (1 apellido, 2 municipio o lugar, 3 oficio) dentro del alcance del medio;
#   - muestra de 300 URL de las prioridades 4 (departamento o subregion) y 5 para todo el conjunto regional, estratificada por medio
#     con asignacion proporcional (resto mayor) y semilla 20261127; peso = URL del estrato / URL de la muestra del estrato.
# Una URL cuenta una vez con su menor prioridad entre los anios. Marco: candidatas_ampliadas_<anio>.csv (r05_emparejar.py) con
# victimas_dentro_alcance > 0.
#   plan   escribe intermedios/medios_regionales/plan_ampliadas.csv (url, medio, prioridad, seleccion, estrato_N, estrato_n, peso, anios)
#   <medio> baja el plan de ese medio (tarea reg_ampliadas_<medio>; HTML en la cache de la libreria) y escribe
#          cuerpos_ampliadas_<medio>_<anio>.csv con las columnas de r06_cuerpos.py (sin texto; regla de pago incluida) mas seleccion,
#          peso, celdas_sin_candidatas y ventana_corta; suma las fechas de pagina al registro paginas_fechas_regionales.csv.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from comun_reg import MEDIOS, MAPAS, INTER, ANIOS, raspador
from prensa_web import TopeAlcanzado
import r06_cuerpos as R6

SEMILLA, N_MUESTRA = 20261127, 300
EXTRA = ["seleccion", "peso", "celdas_sin_candidatas", "ventana_corta"]


def marco():
    a = pd.concat([pd.read_csv(INTER / f"candidatas_ampliadas_{y}.csv").assign(anio=y) for y in ANIOS
                   if (INTER / f"candidatas_ampliadas_{y}.csv").stat().st_size > 10], ignore_index=True)
    return a[a.victimas_dentro_alcance > 0]


def hacer_plan():
    a = marco()
    anios = a.groupby("url").anio.apply(lambda s: ";".join(str(x) for x in sorted(set(s))))
    u = a.sort_values(["prioridad", "anio"]).drop_duplicates("url").copy()
    u["anios"] = u.url.map(anios)
    censo = u[u.prioridad <= 3].assign(seleccion="censo prioridad 1 a 3", estrato_N=np.nan, estrato_n=np.nan, peso=1.0)
    resto = u[u.prioridad.isin([4, 5])]
    N = resto.groupby("medio").size()
    cuota = N / N.sum() * N_MUESTRA
    n = np.floor(cuota).astype(int)
    faltan = N_MUESTRA - n.sum()
    n[(cuota - n).sort_values(ascending=False).index[:faltan]] += 1       # resto mayor
    partes = []
    for medio, g in resto.groupby("medio"):
        k = int(min(n[medio], len(g)))
        s = g.sort_values("url").sample(k, random_state=SEMILLA)
        partes.append(s.assign(seleccion="muestra prioridad 4 y 5", estrato_N=len(g), estrato_n=k, peso=len(g) / k if k else np.nan))
    p = pd.concat([censo] + partes, ignore_index=True)
    p[["url", "medio", "prioridad", "seleccion", "estrato_N", "estrato_n", "peso", "anios"]].to_csv(INTER / "plan_ampliadas.csv", index=False)
    print(p.groupby(["medio", "seleccion"]).size().unstack(fill_value=0).to_string())
    print("total", len(p))


def bajar(medio):
    cfg = MEDIOS[medio]
    p = pd.read_csv(INTER / "plan_ampliadas.csv")
    p = p[p.medio == medio]
    if len(p) == 0:
        print(medio, "sin plan"); return
    r = raspador(f"reg_ampliadas_{medio}", tope=int(len(p) * 1.05) + 15, host=cfg["host"])
    print(medio, "URL del plan", len(p), "pausa", r.pausa, "peticiones previas", r.n, flush=True)
    bajados, k = {}, 0
    for u in p.sort_values(["prioridad"]).url:
        try:
            bajados[u] = r.bajar(u)
        except TopeAlcanzado as e:
            print("TOPE", e, flush=True); break
        k += 1
        if k % 50 == 0:
            print(medio, k, "de", len(p), "peticiones de red:", r.n, flush=True)
    mp = pd.read_csv(MAPAS / medio / "completo.csv", dtype=str, keep_default_na=False).drop_duplicates("url")
    mapa = dict(zip(mp.url, zip(mp.fecha, mp.lastmod)))
    a = marco()
    a = a[(a.medio == medio) & a.url.isin(p.url)].merge(p[["url", "seleccion", "peso"]], on="url")
    a = a.rename(columns={"anclas": "motivos"})
    todas = []
    for anio, g in a.groupby("anio"):
        filas = []
        for x in g.itertuples():
            if x.url not in bajados:
                continue
            f = R6.fila_de(x, bajados[x.url], mapa, set())
            f.update({"seleccion": x.seleccion, "peso": x.peso, "celdas_sin_candidatas": x.celdas_sin_candidatas, "ventana_corta": x.ventana_corta})
            filas.append(f)
        pd.DataFrame(filas).reindex(columns=R6.CAMPOS + EXTRA).to_csv(INTER / f"cuerpos_ampliadas_{medio}_{anio}.csv", index=False)
        todas += filas
        print(medio, anio, "filas", len(filas), flush=True)
    reg = INTER / "paginas_fechas_regionales.csv"
    nuevo = pd.DataFrame([{"url": f["url"], "medio": medio, "http": f["http"], "publicado_iso": f.get("publicado_iso", ""),
                           "fuente_publicado": f.get("fuente_publicado", "")} for f in todas])
    if reg.exists():
        nuevo = pd.concat([pd.read_csv(reg, dtype=str, keep_default_na=False), nuevo.astype(str)], ignore_index=True)
    nuevo.drop_duplicates("url", keep="last").to_csv(reg, index=False)
    print(medio, "listo; peticiones de red de la tarea (acumuladas):", r.n, flush=True)


if __name__ == "__main__":
    hacer_plan() if sys.argv[1] == "plan" else bajar(sys.argv[1])
