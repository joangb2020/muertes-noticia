# a2_respaldo.py: respaldo fechado de todo lo que la ampliación puede tocar en 02_datos\intermedios\, antes de tocarlo.
# Es un respaldo COMPLETO (no incremental frente al de la dirigida): así deshacer es una sola operación con una sola fuente y no
# depende de que el respaldo de la dirigida siga en su sitio. Copia (con fecha y hora de cada archivo) a
# intermedios\respaldo_antes_ampliada_2026-12-03\ con la misma ruta relativa:
#   codificacion_v10\  archivos sueltos, adjudicacion_clave\, adjudicacion_LOCAL\ y b_crudo_LOCAL\b_v3_297fab8f1f_qwen3-8b\;
#   corpus_v10\        archivos sueltos, texto_LOCAL\ y extraccion_LOCAL\;
#   instrumento_v10\   salidas del instrumento de 2024 y 2025 (celdas, evidencia, candidatas, cobertura): la tarea de los mapas
#                      recuperados las parchea.
# Escribe INVENTARIO.csv (ruta relativa, bytes, SHA-256) para comprobar después qué cambió (a2b_cambios.py) y para deshacer
# (a99_deshacer.py). No copia cache_web (solo crece), las bitácoras de red ni los logs. Uso: python -I a2_respaldo.py
import sys, csv, shutil, pathlib, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import av_comun as av

if (av.RESPALDO / "INVENTARIO.csv").exists():
    sys.exit("el respaldo ya existe: no se pisa")
av.RESPALDO.mkdir(exist_ok=True)
filas = []
for f in av.archivos_vigilados():
    rel = f.relative_to(av.INT)
    dst = av.RESPALDO / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, dst)
    h = av.sha256(dst)
    assert h == av.sha256(f), f"copia distinta: {rel}"
    filas.append({"ruta": rel.as_posix(), "bytes": dst.stat().st_size, "sha256": h})
with open(av.RESPALDO / "INVENTARIO.csv", "w", newline="", encoding="utf-8") as g:
    w = csv.DictWriter(g, fieldnames=["ruta", "bytes", "sha256"]); w.writeheader(); w.writerows(filas)
(av.RESPALDO / "LEEME.txt").write_text(
    f"Respaldo hecho el {dt.datetime.now().isoformat(timespec='seconds')} por 02_datos\\scripts\\ampliada_v12\\a2_respaldo.py, antes de la "
    "ampliación de la v12 (pares colaterales y mapas diarios recuperados).\nEstado de 02_datos\\intermedios\\ tal como lo dejó la lectura "
    "dirigida (base_v12_dirigida, 3 de diciembre de 2026, 16:09).\n"
    "Para deshacer la ampliación: python -I 02_datos\\scripts\\ampliada_v12\\a99_deshacer.py --ejecutar\n", encoding="utf-8")
print("archivos respaldados", len(filas), "bytes", sum(x["bytes"] for x in filas))
