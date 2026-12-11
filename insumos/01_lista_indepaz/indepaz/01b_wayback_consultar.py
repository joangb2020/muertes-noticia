# 01b_wayback_consultar.py: consulta el indice del archivo de Internet (CDX) para los listados de Indepaz que ya no estan en el
# sitio (404 el 27-nov-2026) o que nunca tuvieron pagina propia (2019). Solo lista capturas; no baja contenido.
# Salida: crudos/indepaz/wayback/cdx_<n>.json
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import datetime as dt
from comun_indepaz import raspador, CRUDOS, sha256, escribir_manifiesto

CONSULTAS = [  # (url o prefijo, tipo, desde, hasta, filtros)
    ("indepaz.org.co/wp-content/uploads/2021/11/", "prefix", "2021", "2026", ("statuscode:200",)),
    ("indepaz.org.co/paz-al-liderazgo-social/", "exact", "2019", "2021", ("statuscode:200",)),
    ("indepaz.org.co/wp-content/uploads/2018/05/", "prefix", "2018", "2026", ("statuscode:200",)),
]
r = raspador()
(CRUDOS / "wayback").mkdir(exist_ok=True)
man = []
for k, (u, tipo, a, b, filt) in enumerate(CONSULTAS):
    filas = r.wayback_cdx(u, desde=a, hasta=b, tipo=tipo, filtros=filt, colapsar="urlkey" if tipo == "prefix" else "digest")
    (CRUDOS / "wayback" / f"cdx_{k}.json").write_text(json.dumps({"consulta": u, "filas": filas}, ensure_ascii=False, indent=1), encoding="utf-8")
    arch = CRUDOS / "wayback" / f"cdx_{k}.json"
    man.append({"archivo": f"wayback/cdx_{k}.json", "url": "https://web.archive.org/cdx/search/cdx?url=" + u, "url_final": "", "http": 200,
                "fecha_consulta": dt.datetime.fromtimestamp(arch.stat().st_mtime).isoformat(timespec="seconds"), "bytes": arch.stat().st_size,
                "sha256": sha256(arch), "desde_cache": "", "descripcion": "indice CDX del archivo de Internet (filas parseadas, JSON)"})
    print(u, len(filas))
    for f in filas[:80]:
        print("   ", f.get("timestamp"), f.get("mimetype"), f.get("length"), f.get("original"))
escribir_manifiesto(man)
print("peticiones de red en la tarea:", r.n)
