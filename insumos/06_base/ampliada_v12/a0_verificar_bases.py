# a0_verificar_bases.py: comprueba que 02_datos\base_v10_cerrada\ y 02_datos\base_v12_dirigida\ siguen idénticas a sus
# MANIFIESTO.json (bytes y SHA-256 de cada archivo, ningún archivo de más) y guarda el resultado con una etiqueta en
# intermedios\ampliada_v12\verificacion_bases.json. Copia de dirigida_v12\d0_verificar_cerrada.py para las dos bases.
# Uso: python -I a0_verificar_bases.py <etiqueta>      (antes, despues, ...)
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import av_comun as av

etiqueta = sys.argv[1] if len(sys.argv) > 1 else "control"
r = {"base_v10_cerrada": av.verificar_base(av.CERRADA), "base_v12_dirigida": av.verificar_base(av.BASE_DIRIGIDA)}
f = av.AMPLIADA / "verificacion_bases.json"
todo = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
todo[etiqueta] = r
f.write_text(json.dumps(todo, indent=1, ensure_ascii=False), encoding="utf-8")
print(etiqueta, json.dumps(r, ensure_ascii=False))
sys.exit(0 if all(x["identica"] for x in r.values()) else 1)
