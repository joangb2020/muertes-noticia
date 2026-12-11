# a99_deshacer.py: deshace la ampliación de la v12 en 02_datos\intermedios\ con el respaldo del 3 de diciembre de 2026 (17:09).
#   - restaura desde intermedios\respaldo_antes_ampliada_2026-12-03\ todo archivo del INVENTARIO.csv que hoy sea distinto o falte;
#   - borra los archivos nuevos (los que no están en el inventario) de las mismas carpetas (av_comun.archivos_vigilados): archivos
#     sueltos de codificacion_v10 y corpus_v10, adjudicacion_clave, adjudicacion_LOCAL, salidas crudas de B (b_v3_297fab8f1f), texto y
#     extracción de las notas y las salidas del instrumento de 2024 y 2025.
# El estado que deja es el de la lectura dirigida terminada (base_v12_dirigida construida). NO borra: cache_web, las bitácoras de red
# (ampliada_v12_*.csv y nucleo_v12_*.csv: las peticiones se hicieron y deben constar), intermedios\ampliada_v12\ ni la bitácora.
# Sin --ejecutar solo cuenta lo que haría. Uso: python -I a99_deshacer.py [--ejecutar]
import sys, shutil, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import av_comun as av

ejecutar = "--ejecutar" in sys.argv
inv = {r["ruta"]: r for r in av.leer_csv(av.RESPALDO / "INVENTARIO.csv")}
vistos, restaurar, borrar = set(), [], []
for f in av.archivos_vigilados():
    rel = f.relative_to(av.INT).as_posix(); vistos.add(rel)
    if rel not in inv:
        borrar.append(f)
    elif f.stat().st_size != int(inv[rel]["bytes"]) or av.sha256(f) != inv[rel]["sha256"]:
        restaurar.append(rel)
restaurar += [r for r in inv if r not in vistos]
print("por restaurar:", len(restaurar), "| nuevos por borrar:", len(borrar), "| ejecutar:", ejecutar)
if ejecutar:
    for rel in restaurar:
        dst = av.INT / rel; dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(av.RESPALDO / rel, dst)
    for f in borrar:
        f.unlink()
    for d in sorted((av.COD / "adjudicacion_LOCAL").iterdir()):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    print("hecho; comprobar con a2b_cambios.py (todo debe salir igual)")
