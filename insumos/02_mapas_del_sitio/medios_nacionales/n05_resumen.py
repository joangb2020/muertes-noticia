# n05_resumen.py: tablas de control del frente de medios nacionales (para el informe 02_datos/informes/medios_nacionales.md).
#  - peticiones de red por tarea nac_* (bitacoras/*.csv: filas con desde_cache = 0), con respuestas 200, otras y vetadas;
#  - cobertura por medio y anio (cobertura_medios_<anio>.csv) y filas de cada mapa;
#  - celdas por estado y anio (celdas_<anio>[_provisional].csv);
#  - cuerpos por anio (cuerpos_<anio>*.csv): http, fecha original y su fuente, muro de pago.
# Escribe intermedios/medios_nacionales/resumen_peticiones.csv y muestra todo en pantalla.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from comun_nac import DATOS, INTER, MAPAS

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 200)
filas = []
for f in sorted((DATOS / "bitacoras").glob("nac_*.csv")):
    b = pd.read_csv(f)
    red = b[b.desde_cache == 0]
    filas.append({"tarea": f.stem, "peticiones_red": len(red), "http_200": int((red.http == 200).sum()),
                  "otras": int(((red.http != 200)).sum()), "vetadas_o_robots": int((b.http == -1).sum()),
                  "robots_txt": int(red.motivo.astype(str).str.contains("robots").sum()),
                  "desde": b.t.min(), "hasta": b.t.max()})
pet = pd.DataFrame(filas)
pet["etapa"] = pet.tarea.str.extract(r"^nac_([a-z]+)")[0]
pet["anio"] = pet.tarea.str.extract(r"^nac_[a-z]+(\d{4}|pend\d{4}|pend)?_")[0].fillna("")
pet.to_csv(INTER / "resumen_peticiones.csv", index=False)
print(pet.to_string(index=False))
print("\nTOTAL peticiones de red:", int(pet.peticiones_red.sum()), "| por etapa:", pet.groupby("etapa").peticiones_red.sum().to_dict())

for anio in (2026, 2023, 2022, 2025):
    f = INTER / f"cobertura_medios_{anio}.csv"
    if f.exists():
        print(f"\nCobertura {anio}"); print(pd.read_csv(f).to_string(index=False))
    d = MAPAS / str(anio)
    if d.exists():
        print("filas por mapa:", {p.stem: sum(1 for _ in open(p, encoding="utf-8")) - 1 for p in sorted(d.glob("*.csv"))
                                  if not p.stem.endswith(("_dias", "_log"))})

for f in sorted(INTER.glob("celdas_*.csv")):
    c = pd.read_csv(f)
    print(f"\n{f.name}: victimas {c.id_caso.nunique()}, celdas {len(c)}")
    print(c.estado.value_counts().to_string())
    print(pd.crosstab(c.medio, c.estado).to_string())

for f in sorted(INTER.glob("cuerpos_*.csv")):
    c = pd.read_csv(f)
    print(f"\n{f.name}: URL {len(c)}; http {c.http.value_counts().to_dict()}; con fecha original {int(c.fecha_original.notna().sum())};"
          f" fuente {c.fuente_fecha.value_counts().to_dict()}; muro {int(c.muro_pago.fillna(0).sum())};"
          f" palabras mediana {c.palabras.median()}; menos de 100 palabras {int((c.palabras.fillna(0) < 100).sum())};"
          f" por prioridad {c.prioridad.value_counts().to_dict()}")
