# d2_respaldo.py: respaldo fechado de todo lo que la lectura dirigida puede tocar en 02_datos\intermedios\, antes de tocarlo.
# Copia (con fecha y hora de cada archivo) a intermedios\respaldo_antes_dirigida_2026-12-03\ con la misma ruta relativa:
#   codificacion_v10\  archivos sueltos (pares, códigos, verdad, listas de B, ciclos), adjudicacion_clave\, adjudicacion_LOCAL\ y
#                      b_crudo_LOCAL\b_v3_297fab8f1f_qwen3-8b\ (salidas crudas de B del cierre);
#   corpus_v10\        archivos sueltos (notas.csv, urls_corpus.csv, de_pago.json, ...), texto_LOCAL\ y extraccion_LOCAL\.
# Escribe INVENTARIO.csv (ruta relativa, bytes, SHA-256) para comprobar después qué cambió y para deshacer (d99_deshacer.py).
# No copia cache_web (solo crece: una página nueva por petición) ni los logs. Uso: python -I d2_respaldo.py
import sys, csv, shutil, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dv_comun as dv

if (dv.RESPALDO / "INVENTARIO.csv").exists():
    sys.exit("el respaldo ya existe: no se pisa")
dv.RESPALDO.mkdir(exist_ok=True)
origenes = []
for f in sorted(dv.COD.iterdir()):
    if f.is_file():
        origenes.append(f)
for d in (dv.COD / "adjudicacion_clave", dv.COD / "adjudicacion_LOCAL", dv.COD / "b_crudo_LOCAL" / "b_v3_297fab8f1f_qwen3-8b",
          dv.CORPUS / "texto_LOCAL", dv.CORPUS / "extraccion_LOCAL"):
    origenes += sorted(x for x in d.rglob("*") if x.is_file())
for f in sorted(dv.CORPUS.iterdir()):
    if f.is_file():
        origenes.append(f)
filas = []
for f in origenes:
    rel = f.relative_to(dv.INT)
    dst = dv.RESPALDO / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, dst)
    h = dv.sha256(dst)
    assert h == dv.sha256(f), f"copia distinta: {rel}"
    filas.append({"ruta": rel.as_posix(), "bytes": dst.stat().st_size, "sha256": h})
with open(dv.RESPALDO / "INVENTARIO.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.DictWriter(g, fieldnames=["ruta", "bytes", "sha256"]); w.writeheader(); w.writerows(filas)
(dv.RESPALDO / "LEEME.txt").write_text(
    f"Respaldo hecho el {dt.datetime.now().isoformat(timespec='seconds')} por 02_datos\\scripts\\dirigida_v12\\d2_respaldo.py, antes de la "
    "lectura dirigida de la v12.\nEstado de 02_datos\\intermedios\\ tal como lo dejó el cierre de la v10 (1 de diciembre de 2026).\n"
    "Para deshacer la lectura dirigida: python -I 02_datos\\scripts\\dirigida_v12\\d99_deshacer.py --ejecutar\n", encoding="utf-8")
print("archivos respaldados", len(filas), "bytes", sum(x["bytes"] for x in filas))
