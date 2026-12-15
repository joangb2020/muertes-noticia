# g01: baja los cinco PDF de Indepaz autorizados por el autor, con prensa_web.Raspador (robots.txt, pausa, tope, bitacora).
# Guarda en fuentes_indepaz\ y anota tamano y SHA-256. No abre los PDF.
import sys, pathlib, hashlib, csv, datetime as dt

MN = pathlib.Path(r"<raiz_de_trabajo>")
sys.path.insert(0, str(MN / "herramientas"))
from prensa_web import Raspador  # noqa: E402

AQUI = MN / "<carpeta_de_estudios>" / "grupos_armados"
DEST = AQUI / "fuentes_indepaz"
DEST.mkdir(exist_ok=True)

URLS = {
    "I1_colombia_en_transformacion_2024-12.pdf": "https://indepaz.org.co/wp-content/uploads/2024/12/Colombia-en-transformacion.-retos-y-estrategias-frente-al-conflicto-armado-y-las-economias-ilegales.pdf",
    "I2_clan_del_golfo_2026-04.pdf": "https://indepaz.org.co/wp-content/uploads/2026/04/El-Clan-del-Golfo-EGC-expansion-territorial-y-redes-con-la-mafia-internacional.pdf",
    "I3_informe_grupos_2022-11.pdf": "https://indepaz.org.co/wp-content/uploads/2022/11/INFORME_GRUPOS_FINAL_NOV28.pdf",
    "I4_resumen_grupos_2022-11.pdf": "https://indepaz.org.co/wp-content/uploads/2022/11/RESUMEN_GRUPOS_2022.pdf",
    "I5_cese_2023-2024.pdf": "https://indepaz.org.co/wp-content/uploads/2024/02/CESE-2023-2024-2.pdf",
}

r = Raspador(raiz=MN / "02_datos", tarea="grupos_armados_canon_2026-12-11", tope=120, timeout=180)
filas = []
for nombre, url in URLS.items():
    destino = DEST / nombre
    if destino.exists():
        datos = destino.read_bytes()
        http, origen = 200, "ya en disco"
    else:
        d = r.bajar(url, binario=True)
        http, origen = d["http"], ("cache" if d.get("desde_cache") else "red")
        datos = d["html"] if http == 200 else b""
        if http == 200 and datos[:5] == b"%PDF-":
            destino.write_bytes(datos)
        elif http == 200:
            print(nombre, "no empieza por %PDF-; no se guarda")
            datos = b""
    filas.append({"archivo": nombre, "url": url, "http": http, "origen": origen, "bytes": len(datos),
                  "sha256": hashlib.sha256(datos).hexdigest() if datos else "",
                  "fecha": dt.datetime.now().isoformat(timespec="seconds")})
    print(filas[-1])

with open(DEST / "MANIFIESTO.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0]))
    w.writeheader()
    w.writerows(filas)
print("peticiones de red usadas en la tarea:", r.n)
