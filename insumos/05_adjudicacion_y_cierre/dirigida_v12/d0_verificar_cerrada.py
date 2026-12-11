# d0_verificar_cerrada.py: comprueba que 02_datos\base_v10_cerrada\ sigue idéntica a su MANIFIESTO.json (bytes y SHA-256 de cada
# archivo, ningún archivo de más) y guarda el resultado con una etiqueta en intermedios\dirigida_v12\verificacion_cerrada.json.
# Uso: python -I d0_verificar_cerrada.py <etiqueta>      (antes, despues, ...)
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dv_comun as dv

etiqueta = sys.argv[1] if len(sys.argv) > 1 else "control"
r = dv.verificar_cerrada()
f = dv.DIRIGIDA / "verificacion_cerrada.json"
todo = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
todo[etiqueta] = r
f.write_text(json.dumps(todo, indent=1, ensure_ascii=False), encoding="utf-8")
print(etiqueta, json.dumps(r, ensure_ascii=False))
sys.exit(0 if r["identica"] else 1)
