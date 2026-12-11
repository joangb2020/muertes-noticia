# e06_paginas.py: baja de la Wayback la página archivada de cada candidata, extrae texto, titular y fecha de publicación y codifica A
# en sus pares del conjunto. Todo lo que escribe vive en intermedios/wayback_heraldo_v12/ (nada en los intermedios compartidos).
#   Orden: primero notas con algún par de víctima sin nota; después por la mejor prioridad de la nota (1, 2, 3, 11, 12,
#   13; con --hasta 15 también 4, 5, 14 y 15). Como en c07, una nota no se baja si todas sus celdas del conjunto ya tienen un A = 1.
#   Red: Raspador (tarea wayback_heraldo_v12), solo web.archive.org (sufijo id_), como mucho un reintento por página, 25 s entre
#   páginas nuevas; si dos páginas seguidas fallan, 120 s más. Para al llegar al cupo.
#   Extracción: la de c02 (extraer, fecha_publicacion, etiquetar de limpieza.py, regla de pago: JSON-LD isAccessibleForFree falso o
#   clase «paywall» exacta => solo titular). Texto limpio en texto_LOCAL/ (NO redistribuir).
#   A: codificar_A de c03 y confirmar_por_cuerpo del instrumento (nombre_en_cuerpo), sin llamar al modelo de lenguaje.
# Salidas: paginas.csv (una fila por nota intentada, sin dirección ni titular) y pares_A.csv (una fila por par leído).
# Uso: python -I e06_paginas.py [--hasta 3|5|15] [--cupo 210] [--solo-cache] [--solo-sin-nota]
import sys, pathlib, re, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from e2_comun import *
sys.path.insert(0, str(DATOS / "scripts" / "codificacion_v10"))
from prensa_web import extraer, fecha_publicacion, TopeAlcanzado
import instrumento as I
from limpieza import etiquetar
from c03_codificador_A import codificar_A, Otras
from cv_comun import cargar_victimas, norm

RE_ERR = re.compile(r"p[aá]gina no encontrada|not found|error 404|no existe|ha sido eliminad|contenido no disponible", re.I)
RE_LIBRE = re.compile(r'"isAccessibleForFree"\s*:\s*"?(false|False|FALSE)"?')
RE_PAGO_CLASE = re.compile(r'class="(?:[^"]*\s)?paywall(?:\s[^"]*)?"', re.I)
F_PAG, F_PARES = SAL / "paginas.csv", SAL / "pares_A.csv"
PAUSA = 50


def guardar_texto(idn, d):
    f = TEXTO / idn[:2] / f"{idn}.json.gz"; f.parent.mkdir(exist_ok=True)
    with gzip.open(f, "wt", encoding="utf-8") as g: json.dump(d, g, ensure_ascii=False)


def leer_texto(idn):
    f = TEXTO / idn[:2] / f"{idn}.json.gz"
    if not f.exists(): return None
    with gzip.open(f, "rt", encoding="utf-8") as g: return json.load(g)


def procesar(idn, url, d):
    """Texto, metadatos y errores de una página archivada (como extraer_una + construir de c02)."""
    html = d.get("html") or ""
    uf = d.get("url_final") or ""
    orig_final = uf.split("id_/", 1)[1] if "id_/" in uf else url
    m = extraer(html, orig_final)
    fp, fuente = fecha_publicacion(m)
    pars = [p.strip() for p in (m.get("texto") or "").split("\n") if p.strip()]
    autor = m.get("ld_autor") or m.get("autor") or ""
    et = etiquetar(pars, autor if isinstance(autor, str) else "", m.get("img_pie") or "", set())
    tit = m.get("titulo") or m.get("h1") or ""; tit = tit if isinstance(tit, str) else ""
    desc = m.get("descripcion") or ""; desc = desc if isinstance(desc, str) else ""
    cuerpo = [p for p in et if p["papel"] == "cuerpo"]
    pal = sum(len(p["t"].split()) for p in cuerpo)
    err = []
    if I.url_canonica(orig_final).rstrip("/").count("/") <= 1 and I.url_canonica(url).count("/") >= 2: err.append("redirige_portada")
    if RE_ERR.search(tit) and pal < 150: err.append("error_404_blando")
    if pal == 0: err.append("sin_texto")
    pago = int(bool(RE_LIBRE.search(html) or RE_PAGO_CLASE.search(html)))
    fuente_texto = "wayback_html" if cuerpo and not err else ""
    if pago and (fuente_texto or tit):
        et = []; fuente_texto = "solo_titular"
    texto = {"id_nota": idn, "url": url, "medio": "heraldo", "titulo": tit, "descripcion": desc, "fecha_publicacion": fp,
             "parrafos": et, "fuente_texto": fuente_texto, "de_pago": pago, "solo_titular": int(fuente_texto == "solo_titular"),
             "seccion": m.get("ld_seccion") or m.get("og_seccion") or ""}
    meta = {"fuente_texto": fuente_texto, "fecha_publicacion": fp, "fuente_fecha": fuente, "palabras": pal, "con_titular": int(bool(tit)),
            "error": ";".join(err), "de_pago": pago}
    return texto, meta


def codificar(idn, texto, pares, V, O):
    filas = []
    cuerpo = " ".join([texto.get("titulo") or "", texto.get("descripcion") or ""] +
                      [p["t"] for p in texto.get("parrafos", []) if p.get("papel") in ("cuerpo", "pie")])
    for r in pares.itertuples():
        v = V.loc[r.id_victima]
        a = codificar_A(texto, v, O)
        c = I.confirmar_por_cuerpo(cuerpo, v["nombre"], v["municipio"], fecha_hecho=v["fecha"], fecha_nota=texto.get("fecha_publicacion") or None)
        fp = texto.get("fecha_publicacion") or ""
        dias = (pd.Timestamp(fp) - v["fecha"]).days if fp else np.nan
        filas.append({"id_nota": idn, "id_victima": r.id_victima, **a, "confirmacion": c["resultado"], "nombre_en_cuerpo": int(c["resultado"] == "nombre"),
                      "dias_desde_hecho": dias})
    return filas


def main():
    a = sys.argv
    hasta = int(a[a.index("--hasta") + 1]) if "--hasta" in a else 3
    cupo = int(a[a.index("--cupo") + 1]) if "--cupo" in a else TOPE
    solo_cache = "--solo-cache" in a
    E = pd.read_csv(SAL / "evidencia_LOCAL.csv", dtype=str, keep_default_na=False)
    E["prioridad"] = E.prioridad.astype(int)
    lect = {1, 2, 3, 11, 12, 13} | ({4, 5} if hasta >= 5 else set()) | ({14, 15} if hasta >= 15 else set())   # --hasta 5: también inciertas y extra del instrumento (como c07)
    S = E[E.prioridad.isin(lect)].copy()
    S["orden_p"] = S.prioridad.map(lambda p: p if p < 10 else p - 10 + 0.5)       # 1, 1.5, 2, 2.5, 3, 3.5...
    g = S.groupby("id_nota").agg(sin_nota=("sin_nota", lambda s: int((s == "1").any())), p=("orden_p", "min"), url=("url", "first"),
                                 ts=("timestamp", "first")).reset_index()
    g = g.sort_values(["sin_nota", "p", "id_nota"], ascending=[False, True, True])
    if "--solo-sin-nota" in a: g = g[g.sin_nota == 1]
    V = cargar_victimas(); O = Otras(V)
    # ya intentadas: con respuesta 200, o dos intentos fallidos (una nota que falló una vez se vuelve a pedir en otra corrida)
    PG = pd.read_csv(F_PAG, dtype=str) if F_PAG.exists() else pd.DataFrame(columns=["id_nota", "http"])
    # (los fallos por límite del servidor, 429 o 503, no cuentan hasta el tercero; otro fallo, como 404, cuenta a la primera)
    limitado = PG.http.isin(["429", "503", "0", "429_o_503", "503 sin insistir"])
    hechas = set(PG[PG.http == "200"].id_nota) | set(PG[~limitado].id_nota) | set(PG[limitado].id_nota.value_counts()[lambda s: s >= 3].index)
    PA = pd.read_csv(F_PARES, dtype=str) if F_PARES.exists() else pd.DataFrame(columns=["id_nota", "id_victima", "codigo_A"])
    con1 = set(PA[PA.codigo_A == "1"].id_victima)
    r = raspador()
    print("usadas al empezar:", r.n, "| notas en la lista:", len(g), "| ya intentadas:", len(hechas & set(g.id_nota)), flush=True)
    fallos_seguidos, nuevas = 0, 0
    for x in g.itertuples():
        if x.id_nota in hechas: continue
        pares = S[S.id_nota == x.id_nota].drop_duplicates("id_victima")
        if set(pares.id_victima) <= con1:
            continue                                               # todas sus celdas ya tienen un A = 1 (no se registra: puede volver)
        wurl = f"https://web.archive.org/web/{x.ts}id_/{x.url}"
        desde_cache = en_cache(wurl)
        if not desde_cache:
            if solo_cache: continue
            if r.n >= cupo - 1:
                print("cupo alcanzado", flush=True); break
            try:
                r.tope = min(cupo, r.n + 1)                   # sin reintento de la librería: un 429 para la corrida
                d = r.wayback_pagina(x.ts, x.url)
            except TopeAlcanzado:
                d = {"http": "429_o_503", "html": ""}
            finally:
                r.tope = TOPE
            nuevas += 1
        else:
            d = leer_cache(wurl); d["http"] = int(d.get("http") or 200)
        fila = {"id_nota": x.id_nota, "clave_cache": clave_cache(wurl), "captura": x.ts[:8], "http": d["http"], "sin_nota": x.sin_nota,
                "prioridad_min": x.p, "desde_cache": int(desde_cache), "hora": time.strftime("%H:%M:%S")}
        if d["http"] == 200:
            texto, meta = procesar(x.id_nota, x.url, d)
            guardar_texto(x.id_nota, texto)
            fila.update(meta)
            if meta["fuente_texto"]:
                filas = codificar(x.id_nota, texto, pares, V, O)
                nuevo = not F_PARES.exists()
                pd.DataFrame(filas).to_csv(F_PARES, mode="a", header=nuevo, index=False)
                con1 |= {f["id_victima"] for f in filas if f["codigo_A"] == "1"}
            fallos_seguidos = 0
        else:
            fallos_seguidos += 1
        nuevo = not F_PAG.exists()
        cols = ["id_nota", "clave_cache", "captura", "http", "sin_nota", "prioridad_min", "desde_cache", "hora", "fuente_texto",
                "fecha_publicacion", "fuente_fecha", "palabras", "con_titular", "error", "de_pago"]
        pd.DataFrame([fila]).reindex(columns=cols).to_csv(F_PAG, mode="a", header=nuevo, index=False)
        hechas.add(x.id_nota)
        print(f"nota {len(hechas)} http {d['http']} texto {fila.get('fuente_texto', '')} | usadas {r.n}/{TOPE}", flush=True)
        if not desde_cache and str(d["http"]) in ("429", "503", "0", "429_o_503"):
            print("limitado por el servidor: se para la corrida para enfriar", flush=True); sys.exit(3)
        if not desde_cache:
            time.sleep(PAUSA)
    print("fin: usadas", r.n, "| páginas nuevas pedidas", nuevas, flush=True)


if __name__ == "__main__":
    main()
