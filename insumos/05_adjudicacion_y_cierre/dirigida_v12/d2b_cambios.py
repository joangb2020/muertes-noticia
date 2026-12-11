# d2b_cambios.py: qué cambió en 02_datos\intermedios\ frente al respaldo (INVENTARIO.csv de d2_respaldo.py).
# Recorre las mismas carpetas que el respaldo y cuenta, por carpeta, archivos iguales, cambiados, nuevos y faltantes.
# Con --lista escribe intermedios\dirigida_v12\cambios_frente_al_respaldo.csv (ruta y estado; sin contenido).
# Uso: python -I d2b_cambios.py [--lista]
import sys, csv, collections, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dv_comun as dv

inv = {r["ruta"]: r for r in dv.leer_csv(dv.RESPALDO / "INVENTARIO.csv")}
actual = []
for f in sorted(dv.COD.iterdir()):
    if f.is_file():
        actual.append(f)
for d in (dv.COD / "adjudicacion_clave", dv.COD / "adjudicacion_LOCAL", dv.COD / "b_crudo_LOCAL" / "b_v3_297fab8f1f_qwen3-8b",
          dv.CORPUS / "texto_LOCAL", dv.CORPUS / "extraccion_LOCAL"):
    actual += sorted(x for x in d.rglob("*") if x.is_file())
for f in sorted(dv.CORPUS.iterdir()):
    if f.is_file():
        actual.append(f)
filas, vistos = [], set()
for f in actual:
    rel = f.relative_to(dv.INT).as_posix(); vistos.add(rel)
    if rel not in inv:
        estado = "nuevo"
    elif f.stat().st_size == int(inv[rel]["bytes"]) and dv.sha256(f) == inv[rel]["sha256"]:
        estado = "igual"
    else:
        estado = "cambiado"
    filas.append({"ruta": rel, "estado": estado})
filas += [{"ruta": r, "estado": "falta"} for r in inv if r not in vistos]


def grupo(r):
    p = r.split("/")
    if p[1] in ("texto_LOCAL", "extraccion_LOCAL", "adjudicacion_clave"):
        return "/".join(p[:2])
    if p[1] in ("adjudicacion_LOCAL", "b_crudo_LOCAL"):
        return "/".join(p[:3])
    return p[0] + "/(archivos sueltos)"


c = collections.Counter((grupo(x["ruta"]), x["estado"]) for x in filas)
for (g, e), n in sorted(c.items()):
    print(f"{g:70s} {e:9s} {n}")
suel = [x for x in filas if x["estado"] != "igual" and grupo(x["ruta"]).endswith("(archivos sueltos)")]
print("sueltos distintos:", ", ".join(f"{x['ruta'].split('/')[-1]} ({x['estado']})" for x in suel) or "ninguno")
if "--lista" in sys.argv:
    with open(dv.DIRIGIDA / "cambios_frente_al_respaldo.csv", "w", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, fieldnames=["ruta", "estado"]); w.writeheader(); w.writerows(x for x in filas if x["estado"] != "igual")
