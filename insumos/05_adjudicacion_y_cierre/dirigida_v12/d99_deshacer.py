# d99_deshacer.py: deshace la lectura dirigida en 02_datos\intermedios\ con el respaldo del 3 de diciembre de 2026.
#   - restaura desde intermedios\respaldo_antes_dirigida_2026-12-03\ todo archivo del INVENTARIO.csv que hoy sea distinto o falte;
#   - borra los archivos nuevos (los que no están en el inventario) de las mismas carpetas: archivos sueltos de codificacion_v10 y
#     corpus_v10, adjudicacion_clave, adjudicacion_LOCAL, salidas crudas de B (b_v3_297fab8f1f) y texto y extracción de las notas.
# NO borra: las páginas bajadas (cache_web), las bitácoras de red (dirigida_v12_*.csv: las peticiones se hicieron y deben constar),
# intermedios\dirigida_v12\, la bitácora de la tanda ni 02_datos\base_v12_dirigida\ (se borran a mano si se quiere).
# Sin --ejecutar solo cuenta lo que haría. Uso: python -I d99_deshacer.py [--ejecutar]
import sys, shutil, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dv_comun as dv

ejecutar = "--ejecutar" in sys.argv
inv = {r["ruta"]: r for r in dv.leer_csv(dv.RESPALDO / "INVENTARIO.csv")}
actual = [f for f in sorted(dv.COD.iterdir()) if f.is_file()] + [f for f in sorted(dv.CORPUS.iterdir()) if f.is_file()]
for d in (dv.COD / "adjudicacion_clave", dv.COD / "adjudicacion_LOCAL", dv.COD / "b_crudo_LOCAL" / "b_v3_297fab8f1f_qwen3-8b",
          dv.CORPUS / "texto_LOCAL", dv.CORPUS / "extraccion_LOCAL"):
    actual += sorted(x for x in d.rglob("*") if x.is_file())
vistos, restaurar, borrar = set(), [], []
for f in actual:
    rel = f.relative_to(dv.INT).as_posix(); vistos.add(rel)
    if rel not in inv:
        borrar.append(f)
    elif f.stat().st_size != int(inv[rel]["bytes"]) or dv.sha256(f) != inv[rel]["sha256"]:
        restaurar.append(rel)
restaurar += [r for r in inv if r not in vistos]
print("por restaurar:", len(restaurar), "| nuevos por borrar:", len(borrar), "| ejecutar:", ejecutar)
if ejecutar:
    for rel in restaurar:
        dst = dv.INT / rel; dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dv.RESPALDO / rel, dst)
    for f in borrar:
        f.unlink()
    for d in sorted((dv.COD / "adjudicacion_LOCAL").iterdir()):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    print("hecho; comprobar con d2b_cambios.py (todo debe salir igual)")
