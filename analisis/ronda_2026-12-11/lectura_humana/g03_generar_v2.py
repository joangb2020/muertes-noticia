# g03_generar_v2.py: arma lectura_LOCAL_v2.html con el diseño corregido de la búsqueda independiente, SIN cambiar el lote.
# Toma los datos que ya están dentro de lectura_LOCAL.html (mismos casos, mismas notas, mismas víctimas, mismo lote
# LH-6b323294, misma clave_casos_LOCAL.csv) y los mete en app_plantilla_v2.html. No toca lectura_LOCAL.html ni la plantilla vieja.
# Cambios de la versión 2 (dictamen externo, punto 1.17):
#   - búsqueda independiente desde t−3 (antes: desde t) hasta t+45, con la fecha de la nota hallada: la aplicación separa lo
#     hallado dentro de la ventana del estudio (t−3 a t+21) de lo posterior;
#   - la búsqueda va primero: los casos de las tandas 1 a 3 cuya víctima está en la búsqueda esperan a que esa búsqueda esté
#     completa (39 casos: 2 de la tanda 1, 33 de la 2 y 4 de la 3); cada respuesta guarda si la búsqueda ya estaba completa;
#   - «No evaluable» es una respuesta propia en la búsqueda (reemplaza «No pude buscar») y es el rótulo de la respuesta x;
#   - el avance se guarda con otra clave del navegador (f10v2:) y el CSV se llama lecturas_v2_...: no se mezcla con la v1.
# Uso: python -I -X utf8 g03_generar_v2.py
import json, pathlib, collections, datetime as dt

AQUI = pathlib.Path(__file__).resolve().parent
viejo = (AQUI / "lectura_LOCAL.html").read_text(encoding="utf-8")
i = viejo.index("const D = ") + len("const D = ")
j = viejo.index(";\nconst $ = ", i)
D = json.loads(viejo[i:j])
D["meta"]["version_app"] = 2
D["meta"]["creado_v2"] = dt.datetime.now().isoformat(timespec="seconds")
D["meta"]["ventana_busqueda"] = {"desde": -3, "ventana_hasta": 21, "busca_hasta": 45}
dv = {d["v"] for d in D["D"]}
esperan = collections.Counter(c["t"] for c in D["casos"] if c["v"] in dv)
plantilla = (AQUI / "app_plantilla_v2.html").read_text(encoding="utf-8")
assert plantilla.count("/*__DATOS__*/null") == 1
js = json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
(AQUI / "lectura_LOCAL_v2.html").write_text(plantilla.replace("/*__DATOS__*/null", js), encoding="utf-8")
inf = {"lote": D["meta"]["lote"], "version_app": 2, "casos_por_tanda": dict(collections.Counter(c["t"] for c in D["casos"])),
       "victimas_busqueda": len(D["D"]), "medios_con_archivo_en_busqueda": sum(m["obs"] for d in D["D"] for m in d["medios"]),
       "casos_que_esperan_la_busqueda_por_tanda": dict(esperan)}
(AQUI / "g03_informe_v2.json").write_text(json.dumps(inf, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(inf, ensure_ascii=False, indent=1))
