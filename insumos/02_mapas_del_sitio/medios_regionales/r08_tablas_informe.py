# r08_tablas_informe.py: imprime en Markdown (coma decimal, espacio de miles) las tablas del informe medios_regionales.md a partir de
# los CSV de intermedios/medios_regionales/. Sin red. Las tablas se pegan en el informe tal como salen.
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_reg import MEDIOS, MAPAS, INTER, ANIOS

sys.stdout.reconfigure(encoding="utf-8")
NOM = {m: c["nombre"].split(" (")[0] for m, c in MEDIOS.items()}


def n(x):
    if pd.isna(x): return ""
    if isinstance(x, float) and not x.is_integer(): return f"{x:,.1f}".replace(",", " ").replace(".", ",")
    return f"{int(x):,}".replace(",", " ")


def pct(a, b):
    return f"{100 * a / b:.1f}".replace(".", ",") + " %" if b else ""


def tabla(df):
    cols = list(df.columns)
    print("| " + " | ".join(cols) + " |"); print("|" + "---|" * len(cols))
    for r in df.itertuples(index=False):
        print("| " + " | ".join(str(x) for x in r) + " |")
    print()


# 1. mapas
f = []
for m in MEDIOS:
    r = json.loads((MAPAS / m / "resumen.json").read_text(encoding="utf-8"))
    f.append({"Medio": NOM[m], "Hojas bajadas / en el índice": f"{r['hojas_bajadas']} / {r['hojas_en_indice']}", "URL únicas": n(r["url_unicas"]),
              **{str(a): n(r[f"filas_{a}"]) for a in ANIOS}})
print("## mapas"); tabla(pd.DataFrame(f))

# 2. cobertura
c = pd.read_csv(INTER / "resumen_cobertura.csv")
f = []
for m in MEDIOS:
    fila = {"Medio": NOM[m]}
    for a in ANIOS:
        x = c[(c.medio == m) & (c.anio == a)]
        fila[str(a)] = f"{n(x.dias_cubiertos.iloc[0])} de {n(x.dias_periodo.iloc[0])}" if len(x) else "sin mapa"
    f.append(fila)
print("## cobertura (dias cubiertos de los del periodo)"); tabla(pd.DataFrame(f))

# 3. fechas
fe = pd.read_csv(INTER / "resumen_fechas.csv")
f = []
for r in fe.itertuples():
    f.append({"Medio": NOM[r.medio], "Muestra: igual / distinta": f"{n(r.muestra_igual)} / {n(r.muestra_mapa_posterior + r.muestra_mapa_anterior)}",
              "Igual en la muestra": pct(r.muestra_igual, r.muestra), "Cuerpos: igual / distinta": f"{n(r.cuerpos_igual)} / {n(r.cuerpos_mapa_posterior + r.cuerpos_mapa_anterior)}"})
print("## fechas"); tabla(pd.DataFrame(f))

# 4. alcance
al = pd.read_csv(INTER / "alcance_medios.csv")
f = []
for r in al.itertuples():
    f.append({"Medio": NOM[r.medio], "Región": r.region, "Notas de violencia 2022 a 2026": n(r.notas_violencia), "Con lugar": n(r.con_lugar),
              "Fuera de la región": (pct(r.fuera_region, r.con_lugar) if not pd.isna(r.fuera_region) else "no aplica"), "Publica de fuera": r.replica_fuera_de_region})
print("## alcance"); tabla(pd.DataFrame(f))

# 5. estados
cel = pd.concat([pd.read_csv(INTER / f"celdas_{a}.csv") for a in ANIOS])
EST = ["nota localizada", "positivo R por leer", "lectura ambigua", "ausencia en ventana cubierta", "nota en ventana incompleta", "ventana no observada", "fuera de alcance"]
for nombre, df in (("por medio (cinco años)", cel.groupby("medio")), ("por año (ocho medios)", cel.groupby("anio"))):
    f = []
    for k, g in df:
        vc = g.estado.value_counts()
        f.append({"": NOM.get(k, k), **{e: n(vc.get(e, 0)) for e in EST}, "total": n(len(g))})
    vc = cel.estado.value_counts()
    f.append({"": "Total", **{e: n(vc.get(e, 0)) for e in EST}, "total": n(len(cel))})
    print("## estados", nombre); tabla(pd.DataFrame(f))
fu = cel[cel.alcance == "fuera"]
print("positivos fuera de alcance:", fu[fu.y == 1].groupby("medio").size().to_dict(), int((fu.y == 1).sum()))
d = cel[cel.alcance == "dentro"]
print("dentro, regla de volumen para todos:", d.estado_regla_volumen.value_counts().to_dict())

# 6. sin nota nacional
s = pd.read_csv(INTER / "resumen_sin_nota_nacional.csv")
print("## sin nota nacional"); print(s.to_string())

# 7. cuerpos
import glob
todos = [x for x in glob.glob(str(INTER / "cuerpos_*_*.csv"))]
cu = pd.concat([pd.read_csv(x).assign(archivo=pathlib.Path(x).stem) for x in todos if "ampliadas" not in x])
u = cu.drop_duplicates("url")
f = []
for m, g in u.groupby("medio"):
    f.append({"Medio": NOM[m], "URL": n(len(g)), "Prioridad 1 a 4": n((g.prioridad <= 4).sum()), "Prioridad 5": n((g.prioridad >= 5).sum()),
              "Respuesta 200": n((g.http == 200).sum()), "Con fecha de la página": n(g.publicado_iso.notna().sum()),
              "Palabras (mediana, sin las de pago)": n(g[g.de_pago != 1].palabras.median()), "De pago": n(g.de_pago.sum())})
print("## cuerpos"); tabla(pd.DataFrame(f))
am = [pd.read_csv(x) for x in todos if "ampliadas" in x]
if am:
    am = pd.concat(am).drop_duplicates("url")
    f = []
    for m, g in am.groupby("medio"):
        c = g[g.seleccion.str.startswith("censo")]; s_ = g[g.seleccion.str.startswith("muestra")]
        f.append({"Medio": NOM[m], "Censo prioridad 1 a 3": n(len(c)), "Muestra prioridad 4 y 5": n(len(s_)),
                  "Peso de la muestra": n(s_.peso.iloc[0]) if len(s_) else "", "Respuesta 200": n((g.http == 200).sum()), "De pago": n(g.de_pago.sum())})
    print("## ampliadas"); tabla(pd.DataFrame(f))
    print("ampliadas total", len(am), "de pago", int(am.de_pago.sum()))
dp = pd.concat([cu.drop_duplicates("url")[["url", "medio", "de_pago"]]] + ([am[["url", "medio", "de_pago"]]] if len(am) else [])).drop_duplicates("url")
print("de pago por medio (todas las tablas):", dp.groupby("medio").de_pago.sum().to_dict(), "de", dp.groupby("medio").size().to_dict())
print("filas por medio y anio:", cu.groupby(["medio", "anio"]).size().to_dict())

# 8. peticiones
p = pd.read_csv(INTER / "resumen_peticiones.csv")
print("## peticiones"); tabla(p[["tarea", "peticiones_red", "http_200", "otras_respuestas", "vetadas_o_robots", "mb"]])
print("total:", int(p.peticiones_red.sum()), "por etapa:", p.assign(e=p.tarea.str.split("_").str[1]).groupby("e").peticiones_red.sum().to_dict())
