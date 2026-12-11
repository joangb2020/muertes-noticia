# f6_manifiesto.py: MANIFIESTO.json de 02_datos\base_v10_cerrada\ (SHA-256, bytes y filas de cada archivo, fecha y procedencia).
# Se corre al final, después de escribir LEEME.md. Uso: python -I f6_manifiesto.py
import hashlib, json, pathlib, datetime as dt

OUT = pathlib.Path(r"D:\Maestria2024\Clases\Redes\Proyecto\MuertesNoticia\02_datos\base_v10_cerrada")
archivos = []
for f in sorted(OUT.iterdir()):
    if not f.is_file() or f.name == "MANIFIESTO.json":
        continue
    b = f.read_bytes()
    d = {"archivo": f.name, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    if f.suffix == ".csv":
        d["filas"] = max(b.count(b"\n") - 1, 0)
    archivos.append(d)
m = {"base": "v10 cerrada 2022 a 2026", "proyecto": "¿Qué muertes son noticia? (Redes, 2026-II)",
     "fecha": dt.datetime.now().isoformat(timespec="seconds"),
     "construida_con": ["02_datos/scripts/cierre_v10/f1_fase_cpu.py", "f2_lotes.py", "f3_codificador_B.py", "f4_unir.py", "f5_base.py",
                        "base_comun.py", "02_datos/scripts/codificacion_v10/c07_ciclo.py, c07d, c12, c04 (b_v3), c06, c07b",
                        "02_datos/scripts/instrumento_v10/verdad.py"],
     "codificacion": "automática: reglas (A), qwen3:8b local por Ollama con instrucción b_v3 huella 297fab8f1f y modelo 500a1f067a9f (B), "
                     "un modelo de lenguaje como adjudicador (identificador en METODO.md); ninguna lectura humana",
     "distribucion": "NO publicar ni empaquetar: identificadores y atributos derivados de la lista de Indepaz, que no se redistribuye",
     "archivos": archivos}
(OUT / "MANIFIESTO.json").write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(m, indent=1, ensure_ascii=False))
