# a2b_cambios.py: qué cambió en 02_datos\intermedios\ frente al respaldo de la ampliación (INVENTARIO.csv de a2_respaldo.py).
# Recorre las mismas carpetas que el respaldo (av_comun.archivos_vigilados) y cuenta, por grupo, archivos iguales, cambiados, nuevos y
# faltantes. Con --lista escribe intermedios\ampliada_v12\cambios_frente_al_respaldo.csv (ruta y estado; sin contenido).
# Uso: python -I a2b_cambios.py [--lista]
import sys, csv, collections, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import av_comun as av

inv = {r["ruta"]: r for r in av.leer_csv(av.RESPALDO / "INVENTARIO.csv")}
filas, vistos = [], set()
for f in av.archivos_vigilados():
    rel = f.relative_to(av.INT).as_posix(); vistos.add(rel)
    if rel not in inv:
        estado = "nuevo"
    elif f.stat().st_size == int(inv[rel]["bytes"]) and av.sha256(f) == inv[rel]["sha256"]:
        estado = "igual"
    else:
        estado = "cambiado"
    filas.append({"ruta": rel, "estado": estado})
filas += [{"ruta": r, "estado": "falta"} for r in inv if r not in vistos]


def grupo(r):
    p = r.split("/")
    if p[0] == "instrumento_v10":
        return "instrumento_v10"
    if p[1] in ("texto_LOCAL", "extraccion_LOCAL", "adjudicacion_clave"):
        return "/".join(p[:2])
    if p[1] in ("adjudicacion_LOCAL", "b_crudo_LOCAL"):
        return "/".join(p[:3])
    return p[0] + "/(archivos sueltos)"


c = collections.Counter((grupo(x["ruta"]), x["estado"]) for x in filas)
for (g, e), n in sorted(c.items()):
    print(f"{g:70s} {e:9s} {n}")
suel = [x for x in filas if x["estado"] != "igual" and (grupo(x["ruta"]).endswith("(archivos sueltos)") or x["ruta"].startswith("instrumento"))]
print("sueltos distintos:", ", ".join(f"{x['ruta'].split('/')[-1]} ({x['estado']})" for x in suel) or "ninguno")
print("inventario:", len(inv), "| vigilados hoy:", len(vistos), "| distintos del respaldo:", sum(1 for x in filas if x["estado"] != "igual"))
if "--lista" in sys.argv:
    with open(av.AMPLIADA / "cambios_frente_al_respaldo.csv", "w", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, fieldnames=["ruta", "estado"]); w.writeheader(); w.writerows(x for x in filas if x["estado"] != "igual")
