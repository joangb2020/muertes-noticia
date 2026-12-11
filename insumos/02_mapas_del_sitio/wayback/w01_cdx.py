# w01_cdx.py: corre el plan de consultas al índice CDX del archivo de Internet (plan_consultas.csv de w00_diseno.py).
# Por la librería del proyecto (robots.txt, 4 s de pausa en web.archive.org coordinada entre procesos, tope, bitácora y caché).
# Solo pide el índice (URL original y marca de la primera captura), nunca páginas. Filtros: respuesta 200, text/html, sin
# parámetros en la URL (las variantes utm duplican las notas), una fila por URL (collapse=urlkey).
# Escribe intermedios\wayback\cdx\<id_consulta>.csv.gz y una fila por consulta en intermedios\wayback\consultas_cdx.csv.
# Uso: python -I w01_cdx.py [--medios a,b] [--anios 2024,2025] [--limite 5000] [--cupo N] [--ids q0001,q0002]
import sys, time, json, gzip, pathlib, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun_wb import *
from prensa_web import TopeAlcanzado

BASE = "https://web.archive.org/cdx/search/cdx"
FILTROS = ("statuscode:200", "mimetype:text/html", "!original:.*\\?.*")
PAUSA_TRAS_PAGINA = 15


def url_cdx(prefijo, desde, hasta, limite, clave):
    p = {"url": prefijo, "matchType": "prefix", "output": "json", "fl": "original,timestamp", "collapse": "urlkey",
         "limit": limite, "showResumeKey": "true"}
    if desde: p["from"] = desde
    if hasta: p["to"] = hasta
    if clave: p["resumeKey"] = clave
    return BASE + "?" + urllib.parse.urlencode(p) + "".join(f"&filter={urllib.parse.quote(x)}" for x in FILTROS)


def listar(r, prefijo, desde, hasta, limite):
    """Todas las páginas de una consulta (resumeKey). Devuelve (filas, paginas, http_ultimo, completa, peticiones)."""
    filas, clave, pags, n0 = [], None, 0, r.n
    lim = limite
    while True:
        d = r.bajar(url_cdx(prefijo, desde, hasta, lim, clave))
        # 504 o tiempo agotado: la página recorrió demasiado índice; se pide la misma posición con la mitad de filas (hasta 2 veces)
        while d["http"] in (504, 0) and lim > limite // 4:
            lim //= 2
            d = r.bajar(url_cdx(prefijo, desde, hasta, lim, clave))
        if d["http"] != 200:
            return filas, pags, d["http"], False, r.n - n0
        pags += 1
        if not d.get("desde_cache"):
            time.sleep(PAUSA_TRAS_PAGINA)   # cortesía: tras una página pesada la Wayback suele responder 503 a la siguiente
        txt = d["html"].strip()
        if not txt:
            return filas, pags, 200, True, r.n - n0
        datos = json.loads(txt)
        cab, clave = (datos[0] if datos else []), None
        for f in datos[1:]:
            if not f: continue
            if len(f) == 1: clave = f[0]; continue
            filas.append(dict(zip(cab, f)))
        if not clave:
            return filas, pags, 200, True, r.n - n0


def sufijos(prefijo):
    """Partición de un prefijo que la Wayback no alcanza a recorrer (504): por mes si termina en /AAAA/, si no por primer carácter del
    slug (a-z, 0-9). Cada parte recorre solo su tramo del índice."""
    if re.search(r"/20\d\d/$", prefijo):
        return [f"{m:02d}/" for m in range(1, 13)]
    return list("abcdefghijklmnopqrstuvwxyz0123456789")


def listar_partido(r, q, limite):
    """Corre las partes de una consulta y, si todas quedan completas, devuelve la unión."""
    filas, pags, npet, http, completa = [], 0, 0, 200, True
    for s in sufijos(q.prefijo):
        f = CDX / f"{q.id_consulta}__{s.strip('/')}.csv.gz"
        if f.exists():
            filas += pd.read_csv(f, dtype=str, keep_default_na=False).to_dict("records"); continue
        fs, pg, h, comp, n = listar(r, q.prefijo + s, q.desde or None, q.hasta or None, limite)
        pags += pg; npet += n
        print("   parte", q.prefijo + s, len(fs), "filas", "http", h, "completa", int(comp), flush=True)
        if not comp:
            http, completa = h, False; continue
        with gzip.open(f, "wt", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh); w.writerow(["original", "timestamp"])
            for x in fs: w.writerow([x.get("original", ""), x.get("timestamp", "")])
        filas += fs
    return filas, pags, http, completa, npet


def main(argv):
    def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
    partir = "--partir" in argv
    plan = pd.read_csv(SAL / "plan_consultas.csv", dtype=str, keep_default_na=False)
    if arg("--medios"): plan = plan[plan.medio.isin(arg("--medios").split(","))]
    if arg("--anios"): plan = plan[plan.anio_tarea.isin(arg("--anios").split(","))]
    if arg("--ids"): plan = plan[plan.id_consulta.isin(arg("--ids").split(","))]
    if "--reverso" in argv: plan = plan.iloc[::-1]   # para que dos procesos recorran el mismo medio desde extremos opuestos
    limite = int(arg("--limite", 5000)); cupo = int(arg("--cupo", TOPE_GLOBAL))
    CDX.mkdir(parents=True, exist_ok=True)
    reg_f = SAL / "consultas_cdx.csv"
    hechas = set()
    if reg_f.exists():
        t = pd.read_csv(reg_f, dtype=str, keep_default_na=False)
        hechas = set(t[t.completa == "1"].id_consulta)
    usadas0 = usadas_global()
    for q in plan.itertuples():
        if q.id_consulta in hechas:
            continue
        gastadas = usadas_global() - usadas0
        if gastadas >= cupo:
            print("cupo de esta corrida agotado:", gastadas, flush=True); break
        r = raspador(q.medio, q.anio_tarea, cupo=cupo - gastadas)
        t0 = time.time()
        try:
            if partir:
                filas, pags, http, completa, npet = listar_partido(r, q, limite)
            else:
                filas, pags, http, completa, npet = listar(r, q.prefijo, q.desde or None, q.hasta or None, limite)
        except TopeAlcanzado as e:
            print("TOPE", e, flush=True); break
        seg = round(time.time() - t0, 1)
        with gzip.open(CDX / f"{q.id_consulta}.csv.gz", "wt", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh); w.writerow(["original", "timestamp"])
            for x in filas: w.writerow([x.get("original", ""), x.get("timestamp", "")])
        nuevo = not reg_f.exists()
        with open(reg_f, "a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=["id_consulta", "medio", "tarea", "prefijo", "desde", "hasta", "limite", "filas", "paginas",
                                               "peticiones", "http_ultimo", "completa", "segundos", "hora"])
            if nuevo: w.writeheader()
            w.writerow({"id_consulta": q.id_consulta, "medio": q.medio, "tarea": q.tarea, "prefijo": q.prefijo, "desde": q.desde, "hasta": q.hasta,
                        "limite": limite, "filas": len(filas), "paginas": pags, "peticiones": npet, "http_ultimo": http,
                        "completa": int(completa), "segundos": seg, "hora": time.strftime("%H:%M:%S")})
        print(q.id_consulta, q.prefijo, q.desde, q.hasta, "filas", len(filas), "pags", pags, "pet", npet, "http", http,
              "completa", int(completa), f"{seg} s", "global", usadas_global(), flush=True)
    print("fin; peticiones globales wb_*:", usadas_global(), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
